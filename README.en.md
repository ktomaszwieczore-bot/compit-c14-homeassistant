# COMPIT C14 → Home Assistant (NANO ONE / AERO / R810)

Unofficial community integration for monitoring and limited control over the existing C14 RS-485 bus. **Polish installation instructions:** [README.md](README.md). [Hardware and wiring](docs/SPRZET.md) · [Observed protocol](docs/PROTOKOL.md) · [Safety and disclaimer (PL/EN)](docs/BEZPIECZENSTWO.md).

## Features and reference setup

- Original NANO ONE (address 41) remains the sole master.
- AERO ventilation controller (address 99), R810 heating circuit controller (address 11).
- ESP32 DevKit, automatic-direction 3.3 V-compatible TTL–RS485 transceiver, UART GPIO16 RX / GPIO17 TX, 9600 8N1. The exact transceiver model was not identified.
- Home Assistant dashboard (native cards, no HACS) and native HA scripts.
- Monitoring of room temperature, humidity, ventilation gear/power, supply temperature, heating-circuit temperature, calculated heating curve setpoint, outdoor temperature, buffer-protection sensor and heating-program permission.
- NANO ONE program register 108: manual fan gears 0–3, schedule, holiday and away. R108=4 and R108=2 remote writes were individually confirmed; other program encodings were observed on the panel and exposed in the reference dashboard.
- R810 register 61: permission for heating program, 0=enabled, 1=disabled. This is **not** a direct physical pump output.
- Airing/boost state and duration monitoring only. No verified remote boost command for NANO ONE; register 81 write was acknowledged but did not activate boost.
- No second master, no original controller firmware or electronics changes, no physical iNext device needed in the reference setup.

## Install

1. Copy [esphome/c14.yaml](esphome/c14.yaml) to ESPHome. Merge [secrets.example.yaml](esphome/secrets.example.yaml) into your private secrets.yaml, with your own random keys/passwords.
2. Leave enable_writes: "false" for initial monitoring and confirm addresses, normal controller operation and observed values. Do not send read requests while performing a purely passive test.
3. Merge [homeassistant/scripts.yaml](homeassistant/scripts.yaml) into HA's existing scripts.yaml; reload scripts.
4. Create a new dashboard and paste [homeassistant/dashboard.yaml](homeassistant/dashboard.yaml) into its raw configuration editor. Adapt the example entity prefix compit_c14_ to your own HA entity IDs.
5. After successful verification and supervised checking of safe conditions, set enable_writes: "true" in ESPHome and recompile/upload to the ESP32 only. Test a single program at a time; check both the bus response and actual state. Do not bypass original protective functions.

Reference hardware was tested with ESPHome 2026.12.1. The public bundle is consolidated from that installation; it has not itself undergone a new physical end-to-end test. The complete firmware must be validated and compiled with ESPHome on the target environment. The upstream component is [d-lebed/esphome-awenta-auros](https://github.com/d-lebed/esphome-awenta-auros) (Apache-2.0); used here as an external read-only dependency, not copied into this repository.

## Important disclaimer

**Independent, unofficial, experimental software.** No affiliation with, endorsement by or authorization from COMPIT is claimed. Product names are used only for identification. No proprietary firmware, source code, keys, or copied manuals are distributed. The original controller electronics and firmware are not modified; messages are sent over the existing bus, which can affect device settings and operation.

Provided AS IS, without warranties. Use at your own risk, under your own responsibility. To the extent allowed by applicable law, the author and contributors disclaim liability for damage to equipment, losses, malfunctions and any other direct or indirect consequences of use. Liability that cannot legally be excluded remains unaffected. See the [complete bilingual disclaimer](docs/BEZPIECZENSTWO.md).
