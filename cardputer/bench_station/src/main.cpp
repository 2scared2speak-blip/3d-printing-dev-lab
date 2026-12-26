// Bench station: room climate, spool scale, printer light and small screen on one ESP32.
// Every part is optional. The program finds out what is connected and skips the rest.
//
//   OLED SSD1306 and BME280   3V3, GND, SDA = GPIO 21, SCL = GPIO 22
//   HX711 (spool scale)       VCC = 3V3, GND, DT = GPIO 16, SCK = GPIO 17
//   LED + 330 ohm resistor    GPIO 25 to GND
//   Buzzer module (3.3 V)     GPIO 26
//
// Everything runs from the board's USB supply. Nothing is connected to the printer.
// Settings are typed in the serial monitor (115200 baud). Type help.
#include <Adafruit_BME280.h>
#include <Adafruit_SSD1306.h>
#include <ArduinoJson.h>
#include <HTTPClient.h>
#include <HX711.h>
#include <Preferences.h>
#include <WebServer.h>
#include <WiFi.h>

static const int PIN_DT = 16, PIN_SCK = 17, PIN_LED = 25, PIN_BUZZER = 26;

Adafruit_SSD1306 screen(128, 64, &Wire, -1);
Adafruit_BME280 climate;
HX711 scale;
Preferences store;
WebServer web(80);
bool hasScreen, hasClimate, hasScale;
String state = "not asked yet", host;
float progress = 0, nozzle = NAN, emptySpool = 0;
uint32_t nextRead = 0, nextPoll = 0, waitMs = 10000, blinkUntil = 0;

float filamentGrams() {
  if (!hasScale || !scale.wait_ready_timeout(200)) return NAN;
  return scale.get_units(5) - emptySpool;
}

void pollPrinter() {
  if (!host.length() || !WiFi.isConnected()) return;
  HTTPClient http;
  http.setConnectTimeout(3000);
  http.setTimeout(4000);
  http.useHTTP10(true);
  http.begin("http://" + host + ":4408/printer/objects/query?print_stats&display_status&extruder");
  String old = state;
  JsonDocument doc;
  if (http.GET() == 200 && !deserializeJson(doc, http.getStream())) {
    JsonObject d = doc["result"]["status"];
    state = d["print_stats"]["state"] | "unknown";
    progress = 100 * (d["display_status"]["progress"] | 0.0f);
    nozzle = d["extruder"]["temperature"] | NAN;
    waitMs = 10000;
  } else {
    state = "offline";
    waitMs = min<uint32_t>(120000, waitMs * 2);
  }
  http.end();
  if (old == "printing" && state != "printing" && state != "offline") {
    blinkUntil = millis() + 60000;                          // attract attention for a minute
    for (int i = 0; i < 3; i++) {
      digitalWrite(PIN_BUZZER, HIGH);
      delay(120);
      digitalWrite(PIN_BUZZER, LOW);
      delay(120);
    }
  }
}

void sendJson() {
  JsonDocument doc;
  if (hasClimate) {
    doc["temperature_c"] = climate.readTemperature();
    doc["humidity_percent"] = climate.readHumidity();
  }
  float g = filamentGrams();
  if (!isnan(g)) doc["filament_g"] = g;
  doc["printer"] = state;
  String text;
  serializeJson(doc, text);
  web.send(200, "application/json", text);
}

void show() {
  float t = hasClimate ? climate.readTemperature() : NAN;
  float h = hasClimate ? climate.readHumidity() : NAN;
  float g = filamentGrams();
  Serial.printf("room %.1f C, %.0f %%  filament %.0f g  printer %s %.0f%%\n", t, h, g,
                state.c_str(), progress);
  if (!hasScreen) return;
  screen.clearDisplay();
  screen.setTextColor(SSD1306_WHITE);
  screen.setCursor(0, 0);
  screen.printf("K2 %s\n%.0f%%  nozzle %.0f C\n\n", state.c_str(), progress, nozzle);
  if (hasClimate) screen.printf("Room  %.1f C  %.0f%%\n", t, h);
  if (!isnan(g)) screen.printf("Spool %.0f g left\n", g);
  screen.print(WiFi.isConnected() ? WiFi.localIP().toString() : String("no Wi-Fi"));
  screen.display();
}

void command(String line) {
  line.trim();
  int space = line.indexOf(' ');
  String word = space < 0 ? line : line.substring(0, space);
  String rest = space < 0 ? "" : line.substring(space + 1);
  if (word == "wifi" && rest.indexOf('|') > 0) {
    store.putString("ssid", rest.substring(0, rest.indexOf('|')));
    store.putString("pass", rest.substring(rest.indexOf('|') + 1));
    ESP.restart();
  } else if (word == "printer") {
    host = rest;
    store.putString("host", host);
  } else if (word == "tare" && hasScale) {
    scale.tare(20);
    store.putLong("offset", scale.get_offset());
  } else if (word == "calibrate" && hasScale && rest.toFloat() > 0) {
    float factor = scale.get_value(20) / rest.toFloat();    // raw units per gram
    if (fabs(factor) < 1) {
      Serial.println("The reading barely changed. Check the wiring and the weight.");
      return;
    }
    scale.set_scale(factor);
    store.putFloat("factor", factor);
  } else if (word == "spool") {
    emptySpool = rest.toFloat();
    store.putFloat("spool", emptySpool);
  } else {
    Serial.println("wifi NAME|PASSWORD    printer IP    tare (empty scale)\n"
                   "calibrate GRAMS (known weight on the scale)    spool GRAMS (empty spool)");
    return;
  }
  Serial.println("Saved.");
}

void setup() {
  Serial.begin(115200);
  Serial.setTimeout(200);
  pinMode(PIN_LED, OUTPUT);
  pinMode(PIN_BUZZER, OUTPUT);
  Wire.begin(21, 22);
  hasScreen = screen.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  hasClimate = climate.begin(0x76) || climate.begin(0x77);
  scale.begin(PIN_DT, PIN_SCK);
  hasScale = scale.wait_ready_timeout(1000);
  store.begin("bench");
  host = store.getString("host", "");
  emptySpool = store.getFloat("spool", 0);
  scale.set_scale(store.getFloat("factor", 1));
  scale.set_offset(store.getLong("offset", 0));
  Serial.printf("\nscreen %d, climate %d, scale %d. Type help.\n", hasScreen, hasClimate, hasScale);
  if (store.getString("ssid", "").length()) {
    WiFi.mode(WIFI_STA);
    WiFi.begin(store.getString("ssid").c_str(), store.getString("pass").c_str());
  }
  web.on("/", sendJson);
  web.begin();
}

void loop() {
  web.handleClient();
  if (Serial.available()) command(Serial.readStringUntil('\n'));
  bool on = state == "printing" || (millis() < blinkUntil && millis() / 250 % 2);
  digitalWrite(PIN_LED, on);
  if ((int32_t)(millis() - nextPoll) >= 0) {
    pollPrinter();
    nextPoll = millis() + waitMs;
  }
  if ((int32_t)(millis() - nextRead) >= 0) {
    show();
    nextRead = millis() + 5000;
  }
  delay(5);
}
