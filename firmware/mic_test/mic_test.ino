// Microphone check for the XIAO ESP32S3 Sense. Uses no external pins.
// The Sense expansion board's PDM microphone is on GPIO42 (clock) and
// GPIO41 (data). Prints the loudness four times a second; the built-in
// LED lights while the sound is above LOUD_LEVEL (clap or speak to test).

#include <ESP_I2S.h>

I2SClass mic;
const int LOUD_LEVEL = 2000;

void setup() {
  Serial.begin(115200);
  pinMode(LED_BUILTIN, OUTPUT);
  digitalWrite(LED_BUILTIN, HIGH);
  mic.setPinsPdmRx(42, 41);
  if (!mic.begin(I2S_MODE_PDM_RX, 16000, I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_MONO)) {
    while (true) {
      Serial.println("MIC INIT FAILED");
      delay(1000);
    }
  }
}

void loop() {
  static int16_t buf[4000];  // 0.25 s at 16 kHz
  size_t got = mic.readBytes((char *)buf, sizeof(buf)) / 2;
  int lo = 32767, hi = -32768;
  for (size_t i = 0; i < got; i++) {
    if (buf[i] < lo) lo = buf[i];
    if (buf[i] > hi) hi = buf[i];
  }
  int level = got ? hi - lo : 0;
  digitalWrite(LED_BUILTIN, level > LOUD_LEVEL ? LOW : HIGH);
  Serial.printf("samples=%u level=%d\n", (unsigned)got, level);
}
