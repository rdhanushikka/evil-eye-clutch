// Bench test for the Miuzei MS18 (SG90-type) servo on a XIAO ESP32S3.
// Wiring: brown -> GND, red -> 5V, orange -> D0. Nothing attached to the shaft.
//
// Moves gently between two positions every 3 seconds, using the same eased
// motion planned for the visor: angle = range * (3u^2 - 2u^3) over 1 second.
// The pulse range is deliberately conservative (about 90 degrees of travel);
// widen PULSE_MIN_US / PULSE_MAX_US in small steps later to find the real
// end stops, and back off if the servo buzzes or strains.

const int SERVO_PIN = D0;
const int PWM_HZ = 50;          // standard hobby-servo frame rate (20 ms)
const int PWM_BITS = 14;
const int PULSE_MIN_US = 1000;
const int PULSE_MAX_US = 2000;
const int MOVE_MS = 1000;
const int HOLD_MS = 2000;

void writePulse(int us) {
  ledcWrite(SERVO_PIN, (uint32_t)us * (1 << PWM_BITS) / 20000);
}

void easedMove(int fromUs, int toUs) {
  for (int t = 0; t <= MOVE_MS; t += 20) {
    float u = (float)t / MOVE_MS;
    float s = u * u * (3.0f - 2.0f * u);
    writePulse(fromUs + (int)((toUs - fromUs) * s));
    delay(20);
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_BUILTIN, OUTPUT);
  ledcAttach(SERVO_PIN, PWM_HZ, PWM_BITS);
  writePulse(PULSE_MIN_US);
  delay(1000);
}

void loop() {
  digitalWrite(LED_BUILTIN, LOW);   // light on while "open"
  Serial.println("moving to max");
  easedMove(PULSE_MIN_US, PULSE_MAX_US);
  delay(HOLD_MS);

  digitalWrite(LED_BUILTIN, HIGH);  // light off while "closed"
  Serial.println("moving to min");
  easedMove(PULSE_MAX_US, PULSE_MIN_US);
  delay(HOLD_MS);
}
