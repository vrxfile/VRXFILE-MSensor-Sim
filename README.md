# VRXFILE Magnetometer Simulator (`VRXFILE-MSensor-Sim.py`)

Interactive 3D spacecraft 3-axis magnetometer simulator, geomagnetic field & telemetry analyzer, technical specifications comparator, electrical circuit schematic (E3) generator, wiring schematic viewer, magnetic field & heading algorithm explorer, Dark/Light interface switcher, and zero-dependency pure-black vector PDF report generator designed for Low Earth Orbit (LEO ≤ 800 km, 5-year mission lifetime) spacecraft attitude determination magnetometers.

## Supported Magnetometer Architectures (8 Models)

1. **`ST IIS2MDCTR` — High-Dynamic-Range 3-Axis Magnetometer (`MAG-IIS2MDC-3D`)**
   - Unified non-magnetic CNC aluminum housing `60.0 × 38.0 × 18.50 mm` (`AMg6 / 6061-T6`, zero nickel, 4.80 mm TID side walls, 3.00 mm base, 2.50 mm stepped EMI lid, 4× M2.5 Ti bolts + 2× Ø2.0 H7 dowels).
   - STMicroelectronics `IIS2MDCTR` (`LGA-12`, `2.00 × 2.00 × 0.70 mm`, DocID030986 Rev 1) placed in the magnetically quiet `+Y` zone `(0.0, +6.50 mm)` on a `36.0 × 28.0 × 1.50 mm` amber polyimide PCB with zero-copper magnetic keepout.
   - Fixed full-scale `±49.152 gauss` (`±4915.2 µT`), fixed sensitivity `1.500 mG/LSB` (`0.150 µT/LSB`, `666.67 LSB/G`), `3.0 mG` RMS noise (HR + LPF / `OFF_CANC`), built-in 12-bit temperature sensor (`8 LSB/°C`) + external `0805 Pt1000` RTD, `M_EF = 10,000 G`.
   - Mandatory non-magnetic `C1 = 220 nF` low-ESR pulse capacitor across Pins 5–6, `C2 = 1.0 µF` (`Vdd`), `C3 = 0.1 µF` (`Vdd_IO`), `U2` 3.3 V LDO + SEL eFuse, `MDM-9P` non-magnetic aluminum Micro-D connector.
   - Digital interfaces: **3-wire SPI** (up to 10 MHz) or **I²C** (`0x1E` fixed 7-bit address, up to 3.4 MHz); `WHO_AM_I (4Fh) = 0x40`.

2. **`ST LIS3MDLTR` — High-Resolution Selectable-Range 3-Axis Magnetometer (`MAG-LIS3MDL-3D`)**
   - 100% mechanically unified `60.0 × 38.0 × 18.50 mm` non-magnetic housing and `36.0 × 28.0 × 1.50 mm` polyimide PCB.
   - STMicroelectronics `LIS3MDLTR` (`LGA-12L`, `2.00 × 2.00 × 1.00 mm`, DS9463 Rev 7) at `(0.0, +6.50 mm)` with selectable full-scale `FS[1:0]`:
     - **`±4 gauss`**: `6842 LSB/G` (`0.146 mG/LSB` / `14.6 nT/LSB`) — optimal resolution for LEO geomagnetic field (`0.24–0.49 G`).
     - **`±8 gauss`**: `3421 LSB/G` (`0.292 mG/LSB`).
     - **`±12 gauss`**: `2281 LSB/G` (`0.438 mG/LSB`).
     - **`±16 gauss`**: `1711 LSB/G` (`0.584 mG/LSB`).
   - Built-in temperature sensor (`8 LSB/°C`, `TEMP_EN=1`), hard-iron offset registers (`05h–0Ah`), `DF = 50 G` disturbance warning threshold, `M_EF = 1,000 G`, external `Pt1000` RTD.
   - Mandatory non-magnetic `C1 = 100 nF` across Pins 4–3, `C2 = 1.0 µF`, `C3 = 100 nF`, `TP_INT` test pad, `U2` 3.3 V LDO + SEL eFuse, `MDM-9P` non-magnetic connector.
   - Digital interfaces: **4-wire SPI** (default, up to 10 MHz; or 3-wire via `SIM=1`) or **I²C** (`0x1C` / `0x1E` via `SA1`, up to 400 kHz); `WHO_AM_I (0Fh) = 0x3D`.

