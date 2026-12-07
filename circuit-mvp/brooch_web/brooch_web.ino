// Brooch + web master control (one sketch).
//  Qwiic Button: press -> eyelid opens, button glows, records to SD.
//                press again -> saves WAV, eyelid closes.
//  Web: join Wi-Fi "Brooch-Servo" (password brooch123), open http://192.168.4.1
//       Center button, slider, steps, and "Save as CLOSED / OPEN" for the brooch.
// Wiring: servo signal D2 / 5V / GND. Qwiic Button GND, 3V3, D4 (SDA), D5 (SCL).
// microSD (FAT32) in the Sense board slot. Mic is built in.
// Camera (Sense board): one photo per recording, saved as entry_NNNN.jpg next to entry_NNNN.wav.
//   Needs PSRAM "OPI" in the board settings for full-size photos.
#include <ESP_I2S.h>
#include <Wire.h>
#include <SparkFun_Qwiic_Button.h>
#include <FS.h>
#include <SD.h>
#include <WiFi.h>
#include <WebServer.h>
#include <Preferences.h>
#include "esp_camera.h"

const char* AP_SSID = "Brooch-Servo";
const char* AP_PASS = "brooch123";
const int SERVO_PIN = D2;
const int SD_CS = 21;
const int MOVE_MS = 350;
const uint32_t SAMPLE_RATE = 16000;
const int GAIN = 4;
const uint32_t MAX_RECORD_MS = 5UL * 60 * 1000;

QwiicButton button;
I2SClass i2s;
WebServer server(80);
Preferences prefs;

int closedDeg = 180, openDeg = 0;   // saved from the web page
float curDeg = 180;
const unsigned long SERVO_HOLD_MS = 600;
unsigned long lastServoMs = 0;
bool servoResting = false;
bool recording = false;
volatile bool webToggle = false;   // web Record/Stop button
bool haveButton = false;
bool haveCam = false;
String curFile = "", lastFile = "";
float lastSecs = 0;

// ---------- Servo ----------
void servoDeg(float deg) {
  curDeg = constrain(deg, 0, 180);
  // 500-2400 us (was 500-2500): 2500 drives this servo past its end stop.
  float us = 500 + curDeg * 1900.0 / 180.0;
  ledcWrite(SERVO_PIN, (uint32_t)(us * 16383.0 / 20000.0));
  lastServoMs = millis();
  servoResting = false;
}
// Stop sending pulses shortly after the last move, so the servo goes quiet
// instead of twitching while it holds position. The gears keep it in place.
void servoRest() {
  if (!servoResting && millis() - lastServoMs > SERVO_HOLD_MS) {
    ledcWrite(SERVO_PIN, 0);
    servoResting = true;
  }
}
void moveSmooth(float to, int ms) {
  float from = curDeg;
  unsigned long t0 = millis();
  while (true) {
    float u = (millis() - t0) / (float)ms;
    if (u > 1) u = 1;
    servoDeg(from + (to - from) * u * u * (3 - 2 * u));
    server.handleClient();
    if (u >= 1) break;
    delay(10);
  }
}

// ---------- Button ----------
bool buttonPressed() {
  if (webToggle) { webToggle = false; return true; }
  if (!haveButton) return false;
  static bool was = false;
  static unsigned long last = 0;
  if (millis() - last < 20) return false;
  last = millis();
  bool now = button.isPressed();
  bool p = now && !was;
  was = now;
  return p;
}
void led(bool on) { if (!haveButton) return; if (on) button.LEDon(150); else button.LEDoff(); }

