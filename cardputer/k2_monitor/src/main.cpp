// K2 monitor for the M5Stack Cardputer ADV. Read-only: it only sends HTTP GET requests.
//
// Keys:  1 status   2 network check   s setup   m sound on/off
// Setup asks for Wi-Fi name, password and the printer's IP address on the keyboard and keeps
// them in the device's own flash memory, so no password is ever written in this source file.
#include <ArduinoJson.h>
#include <HTTPClient.h>
#include <M5Cardputer.h>
#include <Preferences.h>
#include <WiFi.h>

static const int HTTP_PORT = 4408;               // Fluidd's port, which passes on Moonraker
static const uint32_t POLL_MS = 5000;
static const uint32_t MAX_WAIT_MS = 60000;
static const char *QUERY =
    "/printer/objects/query?print_stats&display_status&extruder&heater_bed"
    "&temperature_sensor%20chamber_temp";

Preferences store;
String ssid, password, host;
bool sound = true;
int page = 1;
uint32_t nextPoll = 0, waitMs = POLL_MS;

struct Status {
  bool online = false;
  String state = "starting", file, note;
  float progress = 0, nozzle = NAN, nozzleTarget = 0, bed = NAN, bedTarget = 0, chamber = NAN;
  uint32_t elapsed = 0;
} now;

auto &lcd = M5Cardputer.Display;

String askLine(const char *title, const String &old, bool secret = false) {
  String text;
  bool dirty = true;
  while (true) {
    if (dirty) {
      lcd.fillScreen(TFT_BLACK);
      lcd.setTextColor(TFT_ORANGE);
      lcd.setCursor(4, 6);
      lcd.println(title);
      lcd.setTextColor(TFT_DARKGREY);
      lcd.setCursor(4, 112);
      lcd.print(old.length() ? "Enter alone keeps the old value" : "Enter saves");
      lcd.setTextColor(TFT_WHITE);
      lcd.setCursor(4, 40);
      if (secret) for (size_t i = 0; i < text.length(); i++) lcd.print('*');
      else lcd.print(text);
      dirty = false;
    }
    M5Cardputer.update();
    if (M5Cardputer.Keyboard.isChange() && M5Cardputer.Keyboard.isPressed()) {
      auto keys = M5Cardputer.Keyboard.keysState();
      for (char c : keys.word) text += c;
      if (keys.del && text.length()) text.remove(text.length() - 1);
      if (keys.enter) return text.length() ? text : old;
      dirty = true;
    }
    delay(10);
  }
}

void connectWifi() {
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.begin(ssid.c_str(), password.c_str());
}

void setupMenu() {
  ssid = askLine("Wi-Fi name (2.4 GHz)", ssid);
  password = askLine("Wi-Fi password", password, true);
  host = askLine("Printer IP address", host);
  store.putString("ssid", ssid);
  store.putString("pass", password);
  store.putString("host", host);
  WiFi.disconnect();
  connectWifi();
  nextPoll = 0;
}

bool readPrinter(Status &s) {
  if (WiFi.status() != WL_CONNECTED) {
    s.note = "no Wi-Fi";
    return false;
  }
  HTTPClient http;
  http.setConnectTimeout(3000);
  http.setTimeout(4000);
  http.useHTTP10(true);                           // lets ArduinoJson read from the stream
  if (!http.begin("http://" + host + ":" + HTTP_PORT + QUERY)) {
    s.note = "bad address";
    return false;
  }
  int code = http.GET();
  if (code != 200) {
    s.note = code < 0 ? "printer does not answer" : "HTTP " + String(code);
    http.end();
    return false;
  }
  JsonDocument doc;
  DeserializationError bad = deserializeJson(doc, http.getStream());
  http.end();
  if (bad) {
    s.note = "answer is not JSON";
    return false;
  }
  JsonObject d = doc["result"]["status"];
  s.state = d["print_stats"]["state"] | "unknown";
  s.file = d["print_stats"]["filename"] | "";
  s.elapsed = d["print_stats"]["print_duration"] | 0.0f;
  s.progress = 100 * (d["display_status"]["progress"] | 0.0f);
  s.nozzle = d["extruder"]["temperature"] | NAN;  // a missing value stays "not reported"
  s.nozzleTarget = d["extruder"]["target"] | 0.0f;
  s.bed = d["heater_bed"]["temperature"] | NAN;
  s.bedTarget = d["heater_bed"]["target"] | 0.0f;
  s.chamber = d["temperature_sensor chamber_temp"]["temperature"] | NAN;
  s.note = "";
  return true;
}

void temperature(int y, const char *name, float value, float target, uint16_t color) {
  lcd.setCursor(6, y);
  lcd.setTextColor(TFT_LIGHTGREY, TFT_BLACK);
  lcd.printf("%-8s", name);
  lcd.setTextColor(color, TFT_BLACK);
  if (isnan(value)) lcd.print("not reported");
  else if (target > 0) lcd.printf("%5.1f / %.0f C", value, target);
  else lcd.printf("%5.1f C", value);
}