3. **`Honeywell HMC1053` — Radiation-Tolerant Passive AMR 3-Axis Magnetometer (`MAG-HMC1053-3D`)**
   - Extended non-magnetic CNC aluminum housing `72.0 × 54.0 × 18.50 mm` (`AMg6`, 4.80 mm TID side walls, 3.00 mm base, 2.50 mm stepped lid, 4× M2.5 Ti bolts + 2× Ø2.0 H7 dowels) housing a `48.0 × 44.0 × 1.50 mm` 6-point mounted polyimide PCB.
   - Passive 3-axis NiFe AMR Wheatstone bridge triad (`HMC1053`, ceramic `LCC-16` `7.11 × 7.11 × 3.20 mm`, Pin-1 chamfer Top-Left, placed at `(0.0, +13.50 mm)` in the magnetically quiet `+Y` zone) — zero active CMOS inside the sensing die (inherently SEL-immune).
   - Full-scale `±6.0 gauss`, bridge sensitivity `1.0 mV/V/G` (`5.0 mV/G @ Vbridge = 5.0 V`, `R_bridge = 1000 Ω`), `50 nV/√Hz @ 1 kHz`, `120 µG` resolution (`50 Hz BW`), DC–5 MHz bandwidth, `-40..+125 °C` operating range.
   - Onboard conditioning electronics: 3× precision instrumentation amplifiers (`INA G=80`, `MSOP-8`), `Q1` `SOIC-8` dual MOSFET + `1210 10 µF` pulse capacitor (`C_SR`) generating `0.5 A / 2 µs` Set/Reset pulses across the `4.5 Ω` S/R strap (clears `DF > 20 G` disturbances and cancels bridge offset to `±10 ppm/°C`), `U3` 24-bit ΣΔ ADC (`1,342,177.28 LSB/G`), `U4` `2.5 V` VREF, `U5` LDO + SEL eFuse, external `Pt1000` RTD, `MDM-9P` connector (`SPI / Analog`).

4. **`MEMSIC MMC5983MA` — 18-Bit Ultra-Low-Noise AMR 3-Axis Magnetometer (`MAG-MMC5983MA-3D`)**
   - 100% mechanically unified `60.0 × 38.0 × 18.50 mm` non-magnetic housing and `36.0 × 28.0 × 1.50 mm` polyimide PCB.
   - MEMSIC `MMC5983MA` (`16-pin LGA`, `3.00 × 3.00 × 1.00 mm`, `0.50 mm` pitch, Pin-1 dot Top-Right `+X/+Y`) at `(0.0, +6.50 mm)` with selectable **18-bit** (`16384 LSB/G = 0.0625 mG/LSB = 6.25 nT/LSB`, null `131072`) or **16-bit** (`4096 LSB/G = 0.25 mG/LSB`, null `32768`) unsigned output.
   - Fixed full-scale `±8.0 gauss`, `0.4 mG` RMS noise (`BW=00`, 100 Hz), `0.1 %FS` linearity, `0.01 %FS` hysteresis, `±0.5°..±1.0°` heading accuracy, built-in `SET/RESET` (`500 ns` via external non-magnetic `1206 10 µF` low-ESR capacitor on Pin 10, null drift `±3 mG` over `-40..+105 °C`, clears `DF > 10 G`, `M_EF = 10,000 G`).
   - Built-in temperature register `Tout (0x07)` (`-75..+125 °C`, `0.8 °C/LSB`) + external `0805 Pt1000` RTD at `(-7.5, +6.5 mm)`, `Product ID1 (0x2F) = 0x30`.
   - Digital interfaces: **4-wire SPI** (up to 10 MHz) or **I²C Fast** (`400 kHz`, fixed 7-bit address `0x30`, `2.7 kΩ` pull-ups).