// ---------- Camera ----------
// Pins of the XIAO ESP32S3 Sense camera connector (CAMERA_MODEL_XIAO_ESP32S3).
bool setupCamera() {
  camera_config_t c = {};
  // The servo already uses LEDC channel 0 / timer 0 at 50 Hz. The camera clock must not share them.
  c.ledc_channel = LEDC_CHANNEL_4; c.ledc_timer = LEDC_TIMER_2;
  c.pin_d0 = 15; c.pin_d1 = 17; c.pin_d2 = 18; c.pin_d3 = 16; c.pin_d4 = 14; c.pin_d5 = 12; c.pin_d6 = 11; c.pin_d7 = 48;
  c.pin_xclk = 10; c.pin_pclk = 13; c.pin_vsync = 38; c.pin_href = 47;
  c.pin_sccb_sda = 40; c.pin_sccb_scl = 39; c.pin_pwdn = -1; c.pin_reset = -1;
  c.xclk_freq_hz = 20000000;
  c.pixel_format = PIXFORMAT_JPEG;
  bool big = psramFound();
  c.frame_size = big ? FRAMESIZE_UXGA : FRAMESIZE_SVGA;   // 1600x1200, or 800x600 without PSRAM
  c.jpeg_quality = 10;
  c.fb_count = 1;
  c.fb_location = big ? CAMERA_FB_IN_PSRAM : CAMERA_FB_IN_DRAM;
  c.grab_mode = CAMERA_GRAB_WHEN_EMPTY;
  if (esp_camera_init(&c) != ESP_OK) return false;
  sensor_t* s = esp_camera_sensor_get();
  if (s && s->id.PID == OV3660_PID) { s->set_vflip(s, 1); s->set_brightness(s, 1); s->set_saturation(s, -2); }
  return true;
}
// The buffered frame is old (and dark, if the eyelid was closed), so a few are thrown away first.
camera_fb_t* freshFrame() {
  for (int i = 0; i < 3; i++) { camera_fb_t* old = esp_camera_fb_get(); if (old) esp_camera_fb_return(old); }
  return esp_camera_fb_get();
}
// The photo is taken just after the recording has started, in its own task, so the audio has no gap.
// The picture waits in memory and is written to the SD card once the recording has been saved.
camera_fb_t* volatile photoFb = NULL;
volatile bool photoBusy = false;
void photoTask(void*) { photoFb = freshFrame(); photoBusy = false; vTaskDelete(NULL); }
void startPhoto() {
  if (!haveCam || photoBusy) return;
  if (photoFb) { esp_camera_fb_return(photoFb); photoFb = NULL; }
  photoBusy = true;
  if (xTaskCreate(photoTask, "photo", 4096, NULL, 1, NULL) != pdPASS) photoBusy = false;
}
bool savePhoto(const String& path) {
  if (!haveCam) return false;
  for (int i = 0; i < 300 && photoBusy; i++) delay(10);
  camera_fb_t* fb = photoFb; photoFb = NULL;
  if (!fb) { Serial.println("Camera gave no picture"); return false; }
  File f = SD.open(path, FILE_WRITE);
  bool ok = false;
  if (f) { ok = f.write(fb->buf, fb->len) == fb->len; f.close(); }
  Serial.printf("Photo %s: %u bytes, %s\n", path.c_str(), (unsigned)fb->len, ok ? "saved" : "NOT saved");
  esp_camera_fb_return(fb);
  return ok;
}

// ---------- WAV ----------
void put16(uint8_t* p, uint16_t v) { p[0] = v; p[1] = v >> 8; }
void put32(uint8_t* p, uint32_t v) { for (int i = 0; i < 4; i++) p[i] = v >> (8 * i); }
void wavHeader(uint8_t* h, uint32_t n) {
  memcpy(h, "RIFF", 4); put32(h + 4, 36 + n); memcpy(h + 8, "WAVEfmt ", 8);
  put32(h + 16, 16); put16(h + 20, 1); put16(h + 22, 1);
  put32(h + 24, SAMPLE_RATE); put32(h + 28, SAMPLE_RATE * 2);
  put16(h + 32, 2); put16(h + 34, 16); memcpy(h + 36, "data", 4); put32(h + 40, n);
}
String nextFileName() {
  char name[40];
  for (int i = 1; i < 10000; i++) {
    snprintf(name, sizeof(name), "/entry_%04d.wav", i);
    if (!SD.exists(name)) break;
  }
  return String(name);
}
uint32_t recordToFile(const String& path) {
  File f = SD.open(path, FILE_WRITE);
  if (!f) { Serial.println("Could not open file"); led(false); moveSmooth(closedDeg, MOVE_MS); return 0; }
  uint8_t header[44]; wavHeader(header, 0); f.write(header, 44);
  static int16_t buf[512];
  uint32_t total = 0;
  unsigned long t0 = millis();
  while (millis() - t0 < MAX_RECORD_MS) {
    size_t n = i2s.readBytes((char*)buf, sizeof(buf));
    for (size_t i = 0; i < n / 2; i++) {
      int32_t v = (int32_t)buf[i] * GAIN;
      buf[i] = v > 32767 ? 32767 : (v < -32768 ? -32768 : v);
    }
    f.write((uint8_t*)buf, n);
    total += n;
    server.handleClient();
    servoRest();
    if (buttonPressed()) break;
  }
  // Light off and eyelid closed first, so the response to the press is immediate; the SD card can take a moment.
  led(false);
  moveSmooth(closedDeg, MOVE_MS);
  f.close();
  f = SD.open(path, "r+");
  if (f) { wavHeader(header, total); f.seek(0); f.write(header, 44); f.close(); }
  return total;
}