void drawStatus() {
  lcd.fillScreen(TFT_BLACK);
  uint16_t color = !now.online ? TFT_RED : now.state == "printing" ? TFT_GREEN
                   : now.state == "error" ? TFT_RED : TFT_ORANGE;
  lcd.fillRect(0, 0, 240, 20, color);
  lcd.setTextColor(TFT_BLACK, color);
  lcd.setCursor(6, 2);
  lcd.print(now.online ? now.state : "offline");
  lcd.setCursor(190, 2);
  lcd.printf("%3d%%", (int)M5Cardputer.Power.getBatteryLevel());
  lcd.setTextColor(TFT_WHITE, TFT_BLACK);
  lcd.setCursor(6, 25);
  lcd.print(now.online ? (now.file.length() ? now.file.substring(0, 28) : "nothing printing")
                       : now.note);
  lcd.drawRect(6, 45, 180, 12, TFT_DARKGREY);
  lcd.fillRect(8, 47, (int)(176 * constrain(now.progress, 0, 100) / 100), 8, TFT_ORANGE);
  lcd.setCursor(192, 43);
  lcd.printf("%3.0f%%", now.progress);
  temperature(62, "Nozzle", now.nozzle, now.nozzleTarget, TFT_ORANGE);
  temperature(80, "Bed", now.bed, now.bedTarget, TFT_CYAN);
  temperature(98, "Chamber", now.chamber, 0, TFT_GREEN);
  lcd.setTextColor(TFT_LIGHTGREY, TFT_BLACK);
  lcd.setCursor(6, 117);
  lcd.printf("%luh %02lum   sound %s", (unsigned long)now.elapsed / 3600,
             (unsigned long)now.elapsed / 60 % 60, sound ? "on" : "off");
}

void drawNetwork() {
  static const struct { int port; const char *name; } LIST[] = {
      {80, "Web page"}, {4408, "Fluidd/API"}, {9999, "Creality/CFS"}, {22, "SSH"}};
  lcd.fillScreen(TFT_BLACK);
  lcd.setTextColor(TFT_ORANGE, TFT_BLACK);
  lcd.setCursor(6, 2);
  lcd.printf("Wi-Fi %s %d dBm", WiFi.isConnected() ? "ok" : "off", WiFi.RSSI());
  lcd.setCursor(6, 20);
  lcd.print("Me " + WiFi.localIP().toString());
  int y = 42;
  for (auto &p : LIST) {
    WiFiClient c;
    uint32_t start = millis();
    bool ok = WiFi.isConnected() && c.connect(host.c_str(), p.port, 1500);
    c.stop();
    lcd.setCursor(6, y);
    lcd.setTextColor(ok ? TFT_GREEN : TFT_LIGHTGREY, TFT_BLACK);
    lcd.printf("%-5d%-13s%s", p.port, p.name, ok ? (String(millis() - start) + " ms").c_str() : "-");
    y += 18;
  }
  lcd.setTextColor(TFT_DARKGREY, TFT_BLACK);
  lcd.setCursor(6, 117);
  lcd.print("1 = status   2 = test again");
}

void poll() {
  Status s;
  s.online = readPrinter(s);
  if (now.online && s.online && now.state == "printing" && s.state != "printing" && sound) {
    int tone = s.state == "complete" ? 1800 : 500;
    for (int i = 0; i < 3; i++) {
      M5Cardputer.Speaker.tone(tone, 150);
      delay(220);
    }
  }
  waitMs = s.online ? POLL_MS : min(MAX_WAIT_MS, waitMs * 2);   // ask less while it is away
  now = s;
  nextPoll = millis() + waitMs;
  if (page == 1) drawStatus();
}

void setup() {
  auto config = M5.config();
  M5Cardputer.begin(config, true);
  lcd.setRotation(1);
  lcd.setFont(&fonts::Font2);
  store.begin("k2monitor");
  ssid = store.getString("ssid", "");
  password = store.getString("pass", "");
  host = store.getString("host", "");
  sound = store.getBool("sound", true);
  if (!ssid.length() || !host.length()) setupMenu();
  else connectWifi();
}

void loop() {
  M5Cardputer.update();
  if (M5Cardputer.Keyboard.isChange() && M5Cardputer.Keyboard.isPressed()) {
    for (char c : M5Cardputer.Keyboard.keysState().word) {
      if (c == '1') { page = 1; drawStatus(); }
      if (c == '2') { page = 2; drawNetwork(); }
      if (c == 's') setupMenu();
      if (c == 'm') { sound = !sound; store.putBool("sound", sound); if (page == 1) drawStatus(); }
    }
  }
  if ((int32_t)(millis() - nextPoll) >= 0) poll();
  delay(10);
}