5. **`Texas Instruments 3×DRV425-Q1` — Integrated Closed-Loop Fluxgate Triad (`MAG-DRV425-3D`)**
   - Tall non-magnetic CNC aluminum housing `72.0 × 54.0 × 25.50 mm` (`AMg6`, 4.80 mm TID side walls, 3.00 mm base, 2.50 mm stepped EMI lid) enclosing a `48.0 × 44.0 mm` main polyimide PCB plus a vertical `16.0 × 14.0 mm` Z-axis daughterboard clamped to a CNC PEEK 90° datum bracket (`±0.1°` orthogonality).
   - Three `DRV425-Q1` (`WQFN-20`, `4.00 × 4.00 × 0.75 mm`, SBOS988A Apr 2020) integrated closed-loop fluxgates spaced `≥ 20.7 mm` apart to prevent 47 kHz excitation beat-note coupling.
   - Selectable precision foil shunt `R_SHUNT` (`0.05%`, `±5 ppm/°C`):
     - **`22 Ω` (`±20 G / ±2 mT`)**: `107.36 mV/G`, `47 kHz` bandwidth, high dynamic range.
     - **`250 Ω` (`±2 G / ±200 µT LEO`)**: `1.220 V/G`, `16.4 kHz` bandwidth, ultra-high LEO resolution.
   - Transfer function `V_OUT − V_REFIN = B [mT] × 12.2 mA/mT × R_SHUNT × 4`, `1.5 nT/√Hz` (`17 nT` RMS 0.1–10 Hz), zero hysteresis with power-up degauss, `±5 nT/°C` offset drift, open-drain `OR#` / `ERROR#` fault bus, shared `U4 2.500 V` VREF, onboard `U3` 24-bit Σ-Δ ADC (`4-wire SPI` or `3×Analog VOUT`), `Pt1000` at `(0.0, +14.5 mm)`, `-40..+125 °C`.

6. **`PNI RM3100` — Flight-Proven Magneto-Inductive 3-Axis Suite (`MAG-RM3100-3D`)**
   - Tall non-magnetic CNC aluminum housing `68.0 × 50.0 × 24.50 mm` (`AMg6`) with `44.0 × 40.0 mm` polyimide PCB, PEEK U-saddles for horizontal `Sen-X / Sen-Y` coils (`12.5 × 3.0 × 3.0 mm`), and bolted CNC PEEK capture tower for the vertical `Sen-Z` coil (`5.5 × 5.5 × 12.6 mm`).
   - PNI `MagI2C` ASIC (`QFN-28`, `4.0 × 4.0 × 0.85 mm`, Doc 1017252 V15.0; center exposed pad left unsoldered per PNI datasheet), `6× 121 Ω` `R_Bias` and `33 kΩ` `R_EXT` driving the `180 kHz` LR oscillator.
   - Full-scale `±8.0 gauss` (`±800 µT`), 24-bit signed two's complement output, selectable Cycle Count (`CC`):
     - **`CC = 200`**: `75 LSB/µT` (`7500 LSB/G`), `15 nT` RMS noise, up to `146 Hz`.
     - **`CC = 100`**: `38 LSB/µT` (`3800 LSB/G`), `20 nT` RMS noise, up to `283 Hz`.
     - **`CC = 50`**: `20 LSB/µT` (`2000 LSB/G`), `30 nT` RMS noise, up to `533 Hz`.
   - Zero AMR permalloy domain-flip upset, NASA/UMich flight heritage (`150 krad (Si)` TID, SEL-free `> 75 MeV·cm²/mg`), built-in `BIST (0x33)` coil self-test, `REVID (0x36) = 0x22`, `Pt1000` at `(-7.0, +3.5 mm)`, **4-wire SPI** (`1 MHz`, `I2CEN=0`) or **I²C** (`1 MHz`, `I2CEN=1`, addr `0x20–0x23`).