// ---------- Web ----------
String state() {
  return String((int)round(curDeg)) + "," + closedDeg + "," + openDeg + "," + (recording ? 1 : 0) + "," +
         (haveButton ? 1 : 0) + "," + curFile + "," + lastFile + "," + String(lastSecs, 1) + "," + (haveCam ? 1 : 0);
}
const char PAGE[] PROGMEM = R"HTML(<!DOCTYPE html>
<html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Brooch</title>
<style>
body{font-family:-apple-system,system-ui,sans-serif;text-align:center;margin:0;padding:20px;background:#f4f1ea;color:#222}
h1{font-size:20px;margin:0}
#a{font-size:64px;font-weight:700;margin:6px 0 0}
#info{color:#555;margin-bottom:6px}
#rec{color:#c33;font-weight:700;min-height:20px}
.row{display:flex;gap:10px;justify-content:center;margin:10px 0;flex-wrap:wrap}
button{font-size:20px;padding:14px 0;width:130px;border:0;border-radius:14px;background:#1f4fa8;color:#fff}
button:active{opacity:.7}
.c{width:100%;max-width:300px;background:#c33;font-size:24px}
.s button{width:56px;font-size:16px;padding:10px 0;background:#ccc;color:#222}
.s button.on{background:#222;color:#fff}
.k button{background:#6a5;font-size:16px;width:150px}
.t button{width:140px;font-size:16px;padding:10px 0;background:#ccc;color:#222}
.t button.on{background:#222;color:#fff}
input[type=range]{width:100%;height:40px}
</style></head><body>
<h1>Brooch master control</h1>
<div class="row t"><button id="t0" class="on" onclick="tab(0)">Control</button><button id="t1" onclick="tab(1)">Recordings</button></div>
<div id="p0">
<div id="a">--&deg;</div><div id="info"></div><div id="rec"></div>
<div class="row"><button id="rb" class="c" style="background:#222" onclick="call('/record')">&#9679; Record</button></div>
<div id="files" style="color:#555;font-size:14px"></div>
<div class="row"><button class="c" style="background:#555" onclick="snap()">Test photo</button></div>
<img id="ph" style="display:none;width:100%;max-width:400px;border-radius:10px">
<div class="row"><button class="c" onclick="call('/set?a=90')">Center (90&deg;)</button></div>
<input id="r" type="range" min="0" max="180" step="1" oninput="slide(this.value)">
<div class="row s" id="steps"></div>
<div class="row"><button onclick="step(-1)">&minus;<span class="sv">10</span>&deg;</button><button onclick="step(1)">+<span class="sv">10</span>&deg;</button></div>
<div class="row k"><button onclick="call('/saveclosed')">Save as CLOSED</button><button onclick="call('/saveopen')">Save as OPEN</button></div>
<div class="row k"><button onclick="call('/goclosed')">Go to closed</button><button onclick="call('/goopen')">Go to open</button></div>
</div>
<div id="p1" style="display:none">
<audio id="au" controls style="width:100%;max-width:400px;margin-top:8px"></audio>
<img id="pj" style="display:none;width:100%;max-width:400px;border-radius:10px;margin-top:8px">
<div id="none" style="color:#555;margin:10px 0">No recordings yet</div>
<div id="list" style="margin:6px 0"></div>
</div>
<script>
function tab(i){for(var k=0;k<2;k++){document.getElementById('p'+k).style.display=k==i?'':'none';document.getElementById('t'+k).className=k==i?'on':''}}
var st=10,t=null,S=[1,5,10,45,90],box=document.getElementById('steps');
S.forEach(function(n){var b=document.createElement('button');b.textContent=n+'°';b.onclick=function(){st=n;mark()};box.appendChild(b)});
function mark(){[].forEach.call(box.children,function(b,i){b.className=S[i]==st?'on':''});[].forEach.call(document.querySelectorAll('.sv'),function(e){e.textContent=st})}
function show(x){var p=x.split(',');document.getElementById('a').innerHTML=p[0]+'&deg;';document.getElementById('r').value=p[0];
document.getElementById('info').textContent='Brooch: closed '+p[1]+'°, open '+p[2]+'°';
var r=p[3]=='1';document.getElementById('rec').textContent=r?'● RECORDING '+p[5]:'';
document.getElementById('rb').innerHTML=r?'&#9632; Stop &amp; save':'&#9679; Record';
document.getElementById('files').textContent='Qwiic Button: '+(p[4]=='1'?'connected':'NOT FOUND')+'  |  Camera: '+(p[8]=='1'?'ok':'NOT FOUND')+(p[6]?'  |  Last saved: '+p[6]+' ('+p[7]+' s)':'');}
function snap(){var i=document.getElementById('ph');i.style.display='';i.src='/snap?t='+Date.now()}
function call(u){fetch(u).then(function(r){return r.text()}).then(show).catch(function(){})}
function step(d){call('/step?d='+(d*st))}
function slide(v){document.getElementById('a').innerHTML=v+'&deg;';clearTimeout(t);t=setTimeout(function(){call('/set?a='+v)},60)}
var lf=null;
function play(n){var j=document.getElementById('pj');j.onload=function(){j.style.display=''};j.onerror=function(){j.style.display='none'};j.src='/jpg?f='+n.replace('.wav','.jpg');
var a=document.getElementById('au');a.src='/wav?f='+n;a.play()}
function loadList(){fetch('/list').then(function(r){return r.text()}).then(function(x){var L=document.getElementById('list');L.innerHTML='';
var F=x.split('\n').filter(function(n){return n});document.getElementById('none').style.display=F.length?'none':'';
F.reverse().forEach(function(n){var b=document.createElement('button');b.textContent='\u25B6 '+n;b.style.cssText='width:auto;padding:8px 12px;margin:3px;font-size:14px;background:#444';b.onclick=function(){play(n)};L.appendChild(b)})}).catch(function(){})}
var oldShow=show;show=function(x){oldShow(x);var p=x.split(',');if(p[6]!==lf){lf=p[6];setTimeout(loadList,1500);}};
mark();call('/state');setInterval(function(){call('/state')},1500);
</script></body></html>)HTML";

void setupWeb() {
  WiFi.softAP(AP_SSID, AP_PASS);
  server.on("/", []() { server.send_P(200, "text/html", PAGE); });
  server.on("/state", []() { server.send(200, "text/plain", state()); });
  server.on("/set", []() { servoDeg(server.arg("a").toInt()); server.send(200, "text/plain", state()); });
  server.on("/step", []() { servoDeg(curDeg + server.arg("d").toInt()); server.send(200, "text/plain", state()); });
  server.on("/saveclosed", []() { closedDeg = round(curDeg); prefs.putInt("closed2", closedDeg); server.send(200, "text/plain", state()); });
  server.on("/saveopen", []() { openDeg = round(curDeg); prefs.putInt("open2", openDeg); server.send(200, "text/plain", state()); });
  server.on("/goclosed", []() { servoDeg(closedDeg); server.send(200, "text/plain", state()); });
  server.on("/record", []() { webToggle = true; server.send(200, "text/plain", state()); });
  server.on("/list", []() {
    String out; File root = SD.open("/");
    if (root) { File f = root.openNextFile();
      while (f) { String n = f.name(); if (n.endsWith(".wav") && !f.isDirectory()) out += n + "\n"; f = root.openNextFile(); } }
    server.send(200, "text/plain", out); });
  server.on("/wav", []() {
    String n = server.arg("f");
    if (recording || n.indexOf('/') >= 0 || !n.endsWith(".wav")) { server.send(409, "text/plain", "busy"); return; }
    File f = SD.open("/" + n);
    if (!f) { server.send(404, "text/plain", "not found"); return; }
    server.streamFile(f, "audio/wav"); f.close(); });
  server.on("/jpg", []() {
    String n = server.arg("f");
    if (recording || n.indexOf('/') >= 0 || !n.endsWith(".jpg")) { server.send(409, "text/plain", "busy"); return; }
    File f = SD.open("/" + n);
    if (!f) { server.send(404, "text/plain", "not found"); return; }
    server.streamFile(f, "image/jpeg"); f.close(); });
  // Test photo: straight from the camera to the page, nothing saved. For checking aim and focus.
  server.on("/snap", []() {
    if (recording) { server.send(409, "text/plain", "busy"); return; }
    camera_fb_t* fb = haveCam ? freshFrame() : NULL;
    if (!fb) { server.send(503, "text/plain", "no camera"); return; }
    server.sendHeader("Cache-Control", "no-store");
    server.send_P(200, "image/jpeg", (const char*)fb->buf, fb->len);
    esp_camera_fb_return(fb); });
  // The laptop deletes an entry once it has been copied and transcribed: /del?f=entry_0007.wav (or .jpg)
  server.on("/del", []() {
    String n = server.arg("f");
    bool okName = n.startsWith("entry_") && n.indexOf('/') < 0 && (n.endsWith(".wav") || n.endsWith(".jpg"));
    if (recording || !okName) { server.send(409, "text/plain", "busy"); return; }
    server.send(200, "text/plain", SD.remove("/" + n) ? "deleted" : "not found"); });
  server.on("/goopen", []() { servoDeg(openDeg); server.send(200, "text/plain", state()); });
  server.begin();
}

void setup() {
  Serial.begin(115200);
  delay(1500);
  prefs.begin("brooch", false);
  closedDeg = prefs.getInt("closed2", 180);
  openDeg = prefs.getInt("open2", 0);

  ledcAttach(SERVO_PIN, 50, 14);
  servoDeg(closedDeg);
  setupWeb();
  Serial.printf("Web: join \"%s\" (%s), open http://%s\n", AP_SSID, AP_PASS, WiFi.softAPIP().toString().c_str());

  Wire.begin();
  haveButton = button.begin();
  if (haveButton) led(false); else Serial.println("Qwiic Button not found (web still works)");
  bool haveSD = SD.begin(SD_CS);
  if (!haveSD) Serial.println("SD card not found (web still works)");
  i2s.setPinsPdmRx(42, 41);
  bool haveMic = i2s.begin(I2S_MODE_PDM_RX, SAMPLE_RATE, I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_MONO);
  if (!haveMic) Serial.println("Mic failed to start");
  haveCam = setupCamera();
  Serial.println(haveCam ? "Camera ready" : "Camera not found (everything else still works)");
  Serial.printf("Closed %d, open %d. %s\n", closedDeg, openDeg,
                (haveButton && haveSD && haveMic) ? "Ready. Press the button." : "Recording disabled.");
}

// ---------- Recordings over the USB cable (no Wi-Fi needed) ----------
// The laptop sends "L" to list the WAV files or "G name.wav" to fetch one.
// Used by fetch_recordings.py.
void serialCommands() {
  if (!Serial.available()) return;
  String line = Serial.readStringUntil('\n');
  line.trim();
  if (line == "L") {
    File root = SD.open("/");
    if (root) {
      File f = root.openNextFile();
      while (f) {
        String n = f.name();
        if (!f.isDirectory() && n.endsWith(".wav") && !n.startsWith("."))
          Serial.printf("FILE %s %u\n", n.c_str(), (unsigned)f.size());
        f = root.openNextFile();
      }
    }
    Serial.println("END");
  } else if (line.startsWith("G ")) {
    String n = line.substring(2);
    File f = (n.indexOf('/') < 0 && n.endsWith(".wav")) ? SD.open("/" + n) : File();
    if (!f) { Serial.println("ERR"); return; }
    Serial.printf("SIZE %u\n", (unsigned)f.size());
    static uint8_t b[1024];
    while (f.available()) { size_t k = f.read(b, sizeof(b)); Serial.write(b, k); }
    f.close();
    Serial.flush();
  }
}

void loop() {
  server.handleClient();
  servoRest();
  serialCommands();
  if (!buttonPressed()) { delay(5); return; }

  Serial.println("Opening...");
  led(true);   // straight away: shows the press was heard, before the eyelid moves
  moveSmooth(openDeg, MOVE_MS);
  delay(200);
  String path = nextFileName();
  recording = true;
  curFile = path.substring(1);
  Serial.println("Recording to " + path + " (press again to stop)");
  startPhoto();                          // the picture of the moment, taken while the recording runs
  uint32_t bytes = recordToFile(path);   // also turns the light off and closes the eyelid
  savePhoto(path.substring(0, path.length() - 4) + ".jpg");
  recording = false;
  lastFile = curFile; curFile = ""; lastSecs = bytes / (SAMPLE_RATE * 2.0);
  Serial.printf("Saved %.1f s of audio\n", bytes / (SAMPLE_RATE * 2.0));
}
