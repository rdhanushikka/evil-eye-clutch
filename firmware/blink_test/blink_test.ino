// Board check for the XIAO ESP32S3: blinks the built-in orange LED and
// prints a line over USB every two seconds. Uses no external pins.
// On the XIAO the built-in LED is active-low (LOW = on).

void setup() {
  Serial.begin(115200);
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_BUILTIN, LOW);
  delay(1000);
  digitalWrite(LED_BUILTIN, HIGH);
  delay(1000);
  Serial.println("XIAO alive");
}