7. **`Sensitec 3×AFF755B` — Ultra-Low-Noise Passive AMR Triad with Flip & Test Coils (`MAG-AFF755B-3D`)**
   - Mechanically unified tall non-magnetic CNC aluminum housing `72.0 × 54.0 × 25.50 mm` (`AMg6`, shared footprint with `MAG-DRV425-3D`) enclosing a `48.0 × 44.0 mm` main polyimide PCB + vertical `16.0 × 14.0 mm` Z-axis daughterboard clamped to a CNC PEEK 90° datum bracket (`±0.1°` orthogonality).
   - Three passive NiFe AMR Wheatstone bridges (`Sensitec AFF755B`, `SOIC-8` `4.90 × 3.90 × 1.50 mm`, `AFF755B.DSE.07` Mar 2024; `R_bridge = 1.1 kΩ`, zero active CMOS in the sensing dies -> inherently SEL-immune).
   - Bridge sensitivity `15.0 (mV/V)/(kA/m)` = `1.1937 mV/V/G` (`5.9683 mV/G @ Vcc = 5.0 V`), ultra-low noise `0.1 nT/√Hz @ 1 kHz` (`50 pT/√Hz` thermal floor), integrated Flip coil (`1.5 Ω`, `±150 mA / 1–2 µs` driven in series by `Q1` H-bridge + `C_FLIP 10 µF (1210)`) and Test coil (`50 Ω`, `11.5 (A/m)/mA`) for in-orbit health verification.
   - Direct differential connection to onboard `U3` 24-bit PGA Σ-Δ ADC (no external instrumentation amplifiers required), selectable PGA:
     - **`PGA = 64` (`±5.0 G / ±500 µT`)**: `0.382 V/G` effective, `1,283,100 LSB/G` (`0.0008 mG/LSB`).
     - **`PGA = 128` (`±2.0 G / ±200 µT LEO`)**: `0.764 V/G` effective, `2,566,200 LSB/G` (`0.0004 mG/LSB`).
   - Dual-flip modulation `B = (V_+flip − V_-flip) / 2` completely cancels bridge offset (`±1.5 mV/V`) and offset drift, `-40..+125 °C`, `Pt1000` at `(0.0, +14.5 mm)`, `MDM-9P` (`4-wire SPI` or `3×Analog Diff`).

8. **`MDT 3×TMR2905D` — Ultra-High-Sensitivity Passive MgO TMR Triad (`MAG-TMR2905-3D`)**
   - Mechanically unified tall non-magnetic CNC aluminum housing `72.0 × 54.0 × 25.50 mm` (`AMg6`, shared footprint with `MAG-DRV425-3D` and `MAG-AFF755B-3D`) with `48.0 × 44.0 mm` main polyimide PCB + vertical `16.0 × 14.0 mm` Z-axis daughterboard on a CNC PEEK 90° datum bracket.
   - Three passive MgO Tunnel Magnetoresistance bridges (`MultiDimension Technology TMR2905D`, `DFN8L` `3.00 × 3.00 × 0.75 mm`, Datasheet `V2.0.2`; zero active CMOS in sensing dies -> inherently SEL-immune).
   - Exceptional sensitivity `55 mV/V/G` (`137.5 mV/G` at ratiometric `V_REF = 2.500 V` shared between all 3 bridges and `U3` 24-bit ADC -> zero reference drift), ultra-low `1/f` noise `0.15 nT/√Hz @ 1 Hz` (`0.05 nT/√Hz @ 100 Hz`), linear `±5.0 G` (`B_SAT = ±10 G`), extraordinary magnetic over-field survivability up to `4,000 G`.
   - **Zero Flip / Set-Reset coil required** (no high-current `Q1` H-bridge pulse EMI!), selectable resistance/power grade:
     - **`SD (5 kΩ)`**: `0.50 mA/axis` (`1.50 mA` triad @ `2.5 V`), lowest Johnson thermal noise.
     - **`BD (45 kΩ)`**: `0.056 mA/axis` (`0.17 mA` triad @ `2.5 V`), ultra-low CubeSat power budget (`0.42 mW`).
   - Onboard `U3` 24-bit PGA=2 Σ-Δ ADC (`±1.25 V` differential headroom accommodating `±30 mV/V` initial bridge offset), `-40..+125 °C`, `Pt1000` at `(0.0, +14.5 mm)`, `MDM-9P` (`4-wire SPI` or `3×Analog Diff`).

