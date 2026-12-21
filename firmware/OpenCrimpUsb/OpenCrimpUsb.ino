#include <SPI.h>
#include <cstring>
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>

// ESP32-C3 SuperMini -> ADS1220, cablaggio di MONTAGGIO.md.
constexpr int CS = 3, DRDY = 0;
const SPISettings adcSpi(1000000, MSBFIRST, SPI_MODE1);
// TI ADS1220 tabelle 8-10–14: AIN0−AIN1, gain 32; 1000 SPS continui;
// REFP0/REFN0, PSW chiuso dopo START; DRDY separato da DOUT.
constexpr uint8_t config[] = {0x0A, 0xC4, 0x48, 0x00};

constexpr int32_t signed24(uint32_t x) {
  return static_cast<int32_t>(x) - (x & 0x800000 ? 0x1000000 : 0);
}
static_assert(signed24(0) == 0 && signed24(0x7FFFFF) == 8388607 &&
              signed24(0x800000) == -8388608 && signed24(0xFFFFFF) == -1);

TaskHandle_t adcConsumer;
volatile uint32_t edges = 0;
bool adcStarted = false;
uint32_t handled = 0, windowStart = 0, windowEdges = 0, samples = 0;
int32_t lo = INT32_MAX, hi = INT32_MIN;
int64_t sum = 0;

void ARDUINO_ISR_ATTR ready() {
  edges = edges + 1; // unico scrittore: ISR, lettura 32 bit dal loop
  BaseType_t wake = pdFALSE;
  vTaskNotifyGiveFromISR(adcConsumer, &wake);
  if (wake) portYIELD_FROM_ISR();
}

void selectAdc(uint8_t command) {
  SPI.beginTransaction(adcSpi);
  digitalWrite(CS, LOW);
  SPI.transfer(command);
}

void deselectAdc() {
  digitalWrite(CS, HIGH);
  SPI.endTransaction();
}

bool startAdc() {
  selectAdc(0x06);  // RESET: registro ADC, non modifica la flash ESP.
  deselectAdc();
  delay(2);
  selectAdc(0x43);  // WREG, da R0, 4 byte.
  for (auto v : config) SPI.transfer(v);
  deselectAdc();
  selectAdc(0x23);  // RREG, da R0, 4 byte.
  uint8_t readback[sizeof config];
  for (auto &v : readback) v = SPI.transfer(0);
  deselectAdc();
  if (std::memcmp(readback, config, sizeof config) != 0) {
    Serial.println("Open-Crimp USB | ADS1220 non risponde: controlla alimentazione e SPI");
    return false;
  }
  attachInterrupt(DRDY, ready, FALLING);
  selectAdc(0x08);  // START/SYNC.
  deselectAdc();
  return true;
}

void setup() {
  Serial.begin(115200);
  Serial.setTxTimeoutMs(1);
  SPI.begin(5, 1, 4, CS);
  pinMode(CS, OUTPUT);
  digitalWrite(CS, HIGH);
  pinMode(DRDY, INPUT_PULLUP);
  adcConsumer = xTaskGetCurrentTaskHandle();
}

void loop() {
  if (!adcStarted) {
    adcStarted = startAdc();
    if (!adcStarted) {
      delay(1000);
      return;
    }
    windowStart = millis();
  }

  ulTaskNotifyTake(pdTRUE, pdMS_TO_TICKS(20));
  const uint32_t latest = edges;
  if (latest != handled) {
    handled = latest;
    selectAdc(0x10);  // RDATA: tre byte big-endian.
    uint32_t raw = SPI.transfer(0);
    raw = (raw << 8) | SPI.transfer(0);
    raw = (raw << 8) | SPI.transfer(0);
    deselectAdc();
    if (edges == latest) {
      const int32_t v = signed24(raw);
      if (v < lo) lo = v;
      if (v > hi) hi = v;
      ++samples;
      sum += v;
    }
  }

  const uint32_t now = millis(), ms = now - windowStart;
  if (ms < 1000) return;
  if (samples == 0) {
    Serial.println("Open-Crimp USB | nessun campione: controlla DRDY (GPIO0), CLK e START");
  } else {
    Serial.printf("Open-Crimp USB | letture/s=%.1f persi=%lu media=%ld pp=%ld%s\n",
                  samples * 1000.0 / ms, static_cast<unsigned long>(handled - windowEdges - samples),
                  static_cast<long>(sum / samples), static_cast<long>(hi - lo),
                  lo == -8388608 || hi == 8388607 ? " SATURO" : "");
  }
  windowEdges = handled;
  windowStart = now;
  samples = 0;
  sum = 0;
  lo = INT32_MAX;
  hi = INT32_MIN;
}