## Key Features

- **Dark / Light Interface Theme Switcher:** Instant one-click switch between the classic pure-black neon-lime/cyan instrument theme (`DARK`) and a high-contrast engineering daylight theme (`LIGHT`) across all panels, 3D CAD canvas, telemetry bars, wiring & E3 schematics, flight code viewer, and modal dialogs (persisted automatically in the web app and supported live in the desktop Tkinter app).
- **Interactive 3D Sensor + Earth Dipole Magnetic Field Viewport:** Left-drag 3D orbit (yaw/pitch), mouse-wheel zoom, `ISO / TOP / SIDE / LID / RESET` camera presets, complete CAD geometry of all 8 sensor assemblies (`MAG-IIS2MDC`, `MAG-LIS3MDL`, `MAG-HMC1053`, `MAG-MMC5983MA`, `MAG-DRV425`, `MAG-RM3100`, `MAG-AFF755B`, `MAG-TMR2905`), 3D Earth globe with geomagnetic dipole field lines (`N_m / S_m`), spacecraft orbital latitude marker, and live 3D magnetic flux vector $\vec{B}$ + streamlines piercing the sensor die.
- **Magnetic Field & Orbital Controls:** Adjust Geomagnetic Latitude (`-90°..+90°`), Spacecraft Yaw (`-180°..+180°`), Spacecraft Pitch/Tilt (`-90°..+90°`), External Field Magnitude `|B|` (`0.10..55.00 G`), Base Temperature (`-40..+85 °C`), per-sensor hardware range/mode selectors (`LIS3MDLTR FS`, `MMC5983MA 18/16-bit`, `DRV425 22/250 Ω`, `RM3100 CC=200/100/50`, `AFF755B PGA=64/128`, `TMR2905 SD 5kΩ / BD 45kΩ`), quick orbital presets (`Equator`, `LEO 51.6°`, `Pole +85°`, `MTQ 12 G`), and automated polar `ORBIT SWEEP`.
- **Telemetry & Field Diagnostics:** Real-time measured `Bx, By, Bz` (mG / µT), magnitude `|B|`, magnetic heading & inclination, quantization/thermal error `ΔB`, operating zone status (`LINEAR LEO`, `HIGH FIELD / MTQ`, `SATURATION / DF`), raw register LSB bars for all 8 architectures, and IEC 60751 `Pt1000` resistance telemetry.
- **Electrical Wiring, E3 Circuit Schematic & Flight Code:** Switchable interface E3 circuit schematic generator (`SPI / I²C / Analog`), wiring diagrams, full 8-sensor side-by-side Technical Specifications modal, and copyable flight C register & field calculation code for all 8 sensors.
- **Zero-Dependency Vector PDF Export:** Multi-page pure-black (`#000000`) PDF 1.4 engineering dossier with embedded Unicode TrueType font support containing simulation summary & telemetry, 8-sensor comparative specs tables, 2×4 3D sensor & Earth field models, wiring schematics, active E3 circuit schematic + BOM, and full unclipped C source code listings.
- **Bilingual UI (RU / EN):** Instant Russian/English interface toggle.

## Requirements & Running

No external PyPI packages are required. Every module is part of the Python 3.12+ standard library (see `requirements.txt`).

```bash
# Optional verification (no third-party packages required)
pip install -r requirements.txt

# Launch the desktop simulator
python VRXFILE-MSensor-Sim.py
```

On Debian/Ubuntu Linux, ensure Tk is installed:

```bash
sudo apt-get install python3-tk
```

## Author

- **Author:** Rostislav Varzar (`vrxfile@mail.ru`, `vrxfile1987@gmail.com`)
- **Version:** `1.0.0`
