# -*- coding: utf-8 -*-
"""
================================================================================
VRXFILE Magnetometer Simulator (Симулятор магнитометров КА)
Author (Автор):  Rostislav Varzar
Email (Почта):   vrxfile@mail.ru, vrxfile1987@gmail.com
Version (Версия): 1.0.0
Target OS:       Windows (Python 3.12+, pure user-mode Tkinter, zero .dll deps)
================================================================================
Interactive 3D simulator, Earth geomagnetic dipole & telemetry analyzer,
wiring schematic viewer, E3 circuit schematic generator, magnetic field &
heading calculation code explorer, and pure-black vector PDF report exporter
for 6 spacecraft 3-axis magnetometer architectures (LEO <= 800 km, 5-yr mission):
  1. STMicroelectronics IIS2MDCTR — High-Dynamic-Range 3-Axis Magnetometer
     (LGA-12 2.0x2.0x0.7 mm, ±49.152 G, 1.5 mG/LSB, 3-wire SPI / I2C 0x1E)
  2. STMicroelectronics LIS3MDLTR — High-Resolution 3-Axis Magnetometer
     (LGA-12L 2.0x2.0x1.0 mm, ±4/8/12/16 G, 4-wire SPI / I2C 0x1C/0x1E)
  3. Honeywell HMC1053 — Radiation-Tolerant Passive AMR 3-Axis Magnetometer
     (Ceramic LCC-16 7.11x7.11x3.2 mm, ±6 G, 3xINA + S/R + 24-bit ADC, SPI / Analog)
  4. MEMSIC MMC5983MA — 18-Bit Ultra-Low-Noise AMR 3-Axis Magnetometer
     (LGA-16 3.0x3.0x1.0 mm, ±8 G, 0.0625 mG/LSB, SET/RESET, 4-wire SPI / I2C 0x30)
  5. Texas Instruments 3x DRV425-Q1 — Integrated Closed-Loop Fluxgate Triad
     (3x WQFN-20 4.0x4.0x0.75 mm + Z-board, ±20/±2 G via R_SHUNT, 24-bit ADC SPI / Analog)
  6. PNI RM3100 — Flight-Proven 3-Axis Magneto-Inductive Magnetometer Suite
     (MagI2C QFN-28 + 2x Sen-XY + Sen-Z coils, ±8 G, 24-bit, CC=200/100/50, SPI / I2C)
"""

# Standard library imports only (zero external third-party packages required)
import os         # Filesystem path verification for locating system TrueType fonts
import sys        # Python runtime interpreter metadata
import math       # Earth dipole field, Euler rotations, and 3D camera projection
import zlib       # FlateDecode stream compression for generated PDF objects
import struct     # Big-endian binary unpacking of TrueType (.ttf) font tables
import datetime   # Report timestamps and automatic PDF report filenames
import tkinter as tk
from tkinter import ttk, filedialog, messagebox  # Themed widgets & native OS dialogs

# =============================================================================
# METADATA & STRICT COLOR PALETTE (BLACK, LIME GREEN, SKY BLUE, WHITE)
# =============================================================================
APP_AUTHOR = "Rostislav Varzar"
APP_EMAIL_1 = "vrxfile@mail.ru"
APP_EMAIL_2 = "vrxfile1987@gmail.com"
APP_VERSION = "1.0.0"

WIN_W = 1360
WIN_H = 790
WIN_X = 10
WIN_Y = 10

THEME_PALETTES = {
    "dark": {
        "BG_BLACK": "#000000",
        "BG_PANEL": "#080C0E",
        "BG_CARD": "#0F161A",
        "BG_INPUT": "#152026",
        "FG_WHITE": "#FFFFFF",
        "FG_DIM": "#B6CAD6",
        "FG_LIME": "#84FF00",
        "FG_LIME_DARK": "#173300",
        "FG_LIME_ON": "#000000",
        "FG_CYAN": "#38BDF8",
        "FG_CYAN_DARK": "#072B40",
        "FG_CYAN_ON": "#000000",
        "BORDER_LIME": "#84FF00",
        "BORDER_CYAN": "#38BDF8",
        "BORDER_WHITE": "#4A5A64",
        "SOFT_BLUE_BOX": "#091820",
        "SOFT_GREEN_BOX": "#0B1F0A",
        "SOFT_TEAL_BOX": "#0A1B14",
        "ACTIVE_COL_A": "#0A1C0A",
        "ACTIVE_COL_B": "#0E240E",
        "SAT_BG": "#FFFFFF",
        "SAT_FG": "#000000",
    },
    "light": {
        "BG_BLACK": "#E8EFF5",
        "BG_PANEL": "#FFFFFF",
        "BG_CARD": "#F4F8FB",
        "BG_INPUT": "#E2ECF4",
        "FG_WHITE": "#0F172A",
        "FG_DIM": "#475569",
        "FG_LIME": "#15803D",
        "FG_LIME_DARK": "#DCFCE7",
        "FG_LIME_ON": "#FFFFFF",
        "FG_CYAN": "#0369A1",
        "FG_CYAN_DARK": "#E0F2FE",
        "FG_CYAN_ON": "#FFFFFF",
        "BORDER_LIME": "#15803D",
        "BORDER_CYAN": "#0369A1",
        "BORDER_WHITE": "#94A3B8",
        "SOFT_BLUE_BOX": "#E0F2FE",
        "SOFT_GREEN_BOX": "#DCFCE7",
        "SOFT_TEAL_BOX": "#E0F2FE",
        "ACTIVE_COL_A": "#DCFCE7",
        "ACTIVE_COL_B": "#BBF7D0",
        "SAT_BG": "#DC2626",
        "SAT_FG": "#FFFFFF",
    },
}

CURRENT_THEME = "dark"
BG_BLACK = "#000000"
BG_PANEL = "#080C0E"
BG_CARD = "#0F161A"
BG_INPUT = "#152026"

FG_WHITE = "#FFFFFF"
FG_DIM = "#B6CAD6"
FG_LIME = "#84FF00"
FG_LIME_DARK = "#173300"
FG_LIME_ON = "#000000"
FG_CYAN = "#38BDF8"
FG_CYAN_DARK = "#072B40"
FG_CYAN_ON = "#000000"

BORDER_LIME = "#84FF00"
BORDER_CYAN = "#38BDF8"
BORDER_WHITE = "#4A5A64"
SOFT_BLUE_BOX = "#091820"
SOFT_GREEN_BOX = "#0B1F0A"
SOFT_TEAL_BOX = "#0A1B14"
ACTIVE_COL_A = "#0A1C0A"
ACTIVE_COL_B = "#0E240E"
SAT_BG = "#FFFFFF"
SAT_FG = "#000000"


def set_active_theme(mode):
    """Switch active global color tokens between 'dark' and 'light' themes."""
    global CURRENT_THEME, BG_BLACK, BG_PANEL, BG_CARD, BG_INPUT
    global FG_WHITE, FG_DIM, FG_LIME, FG_LIME_DARK, FG_LIME_ON
    global FG_CYAN, FG_CYAN_DARK, FG_CYAN_ON
    global BORDER_LIME, BORDER_CYAN, BORDER_WHITE
    global SOFT_BLUE_BOX, SOFT_GREEN_BOX, SOFT_TEAL_BOX
    global ACTIVE_COL_A, ACTIVE_COL_B, SAT_BG, SAT_FG
    CURRENT_THEME = "light" if mode == "light" else "dark"
    p = THEME_PALETTES[CURRENT_THEME]
    BG_BLACK = p["BG_BLACK"]
    BG_PANEL = p["BG_PANEL"]
    BG_CARD = p["BG_CARD"]
    BG_INPUT = p["BG_INPUT"]
    FG_WHITE = p["FG_WHITE"]
    FG_DIM = p["FG_DIM"]
    FG_LIME = p["FG_LIME"]
    FG_LIME_DARK = p["FG_LIME_DARK"]
    FG_LIME_ON = p["FG_LIME_ON"]
    FG_CYAN = p["FG_CYAN"]
    FG_CYAN_DARK = p["FG_CYAN_DARK"]
    FG_CYAN_ON = p["FG_CYAN_ON"]
    BORDER_LIME = p["BORDER_LIME"]
    BORDER_CYAN = p["BORDER_CYAN"]
    BORDER_WHITE = p["BORDER_WHITE"]
    SOFT_BLUE_BOX = p["SOFT_BLUE_BOX"]
    SOFT_GREEN_BOX = p["SOFT_GREEN_BOX"]
    SOFT_TEAL_BOX = p["SOFT_TEAL_BOX"]
    ACTIVE_COL_A = p["ACTIVE_COL_A"]
    ACTIVE_COL_B = p["ACTIVE_COL_B"]
    SAT_BG = p["SAT_BG"]
    SAT_FG = p["SAT_FG"]
    return p


# Earth dipole constants at LEO altitude h = 550 km
EARTH_R_KM = 6371.0
LEO_ALT_KM = 550.0
EARTH_B0_SURF_G = 0.312  # Equatorial geomagnetic surface field (Gauss)
EARTH_B0_LEO_G = EARTH_B0_SURF_G * (EARTH_R_KM / (EARTH_R_KM + LEO_ALT_KM)) ** 3  # ~0.2435 G

# LIS3MDLTR selectable Full-Scale options (DS9463 Rev 7 Table 2)
LIS3_FS_OPTIONS = [
    (4.0, 6842.0, "±4 Гс", "±4 G", "00b"),
    (8.0, 3421.0, "±8 Гс", "±8 G", "01b"),
    (12.0, 2281.0, "±12 Гс", "±12 G", "10b"),
    (16.0, 1711.0, "±16 Гс", "±16 G", "11b"),
]

# MMC5983MA selectable output resolution options (Rev A Datasheet Table 2)
MMC_RES_OPTIONS = [
    (18, 16384.0, 131072, 262143, "18-бит (±8 Гс)", "18-bit (±8 G)"),
    (16, 4096.0, 32768, 65535, "16-бит (±8 Гс)", "16-bit (±8 G)"),
]

# TI 3x DRV425-Q1 selectable external shunt resistor options (SBOS988A Eq. 1)
# (r_shunt_ohm, fs_gauss, v_per_gauss, bw_khz, df_limit_g, ru_label, en_label)
DRV_SHUNT_OPTIONS = [
    (22.0, 20.0, 0.10736, 47.0, 36.0, "22Ω (±20 Гс)", "22Ω (±20 G)"),
    (250.0, 2.0, 1.220, 16.4, 18.0, "250Ω (±2 Гс)", "250Ω (±2 G)"),
]

# PNI RM3100 selectable Cycle Count options (Doc 1017252 V15.0 Table 3-1)
# (cc, lsb_per_gauss, rms_noise_mg, max_odr_hz, ru_label, en_label)
RM3100_CC_OPTIONS = [
    (200, 7500.0, 0.15, 146.0, "CC=200", "CC=200"),
    (100, 3800.0, 0.20, 283.0, "CC=100", "CC=100"),
    (50, 2000.0, 0.30, 533.0, "CC=50", "CC=50"),
]

# Sensitec 3x AFF755B selectable 24-bit ADC PGA gain options (AFF755B.DSE.07 Mar 2024)
# (pga, fs_gauss, ru_label, en_label)
AFF_PGA_OPTIONS = [
    (64, 5.0, "PGA=64 (±5 Гс)", "PGA=64 (±5 G)"),
    (128, 2.0, "PGA=128 (±2 Гс)", "PGA=128 (±2 G)"),
]

# MDT 3x TMR2905D selectable bridge resistance grade options (TMR2905 V2.0.2)
# (code, r_bridge_kohm, i_triad_ma, rms_noise_mg, ru_label, en_label)
TMR_VARIANT_OPTIONS = [
    ("SD", 5.0, 1.50, 0.008, "SD (5 кОм)", "SD (5 kΩ)"),
    ("BD", 45.0, 0.17, 0.015, "BD (45 кОм)", "BD (45 kΩ)"),
]

# =============================================================================
# BILINGUAL DICTIONARY (RU / EN)
# =============================================================================
TEXTS = {
    "RU": {
        "win_title": f"Симулятор магнитометров КА — {APP_AUTHOR} (v{APP_VERSION})",
        "header_title": "СИМУЛЯТОР МАГНИТОМЕТРОВ КА (НОО ≤ 800 км, САС 5 ЛЕТ)",
        "sensor_lbl": "Модель датчика:",
        "btn_about": "Об авторе",
        "btn_lang": "Язык: RU",
        "btn_theme_dark": "Тема: Тёмная",
        "btn_theme_light": "Тема: Светлая",
        "btn_pdf": "Экспорт в PDF",
        "btn_schematic": "Принципиальная схема (Э3)",
        "btn_specs": "ТТХ датчика",
        "bus_lbl": "Шина:",
        "bus_spi_iis": "3-wire SPI (10 МГц)",
        "bus_spi_lis": "4-wire SPI (10 МГц)",
        "bus_spi_hmc": "SPI АЦП 24-бит",
        "bus_spi_mmc": "4-wire SPI (10 МГц)",
        "bus_spi_drv": "SPI АЦП 24-бит",
        "bus_spi_rm": "4-wire SPI (1 МГц)",
        "bus_spi_aff": "SPI АЦП 24-бит",
        "bus_spi_tmr": "SPI АЦП 24-бит",
        "bus_i2c_iis": "I²C (0x1E)",
        "bus_i2c_lis": "I²C (0x1C / 0x1E)",
        "bus_i2c_hmc": "Аналог. 3×INA",
        "bus_i2c_mmc": "I²C (0x30)",
        "bus_i2c_drv": "Аналог 3×VOUT",
        "bus_i2c_rm": "I²C (0x20–0x23)",
        "bus_i2c_aff": "Аналог 3×AMR",
        "bus_i2c_tmr": "Аналог 3×TMR",
        "fs_lbl": "Диапазон:",
        "fs_fixed_iis": "±49.152 Гс (1.5 мГс/LSB)",
        "fs_fixed_hmc": "±6.0 Гс (24-бит)",
        "sch_win_title": "Генератор электрической принципиальной схемы (Э3)",
        "specs_win_title": "Таблица технических характеристик магнитометров (НОО ≤ 800 км)",
        "specs_tab_active": "Выбранный датчик",
        "specs_tab_all": "Сравнение всех (8)",
        "specs_col_param": "Технический параметр",
        "specs_col_value": "Значение / характеристика",
        "btn_exit": "Выход",
        "sensors": [
            "1. ST IIS2MDCTR — 3-осевой магнитометр (±49.152 Гс, 3-wire SPI / I²C)",
            "2. ST LIS3MDLTR — 3-осевой магнитометр (±4/8/12/16 Гс, 4-wire SPI / I²C)",
            "3. Honeywell HMC1053 — пассивный AMR-мост (±6 Гс, 3×INA + S/R + АЦП 24-бит)",
            "4. MEMSIC MMC5983MA — 18-бит AMR-магнитометр (±8 Гс, SET/RESET, SPI / I²C 0x30)",
            "5. TI 3×DRV425 — феррозондовая триада (±20/±2 Гс, WQFN-20 + АЦП 24-бит)",
            "6. PNI RM3100 — магнито-индуктивный (±8 Гс, 24-бит, SPI / I²C 0x20–0x23)",
            "7. Sensitec 3×AFF755B — пассивная AMR-триада (±5/±2 Гс, Flip ±150мА + АЦП 24-бит)",
            "8. MDT 3×TMR2905D — сверхчувств. MgO TMR-триада (±5 Гс, 55 мВ/В/Гс + АЦП 24-бит)",
        ],
        "grp_3d": " 3D МОДЕЛЬ ДАТЧИКА, ЗЕМЛЯ И МАГНИТНОЕ ПОЛЕ B ",
        "cam_iso": "ИЗО",
        "cam_top": "СВЕРХУ",
        "cam_side": "СБОКУ",
        "cam_lid": "КРЫШКА: ВКЛ",
        "cam_lid_off": "КРЫШКА: СКРЫТА",
        "cam_reset": "СБРОС КАМЕРЫ",
        "hud_hint": "ЛКМ: вращение 3D | Колесо: масштаб | Земля + диполь + вектор B",
        "grp_field": " УПРАВЛЕНИЕ МАГНИТНЫМ ПОЛЕМ ЗЕМЛИ И СРЕДОЙ ",
        "lbl_lat": "Геомагн. широта λ (°):",
        "lbl_yaw": "Курс / Азимут КА ψ (°):",
        "lbl_tilt": "Наклон / Тангаж θ (°):",
        "lbl_bmag": "Поле через датчик |B| (Гс):",
        "lbl_temp": "Температура T (°C):",
        "btn_sweep": "ОРБИТА (АВТО)",
        "btn_sweep_stop": "СТОП ОРБИТА",
        "presets": [
            ("Экватор 0°", 0.0, 0.0, 0.0, 0.24),
            ("НОО 51.6°", 51.6, 35.0, 12.0, 0.41),
            ("Полюс +85°", 85.0, -40.0, 0.0, 0.49),
            ("МТК 12 Гс", 30.0, 60.0, 25.0, 12.0),
        ],
        "grp_calc": " ИЗМЕРЕННОЕ МАГНИТНОЕ ПОЛЕ И ОРИЕНТАЦИЯ ",
        "lbl_bxyz": "Вектор B (Bx, By, Bz):",
        "lbl_bmag_out": "Модуль |B| (Гс / мкТл):",
        "lbl_hdg_inc": "Курс / Наклонение (ψ, I):",
        "lbl_err": "Погрешность ΔB / Δψ:",
        "lbl_zone": "Режим магнитометра:",
        "zone_ok": "ЛИНЕЙНАЯ ЗОНА (НОО)",
        "zone_high": "СИЛЬНОЕ ПОЛЕ (МТК / АНОМ.)",
        "zone_sat": "НАСЫЩЕНИЕ / ВОЗМУЩЕНИЕ DF",
        "grp_telem": " ДАННЫЕ РЕГИСТРОВ И ТЕЛЕМЕТРИЯ (16/18/24-БИТ) ",
        "tab_wire": "Схема подключения датчиков",
        "tab_code": "Код вычисления поля и курса",
        "btn_copy_code": "Копировать код",
        "copied_msg": "Код вычисления магнитного поля скопирован в буфер обмена.",
        "about_title": "Об авторе программы",
        "about_prog": "Симулятор магнитометров космических аппаратов",
        "about_author_lbl": "Автор:",
        "about_email_lbl": "Электронная почта:",
        "about_ver_lbl": "Версия программы:",
        "about_desc": (
            "Интерактивный инженерный симулятор 3D-геометрии, геомагнитного поля Земли,\n"
            "электрических схем подключения (Э3) и алгоритмов расчёта вектора B для 8 датчиков:\n"
            "IIS2MDC, LIS3MDL, HMC1053, MMC5983MA, 3×DRV425, RM3100, 3×AFF755B и 3×TMR2905."
        ),
        "btn_copy_mail": "Копировать E-mail",
        "btn_close": "Закрыть",
        "pdf_title": "Сохранить отчёт в PDF",
        "pdf_ok": "PDF-отчёт со схемами, расчётами и 3D-моделями успешно сохранён:\n",
        "pdf_err": "Ошибка при экспорте PDF:\n",
        "status_ready": f"Готово | Автор: {APP_AUTHOR} | {APP_EMAIL_1} | Версия {APP_VERSION}",
    },
    "EN": {
        "win_title": f"Spacecraft Magnetometer Simulator — {APP_AUTHOR} (v{APP_VERSION})",
        "header_title": "SPACECRAFT MAGNETOMETER SIMULATOR (LEO ≤ 800 km, 5-YEAR LIFETIME)",
        "sensor_lbl": "Sensor Model:",
        "btn_about": "About",
        "btn_lang": "Language: EN",
        "btn_theme_dark": "Theme: Dark",
        "btn_theme_light": "Theme: Light",
        "btn_pdf": "Export to PDF",
        "btn_schematic": "Circuit Schematic (E3)",
        "btn_specs": "Sensor Specs",
        "bus_lbl": "Bus:",
        "bus_spi_iis": "3-wire SPI (10 MHz)",
        "bus_spi_lis": "4-wire SPI (10 MHz)",
        "bus_spi_hmc": "24-bit ADC SPI",
        "bus_spi_mmc": "4-wire SPI (10 MHz)",
        "bus_spi_drv": "24-bit ADC SPI",
        "bus_spi_rm": "4-wire SPI (1 MHz)",
        "bus_spi_aff": "24-bit ADC SPI",
        "bus_spi_tmr": "24-bit ADC SPI",
        "bus_i2c_iis": "I²C (0x1E)",
        "bus_i2c_lis": "I²C (0x1C / 0x1E)",
        "bus_i2c_hmc": "Analog 3×INA",
        "bus_i2c_mmc": "I²C (0x30)",
        "bus_i2c_drv": "Analog 3×VOUT",
        "bus_i2c_rm": "I²C (0x20–0x23)",
        "bus_i2c_aff": "Analog 3×AMR",
        "bus_i2c_tmr": "Analog 3×TMR",
        "fs_lbl": "Full-Scale:",
        "fs_fixed_iis": "±49.152 G (1.5 mG/LSB)",
        "fs_fixed_hmc": "±6.0 G (24-bit)",
        "sch_win_title": "Electrical Circuit Schematic Generator (E3)",
        "specs_win_title": "Spacecraft Magnetometer Technical Specifications (LEO <= 800 km)",
        "specs_tab_active": "Selected Sensor",
        "specs_tab_all": "Compare All (8)",
        "specs_col_param": "Technical Parameter",
        "specs_col_value": "Specification / Value",
        "btn_exit": "Exit",
        "sensors": [
            "1. ST IIS2MDCTR — 3-Axis Magnetometer (±49.152 G, 3-wire SPI / I²C)",
            "2. ST LIS3MDLTR — 3-Axis Magnetometer (±4/8/12/16 G, 4-wire SPI / I²C)",
            "3. Honeywell HMC1053 — Passive AMR Bridge (±6 G, 3×INA + S/R + 24-bit ADC)",
            "4. MEMSIC MMC5983MA — 18-Bit AMR Magnetometer (±8 G, SET/RESET, SPI / I²C 0x30)",
            "5. TI 3×DRV425 — Integrated Fluxgate Triad (±20/±2 G, WQFN-20 + 24-bit ADC)",
            "6. PNI RM3100 — Magneto-Inductive Suite (±8 G, 24-bit, SPI / I²C 0x20–0x23)",
            "7. Sensitec 3×AFF755B — Passive AMR Triad (±5/±2 G, ±150mA Flip + 24-bit ADC)",
            "8. MDT 3×TMR2905D — High-Sens MgO TMR Triad (±5 G, 55 mV/V/G + 24-bit ADC)",
        ],
        "grp_3d": " 3D SENSOR MODEL, EARTH & MAGNETIC FIELD B ",
        "cam_iso": "ISO",
        "cam_top": "TOP",
        "cam_side": "SIDE",
        "cam_lid": "LID: ON",
        "cam_lid_off": "LID: HIDDEN",
        "cam_reset": "RESET VIEW",
        "hud_hint": "LMB Drag: Orbit 3D | Wheel: Zoom | Earth + Dipole + B Vector",
        "grp_field": " EARTH MAGNETIC FIELD & ENVIRONMENT CONTROLS ",
        "lbl_lat": "Geomag. Latitude λ (°):",
        "lbl_yaw": "S/C Yaw / Heading ψ (°):",
        "lbl_tilt": "S/C Pitch / Tilt θ (°):",
        "lbl_bmag": "Field Through Sensor |B| (G):",
        "lbl_temp": "Base Temp T (°C):",
        "btn_sweep": "ORBIT SWEEP",
        "btn_sweep_stop": "STOP SWEEP",
        "presets": [
            ("Equator 0°", 0.0, 0.0, 0.0, 0.24),
            ("LEO 51.6°", 51.6, 35.0, 12.0, 0.41),
            ("Pole +85°", 85.0, -40.0, 0.0, 0.49),
            ("MTQ 12 G", 30.0, 60.0, 25.0, 12.0),
        ],
        "grp_calc": " MEASURED MAGNETIC FIELD & ATTITUDE ",
        "lbl_bxyz": "Vector B (Bx, By, Bz):",
        "lbl_bmag_out": "Magnitude |B| (G / µT):",
        "lbl_hdg_inc": "Heading / Dip (ψ, I):",
        "lbl_err": "Field / Angle Error:",
        "lbl_zone": "Operating Zone:",
        "zone_ok": "LINEAR LEO ZONE",
        "zone_high": "HIGH FIELD (MTQ / ANOM.)",
        "zone_sat": "SATURATION / DF DISTURB.",
        "grp_telem": " REGISTER COUNTS & LIVE TELEMETRY (16/18/24-BIT) ",
        "tab_wire": "Wiring & Interface Schematic",
        "tab_code": "Field & Heading Calculation Code",
        "btn_copy_code": "Copy Code",
        "copied_msg": "Magnetic field calculation code copied to clipboard.",
        "about_title": "About the Author",
        "about_prog": "Spacecraft 3-Axis Magnetometer Simulator",
        "about_author_lbl": "Author:",
        "about_email_lbl": "E-mail:",
        "about_ver_lbl": "Software Version:",
        "about_desc": (
            "Interactive engineering simulator of 3D mechanical geometry, Earth's\n"
            "geomagnetic dipole field, E3 schematics, and B-vector algorithms for 8 sensors:\n"
            "IIS2MDC, LIS3MDL, HMC1053, MMC5983MA, 3×DRV425, RM3100, 3×AFF755B & 3×TMR2905."
        ),
        "btn_copy_mail": "Copy E-mail",
        "btn_close": "Close",
        "pdf_title": "Export Engineering Report to PDF",
        "pdf_ok": "PDF report with schematics, calculations and 3D models saved:\n",
        "pdf_err": "PDF export error:\n",
        "status_ready": f"Ready | Author: {APP_AUTHOR} | {APP_EMAIL_1} | Version {APP_VERSION}",
    },
}


# =============================================================================
# GEOMAGNETIC DIPOLE & MAGNETOMETER PHYSICS ENGINE (8 SPACECRAFT SENSORS)
# =============================================================================
def pt1000_resistance(temp_c):
    """
    Compute platinum RTD resistance (Ohms) at temperature `temp_c` (°C) using the
    IEC 60751 Callendar-Van Dusen polynomial (R0 = 1000 Ohm at 0 °C).
    """
    R0 = 1000.0
    A = 3.9083e-3
    B = -5.775e-7
    C = -4.183e-12 if temp_c < 0.0 else 0.0
    return R0 * (1.0 + A * temp_c + B * temp_c**2 + C * (temp_c - 100.0) * temp_c**3)


def earth_dipole_leo(lat_deg):
    """
    Compute Earth's centered dipole geomagnetic field at LEO altitude (h = 550 km).

    Returns:
        (b_leo_gauss, dip_inclination_deg)
    """
    lat_r = math.radians(max(-90.0, min(90.0, lat_deg)))
    b_leo = EARTH_B0_LEO_G * math.sqrt(1.0 + 3.0 * (math.sin(lat_r) ** 2))
    dip_deg = math.degrees(math.atan2(2.0 * math.sin(lat_r), max(1e-6, math.cos(lat_r))))
    return b_leo, dip_deg


def compute_true_field_body(lat_deg, yaw_deg, tilt_deg, b_mag_gauss):
    """
    Transform local Earth geomagnetic vector (dip inclination I from latitude)
    into the spacecraft magnetometer body frame (X, Y, Z) given Yaw and Pitch/Tilt.
    """
    _b_leo, dip_deg = earth_dipole_leo(lat_deg)
    dip_r = math.radians(dip_deg)
    yaw_r = math.radians(yaw_deg)
    tilt_r = math.radians(tilt_deg)

    bh = b_mag_gauss * math.cos(dip_r)
    bz0 = -b_mag_gauss * math.sin(dip_r)

    bx1 = bh * math.sin(yaw_r)
    by1 = bh * math.cos(yaw_r)
    bz1 = bz0

    ct, st = math.cos(tilt_r), math.sin(tilt_r)
    bx = bx1
    by = by1 * ct + bz1 * st
    bz = -by1 * st + bz1 * ct
    return bx, by, bz, dip_deg


def simulate_magnetometer(
    sensor_idx, lat_deg, yaw_deg, tilt_deg, b_mag_gauss, temp_c,
    lis3_fs_idx=0, mmc_res_idx=0, drv_shunt_idx=0, rm_cc_idx=0,
    aff_pga_idx=0, tmr_var_idx=0
):
    """
    Forward electrical, quantization, thermal-drift, and inverse calculation model
    for IIS2MDCTR (0), LIS3MDLTR (1), HMC1053 (2), MMC5983MA (3),
    3xDRV425-Q1 (4), PNI RM3100 (5), Sensitec 3xAFF755B (6), and MDT 3xTMR2905D (7).
    """
    bx_true, by_true, bz_true, dip_true = compute_true_field_body(lat_deg, yaw_deg, tilt_deg, b_mag_gauss)
    b_leo_nom, _ = earth_dipole_leo(lat_deg)
    dt = temp_c - 25.0

    is_unsigned = False
    null_offset = 0
    raw_min = -32768
    raw_max = 32767
    drv_opt = DRV_SHUNT_OPTIONS[max(0, min(1, drv_shunt_idx))]
    rm_opt = RM3100_CC_OPTIONS[max(0, min(2, rm_cc_idx))]
    aff_opt = AFF_PGA_OPTIONS[max(0, min(1, aff_pga_idx))]
    tmr_opt = TMR_VARIANT_OPTIONS[max(0, min(1, tmr_var_idx))]

    if sensor_idx == 0:
        fs_gauss = 49.152
        lsb_per_gauss = 1000.0 / 1.5
        mg_per_lsb = 1.5
        tc_sens = 0.0003 * dt
        tc_off_g = 0.0003 * dt
        rms_noise_mg = 3.0
        df_limit_g = 10000.0
        who_am_i = "0x40"
        chip_name = "IIS2MDCTR"
    elif sensor_idx == 1:
        fs_gauss, lsb_per_gauss, _, _, _ = LIS3_FS_OPTIONS[max(0, min(3, lis3_fs_idx))]
        mg_per_lsb = 1000.0 / lsb_per_gauss
        tc_sens = 0.00025 * dt
        tc_off_g = 0.0004 * dt
        rms_noise_mg = 3.2
        df_limit_g = 50.0
        who_am_i = "0x3D"
        chip_name = "LIS3MDLTR"
    elif sensor_idx == 2:
        fs_gauss = 6.0
        lsb_per_gauss = 8388608.0 / 6.25
        mg_per_lsb = 1000.0 / lsb_per_gauss
        tc_sens = -0.0006 * dt
        tc_off_g = 0.00005 * dt
        rms_noise_mg = 0.12
        df_limit_g = 20.0
        raw_min = -8388608
        raw_max = 8388607
        who_am_i = "AMR+ADC24"
        chip_name = "HMC1053"
    elif sensor_idx == 3:
        _bits, lsb_per_gauss, null_offset, raw_max, _, _ = MMC_RES_OPTIONS[max(0, min(1, mmc_res_idx))]
        fs_gauss = 8.0
        mg_per_lsb = 1000.0 / lsb_per_gauss
        tc_sens = 0.0002 * dt
        tc_off_g = 0.00005 * dt
        rms_noise_mg = 0.4
        df_limit_g = 10.0
        is_unsigned = True
        raw_min = 0
        who_am_i = "0x30"
        chip_name = "MMC5983MA"
    elif sensor_idx == 4:
        _r_shunt, fs_gauss, v_per_g, _bw_khz, df_limit_g, _, _ = drv_opt
        adc_span_g = 2.5 / v_per_g
        lsb_per_gauss = 8388608.0 / adc_span_g
        mg_per_lsb = 1000.0 / lsb_per_gauss
        tc_sens = 7e-6 * dt
        tc_off_g = 5e-5 * dt
        rms_noise_mg = 0.17
        raw_min = -8388608
        raw_max = 8388607
        who_am_i = "FG+ADC24"
        chip_name = "3xDRV425"
    elif sensor_idx == 5:
        _cc, lsb_per_gauss, rms_noise_mg, _max_odr, _, _ = rm_opt
        fs_gauss = 8.0
        mg_per_lsb = 1000.0 / lsb_per_gauss
        tc_sens = 0.00015 * dt
        tc_off_g = 0.00005 * dt
        df_limit_g = 1000.0
        raw_min = -8388608
        raw_max = 8388607
        who_am_i = "0x22"
        chip_name = "RM3100"
    elif sensor_idx == 6:
        # Sensitec 3x AFF755B Passive AMR Triad (AFF755B.DSE.07 Mar 2024)
        # S = 15.0 (mV/V)/(kA/m) = 1.19366 mV/V/G -> 5.9683 mV/G @ 5.0V; direct 24-bit PGA ADC (VREF=2.5V)
        pga_val, fs_gauss, _, _ = aff_opt
        v_per_g_eff = 0.00596831 * pga_val
        adc_span_g = 2.5 / v_per_g_eff
        lsb_per_gauss = 8388608.0 / adc_span_g
        mg_per_lsb = 1000.0 / lsb_per_gauss
        tc_sens = -0.003 * dt             # -0.30 %/K uncompensated AMR bridge tempco
        tc_off_g = 0.00001 * dt           # Near-zero residual offset drift with +/-150 mA Flip modulation
        rms_noise_mg = 0.015              # 0.1 nT/rtHz @ 1 kHz (~1.5 nT = 0.015 mG @ 20 Hz BW)
        df_limit_g = 25.0                 # Restored immediately by +/-150 mA / 2 us Flip pulse
        raw_min = -8388608
        raw_max = 8388607
        who_am_i = "AMR+FLIP24"
        chip_name = "3xAFF755B"
    else:
        # MDT 3x TMR2905D Ultra-High-Sensitivity MgO TMR Triad (Datasheet V2.0.2)
        # S = 55 mV/V/G -> 137.5 mV/G @ ratiometric 2.500V VREF; 24-bit ADC PGA=2 (±1.25V diff span)
        fs_gauss = 5.0
        v_per_g_eff = 0.1375 * 2.0        # 0.275 V/G after PGA=2
        adc_span_g = 2.5 / v_per_g_eff    # 9.091 G full ADC span (headroom for ±30 mV/V offset)
        lsb_per_gauss = 8388608.0 / adc_span_g
        mg_per_lsb = 1000.0 / lsb_per_gauss
        tc_sens = -0.0005 * dt            # -500 ppm/°C MgO TMR sensitivity tempco
        tc_off_g = 0.00015 * dt           # Compensated via Pt1000 LUT; no flip coil required
        rms_noise_mg = tmr_opt[3]
        df_limit_g = 10.0                 # Linear ±5 G, Bsat = ±10 G (survives 4000 G exposure)
        raw_min = -8388608
        raw_max = 8388607
        who_am_i = "TMR+ADC24"
        chip_name = "3xTMR2905"

    def quantize_axis(b_g, axis_sign):
        b_eff = b_g * (1.0 + tc_sens) + axis_sign * tc_off_g * 0.25
        if is_unsigned:
            raw_float = null_offset + b_eff * lsb_per_gauss
            saturated = abs(b_eff) >= fs_gauss or raw_float <= 0.0 or raw_float >= float(raw_max)
            raw_int = max(0, min(raw_max, int(round(raw_float))))
            b_meas = (raw_int - null_offset) / lsb_per_gauss
        else:
            raw_float = b_eff * lsb_per_gauss
            saturated = abs(b_eff) >= fs_gauss or raw_float <= float(raw_min) or raw_float >= float(raw_max)
            raw_int = max(raw_min, min(raw_max, int(round(raw_float))))
            b_meas = raw_int / lsb_per_gauss
        return raw_int, b_meas, saturated

    raw_x, bx_meas, sat_x = quantize_axis(bx_true, 1.0)
    raw_y, by_meas, sat_y = quantize_axis(by_true, -0.7)
    raw_z, bz_meas, sat_z = quantize_axis(bz_true, 0.5)

    any_sat = sat_x or sat_y or sat_z
    b_meas_mag = math.sqrt(bx_meas**2 + by_meas**2 + bz_meas**2)
    b_true_mag = math.sqrt(bx_true**2 + by_true**2 + bz_true**2)

    hdg_meas = math.degrees(math.atan2(bx_meas, by_meas)) if (abs(bx_meas) + abs(by_meas)) > 1e-6 else 0.0
    hdg_true = math.degrees(math.atan2(bx_true, by_true)) if (abs(bx_true) + abs(by_true)) > 1e-6 else 0.0
    bh_meas = math.hypot(bx_meas, by_meas)
    inc_meas = math.degrees(math.atan2(-bz_meas, max(1e-6, bh_meas)))

    err_b_mg = math.sqrt((bx_meas - bx_true)**2 + (by_meas - by_true)**2 + (bz_meas - bz_true)**2) * 1000.0
    err_hdg = ((hdg_meas - hdg_true + 180.0) % 360.0) - 180.0

    if any_sat or b_true_mag >= df_limit_g:
        status = "SAT"
    elif b_true_mag > 1.2 or abs(bx_true) > 0.85 * fs_gauss or abs(by_true) > 0.85 * fs_gauss or abs(bz_true) > 0.85 * fs_gauss:
        status = "HIGH"
    else:
        status = "OK"

    # External Pt1000 RTD (0805 on PCB) + 16-bit ADC representation
    r_pt = pt1000_resistance(temp_c)
    pt_frac = max(0.0, min(1.0, (r_pt - 842.0) / (1330.0 - 842.0)))
    pt_adc = int(round(pt_frac * 65535))

    # Channel 5: Sensor-specific auxiliary telemetry
    if sensor_idx == 2:
        temp_raw = 0
        v_bridge_mv = b_meas_mag * 5.0
        v_ina_v = min(2.5, v_bridge_mv * 0.080)
        ch5 = (
            "BRIDGE Vout (5V, 1kΩ)",
            f"{v_bridge_mv:6.2f} mV (INA:{v_ina_v:4.2f} V)",
            "S/R:0.5A",
            min(1.0, v_ina_v / 2.5),
            False,
            any_sat,
        )
    elif sensor_idx == 3:
        temp_raw = max(0, min(255, int(round((temp_c + 75.0) / 0.8))))
        temp_meas_c = -75.0 + temp_raw * 0.8
        ch5 = (
            "Tout (MMC5983MA 0x07)",
            f"{temp_meas_c:+6.1f} °C (0.8 °C/LSB)",
            f"REG:0x{temp_raw:02X}",
            max(0.0, min(1.0, (temp_meas_c + 75.0) / 200.0)),
            False,
            False,
        )
    elif sensor_idx == 4:
        temp_raw = 0
        v_per_g = drv_opt[2]
        v_diff = min(2.45, b_meas_mag * v_per_g)
        i_comp_ma = min(44.0, b_meas_mag * 1.22)
        or_n = 0 if any_sat else 1
        err_n = 0 if b_true_mag >= drv_opt[4] else 1
        ch5 = (
            "DRV425 Vout / Icmp",
            f"ΔV:{v_diff:4.2f} V | Ic:{i_comp_ma:4.1f} mA",
            f"OR:{or_n} ERR:{err_n}",
            min(1.0, v_diff / 2.45),
            False,
            any_sat or (err_n == 0),
        )
    elif sensor_idx == 5:
        temp_raw = 0
        cc_val = rm_opt[0]
        lsb_ut = int(round(rm_opt[1] / 100.0))
        bist_ok = not any_sat
        ch5 = (
            "LR Osc / BIST (0x33)",
            f"CC={cc_val} ({lsb_ut} LSB/µT) {'OK' if bist_ok else 'OVF'}",
            "REVID:0x22",
            min(1.0, b_meas_mag / 8.0),
            False,
            any_sat,
        )
    elif sensor_idx == 6:
        temp_raw = 0
        pga_val = aff_opt[0]
        v_brg_mv = b_meas_mag * 5.96831
        v_pga_v = min(2.5, (v_brg_mv / 1000.0) * pga_val)
        ch5 = (
            "AFF755B Vbrg / Flip",
            f"{v_brg_mv:5.2f} mV (PGA{pga_val}:{v_pga_v:4.2f}V)",
            "FLIP:±150mA",
            min(1.0, v_pga_v / 2.5),
            False,
            any_sat,
        )
    elif sensor_idx == 7:
        temp_raw = 0
        v_tmr_mv = b_meas_mag * 137.5
        code_g, r_k, i_triad = tmr_opt[0], tmr_opt[1], tmr_opt[2]
        ch5 = (
            "TMR2905 Vbrg / Icc",
            f"{v_tmr_mv:6.1f} mV | Icc:{i_triad:4.2f}mA",
            f"{code_g}:{int(r_k)}kΩ",
            min(1.0, v_tmr_mv / 1250.0),
            False,
            any_sat,
        )
    else:
        temp_raw = max(-2048, min(2047, int(round((temp_c - 25.0) * 8.0))))
        temp_meas_c = 25.0 + temp_raw / 8.0
        ch5 = (
            f"TEMP_OUT ({chip_name})",
            f"{temp_meas_c:+6.2f} °C (8 LSB/°C)",
            f"REG:{temp_raw:+5d}",
            max(0.0, min(1.0, (temp_meas_c + 40.0) / 125.0)),
            False,
            False,
        )

    def fmt_raw(v):
        if is_unsigned:
            return f"RAW:{v:6d}"
        if sensor_idx in (2, 4, 6, 7):
            return f"ADC:{v:+8d}"
        if sensor_idx == 5:
            return f"CNT:{v:+7d}"
        return f"RAW:{v:+6d}"

    axis_prefix = "AFF_" if sensor_idx == 6 else ("TMR_" if sensor_idx == 7 else "OUT")
    channels = [
        (
            f"{axis_prefix}X (Bx)",
            f"{bx_meas*1000.0:+8.1f} mG ({bx_meas*100.0:+7.2f} µT)",
            fmt_raw(raw_x),
            bx_meas / fs_gauss,
            True,
            sat_x,
        ),
        (
            f"{axis_prefix}Y (By)",
            f"{by_meas*1000.0:+8.1f} mG ({by_meas*100.0:+7.2f} µT)",
            fmt_raw(raw_y),
            by_meas / fs_gauss,
            True,
            sat_y,
        ),
        (
            f"{axis_prefix}Z (Bz)",
            f"{bz_meas*1000.0:+8.1f} mG ({bz_meas*100.0:+7.2f} µT)",
            fmt_raw(raw_z),
            bz_meas / fs_gauss,
            True,
            sat_z,
        ),
        (
            "|B| Total",
            f"{b_meas_mag:7.3f} G ({b_meas_mag*100.0:7.2f} µT)",
            f"FS:±{fs_gauss:g}G",
            min(1.0, b_meas_mag / fs_gauss),
            False,
            any_sat,
        ),
        ch5,
        (
            "Pt1000 RTD (0805)",
            f"{r_pt:7.2f} Ω ({temp_c:+5.1f} °C)",
            f"ADC:{pt_adc:5d}",
            pt_frac,
            False,
            False,
        ),
    ]

    return {
        "bx_true": bx_true,
        "by_true": by_true,
        "bz_true": bz_true,
        "bx_meas": bx_meas,
        "by_meas": by_meas,
        "bz_meas": bz_meas,
        "b_true_mag": b_true_mag,
        "b_meas_mag": b_meas_mag,
        "b_leo_nom": b_leo_nom,
        "dip_true": dip_true,
        "hdg_meas": hdg_meas,
        "inc_meas": inc_meas,
        "err_b_mg": err_b_mg,
        "err_hdg": err_hdg,
        "raw_x": raw_x,
        "raw_y": raw_y,
        "raw_z": raw_z,
        "temp_raw": temp_raw,
        "r_pt": r_pt,
        "fs_gauss": fs_gauss,
        "mg_per_lsb": mg_per_lsb,
        "lsb_per_gauss": lsb_per_gauss,
        "rms_noise_mg": rms_noise_mg,
        "who_am_i": who_am_i,
        "status": status,
        "channels": channels,
    }


# =============================================================================
# FLIGHT C CODE LISTINGS (REGISTER INIT & B-FIELD / HEADING CALCULATION)
# =============================================================================
CODE_LISTINGS = [
    """// =========================================================================
// 1. STMicroelectronics IIS2MDCTR — 3-Axis Spacecraft Magnetometer
//    Package: LGA-12 (2.0x2.0x0.7 mm) | Dynamic Range: ±49.152 G (±4915.2 µT)
//    Sensitivity: 1.500 mG/LSB (0.150 µT/LSB) | WHO_AM_I (0x4F) = 0x40
//    Interfaces: I2C (0x1E, up to 3.4 MHz) or 3-wire SPI (up to 10 MHz)
// =========================================================================
#include <stdint.h>
#include <math.h>

#define IIS2MDC_I2C_ADDR     0x1E    // Fixed 7-bit I2C address (W=0x3C, R=0x3D)
#define IIS2MDC_WHO_AM_I     0x4F    // Expected = 0x40
#define IIS2MDC_OFFSET_X_L   0x45    // Hard-iron 16-bit offset regs (45h..4Ah)
#define IIS2MDC_CFG_REG_A    0x60    // COMP_TEMP_EN | LP | ODR[1:0] | MD[1:0]
#define IIS2MDC_CFG_REG_B    0x61    // OFF_CANC_ONE_SHOT | INT_on_DataOFF | OFF_CANC | LPF
#define IIS2MDC_CFG_REG_C    0x62    // INT_on_PIN | I2C_DIS | BDU | BLE | DRDY_on_PIN
#define IIS2MDC_OUTX_L_REG   0x68    // 6-byte burst: OUTX/Y/Z_L/H (68h..6Dh)
#define IIS2MDC_TEMP_OUT_L   0x6E    // 2-byte internal temp sensor (8 LSB/degC)

#define IIS2MDC_SENS_MG_LSB  1.5f    // Fixed 1.5 mG/LSB (0.15 uT/LSB)

typedef struct {
    float bx_g, by_g, bz_g;          // Calibrated magnetic field (Gauss)
    float b_mag_ut;                  // Total field magnitude (microTesla)
    float heading_deg;               // XY Magnetic Heading (deg)
    float inclination_deg;           // Magnetic Dip / Inclination (deg)
    float temp_c;                    // Internal sensor temperature (degC)
} MagTelemetry_t;

// Recommended LEO Initialization (HR mode, 20 Hz, Temp Comp + Offset Cancel + BDU):
//   CFG_REG_A (0x60) = 0x84  -> COMP_TEMP_EN=1, LP=0 (HR), ODR=20 Hz, MD=00 (Cont)
//   CFG_REG_B (0x61) = 0x03  -> OFF_CANC=1 (set/reset cancel), LPF=1 (ODR/4)
//   CFG_REG_C (0x62) = 0x11  -> BDU=1 (atomic MSB/LSB), DRDY_on_PIN=1 (+0x20 I2C_DIS for SPI)

void iis2mdc_compute_field(const uint8_t raw6[6], const uint8_t temp2[2],
                           const float hard_iron_g[3], const float soft_iron[3][3],
                           MagTelemetry_t *out) {
    int16_t rx = (int16_t)((uint16_t)raw6[0] | ((uint16_t)raw6[1] << 8));
    int16_t ry = (int16_t)((uint16_t)raw6[2] | ((uint16_t)raw6[3] << 8));
    int16_t rz = (int16_t)((uint16_t)raw6[4] | ((uint16_t)raw6[5] << 8));
    int16_t rt = (int16_t)((uint16_t)temp2[0] | ((uint16_t)temp2[1] << 8));

    // Convert 16-bit two's complement LSB to Gauss (1 G = 1000 mG = 100 uT)
    float gx = (rx * IIS2MDC_SENS_MG_LSB) * 1e-3f - hard_iron_g[0];
    float gy = (ry * IIS2MDC_SENS_MG_LSB) * 1e-3f - hard_iron_g[1];
    float gz = (rz * IIS2MDC_SENS_MG_LSB) * 1e-3f - hard_iron_g[2];

    // 3x3 Soft-Iron & Misalignment calibration matrix
    out->bx_g = soft_iron[0][0]*gx + soft_iron[0][1]*gy + soft_iron[0][2]*gz;
    out->by_g = soft_iron[1][0]*gx + soft_iron[1][1]*gy + soft_iron[1][2]*gz;
    out->bz_g = soft_iron[2][0]*gx + soft_iron[2][1]*gy + soft_iron[2][2]*gz;

    float b_g = sqrtf(out->bx_g*out->bx_g + out->by_g*out->by_g + out->bz_g*out->bz_g);
    float b_h = hypotf(out->bx_g, out->by_g);
    out->b_mag_ut        = b_g * 100.0f;
    out->heading_deg     = atan2f(out->bx_g, out->by_g) * (180.0f / 3.14159265f);
    out->inclination_deg = atan2f(-out->bz_g, b_h + 1e-6f) * (180.0f / 3.14159265f);
    out->temp_c          = 25.0f + ((float)rt / 8.0f);
}
""",
    """// =========================================================================
// 2. STMicroelectronics LIS3MDLTR — 3-Axis High-Res Spacecraft Magnetometer
//    Package: LGA-12L (2.0x2.0x1.0 mm) | Selectable FS: ±4 / ±8 / ±12 / ±16 G
//    Sensitivity: 6842 / 3421 / 2281 / 1711 LSB/G | WHO_AM_I (0x0F) = 0x3D
//    Interfaces: 4-wire SPI (10 MHz) or I2C (0x1C if SA1=0, 0x1E if SA1=1)
// =========================================================================
#include <stdint.h>
#include <math.h>

#define LIS3MDL_I2C_ADDR_0   0x1C    // SA1=0 (W=0x38, R=0x39)
#define LIS3MDL_I2C_ADDR_1   0x1E    // SA1=1 (W=0x3C, R=0x3D)
#define LIS3MDL_WHO_AM_I     0x0F    // Expected = 0x3D
#define LIS3MDL_OFFSET_X_L   0x05    // Hard-iron 16-bit offset regs (DS9463 Rev 7)
#define LIS3MDL_CTRL_REG1    0x20    // TEMP_EN | OM[1:0] | DO[2:0] | FAST_ODR | ST
#define LIS3MDL_CTRL_REG2    0x21    // FS[1:0] (00:±4G, 01:±8G, 10:±12G, 11:±16G)
#define LIS3MDL_CTRL_REG3    0x22    // LP | SIM (0=4-wire SPI) | MD[1:0]
#define LIS3MDL_CTRL_REG4    0x23    // OMZ[1:0] (11=UHP Z-axis) | BLE
#define LIS3MDL_CTRL_REG5    0x24    // FAST_READ | BDU
#define LIS3MDL_OUT_X_L      0x28    // 6-byte burst (set bit 6 = 0x40 for SPI auto-inc)
#define LIS3MDL_TEMP_OUT_L   0x2E    // 2-byte internal temp sensor (8 LSB/degC)

static const float LIS3MDL_LSB_PER_G[4] = { 6842.0f, 3421.0f, 2281.0f, 1711.0f };

typedef struct {
    float bx_g, by_g, bz_g;          // Calibrated magnetic field (Gauss)
    float b_mag_ut;                  // Total field magnitude (microTesla)
    float heading_deg;               // XY Magnetic Heading (deg)
    float inclination_deg;           // Magnetic Dip / Inclination (deg)
    float temp_c;                    // Internal temperature (degC)
    uint8_t saturated;               // 1 if any axis clipped at ±32767 LSB
} Lis3Telemetry_t;

// Recommended LEO Initialization (UHP XY & Z, 20 Hz, ±4 G FS, Temp On, BDU On):
//   CTRL_REG1 (0x20) = 0xF4  -> TEMP_EN=1, OM=11 (UHP XY), DO=101 (20 Hz)
//   CTRL_REG2 (0x21) = 0x00  -> FS=00 (±4 G -> 0.146 mG/LSB = 14.6 nT/LSB!)
//   CTRL_REG3 (0x22) = 0x00  -> 4-wire SPI (SIM=0), MD=00 (Continuous-conversion)
//   CTRL_REG4 (0x23) = 0x0C  -> OMZ=11 (UHP Z-axis)
//   CTRL_REG5 (0x24) = 0x40  -> BDU=1 (Block Data Update)

void lis3mdl_compute_field(const uint8_t raw6[6], const uint8_t temp2[2],
                           uint8_t fs_idx, const float hard_iron_g[3],
                           Lis3Telemetry_t *out) {
    int16_t rx = (int16_t)((uint16_t)raw6[0] | ((uint16_t)raw6[1] << 8));
    int16_t ry = (int16_t)((uint16_t)raw6[2] | ((uint16_t)raw6[3] << 8));
    int16_t rz = (int16_t)((uint16_t)raw6[4] | ((uint16_t)raw6[5] << 8));
    int16_t rt = (int16_t)((uint16_t)temp2[0] | ((uint16_t)temp2[1] << 8));

    float scale = LIS3MDL_LSB_PER_G[fs_idx & 0x03];
    out->saturated = (rx >= 32766 || rx <= -32767 ||
                      ry >= 32766 || ry <= -32767 ||
                      rz >= 32766 || rz <= -32767) ? 1 : 0;

    out->bx_g = ((float)rx / scale) - hard_iron_g[0];
    out->by_g = ((float)ry / scale) - hard_iron_g[1];
    out->bz_g = ((float)rz / scale) - hard_iron_g[2];

    float b_g = sqrtf(out->bx_g*out->bx_g + out->by_g*out->by_g + out->bz_g*out->bz_g);
    float b_h = hypotf(out->bx_g, out->by_g);
    out->b_mag_ut        = b_g * 100.0f;
    out->heading_deg     = atan2f(out->bx_g, out->by_g) * (180.0f / 3.14159265f);
    out->inclination_deg = atan2f(-out->bz_g, b_h + 1e-6f) * (180.0f / 3.14159265f);
    out->temp_c          = 25.0f + ((float)rt / 8.0f);
}
""",
    """// =========================================================================
// 3. Honeywell HMC1053 — Radiation-Tolerant Passive 3-Axis AMR Magnetometer
//    Package: Ceramic LCC-16 (7.11x7.11x3.20 mm) | Dynamic Range: ±6.0 G
//    Bridge: 1000 Ohm typ, Vbridge=5.0 V, S=1.0 mV/V/G (5 mV/G), INA G=80
//    Set/Reset Strap: 4.5 Ohm, 0.5 A / 2 us pulse clears DF > 20 G & offset
//    Digitizer: 24-bit Sigma-Delta ADC (VREF=2.5 V -> 1,342,177.28 LSB/G)
// =========================================================================
#include <stdint.h>
#include <math.h>

#define HMC1053_VBRIDGE_V    5.0f       // Precision low-noise bridge supply
#define HMC1053_SENS_MV_VG   1.0f       // 1.0 mV/V/G typical AMR sensitivity
#define HMC1053_INA_GAIN     80.0f      // 3x MSOP-8 INA gain -> 0.40 V/G
#define HMC1053_ADC_VREF     2.5f       // U4 precision 2.5 V reference
#define HMC1053_ADC_FS_LSB   8388608.0f // 2^23 signed 24-bit ADC full-scale

typedef struct {
    float bx_g, by_g, bz_g;             // Calibrated magnetic field (Gauss)
    float b_mag_ut;                     // Total field magnitude (microTesla)
    float heading_deg;                  // XY Magnetic Heading (deg)
    float inclination_deg;              // Magnetic Dip / Inclination (deg)
    float bridge_offset_mv[3];          // Measured bridge + INA null offset
} Hmc1053Telemetry_t;

// Set/Reset Flipping Algorithm (eliminates bridge offset & thermal drift):
//   1. Fire Q1 SET pulse (+0.5 A, 2 us), wait 1 ms, sample raw_set[3] (24-bit)
//   2. Fire Q1 RESET pulse (-0.5 A, 2 us), wait 1 ms, sample raw_rst[3]
//   3. Pure magnetic signal = (raw_set - raw_rst) / 2; Offset = (raw_set + raw_rst) / 2

void hmc1053_compute_set_reset(const int32_t raw_set[3], const int32_t raw_rst[3],
                               float temp_c, Hmc1053Telemetry_t *out) {
    const float v_per_lsb = HMC1053_ADC_VREF / HMC1053_ADC_FS_LSB;
    const float v_per_g   = (HMC1053_SENS_MV_VG * 1e-3f) * HMC1053_VBRIDGE_V * HMC1053_INA_GAIN;
    // Compensate -0.06 %/degC AMR sensitivity tempco using external Pt1000
    const float k_temp    = 1.0f / (1.0f - 0.0006f * (temp_c - 25.0f));

    float b[3];
    for (int i = 0; i < 3; i++) {
        float v_sig = 0.5f * (float)(raw_set[i] - raw_rst[i]) * v_per_lsb;
        float v_off = 0.5f * (float)(raw_set[i] + raw_rst[i]) * v_per_lsb;
        b[i] = (v_sig / v_per_g) * k_temp;
        out->bridge_offset_mv[i] = (v_off / HMC1053_INA_GAIN) * 1000.0f;
    }

    out->bx_g = b[0]; out->by_g = b[1]; out->bz_g = b[2];
    float b_g = sqrtf(b[0]*b[0] + b[1]*b[1] + b[2]*b[2]);
    float b_h = hypotf(b[0], b[1]);
    out->b_mag_ut        = b_g * 100.0f;
    out->heading_deg     = atan2f(b[0], b[1]) * (180.0f / 3.14159265f);
    out->inclination_deg = atan2f(-b[2], b_h + 1e-6f) * (180.0f / 3.14159265f);
}
""",
    """// =========================================================================
// 4. MEMSIC MMC5983MA — 18-Bit Ultra-Low-Noise 3-Axis AMR Magnetometer
//    Package: LGA-16 (3.0x3.0x1.0 mm) | Dynamic Range: ±8.0 G (±800 uT)
//    Sensitivity: 16384 LSB/G (18-bit: 0.0625 mG/LSB) or 4096 LSB/G (16-bit)
//    Product ID1 (0x2F) = 0x30 | Interfaces: 4-wire SPI (10 MHz) / I2C 0x30
// =========================================================================
#include <stdint.h>
#include <math.h>

#define MMC5983_I2C_ADDR     0x30    // Fixed 7-bit I2C address (400 kHz Fast)
#define MMC5983_XOUT0        0x00    // 7-byte burst: X0..Z1 + XYZout2 (00h..06h)
#define MMC5983_TOUT         0x07    // 8-bit Temp: -75..+125 degC (0.8 degC/LSB)
#define MMC5983_STATUS       0x08    // Bit 0: Meas_M_Done | Bit 1: Meas_T_Done
#define MMC5983_CTRL0        0x09    // Bit0:TM_M | Bit1:TM_T | Bit3:SET | Bit4:RESET | Bit5:Auto_SR_en
#define MMC5983_CTRL1        0x0A    // BW[1:0] (00:100Hz, 01:200Hz, 10:400Hz, 11:800Hz)
#define MMC5983_CTRL2        0x0B    // CMM_en | CM_freq[2:0] | En_prd_set | Prd_set[2:0]
#define MMC5983_PROD_ID1     0x2F    // Expected = 0x30

#define MMC5983_NULL_18B     131072.0f  // Unsigned 18-bit zero-field center
#define MMC5983_LSB_PER_G    16384.0f   // 0.0625 mG/LSB (6.25 nT/LSB!)

typedef struct {
    float bx_g, by_g, bz_g;          // Calibrated magnetic field (Gauss)
    float b_mag_ut;                  // Total field magnitude (microTesla)
    float heading_deg;               // XY Magnetic Heading (deg)
    float inclination_deg;           // Magnetic Dip / Inclination (deg)
    float temp_c;                    // Internal temperature Tout (degC)
} Mmc5983Telemetry_t;

// Recommended LEO Initialization (Auto SET/RESET, 100 Hz BW = 0.4 mG RMS noise):
//   CTRL0 (0x09) = 0x20  -> Auto_SR_en = 1 (automatic 500 ns SET/RESET via 10 uF CAP)
//   CTRL1 (0x0A) = 0x00  -> BW = 00 (8 ms integration, 100 Hz, lowest RMS noise)
//   CTRL2 (0x0B) = 0x8B  -> En_prd_set=1, CMM_en=1, CM_freq=011 (20 Hz continuous)

void mmc5983_compute_18bit(const uint8_t raw7[7], uint8_t tout_reg,
                           const float hard_iron_g[3], Mmc5983Telemetry_t *out) {
    uint32_t ux = ((uint32_t)raw7[0] << 10) | ((uint32_t)raw7[1] << 2) | ((raw7[6] >> 6) & 0x03U);
    uint32_t uy = ((uint32_t)raw7[2] << 10) | ((uint32_t)raw7[3] << 2) | ((raw7[6] >> 4) & 0x03U);
    uint32_t uz = ((uint32_t)raw7[4] << 10) | ((uint32_t)raw7[5] << 2) | ((raw7[6] >> 2) & 0x03U);

    out->bx_g = (((float)ux - MMC5983_NULL_18B) / MMC5983_LSB_PER_G) - hard_iron_g[0];
    out->by_g = (((float)uy - MMC5983_NULL_18B) / MMC5983_LSB_PER_G) - hard_iron_g[1];
    out->bz_g = (((float)uz - MMC5983_NULL_18B) / MMC5983_LSB_PER_G) - hard_iron_g[2];

    float b_g = sqrtf(out->bx_g*out->bx_g + out->by_g*out->by_g + out->bz_g*out->bz_g);
    float b_h = hypotf(out->bx_g, out->by_g);
    out->b_mag_ut        = b_g * 100.0f;
    out->heading_deg     = atan2f(out->bx_g, out->by_g) * (180.0f / 3.14159265f);
    out->inclination_deg = atan2f(-out->bz_g, b_h + 1e-6f) * (180.0f / 3.14159265f);
    out->temp_c          = -75.0f + (float)tout_reg * 0.8f;
}
""",
    """// =========================================================================
// 5. Texas Instruments 3x DRV425-Q1 — Integrated Closed-Loop Fluxgate Triad
//    Package: 3x WQFN-20 (X/Y main PCB + Z vertical board, pitch >= 20.7 mm)
//    Transfer Function (SBOS988A Eq. 1):
//      V_OUT - V_REFIN = B [mT] * 12.2 mA/mT * R_SHUNT [Ohm] * 4 [V/V]
//    R_SHUNT = 22 Ohm (±20 G, 107.36 mV/G) or 250 Ohm (±2 G LEO, 1.22 V/G)
// =========================================================================
#include <stdint.h>
#include <math.h>

#define DRV425_G_COMP_MA_MT   12.2f      // Internal compensation coil gain (mA/mT)
#define DRV425_G_AMP          4.0f       // Internal diff instrumentation amp gain
#define DRV425_ADC_VREF_V     2.5f       // U4 precision VREF (also DRV425 REFIN)
#define DRV425_ADC_FULLSCALE  8388608.0f // 2^23 signed 24-bit ADC counts (U3)

typedef struct {
    float bx_g, by_g, bz_g;              // Calibrated magnetic field (Gauss)
    float b_mag_ut;                      // Total field magnitude (microTesla)
    float heading_deg;                   // XY Magnetic Heading (deg)
    float inclination_deg;               // Magnetic Dip / Inclination (deg)
    float i_comp_ma[3];                  // Per-axis compensation current (mA)
    uint8_t fault_flags;                 // Bit0: OR# active, Bit1: ERROR# active
} Drv425Telemetry_t;

// Hardware Pin Config (per DRV425-Q1):
//   RSEL[1:0] = 00 -> Internal VREFOUT = VDD/2 = 2.500 V (matched to U4)
//   BSEL = 1 (22 Ohm, 47 kHz BW) or BSEL = 0 (250 Ohm, high-gain LEO)
//   All 3 open-drain OR# & ERROR# outputs wire-OR'd to OBC fault monitor

void drv425_compute_triad(const int32_t adc24[3], float r_shunt_ohm,
                          uint8_t or_n_pin, uint8_t err_n_pin,
                          const float hard_iron_g[3], Drv425Telemetry_t *out) {
    // Volts per Gauss (1 G = 0.1 mT)
    float v_per_g = 0.1f * (DRV425_G_COMP_MA_MT * 1e-3f) * r_shunt_ohm * DRV425_G_AMP;
    float lsb_to_v = DRV425_ADC_VREF_V / DRV425_ADC_FULLSCALE;

    float b[3];
    for (int i = 0; i < 3; i++) {
        float v_diff = (float)adc24[i] * lsb_to_v; // V_OUT - V_REFIN
        b[i] = (v_diff / v_per_g) - hard_iron_g[i];
        out->i_comp_ma[i] = b[i] * 1.22f;          // 12.2 mA/mT = 1.22 mA/G
    }

    out->bx_g = b[0]; out->by_g = b[1]; out->bz_g = b[2];
    float b_g = sqrtf(b[0]*b[0] + b[1]*b[1] + b[2]*b[2]);
    float b_h = hypotf(b[0], b[1]);
    out->b_mag_ut        = b_g * 100.0f;
    out->heading_deg     = atan2f(b[0], b[1]) * (180.0f / 3.14159265f);
    out->inclination_deg = atan2f(-b[2], b_h + 1e-6f) * (180.0f / 3.14159265f);
    out->fault_flags     = ((or_n_pin == 0) ? 0x01U : 0U) | ((err_n_pin == 0) ? 0x02U : 0U);
}
""",
    """// =========================================================================
// 6. PNI RM3100 — 3-Axis Magneto-Inductive Spacecraft Magnetometer
//    Suite: MagI2C ASIC (QFN-28) + 2x Sen-XY + 1x Vertical Sen-Z Coils
//    Range: ±800 uT (±8.0 G) | 24-bit 2's Complement | REVID (0x36) = 0x22
//    Cycle Count: CC=200 (75 LSB/uT), CC=100 (38 LSB/uT), CC=50 (20 LSB/uT)
// =========================================================================
#include <stdint.h>
#include <math.h>

#define RM3100_I2C_ADDR_BASE 0x20    // 0x20..0x23 via SA1/SA0 when I2CEN=1
#define RM3100_REG_POLL      0x00    // Single measurement trigger (0x70 = XYZ)
#define RM3100_REG_CMM       0x01    // Continuous mode (0x79 = XYZ + DRDM + Start)
#define RM3100_REG_CCX       0x04    // 6-byte big-endian CCX/CCY/CCZ (0x00C8=200)
#define RM3100_REG_TMRC      0x0B    // Update rate (0x96 = 37 Hz, 0x95 = 75 Hz)
#define RM3100_REG_MX        0x24    // 9-byte burst MX/MY/MZ (SPI read = 0xA4)
#define RM3100_REG_BIST      0x33    // Built-In Self-Test (write 0x8F -> check bits)
#define RM3100_REG_STATUS    0x34    // Bit 7 = DRDY (1 when XYZ ready)
#define RM3100_REG_REVID     0x36    // Expected Revision ID = 0x22

typedef struct {
    float bx_g, by_g, bz_g;          // Calibrated magnetic field (Gauss)
    float b_mag_ut;                  // Total field magnitude (microTesla)
    float heading_deg;               // XY Magnetic Heading (deg)
    float inclination_deg;           // Magnetic Dip / Inclination (deg)
} Rm3100Telemetry_t;

// Sign-extend 24-bit big-endian two's complement measurement word
static inline int32_t rm3100_sign_ext24(uint8_t b2, uint8_t b1, uint8_t b0) {
    int32_t v = ((int32_t)b2 << 16) | ((int32_t)b1 << 8) | (int32_t)b0;
    return (v & 0x00800000) ? (v | (int32_t)0xFF000000) : v;
}

// Recommended LEO Initialization (SPI 1 MHz, CC=200 -> 75 LSB/uT = 13.3 nT):
//   1. Verify REVID (0x36 | 0x80) == 0x22; run BIST (0x33 = 0x8F)
//   2. Write CCX=CCY=CCZ = 0x00C8 (200) to 0x04..0x09
//   3. Write TMRC (0x0B) = 0x96 (37 Hz) & CMM (0x01) = 0x79 (Continuous XYZ)

void rm3100_compute_field(const uint8_t raw9[9], float lsb_per_ut,
                          const float hard_iron_g[3], Rm3100Telemetry_t *out) {
    int32_t rx = rm3100_sign_ext24(raw9[0], raw9[1], raw9[2]);
    int32_t ry = rm3100_sign_ext24(raw9[3], raw9[4], raw9[5]);
    int32_t rz = rm3100_sign_ext24(raw9[6], raw9[7], raw9[8]);

    float lsb_per_g = lsb_per_ut * 100.0f; // 1 Gauss = 100 uT
    out->bx_g = ((float)rx / lsb_per_g) - hard_iron_g[0];
    out->by_g = ((float)ry / lsb_per_g) - hard_iron_g[1];
    out->bz_g = ((float)rz / lsb_per_g) - hard_iron_g[2];

    float b_g = sqrtf(out->bx_g*out->bx_g + out->by_g*out->by_g + out->bz_g*out->bz_g);
    float b_h = hypotf(out->bx_g, out->by_g);
    out->b_mag_ut        = b_g * 100.0f;
    out->heading_deg     = atan2f(out->bx_g, out->by_g) * (180.0f / 3.14159265f);
    out->inclination_deg = atan2f(-out->bz_g, b_h + 1e-6f) * (180.0f / 3.14159265f);
}
""",
    """// =========================================================================
// 7. Sensitec 3x AFF755B — Ultra-Low-Noise Passive AMR Triad + Flip Coil
//    Package: 3x SOIC-8 (X/Y main PCB + Z on CNC PEEK 90-deg daughterboard)
//    Sensitivity: 15.0 mV/V/(kA/m) = 1.19366 mV/V/G -> 5.968 mV/G @ VCC=5.0V
//    Direct Differential Bridge -> 24-bit PGA ADC (PGA=64 ±5 G / PGA=128 ±2 G)
//    Series Flip Coils (Pins 1/8, 3x1.5 Ohm): ±150 mA / 1-2 us cuts TC_Voff 100x
// =========================================================================
#include <stdint.h>
#include <math.h>

#define AFF755B_VCC_V         5.0f       // Bridge supply voltage (1.2..9.0 V)
#define AFF755B_SENS_MV_V_G   1.193662f  // 15.0 mV/V/(kA/m) * 0.0795775 (kA/m)/G
#define AFF755B_TC_SENS       -0.0036f   // -0.36 %/K sensitivity tempco (Pt1000 comp)
#define AFF755B_ADC_VREF_V    2.5f       // U4 precision VREF (V)
#define AFF755B_ADC_FULLSCALE 8388608.0f // 2^23 signed 24-bit ADC counts (U3)

typedef struct {
    float bx_g, by_g, bz_g;              // Flip-cancelled & temp-comp field (Gauss)
    float b_mag_ut;                      // Total field magnitude (microTesla)
    float heading_deg;                   // XY Magnetic Heading (deg)
    float inclination_deg;               // Magnetic Dip / Inclination (deg)
    float bridge_offset_mv[3];           // Residual bridge zero-field offset (mV)
} Aff755bTelemetry_t;

// ±Flip Differential Measurement Sequence (eliminates bridge & ADC offset 100x):
//   1. Pulse Q1 H-Bridge +150 mA (1.5 us) through X->Y->Z series flip coils -> read adc_pos[3]
//   2. Pulse Q1 H-Bridge -150 mA (1.5 us) through X->Y->Z series flip coils -> read adc_neg[3]
//   3. V_field = (V_pos - V_neg) / 2;  V_offset = (V_pos + V_neg) / 2
//   4. Compensate TC_S = -0.36 %/K using on-board Pt1000 RTD temperature

void aff755b_compute_flip(const int32_t adc_pos[3], const int32_t adc_neg[3],
                          float pga_gain, float temp_pt1000_c,
                          Aff755bTelemetry_t *out) {
    float v_per_g = AFF755B_VCC_V * (AFF755B_SENS_MV_V_G * 1e-3f) * pga_gain;
    float lsb_to_v = AFF755B_ADC_VREF_V / AFF755B_ADC_FULLSCALE;
    float tc_corr = 1.0f / (1.0f + AFF755B_TC_SENS * (temp_pt1000_c - 25.0f));

    float b[3];
    for (int i = 0; i < 3; i++) {
        float vp = (float)adc_pos[i] * lsb_to_v;
        float vn = (float)adc_neg[i] * lsb_to_v;
        float v_sig = 0.5f * (vp - vn);
        b[i] = (v_sig / v_per_g) * tc_corr;
        out->bridge_offset_mv[i] = (0.5f * (vp + vn) / pga_gain) * 1000.0f;
    }

    out->bx_g = b[0]; out->by_g = b[1]; out->bz_g = b[2];
    float b_g = sqrtf(b[0]*b[0] + b[1]*b[1] + b[2]*b[2]);
    float b_h = hypotf(b[0], b[1]);
    out->b_mag_ut        = b_g * 100.0f;
    out->heading_deg     = atan2f(b[0], b[1]) * (180.0f / 3.14159265f);
    out->inclination_deg = atan2f(-b[2], b_h + 1e-6f) * (180.0f / 3.14159265f);
}
""",
    """// =========================================================================
// 8. MDT 3x TMR2905D — Ultra-High-Sensitivity Passive MgO TMR Triad
//    Package: 3x DFN8L (3.0x3.0x0.75 mm, X/Y main PCB + Z on PEEK bracket)
//    Sensitivity: 55 mV/V/G (~50x AMR!) | Linear ±5.0 G | B_SAT = ±10 G
//    Variants: SD (5 kOhm, 1.50 mA triad) or BD (45 kOhm, 0.17 mA triad)
//    Ratiometric Architecture: U4 2.500 V VREF excites bridges & 24-bit ADC
// =========================================================================
#include <stdint.h>
#include <math.h>

#define TMR2905_SENS_MV_V_G   55.0f      // Typical TMR sensitivity (45..65 mV/V/G)
#define TMR2905_TC_SENS       -0.0011f   // -1100 ppm/degC sensitivity tempco
#define TMR2905_ADC_PGA       2.0f       // Low PGA leaves headroom for ±30 mV/V offset
#define TMR2905_ADC_FULLSCALE 8388608.0f // 2^23 signed 24-bit counts (ratiometric!)

typedef struct {
    float bx_g, by_g, bz_g;              // Calibrated magnetic field (Gauss)
    float b_mag_ut;                      // Total field magnitude (microTesla)
    float heading_deg;                   // XY Magnetic Heading (deg)
    float inclination_deg;               // Magnetic Dip / Inclination (deg)
    uint8_t near_sat;                    // 1 if |B| exceeds ±5.0 G linear limit
} Tmr2905Telemetry_t;

// Ratiometric Readout (V_EXC == V_REF = 2.500 V cancels VREF drift completely!):
//   ADC_Code / 2^23 = (V_bridge / V_REF) * PGA = (B * SEN_V_V_G) * PGA
//   Zero Set/Reset coil needed -> zero EMI spikes & ultra-low 0.17 mA (BD) power

void tmr2905_compute_ratiometric(const int32_t adc24[3],
                                 const float zero_offset_g[3],
                                 float temp_pt1000_c,
                                 Tmr2905Telemetry_t *out) {
    float lsb_per_g = TMR2905_ADC_FULLSCALE * (TMR2905_SENS_MV_V_G * 1e-3f) * TMR2905_ADC_PGA;
    float tc_corr = 1.0f / (1.0f + TMR2905_TC_SENS * (temp_pt1000_c - 25.0f));

    float b[3];
    out->near_sat = 0;
    for (int i = 0; i < 3; i++) {
        b[i] = (((float)adc24[i] / lsb_per_g) - zero_offset_g[i]) * tc_corr;
        if (fabsf(b[i]) >= 5.0f) out->near_sat = 1;
    }

    out->bx_g = b[0]; out->by_g = b[1]; out->bz_g = b[2];
    float b_g = sqrtf(b[0]*b[0] + b[1]*b[1] + b[2]*b[2]);
    float b_h = hypotf(b[0], b[1]);
    out->b_mag_ut        = b_g * 100.0f;
    out->heading_deg     = atan2f(b[0], b[1]) * (180.0f / 3.14159265f);
    out->inclination_deg = atan2f(-b[2], b_h + 1e-6f) * (180.0f / 3.14159265f);
}
""",
]


# =============================================================================
# PURE-PYTHON ZERO-DEPENDENCY VECTOR UNICODE PDF 1.4 WRITER
# =============================================================================
def _find_system_ttf():
    """Search common Windows and Linux paths for a Unicode TrueType font for PDF embedding."""
    candidates = [
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\tahoma.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


class VectorUnicodePDF:
    """
    Pure-Python PDF 1.4 writer with embedded TrueType Cyrillic/Latin font (CIDFontType2
    + Identity-H CMap + ToUnicode table) and vector graphics primitives.
    Requires zero external PDF libraries.
    """

    def __init__(self, ttf_path, page_w=595.28, page_h=841.89):
        self.page_w = page_w
        self.page_h = page_h
        self.pages = []
        self._cur = []
        self.used_chars = set(
            " !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~°±×ΔΣθλψμπΩµ≤≥—–²³"
        )
        with open(ttf_path, "rb") as f:
            self.ttf_data = f.read()
        self._parse_ttf()

    def _parse_ttf(self):
        data = self.ttf_data
        num_tables = struct.unpack(">H", data[4:6])[0]
        tables = {}
        for i in range(num_tables):
            off = 12 + i * 16
            tag = data[off : off + 4].decode("latin1")
            t_off, t_len = struct.unpack(">II", data[off + 8 : off + 16])
            tables[tag] = (t_off, t_len)

        h_off = tables["head"][0]
        self.units_per_em = struct.unpack(">H", data[h_off + 18 : h_off + 20])[0]
        self.bbox = struct.unpack(">hhhh", data[h_off + 36 : h_off + 44])

        hh_off = tables["hhea"][0]
        self.ascent, self.descent = struct.unpack(">hh", data[hh_off + 4 : hh_off + 8])
        self.num_hmetrics = struct.unpack(">H", data[hh_off + 34 : hh_off + 36])[0]

        m_off = tables["maxp"][0]
        self.num_glyphs = struct.unpack(">H", data[m_off + 4 : m_off + 6])[0]

        hm_off = tables["hmtx"][0]
        self.adv_widths = []
        last_aw = 500
        for i in range(self.num_glyphs):
            if i < self.num_hmetrics:
                last_aw = struct.unpack(">H", data[hm_off + i * 4 : hm_off + i * 4 + 2])[0]
            self.adv_widths.append(last_aw)

        c_off = tables["cmap"][0]
        num_sub = struct.unpack(">H", data[c_off + 2 : c_off + 4])[0]
        sub_off = None
        for i in range(num_sub):
            plat, enc, s_off = struct.unpack(">HHI", data[c_off + 4 + i * 8 : c_off + 12 + i * 8])
            if (plat == 3 and enc == 1) or plat == 0:
                sub_off = c_off + s_off
                if plat == 3 and enc == 1:
                    break
        self.char_to_gid = {}
        fmt = struct.unpack(">H", data[sub_off : sub_off + 2])[0]
        if fmt == 4:
            seg_count = struct.unpack(">H", data[sub_off + 6 : sub_off + 8])[0] // 2
            end_codes = struct.unpack(f">{seg_count}H", data[sub_off + 14 : sub_off + 14 + seg_count * 2])
            start_off = sub_off + 16 + seg_count * 2
            start_codes = struct.unpack(f">{seg_count}H", data[start_off : start_off + seg_count * 2])
            delta_off = start_off + seg_count * 2
            id_deltas = struct.unpack(f">{seg_count}h", data[delta_off : delta_off + seg_count * 2])
            range_off_base = delta_off + seg_count * 2
            id_range_offsets = struct.unpack(
                f">{seg_count}H", data[range_off_base : range_off_base + seg_count * 2]
            )
            for seg in range(seg_count):
                sc, ec, delta, ro = start_codes[seg], end_codes[seg], id_deltas[seg], id_range_offsets[seg]
                if sc == 0xFFFF:
                    continue
                for cp in range(sc, ec + 1):
                    if ro == 0:
                        gid = (cp + delta) & 0xFFFF
                    else:
                        idx_off = range_off_base + seg * 2 + ro + (cp - sc) * 2
                        gid = struct.unpack(">H", data[idx_off : idx_off + 2])[0]
                        if gid != 0:
                            gid = (gid + delta) & 0xFFFF
                    if gid != 0:
                        self.char_to_gid[cp] = gid

    def new_page(self):
        if self._cur:
            self.pages.append("\n".join(self._cur))
        self._cur = []
        self.fill_rgb(0.0, 0.0, 0.0)
        self.rect(0.0, 0.0, self.page_w, self.page_h, fill=True, stroke=False)

    def save_state(self):
        self._cur.append("q")

    def restore_state(self):
        self._cur.append("Q")

    def clip_rect(self, x, y_top, w, h):
        y_bot = self._py(y_top + h)
        self._cur.append(f"{x:.2f} {y_bot:.2f} {w:.2f} {h:.2f} re W n")

    def measure_text(self, txt, size=9.5):
        total = 0.0
        scale = size / float(self.units_per_em)
        for ch in txt:
            gid = self.char_to_gid.get(ord(ch), 0)
            aw = self.adv_widths[gid] if gid < len(self.adv_widths) else 500
            total += aw * scale
        return total

    def wrap_text(self, txt, max_w, size=9.0):
        words = txt.split(" ")
        lines = []
        cur = ""
        for w in words:
            cand = (cur + " " + w) if cur else w
            if cur and self.measure_text(cand, size) > max_w:
                lines.append(cur)
                cur = w
            else:
                cur = cand
        if cur:
            lines.append(cur)
        return lines if lines else [""]

    def _py(self, y_top):
        return self.page_h - y_top

    def fill_rgb(self, r, g, b):
        self._cur.append(f"{r:.3f} {g:.3f} {b:.3f} rg")

    def stroke_rgb(self, r, g, b):
        self._cur.append(f"{r:.3f} {g:.3f} {b:.3f} RG")

    def line_w(self, w):
        self._cur.append(f"{w:.2f} w")

    def rect(self, x, y_top, w, h, fill=False, stroke=True):
        y_bot = self._py(y_top + h)
        op = "B" if (fill and stroke) else ("f" if fill else "S")
        self._cur.append(f"{x:.2f} {y_bot:.2f} {w:.2f} {h:.2f} re {op}")

    def line(self, x1, y1_top, x2, y2_top):
        self._cur.append(f"{x1:.2f} {self._py(y1_top):.2f} m {x2:.2f} {self._py(y2_top):.2f} l S")

    def polygon(self, pts, fill=False, stroke=True):
        if len(pts) < 2:
            return
        cmds = [f"{pts[0][0]:.2f} {self._py(pts[0][1]):.2f} m"]
        for x, y in pts[1:]:
            cmds.append(f"{x:.2f} {self._py(y):.2f} l")
        cmds.append("h")
        cmds.append("B" if (fill and stroke) else ("f" if fill else "S"))
        self._cur.append(" ".join(cmds))

    def circle(self, cx, cy_top, r, fill=False, stroke=True):
        k = 0.55228475 * r
        cy = self._py(cy_top)
        cmds = [
            f"{cx + r:.2f} {cy:.2f} m",
            f"{cx + r:.2f} {cy + k:.2f} {cx + k:.2f} {cy + r:.2f} {cx:.2f} {cy + r:.2f} c",
            f"{cx - k:.2f} {cy + r:.2f} {cx - r:.2f} {cy + k:.2f} {cx - r:.2f} {cy:.2f} c",
            f"{cx - r:.2f} {cy - k:.2f} {cx - k:.2f} {cy - r:.2f} {cx:.2f} {cy - r:.2f} c",
            f"{cx + k:.2f} {cy - r:.2f} {cx + r:.2f} {cy - k:.2f} {cx + r:.2f} {cy:.2f} c",
            "B" if (fill and stroke) else ("f" if fill else "S"),
        ]
        self._cur.append(" ".join(cmds))

    def text(self, x, y_top, txt, size=9.5):
        for ch in txt:
            self.used_chars.add(ch)
        hex_gids = [f"{self.char_to_gid.get(ord(ch), 0):04X}" for ch in txt]
        self._cur.append(f"BT /F1 {size:.1f} Tf {x:.2f} {self._py(y_top):.2f} Td <{''.join(hex_gids)}> Tj ET")

    def save(self, out_path):
        if self._cur:
            self.pages.append("\n".join(self._cur))
            self._cur = []

        gid_to_cp = {}
        for ch in self.used_chars:
            cp = ord(ch)
            gid = self.char_to_gid.get(cp, 0)
            if gid not in gid_to_cp:
                gid_to_cp[gid] = cp

        scale = 1000.0 / self.units_per_em
        w_entries = [f"{gid} [{int(round(self.adv_widths[gid] * scale))}]" for gid in sorted(gid_to_cp.keys())]
        w_str = "[" + " ".join(w_entries) + "]"

        bf_lines = [f"<{gid:04X}> <{cp:04X}>" for gid, cp in sorted(gid_to_cp.items())]
        cmap_lines = [
            "/CIDInit /ProcSet findresource begin",
            "12 dict begin begincmap",
            "/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def",
            "/CMapName /Adobe-Identity-UCS def /CMapType 2 def",
            "1 begincodespacerange <0000> <FFFF> endcodespacerange",
        ]
        for i in range(0, len(bf_lines), 100):
            chunk = bf_lines[i : i + 100]
            cmap_lines.append(f"{len(chunk)} beginbfchar")
            cmap_lines.extend(chunk)
            cmap_lines.append("endbfchar")
        cmap_lines.append("endcmap CMapName currentdict /CMap defineresource pop end end")
        cmap_bytes = "\n".join(cmap_lines).encode("ascii")

        ttf_comp = zlib.compress(self.ttf_data)
        bbox_scaled = [int(round(v * scale)) for v in self.bbox]
        asc_scaled = int(round(self.ascent * scale))
        desc_scaled = int(round(self.descent * scale))

        objs = {
            3: b"<< /Type /Font /Subtype /Type0 /BaseFont /EmbeddedTTF /Encoding /Identity-H /DescendantFonts [4 0 R] /ToUnicode 7 0 R >>",
            4: (
                f"<< /Type /Font /Subtype /CIDFontType2 /BaseFont /EmbeddedTTF /CIDToGIDMap /Identity "
                f"/CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> "
                f"/FontDescriptor 5 0 R /DW 500 /W {w_str} >>"
            ).encode("ascii"),
            5: (
                f"<< /Type /FontDescriptor /FontName /EmbeddedTTF /Flags 32 "
                f"/FontBBox [{bbox_scaled[0]} {bbox_scaled[1]} {bbox_scaled[2]} {bbox_scaled[3]}] "
                f"/ItalicAngle 0 /Ascent {asc_scaled} /Descent {desc_scaled} /CapHeight {asc_scaled} /StemV 80 "
                f"/FontFile2 6 0 R >>"
            ).encode("ascii"),
            6: f"<< /Length {len(ttf_comp)} /Length1 {len(self.ttf_data)} /Filter /FlateDecode >>\nstream\n".encode("ascii")
            + ttf_comp
            + b"\nendstream",
            7: f"<< /Length {len(cmap_bytes)} >>\nstream\n".encode("ascii") + cmap_bytes + b"\nendstream",
        }

        page_ids = []
        next_id = 8
        for p_str in self.pages:
            p_bytes = zlib.compress(p_str.encode("ascii"))
            c_id = next_id
            p_id = next_id + 1
            next_id += 2
            objs[c_id] = (
                f"<< /Length {len(p_bytes)} /Filter /FlateDecode >>\nstream\n".encode("ascii") + p_bytes + b"\nendstream"
            )
            objs[p_id] = (
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {self.page_w:.2f} {self.page_h:.2f}] "
                f"/Resources << /Font << /F1 3 0 R >> >> /Contents {c_id} 0 R >>"
            ).encode("ascii")
            page_ids.append(p_id)

        kids = " ".join(f"{pid} 0 R" for pid in page_ids)
        objs[2] = f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>".encode("ascii")
        objs[1] = b"<< /Type /Catalog /Pages 2 0 R >>"

        out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        xref = {0: 0}
        for oid in sorted(objs.keys()):
            xref[oid] = len(out)
            out.extend(f"{oid} 0 obj\n".encode("ascii"))
            out.extend(objs[oid])
            out.extend(b"\nendobj\n")
        xref_pos = len(out)
        max_oid = max(objs.keys())
        out.extend(f"xref\n0 {max_oid + 1}\n".encode("ascii"))
        out.extend(b"0000000000 65535 f \n")
        for oid in range(1, max_oid + 1):
            out.extend(f"{xref[oid]:010d} 00000 n \n".encode("ascii"))
        out.extend(f"trailer\n<< /Size {max_oid + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii"))

        with open(out_path, "wb") as f:
            f.write(out)


# =============================================================================
# 3D MAGNETOMETER CAD + EARTH DIPOLE & MAGNETIC FIELD GEOMETRY BUILDER
# =============================================================================
def _add_box_faces(prims, cx, cy, z0, lx, ly, hz, top_col, side_col, edge_col,
                   layer=3, cull_mode="solid", sub_order=0, lw=1.0, skip_top=False):
    hx, hy = lx * 0.5, ly * 0.5
    z1 = z0 + hz
    gc = (cx, cy, z0 + hz * 0.5)
    faces = [
        ([(cx - hx, cy - hy, z0), (cx + hx, cy - hy, z0), (cx + hx, cy - hy, z1), (cx - hx, cy - hy, z1)], (0.0, -1.0, 0.0), side_col),
        ([(cx + hx, cy + hy, z0), (cx - hx, cy + hy, z0), (cx - hx, cy + hy, z1), (cx + hx, cy + hy, z1)], (0.0, 1.0, 0.0), side_col),
        ([(cx - hx, cy + hy, z0), (cx - hx, cy - hy, z0), (cx - hx, cy - hy, z1), (cx - hx, cy + hy, z1)], (-1.0, 0.0, 0.0), side_col),
        ([(cx + hx, cy - hy, z0), (cx + hx, cy + hy, z0), (cx + hx, cy + hy, z1), (cx + hx, cy - hy, z1)], (1.0, 0.0, 0.0), side_col),
        ([(cx - hx, cy - hy, z0), (cx - hx, cy + hy, z0), (cx + hx, cy + hy, z0), (cx + hx, cy - hy, z0)], (0.0, 0.0, -1.0), side_col),
    ]
    if not skip_top:
        faces.append(([(cx - hx, cy - hy, z1), (cx + hx, cy - hy, z1), (cx + hx, cy + hy, z1), (cx - hx, cy + hy, z1)], (0.0, 0.0, 1.0), top_col))
    for pts, nrm, col in faces:
        prims.append(("poly", pts, col, edge_col, {
            "layer": layer, "cull_mode": cull_mode, "normal": nrm,
            "group_center": gc, "sub_order": sub_order, "line_width": lw
        }))


def build_3d_scene_primitives(sensor_idx, lat_deg, yaw_deg, tilt_deg, b_mag_gauss, show_lid=True, theme=None):
    """
    Build exact 3D vector primitives for all 8 spacecraft magnetometer architectures:
    MAG-IIS2MDC-3D (0), MAG-LIS3MDL-3D (1), MAG-HMC1053-3D (2), MAG-MMC5983MA-3D (3),
    MAG-DRV425-3D (4), MAG-RM3100-3D (5), MAG-AFF755B-3D (6), and MAG-TMR2905-3D (7),
    plus an interactive 3D Earth dipole globe & live magnetic flux vector B.
    """
    prims = []
    active_theme = theme if theme in ("dark", "light") else CURRENT_THEME
    pal = THEME_PALETTES[active_theme]
    c_white = pal["FG_WHITE"]
    c_lime = pal["FG_LIME"]
    c_lime_dk = pal["FG_LIME_DARK"]
    c_cyan = pal["FG_CYAN"]
    c_cyan_dk = pal["FG_CYAN_DARK"]

    if active_theme == "light":
        m = {
            "al_top": "#CBD5E1", "al_side": "#94A3B8", "sh_top": "#E2E8F0", "sh_side": "#CBD5E1",
            "lid_side": "#CBD5E1", "scr_top": "#64748B", "pcb_top": "#BBF7D0", "pcb_side": "#86EFAC",
            "mdm_ftop": "#CBD5E1", "mdm_fside": "#94A3B8", "mdm_stop": "#E2E8F0", "mdm_sside": "#CBD5E1",
            "cer_top": "#E2E8F0", "cer_side": "#94A3B8", "ic_top": "#166534", "ic_side": "#14532D",
            "peek_top": "#E7D5B4", "peek_side": "#C9B18A", "peek_edge": "#92400E",
            "coil_top": "#D97706", "coil_side": "#B45309",
            "chip_top": "#334155", "chip_side": "#1E293B", "adc_top": "#1E3A5F", "adc_side": "#0F172A",
            "res_top": "#64748B", "res_side": "#334155", "q1_top": "#15803D", "q1_side": "#14532D",
            "pt_top": "#F8FAFC", "pt_side": "#94A3B8",
        }
    else:
        m = {
            "al_top": "#121E24", "al_side": "#0A1216", "sh_top": "#101A20", "sh_side": "#0B1318",
            "lid_side": "#0E1A22", "scr_top": "#B6CAD6", "pcb_top": "#0D2618", "pcb_side": "#07180E",
            "mdm_ftop": "#162834", "mdm_fside": "#0E1C26", "mdm_stop": "#0C1820", "mdm_sside": "#091218",
            "cer_top": "#1A242B", "cer_side": "#0E151A", "ic_top": "#062A12", "ic_side": "#0A1E14",
            "peek_top": "#362B16", "peek_side": "#21190B", "peek_edge": "#D4B886",
            "coil_top": "#4A2B10", "coil_side": "#2B1606",
            "chip_top": "#10202A", "chip_side": "#081218", "adc_top": "#102430", "adc_side": "#08141C",
            "res_top": "#1E2D36", "res_side": "#0D151A", "q1_top": "#173300", "q1_side": "#0A1C00",
            "pt_top": "#FFFFFF", "pt_side": "#1E2D36",
        }

    is_hmc = (sensor_idx == 2)
    is_drv = (sensor_idx == 4)
    is_rm = (sensor_idx == 5)
    is_aff = (sensor_idx == 6)
    is_tmr = (sensor_idx == 7)
    is_tall = is_drv or is_aff or is_tmr

    # Housing & PCB dimensions from FreeCAD CAD scripts:
    # IIS2MDC / LIS3MDL / MMC5983MA: 60 x 38 x 18.5 mm (body 46x38x12.5), 36 x 28 mm PCB
    # HMC1053: 72 x 54 x 18.5 mm (body 58x54x12.5), 48 x 44 mm PCB
    # 3xDRV425 / 3xAFF755B / 3xTMR2905D: 72 x 54 x 25.5 mm (body 58x54x19.5 for vertical Z-board), 48 x 44 mm PCB
    # RM3100:   68 x 50 x 24.5 mm (body 54x50x18.5 for vertical Sen-Z tower), 44 x 40 mm PCB
    if is_hmc or is_tall:
        flange_w, flange_l = 72.0, 54.0
        body_w, body_l = 58.0, 54.0
        pcb_w, pcb_l = 48.0, 44.0
        ear_x, ear_y = 32.5, 20.0
    elif is_rm:
        flange_w, flange_l = 68.0, 50.0
        body_w, body_l = 54.0, 50.0
        pcb_w, pcb_l = 44.0, 40.0
        ear_x, ear_y = 30.5, 18.0
    else:
        flange_w, flange_l = 60.0, 38.0
        body_w, body_l = 46.0, 38.0
        pcb_w, pcb_l = 36.0, 28.0
        ear_x, ear_y = 26.5, 13.5

    body_h = 19.5 if is_tall else (18.5 if is_rm else 12.5)
    lid_z = 3.5 + body_h
    mdm_y_base = -(body_l * 0.5 + 0.2)
    mdm_y_shroud = mdm_y_base - 3.6
    mdm_pin_y0 = mdm_y_base - 5.8
    mdm_pin_y1 = mdm_y_base - 3.8

    # 1. Mounting Flange (AMg6 non-magnetic aluminum, Z = 0..3.5 mm)
    _add_box_faces(
        prims, 0.0, 0.0, 0.0, flange_w, flange_l, 3.5,
        top_col=m["al_top"], side_col=m["al_side"], edge_col=c_cyan,
        layer=0, cull_mode="solid", sub_order=0, lw=1.0
    )
    # 4x M2.5 Ti mounting bolts & 2x D2.0 H7 alignment dowels on flange ears
    for mx in (-ear_x, ear_x):
        for my in (-ear_y, ear_y):
            _add_box_faces(prims, mx, my, 3.5, 2.7, 2.7, 0.8, m["scr_top"], c_cyan, c_white, layer=0, sub_order=2, lw=0.8)
        _add_box_faces(prims, mx, 0.0, 3.5, 2.0, 2.0, 1.2, c_lime, c_lime_dk, c_lime, layer=0, sub_order=3, lw=0.8)

    # 2. Monolithic Aluminum Housing Body (Z = 3.5..lid_z, hollow cutaway)
    _add_box_faces(
        prims, 0.0, 0.0, 3.5, body_w, body_l, body_h,
        top_col=m["sh_top"], side_col=m["sh_side"], edge_col=c_cyan,
        layer=2, cull_mode="shell", sub_order=0, lw=1.0, skip_top=True
    )

    # 3. Internal Polyimide PCB at Z = 5.0..6.5 mm
    _add_box_faces(
        prims, 0.0, 0.0, 5.0, pcb_w, pcb_l, 1.5,
        top_col=m["pcb_top"], side_col=m["pcb_side"], edge_col=c_lime,
        layer=3, cull_mode="solid", sub_order=0, lw=1.1
    )
    # PCB M2 Ti mounting screws
    if is_hmc:
        pcb_screws = [(-20.5, -18.5), (20.5, -18.5), (-20.5, 18.5), (20.5, 18.5), (-20.5, 0.0), (20.5, 0.0)]
    elif is_tall:
        pcb_screws = [(-20.5, -18.5), (20.5, -18.5), (-20.5, 18.5), (20.5, 18.5), (-6.0, -2.5), (6.0, -2.5)]
    elif is_rm:
        pcb_screws = [(-18.5, -16.5), (18.5, -16.5), (-18.5, 16.5), (18.5, 16.5), (-14.0, 8.8), (-14.0, -1.8)]
    else:
        pcb_screws = [(-14.5, -10.5), (14.5, -10.5), (-14.5, 10.5), (14.5, 10.5)]
    for sx, sy in pcb_screws:
        _add_box_faces(prims, sx, sy, 6.5, 2.0, 2.0, 0.6, c_white, c_cyan, c_white, layer=4, sub_order=1, lw=0.7)

    # 4. Non-magnetic MDM-9P Connector on -Y wall (19.94 x 10.0 x 7.82 mm)
    _add_box_faces(
        prims, 0.0, mdm_y_base, 6.5, 19.9, 3.6, 7.8,
        top_col=m["mdm_ftop"], side_col=m["mdm_fside"], edge_col=c_cyan,
        layer=4, cull_mode="solid", sub_order=2, lw=1.0
    )
    _add_box_faces(
        prims, 0.0, mdm_y_shroud, 8.0, 10.1, 4.6, 4.9,
        top_col=m["mdm_stop"], side_col=m["mdm_sside"], edge_col=c_white,
        layer=4, cull_mode="solid", sub_order=3, lw=1.0
    )
    for pi in range(5):
        px = -3.2 + pi * 1.6
        prims.append(("line", (px, mdm_pin_y0, 11.2), (px, mdm_pin_y1, 11.2), c_lime, 1.6, {"layer": 4, "sub_order": 5}))
    for pi in range(4):
        px = -2.4 + pi * 1.6
        prims.append(("line", (px, mdm_pin_y0, 9.6), (px, mdm_pin_y1, 9.6), c_cyan, 1.6, {"layer": 4, "sub_order": 5}))

    # 5. Magnetometer IC Package & Sensor-Specific Components (exact FreeCAD coordinates)
    ic_z0 = 6.50
    ic_x = 0.0
    ic_y = 13.50 if is_hmc else (6.00 if (is_tall or is_rm) else 6.50)

    def _add_peek_z_board():
        _add_box_faces(prims, 0.0, -1.85, ic_z0, 16.4, 6.2, 2.6, m["peek_top"], m["peek_side"], m["peek_edge"], layer=5, sub_order=3, lw=1.0)
        _add_box_faces(prims, 0.0, 0.05, ic_z0, 16.0, 2.4, 13.8, m["peek_top"], m["peek_side"], m["peek_edge"], layer=5, sub_order=4, lw=1.0)
        _add_box_faces(prims, 0.0, 2.0, ic_z0, 16.0, 1.5, 14.0, m["pcb_top"], m["pcb_side"], c_lime, layer=5, sub_order=5, lw=1.2)
        _add_box_faces(prims, 0.0, 2.0, ic_z0, 15.2, 2.5, 2.2, m["cer_top"], m["cer_side"], c_white, layer=5, sub_order=6, lw=0.8)

    if is_hmc:
        # HMC1053: Ceramic LCC-16 (7.11 x 7.11 x 3.20 mm) at (0, +13.5) with 12x12 mm keepout
        kz = ic_z0 + 0.06
        kpts = [(ic_x - 6.0, ic_y - 6.0, kz), (ic_x + 6.0, ic_y - 6.0, kz),
                (ic_x + 6.0, ic_y + 6.0, kz), (ic_x - 6.0, ic_y + 6.0, kz)]
        for i in range(4):
            prims.append(("line", kpts[i], kpts[(i + 1) % 4], c_cyan, 1.1, {"layer": 4, "sub_order": 4}))
        _add_box_faces(
            prims, ic_x, ic_y, ic_z0, 7.11, 7.11, 3.20,
            top_col=m["cer_top"], side_col=m["cer_side"], edge_col=c_lime,
            layer=5, cull_mode="solid", sub_order=6, lw=1.5
        )
        _add_box_faces(
            prims, ic_x - 2.4, ic_y + 2.4, ic_z0 + 3.20, 1.1, 1.1, 0.25,
            c_lime, c_lime, c_white, layer=5, sub_order=7, lw=0.8
        )
        for ax_ina in (-11.0, 0.0, 11.0):
            _add_box_faces(prims, ax_ina, 1.5, 6.5, 3.0, 3.0, 1.1, m["chip_top"], m["chip_side"], c_cyan, layer=5, sub_order=4, lw=0.9)
            _add_box_faces(prims, ax_ina + 3.0, 1.5, 6.5, 1.0, 1.8, 0.6, m["res_top"], m["res_side"], c_white, layer=5, sub_order=4, lw=0.7)
        _add_box_faces(prims, -14.0, -7.5, 6.5, 5.0, 4.0, 1.5, m["q1_top"], m["q1_side"], c_lime, layer=5, sub_order=4, lw=1.0)
        _add_box_faces(prims, -14.0, -12.5, 6.5, 3.2, 2.5, 1.8, c_cyan, c_cyan_dk, c_white, layer=5, sub_order=5, lw=1.0)
        _add_box_faces(prims, 0.0, -9.5, 6.5, 5.0, 5.0, 1.2, m["adc_top"], m["adc_side"], c_lime, layer=5, sub_order=4, lw=1.0)
        _add_box_faces(prims, 9.5, -7.5, 6.5, 3.0, 1.7, 1.0, m["chip_top"], m["chip_side"], c_cyan, layer=5, sub_order=4, lw=0.9)
        _add_box_faces(prims, 14.5, -13.5, 6.5, 4.0, 3.0, 1.0, m["chip_top"], m["chip_side"], c_cyan, layer=5, sub_order=4, lw=1.0)
        _add_box_faces(prims, -12.5, 13.5, 6.5, 2.2, 1.3, 0.8, m["pt_top"], m["pt_side"], c_lime, layer=5, sub_order=4, lw=0.9)
    elif is_drv:
        # 3x DRV425-Q1 Fluxgate Triad (exact MAG-DRV425-3D FreeCAD geometry)
        kz = ic_z0 + 0.06
        for kx, ky in ((-15.5, 14.5), (15.5, 14.5)):
            kpts = [(kx - 4.0, ky - 4.0, kz), (kx + 4.0, ky - 4.0, kz),
                    (kx + 4.0, ky + 4.0, kz), (kx - 4.0, ky + 4.0, kz)]
            for i in range(4):
                prims.append(("line", kpts[i], kpts[(i + 1) % 4], c_cyan, 1.0, {"layer": 4, "sub_order": 4}))
        _add_box_faces(prims, -15.5, 14.5, ic_z0, 4.2, 4.2, 1.2, m["ic_top"], m["ic_side"], c_lime, layer=5, sub_order=6, lw=1.4)
        _add_box_faces(prims, -15.5, 9.2, ic_z0, 2.2, 1.3, 0.7, c_cyan, c_cyan_dk, c_white, layer=5, sub_order=4, lw=0.8)
        _add_box_faces(prims, 15.5, 14.5, ic_z0, 4.2, 4.2, 1.2, m["ic_top"], m["ic_side"], c_cyan, layer=5, sub_order=6, lw=1.4)
        _add_box_faces(prims, 15.5, 9.2, ic_z0, 2.2, 1.3, 0.7, c_cyan, c_cyan_dk, c_white, layer=5, sub_order=4, lw=0.8)
        _add_peek_z_board()
        _add_box_faces(prims, 0.0, 3.25, 11.9, 4.2, 1.1, 4.2, m["ic_top"], m["ic_side"], c_lime, layer=5, sub_order=7, lw=1.4)
        _add_box_faces(prims, 5.2, 3.1, 13.0, 1.3, 0.7, 2.2, c_cyan, c_cyan_dk, c_white, layer=5, sub_order=7, lw=0.8)
        _add_box_faces(prims, 0.0, 14.5, ic_z0, 2.2, 1.3, 0.8, m["pt_top"], m["pt_side"], c_lime, layer=5, sub_order=4, lw=0.9)
        _add_box_faces(prims, 0.0, -9.5, ic_z0, 5.0, 5.0, 1.2, m["adc_top"], m["adc_side"], c_lime, layer=5, sub_order=4, lw=1.0)
        _add_box_faces(prims, -13.5, -9.5, ic_z0, 3.0, 1.7, 1.0, m["chip_top"], m["chip_side"], c_cyan, layer=5, sub_order=4, lw=0.9)
        _add_box_faces(prims, 14.0, -11.5, ic_z0, 4.0, 3.0, 1.0, m["chip_top"], m["chip_side"], c_cyan, layer=5, sub_order=4, lw=1.0)
    elif is_rm:
        # PNI RM3100 Magneto-Inductive Suite (exact MAG-RM3100-3D FreeCAD geometry)
        _add_box_faces(prims, 0.0, -3.5, ic_z0, 4.2, 4.2, 1.2, m["ic_top"], m["ic_side"], c_lime, layer=5, sub_order=6, lw=1.4)
        _add_box_faces(prims, -2.0, 14.0, ic_z0, 12.5, 3.0, 3.0, m["coil_top"], m["coil_side"], c_lime, layer=5, sub_order=5, lw=1.2)
        _add_box_faces(prims, -2.0, 14.0, ic_z0 + 0.1, 4.2, 5.4, 3.9, m["peek_top"], m["peek_side"], m["peek_edge"], layer=5, sub_order=6, lw=0.9)
        _add_box_faces(prims, 14.0, 6.0, ic_z0, 3.0, 12.5, 3.0, m["coil_top"], m["coil_side"], c_cyan, layer=5, sub_order=5, lw=1.2)
        _add_box_faces(prims, 14.0, 6.0, ic_z0 + 0.1, 5.4, 4.2, 3.9, m["peek_top"], m["peek_side"], m["peek_edge"], layer=5, sub_order=6, lw=0.9)
        _add_box_faces(prims, -14.0, 3.5, ic_z0, 8.2, 12.0, 2.2, m["peek_top"], m["peek_side"], m["peek_edge"], layer=5, sub_order=3, lw=0.9)
        _add_box_faces(prims, -14.0, 3.5, ic_z0 + 0.2, 7.6, 7.6, 11.4, m["peek_top"], m["peek_side"], m["peek_edge"], layer=5, sub_order=4, lw=1.0)
        _add_box_faces(prims, -14.0, 3.5, ic_z0 + 0.4, 5.5, 5.5, 12.6, m["coil_top"], m["coil_side"], c_lime, layer=5, sub_order=7, lw=1.3)
        _add_box_faces(prims, -7.0, 3.5, ic_z0, 2.2, 1.3, 0.8, m["pt_top"], m["pt_side"], c_lime, layer=5, sub_order=4, lw=0.9)
        _add_box_faces(prims, 12.0, -10.5, ic_z0, 4.0, 3.0, 1.0, m["chip_top"], m["chip_side"], c_cyan, layer=5, sub_order=4, lw=1.0)
        for rx in (-6.5, -4.5, -2.5, 4.5, 6.5):
            _add_box_faces(prims, rx, -9.8, ic_z0, 1.0, 1.6, 0.6, m["res_top"], m["res_side"], c_white, layer=5, sub_order=4, lw=0.7)
    elif is_aff:
        # 3x Sensitec AFF755B AMR Triad (exact MAG-AFF755B-3D FreeCAD geometry)
        # U1_X (-15.5, +14.5) & U1_Y (+15.5, +14.5) SOIC-8 4.9x3.9x1.5 mm + vertical Z-board + Q1 H-bridge Flip
        kz = ic_z0 + 0.06
        for kx, ky in ((-15.5, 14.5), (15.5, 14.5)):
            kpts = [(kx - 3.8, ky - 3.8, kz), (kx + 3.8, ky - 3.8, kz),
                    (kx + 3.8, ky + 3.8, kz), (kx - 3.8, ky + 3.8, kz)]
            for i in range(4):
                prims.append(("line", kpts[i], kpts[(i + 1) % 4], c_cyan, 1.0, {"layer": 4, "sub_order": 4}))
        _add_box_faces(prims, -15.5, 14.5, ic_z0, 4.9, 3.9, 1.5, m["ic_top"], m["ic_side"], c_lime, layer=5, sub_order=6, lw=1.4)
        _add_box_faces(prims, -17.2, 15.6, ic_z0 + 1.5, 0.7, 0.7, 0.16, c_lime, c_lime, c_white, layer=5, sub_order=7, lw=0.8)
        _add_box_faces(prims, 15.5, 14.5, ic_z0, 3.9, 4.9, 1.5, m["ic_top"], m["ic_side"], c_lime, layer=5, sub_order=6, lw=1.4)
        _add_box_faces(prims, 16.6, 16.2, ic_z0 + 1.5, 0.7, 0.7, 0.16, c_cyan, c_cyan, c_white, layer=5, sub_order=7, lw=0.8)
        _add_peek_z_board()
        _add_box_faces(prims, 0.0, 3.5, 11.5, 3.9, 1.5, 4.9, m["ic_top"], m["ic_side"], c_lime, layer=5, sub_order=8, lw=1.5)
        _add_box_faces(prims, 0.0, 3.2, 8.8, 1.8, 0.8, 1.1, c_cyan, c_cyan_dk, c_white, layer=5, sub_order=7, lw=0.8)
        # Q1 H-Bridge Flip Driver, C_FLIP 10uF 1210, R_FLIP, CX/CY, Pt1000, U3 ADC24, U4 VREF, U2 LDO, R_SPI
        _add_box_faces(prims, 14.5, -1.5, ic_z0, 4.9, 3.9, 1.5, m["q1_top"], m["q1_side"], c_lime, layer=5, sub_order=5, lw=1.1)
        _add_box_faces(prims, 19.6, -1.5, ic_z0, 2.5, 3.2, 1.8, c_cyan, c_cyan_dk, c_white, layer=5, sub_order=5, lw=1.0)
        _add_box_faces(prims, 14.5, 3.6, ic_z0, 2.0, 1.25, 0.7, m["res_top"], m["res_side"], c_white, layer=5, sub_order=4, lw=0.8)
        _add_box_faces(prims, -15.5, 19.2, ic_z0, 1.8, 1.0, 0.9, c_cyan, c_cyan_dk, c_white, layer=5, sub_order=4, lw=0.8)
        _add_box_faces(prims, 15.5, 19.2, ic_z0, 1.8, 1.0, 0.9, c_cyan, c_cyan_dk, c_white, layer=5, sub_order=4, lw=0.8)
        _add_box_faces(prims, 0.0, 14.5, ic_z0, 2.2, 1.3, 0.8, m["pt_top"], m["pt_side"], c_lime, layer=5, sub_order=4, lw=0.9)
        _add_box_faces(prims, 0.0, -9.5, ic_z0, 5.0, 5.0, 1.2, m["adc_top"], m["adc_side"], c_lime, layer=5, sub_order=5, lw=1.1)
        _add_box_faces(prims, -13.5, -9.5, ic_z0, 3.0, 3.0, 1.0, m["chip_top"], m["chip_side"], c_cyan, layer=5, sub_order=4, lw=0.9)
        _add_box_faces(prims, 14.0, -11.5, ic_z0, 4.0, 3.0, 1.0, m["chip_top"], m["chip_side"], c_cyan, layer=5, sub_order=4, lw=0.9)
        for rx in (-9.8, -8.0, -6.2, -4.4):
            _add_box_faces(prims, rx, -14.2, ic_z0, 0.8, 1.6, 0.55, m["res_top"], m["res_side"], c_white, layer=5, sub_order=4, lw=0.7)
    elif is_tmr:
        # 3x MDT TMR2905D Passive TMR Triad (exact MAG-TMR2905-3D FreeCAD geometry, NO Flip Driver)
        # U1_X (-15.5, +14.5) & U1_Y (+15.5, +14.5) DFN8L 3.0x3.0x0.75 mm + vertical Z-board
        kz = ic_z0 + 0.06
        for kx, ky in ((-15.5, 14.5), (15.5, 14.5)):
            kpts = [(kx - 2.8, ky - 2.8, kz), (kx + 2.8, ky - 2.8, kz),
                    (kx + 2.8, ky + 2.8, kz), (kx - 2.8, ky + 2.8, kz)]
            for i in range(4):
                prims.append(("line", kpts[i], kpts[(i + 1) % 4], c_cyan, 1.0, {"layer": 4, "sub_order": 4}))
        _add_box_faces(prims, -15.5, 14.5, ic_z0, 3.2, 3.2, 1.0, m["ic_top"], m["ic_side"], c_lime, layer=5, sub_order=6, lw=1.4)
        _add_box_faces(prims, -16.5, 15.5, ic_z0 + 1.0, 0.6, 0.6, 0.15, c_lime, c_lime, c_white, layer=5, sub_order=7, lw=0.8)
        _add_box_faces(prims, 15.5, 14.5, ic_z0, 3.2, 3.2, 1.0, m["ic_top"], m["ic_side"], c_lime, layer=5, sub_order=6, lw=1.4)
        _add_box_faces(prims, 16.5, 15.5, ic_z0 + 1.0, 0.6, 0.6, 0.15, c_cyan, c_cyan, c_white, layer=5, sub_order=7, lw=0.8)
        _add_peek_z_board()
        _add_box_faces(prims, 0.0, 3.15, 12.5, 3.2, 0.9, 3.2, m["ic_top"], m["ic_side"], c_lime, layer=5, sub_order=8, lw=1.5)
        _add_box_faces(prims, 0.0, 3.15, 9.6, 1.6, 0.8, 0.9, c_cyan, c_cyan_dk, c_white, layer=5, sub_order=7, lw=0.8)
        # C_FX/C_EX, C_FY/C_EY, Pt1000, U3 ADC24, U4 2.500V VREF, U2 LDO, R_SPI
        for cx_p in (-15.5, 15.5):
            _add_box_faces(prims, cx_p, 10.2, ic_z0, 1.8, 1.0, 0.8, c_cyan, c_cyan_dk, c_white, layer=5, sub_order=4, lw=0.8)
            _add_box_faces(prims, cx_p, 18.4, ic_z0, 1.8, 1.0, 0.8, c_cyan, c_cyan_dk, c_white, layer=5, sub_order=4, lw=0.8)
        _add_box_faces(prims, 0.0, 14.5, ic_z0, 2.2, 1.3, 0.8, m["pt_top"], m["pt_side"], c_lime, layer=5, sub_order=4, lw=0.9)
        _add_box_faces(prims, 0.0, -9.5, ic_z0, 5.0, 5.0, 1.2, m["adc_top"], m["adc_side"], c_lime, layer=5, sub_order=5, lw=1.1)
        _add_box_faces(prims, -13.5, -9.5, ic_z0, 3.0, 3.0, 1.0, m["chip_top"], m["chip_side"], c_cyan, layer=5, sub_order=4, lw=0.9)
        _add_box_faces(prims, 14.0, -11.5, ic_z0, 4.0, 3.0, 1.0, m["chip_top"], m["chip_side"], c_cyan, layer=5, sub_order=4, lw=0.9)
        for rx in (-9.8, -8.0, -6.2, -4.4):
            _add_box_faces(prims, rx, -14.2, ic_z0, 0.8, 1.6, 0.55, m["res_top"], m["res_side"], c_white, layer=5, sub_order=4, lw=0.7)
    else:
        # Unified 60x38 housing: IIS2MDC (0), LIS3MDL (1), MMC5983MA (3)
        kz = ic_z0 + 0.06
        kh = 3.5 if sensor_idx == 3 else 3.0
        kpts = [(ic_x - kh, ic_y - kh, kz), (ic_x + kh, ic_y - kh, kz),
                (ic_x + kh, ic_y + kh, kz), (ic_x - kh, ic_y + kh, kz)]
        for i in range(4):
            prims.append(("line", kpts[i], kpts[(i + 1) % 4], c_cyan, 1.1, {"layer": 4, "sub_order": 4}))

        ic_w = 4.2 if sensor_idx == 3 else 3.4
        ic_h = 0.70 if sensor_idx == 0 else 1.00
        _add_box_faces(
            prims, ic_x, ic_y, ic_z0, ic_w, ic_w, ic_h * 1.8,
            top_col=m["ic_top"], side_col=m["ic_side"], edge_col=c_lime,
            layer=5, cull_mode="solid", sub_order=6, lw=1.4
        )
        pin1_x = (ic_x + 1.4) if sensor_idx == 3 else (ic_x - 1.1)
        pin1_y = (ic_y + 1.4) if sensor_idx == 3 else (ic_y + 1.1)
        _add_box_faces(
            prims, pin1_x, pin1_y, ic_z0 + ic_h * 1.8, 0.65, 0.65, 0.16,
            c_lime, c_lime, c_white, layer=5, sub_order=7, lw=0.8
        )

        if sensor_idx == 0:
            _add_box_faces(prims, 0.0, 3.3, 6.5, 1.8, 1.0, 0.9, c_cyan, c_cyan_dk, c_white, layer=5, sub_order=4, lw=0.9)
            _add_box_faces(prims, 4.8, 7.2, 6.5, 2.0, 1.2, 1.0, c_cyan, c_cyan_dk, c_white, layer=5, sub_order=4, lw=0.9)
            _add_box_faces(prims, 4.8, 9.6, 6.5, 1.6, 0.9, 0.8, c_cyan, c_cyan_dk, c_white, layer=5, sub_order=4, lw=0.9)
        elif sensor_idx == 1:
            _add_box_faces(prims, -2.9, 5.2, 6.5, 1.0, 1.8, 0.9, c_cyan, c_cyan_dk, c_white, layer=5, sub_order=4, lw=0.9)
            _add_box_faces(prims, 0.8, 3.2, 6.5, 2.0, 1.2, 1.0, c_cyan, c_cyan_dk, c_white, layer=5, sub_order=4, lw=0.9)
            _add_box_faces(prims, 4.6, 3.2, 6.5, 1.6, 0.9, 0.8, c_cyan, c_cyan_dk, c_white, layer=5, sub_order=4, lw=0.9)
            _add_box_faces(prims, 2.6, 5.75, 6.5, 0.9, 0.9, 0.2, c_lime, c_lime, c_white, layer=5, sub_order=4, lw=0.7)
        else:
            _add_box_faces(prims, 1.2, 2.6, 6.5, 3.2, 1.6, 1.4, c_lime, c_lime_dk, c_white, layer=5, sub_order=5, lw=1.0)
            _add_box_faces(prims, -3.6, 7.2, 6.5, 2.0, 1.2, 1.0, c_cyan, c_cyan_dk, c_white, layer=5, sub_order=4, lw=0.9)
            _add_box_faces(prims, 4.2, 7.5, 6.5, 1.6, 0.9, 0.8, c_cyan, c_cyan_dk, c_white, layer=5, sub_order=4, lw=0.9)

        pt_x = -7.5 if sensor_idx == 3 else -8.5
        _add_box_faces(prims, pt_x, 6.5, 6.5, 2.2, 1.3, 0.8, m["pt_top"], m["pt_side"], c_lime, layer=5, sub_order=4, lw=0.9)
        _add_box_faces(prims, 8.5, -5.5, 6.5, 4.0, 3.0, 1.0, m["chip_top"], m["chip_side"], c_cyan, layer=5, sub_order=4, lw=1.0)
        _add_box_faces(prims, 12.8, -5.5, 6.5, 2.0, 1.2, 1.0, c_cyan, c_cyan_dk, c_white, layer=5, sub_order=4, lw=0.8)
        _add_box_faces(prims, 8.5, -1.8, 6.5, 2.0, 1.2, 1.0, c_cyan, c_cyan_dk, c_white, layer=5, sub_order=4, lw=0.8)
        for rx in (-7.2, -5.4, -3.6, -1.8):
            _add_box_faces(prims, rx, -5.5, 6.5, 0.9, 1.6, 0.6, m["res_top"], m["res_side"], c_white, layer=5, sub_order=4, lw=0.7)

    # 7. Stepped EMI/TID Top Lid (Z = lid_z..lid_z+2.5 mm, toggleable)
    if show_lid:
        _add_box_faces(
            prims, 0.0, 0.0, lid_z, body_w, body_l, 2.5,
            top_col="", side_col=m["lid_side"], edge_col=c_cyan,
            layer=7, cull_mode="front_only", sub_order=0, lw=1.0
        )
        lid_top = lid_z + 2.6
        prims.append(("line", (ic_x, ic_y, lid_top), (ic_x + 7.5, ic_y, lid_top), c_lime, 1.5, {"layer": 7, "sub_order": 3}))
        prims.append(("line", (ic_x, ic_y, lid_top), (ic_x, ic_y + 7.5, lid_top), c_cyan, 1.5, {"layer": 7, "sub_order": 3}))

    # 8. Coordinate Triad at Sensor Datum
    tx_o = -25.0 if (is_hmc or is_tall) else (-23.0 if is_rm else -20.0)
    ty_o = -22.0 if (is_hmc or is_tall) else (-20.0 if is_rm else -16.0)
    prims.append(("line", (tx_o, ty_o, 3.6), (tx_o + 9.0, ty_o, 3.6), c_lime, 1.6, {"layer": 8, "sub_order": 0}))
    prims.append(("line", (tx_o, ty_o, 3.6), (tx_o, ty_o + 9.0, 3.6), c_cyan, 1.6, {"layer": 8, "sub_order": 0}))
    prims.append(("line", (tx_o, ty_o, 3.6), (tx_o, ty_o, 13.0), c_white, 1.6, {"layer": 8, "sub_order": 0}))

    # 9. LIVE 3D MAGNETIC FIELD VECTOR B & STREAMLINES PIERCING THE SENSOR DIE
    bx, by, bz, _dip = compute_true_field_body(lat_deg, yaw_deg, tilt_deg, b_mag_gauss)
    b_norm = max(1e-6, math.sqrt(bx**2 + by**2 + bz**2))
    ux, uy, uz = bx / b_norm, by / b_norm, bz / b_norm

    vec_len = 14.0 + 7.5 * math.log10(1.0 + b_norm * 4.0)
    z_off = 8.0 if is_tall else (5.5 if is_rm else (2.5 if is_hmc else 1.2))
    sc = (ic_x, ic_y, ic_z0 + z_off)
    p_tail = (sc[0] - ux * vec_len * 0.55, sc[1] - uy * vec_len * 0.55, sc[2] - uz * vec_len * 0.55)
    p_tip = (sc[0] + ux * vec_len * 0.85, sc[1] + uy * vec_len * 0.85, sc[2] + uz * vec_len * 0.85)

    prims.append(("line", p_tail, p_tip, c_lime, 2.8, {"layer": 9, "sub_order": 5}))

    ref = (0.0, 0.0, 1.0) if abs(uz) < 0.9 else (1.0, 0.0, 0.0)
    ax = uy * ref[2] - uz * ref[1]
    ay = uz * ref[0] - ux * ref[2]
    az = ux * ref[1] - uy * ref[0]
    an = max(1e-6, math.sqrt(ax**2 + ay**2 + az**2))
    ax, ay, az = ax / an, ay / an, az / an
    bxp = uy * az - uz * ay
    byp = uz * ax - ux * az
    bzp = ux * ay - uy * ax
    ah_l, ah_w = 3.8, 1.6
    for sx_a, sy_a in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        fin = (
            p_tip[0] - ux * ah_l + (ax * sx_a + bxp * sy_a) * ah_w,
            p_tip[1] - uy * ah_l + (ay * sx_a + byp * sy_a) * ah_w,
            p_tip[2] - uz * ah_l + (az * sx_a + bzp * sy_a) * ah_w,
        )
        prims.append(("line", p_tip, fin, c_lime, 2.0, {"layer": 9, "sub_order": 6}))

    for ox_s, oy_s in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        off_r = 5.8 if (is_hmc or is_tall or is_rm) else 4.8
        ox = (ax * ox_s + bxp * oy_s) * off_r
        oy = (ay * ox_s + byp * oy_s) * off_r
        oz = (az * ox_s + bzp * oy_s) * off_r
        s1 = (sc[0] + ox - ux * 11.0, sc[1] + oy - uy * 11.0, sc[2] + oz - uz * 11.0)
        s2 = (sc[0] + ox + ux * 13.0, sc[1] + oy + uy * 13.0, sc[2] + oz + uz * 13.0)
        prims.append(("line", s1, s2, c_cyan, 1.1, {"layer": 9, "sub_order": 3}))

    # 10. 3D EARTH GLOBE & GEOMAGNETIC DIPOLE FIELD LOOPS (Orbital Context)
    ec = (36.0, 2.0, 25.0) if (is_tall or is_rm) else ((33.0, 2.0, 23.5) if is_hmc else (30.0, 2.0, 22.5))
    er = 6.4
    prims.append(("earth", ec, er, {"layer": 9, "sub_order": 1, "lat_deg": lat_deg, "yaw_deg": yaw_deg}))

    yaw_e = math.radians(yaw_deg * 0.4)
    for phi_i in range(4):
        phi = yaw_e + phi_i * (math.pi / 2.0)
        cp, sp = math.cos(phi), math.sin(phi)
        L_shell = er * 2.05
        prev_pt = None
        for step in range(-12, 13):
            lam = math.radians(step * 6.5)
            r_dip = L_shell * (math.cos(lam) ** 2)
            rr = r_dip * math.cos(lam)
            zz = r_dip * math.sin(lam)
            pt = (ec[0] + rr * cp, ec[1] + rr * sp, ec[2] + zz)
            if prev_pt is not None:
                prims.append(("line", prev_pt, pt, c_cyan, 0.9, {"layer": 9, "sub_order": 2}))
            prev_pt = pt

    prims.append(("line", (ec[0], ec[1], ec[2] - er * 1.45), (ec[0], ec[1], ec[2] + er * 1.45), c_white, 1.2, {"layer": 9, "sub_order": 2}))

    lam_r = math.radians(lat_deg)
    sat_r = er * 1.42
    sat_pt = (ec[0] + sat_r * math.cos(lam_r) * math.cos(yaw_e),
              ec[1] + sat_r * math.cos(lam_r) * math.sin(yaw_e),
              ec[2] + sat_r * math.sin(lam_r))
    prims.append(("sat", sat_pt, 2.2, {"layer": 9, "sub_order": 8}))

    return prims


def prepare_3d_render_list(prims, yaw_deg, pitch_deg, zoom, cx2, cy2):
    """Project 3D primitives with Z-up orthographic projection, backface culling & cutaway sorting."""
    yaw_r = math.radians(yaw_deg)
    pitch_r = math.radians(pitch_deg)
    cy_a, sy_a = math.cos(yaw_r), math.sin(yaw_r)
    cp_a, sp_a = math.cos(pitch_r), math.sin(pitch_r)
    cam_dir = (-sy_a * cp_a, -cy_a * cp_a, sp_a)

    def project(pt3):
        x, y, z = pt3
        x1 = x * cy_a - y * sy_a
        y1 = x * sy_a + y * cy_a
        screen_up = y1 * sp_a + z * cp_a
        depth = -y1 * cp_a + z * sp_a
        return (cx2 + x1 * zoom, cy2 - screen_up * zoom, depth)

    def map_layer(raw_layer):
        if pitch_deg >= 0.0:
            return raw_layer
        return {9: -1, 0: 8, 1: 6, 2: 5, 3: 4, 4: 3, 5: 2, 7: 0}.get(raw_layer, 6)

    render_list = []
    for item in prims:
        kind = item[0]
        if kind == "poly":
            pts3, fcol, ecol = item[1], item[2], item[3]
            meta = item[4] if len(item) > 4 else {}
            cull_mode = meta.get("cull_mode", "none")
            nrm = meta.get("normal", (0.0, 0.0, 1.0))
            facing = nrm[0] * cam_dir[0] + nrm[1] * cam_dir[1] + nrm[2] * cam_dir[2]
            raw_layer = meta.get("layer", 3)
            lw = meta.get("line_width", 1.0)

            if cull_mode in ("solid", "front_only"):
                if facing <= 1e-6:
                    continue
            elif cull_mode == "shell":
                if facing >= -1e-6:
                    raw_layer = 8
                    fcol = ""
                else:
                    raw_layer = 1

            p2 = [project(p) for p in pts3]
            z_avg = sum(p[2] for p in p2) / len(p2)
            g_center = meta.get("group_center")
            g_depth = project(g_center)[2] if g_center is not None else z_avg
            sort_key = (map_layer(raw_layer), g_depth, meta.get("sub_order", 0), z_avg)
            render_list.append((sort_key, "poly", [(p[0], p[1]) for p in p2], fcol, ecol, lw))
        elif kind == "line":
            p1, p2, lcol, lw = item[1], item[2], item[3], item[4]
            meta = item[5] if len(item) > 5 else {}
            q1 = project(p1)
            q2 = project(p2)
            z_avg = 0.5 * (q1[2] + q2[2])
            sort_key = (map_layer(meta.get("layer", 9)), z_avg, meta.get("sub_order", 0), z_avg)
            render_list.append((sort_key, "line", (q1[0], q1[1]), (q2[0], q2[1]), lcol, lw))
        elif kind == "earth":
            ec, er, meta = item[1], item[2], item[3]
            qe = project(ec)
            sort_key = (map_layer(meta.get("layer", 9)), qe[2], meta.get("sub_order", 1), qe[2])
            render_list.append((sort_key, "earth", (qe[0], qe[1]), max(14.0, er * zoom)))
        elif kind == "sat":
            sp, sr, meta = item[1], item[2], item[3]
            qs = project(sp)
            sort_key = (map_layer(meta.get("layer", 9)), qs[2] + 40.0, meta.get("sub_order", 8), qs[2])
            render_list.append((sort_key, "sat", (qs[0], qs[1]), max(4.0, sr * zoom * 0.45)))

    render_list.sort(key=lambda t: t[0])
    return render_list


# =============================================================================
# DRAWING ADAPTERS (TKINTER CANVAS & VECTOR PDF)
# =============================================================================
class TkCanvasDrawAdapter:
    def __init__(self, canvas):
        self.cv = canvas

    def clear(self):
        self.cv.delete("all")

    def rect(self, x, y, w, h, fill="#000000", stroke="#FFFFFF", lw=1.0):
        self.cv.create_rectangle(x, y, x + w, y + h, fill=fill, outline=stroke, width=lw)

    def line(self, x1, y1, x2, y2, color="#FFFFFF", lw=1.0, dashed=False):
        dash = (4, 3) if dashed else None
        self.cv.create_line(x1, y1, x2, y2, fill=color, width=lw, dash=dash)

    def poly(self, pts, fill="#000000", stroke="#FFFFFF", lw=1.0):
        flat = [c for xy in pts for c in xy]
        self.cv.create_polygon(*flat, fill=fill, outline=stroke, width=lw)

    def circle(self, cx, cy, r, fill="#000000", stroke="#FFFFFF", lw=1.0):
        self.cv.create_oval(cx - r, cy - r, cx + r, cy + r, fill=fill, outline=stroke, width=lw)

    def text(self, x, y, txt, color="#FFFFFF", size=9, bold=False, align="left"):
        weight = "bold" if bold else "normal"
        anchor = {"left": "w", "center": "center", "right": "e"}.get(align, "w")
        self.cv.create_text(x, y, text=txt, fill=color, anchor=anchor, font=("Consolas", max(6, int(round(size))), weight))


class PdfDrawAdapter:
    def __init__(self, pdf, ox, oy):
        self.pdf = pdf
        self.ox = ox
        self.oy = oy

    @staticmethod
    def _hex_to_rgb(h):
        h = h.lstrip("#")
        return tuple(int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))

    def clear(self):
        pass

    def rect(self, x, y, w, h, fill="#000000", stroke="#FFFFFF", lw=1.0):
        self.pdf.line_w(lw * 0.7)
        if fill:
            self.pdf.fill_rgb(*self._hex_to_rgb(fill))
        if stroke:
            self.pdf.stroke_rgb(*self._hex_to_rgb(stroke))
        self.pdf.rect(self.ox + x, self.oy + y, w, h, fill=bool(fill), stroke=bool(stroke))

    def line(self, x1, y1, x2, y2, color="#FFFFFF", lw=1.0, dashed=False):
        self.pdf.line_w(lw * 0.7)
        self.pdf.stroke_rgb(*self._hex_to_rgb(color))
        self.pdf.line(self.ox + x1, self.oy + y1, self.ox + x2, self.oy + y2)

    def poly(self, pts, fill="#000000", stroke="#FFFFFF", lw=1.0):
        self.pdf.line_w(lw * 0.7)
        if fill:
            self.pdf.fill_rgb(*self._hex_to_rgb(fill))
        if stroke:
            self.pdf.stroke_rgb(*self._hex_to_rgb(stroke))
        shifted = [(self.ox + px, self.oy + py) for px, py in pts]
        self.pdf.polygon(shifted, fill=bool(fill), stroke=bool(stroke))

    def circle(self, cx, cy, r, fill="#000000", stroke="#FFFFFF", lw=1.0):
        self.pdf.line_w(lw * 0.7)
        if fill:
            self.pdf.fill_rgb(*self._hex_to_rgb(fill))
        if stroke:
            self.pdf.stroke_rgb(*self._hex_to_rgb(stroke))
        self.pdf.circle(self.ox + cx, self.oy + cy, r, fill=bool(fill), stroke=bool(stroke))

    def text(self, x, y, txt, color="#FFFFFF", size=9, bold=False, align="left"):
        self.pdf.fill_rgb(*self._hex_to_rgb(color))
        fs = max(4.2, size * 0.82)
        approx_w = len(txt) * fs * 0.52
        dx = -approx_w * 0.5 if align == "center" else (-approx_w if align == "right" else 0.0)
        self.pdf.text(self.ox + x + dx, self.oy + y + fs * 0.35, txt, size=fs)


# =============================================================================
# WIRING SCHEMATIC RENDERER (RIGHT TAB & PDF)
# =============================================================================
def draw_wiring_schematic(adapter, sensor_idx, bus_iface, lang, w, h):
    """Draw the sensor harness & MDM-9P interconnection schematic in active theme palette."""
    adapter.clear()
    sx, sy = w / 480.0, h / 650.0
    is_ru = (lang == "RU")

    def rx(v): return v * sx
    def ry(v): return v * sy
    def box(x, y, bw, bh, fill, stroke, lw=1.1):
        adapter.rect(rx(x), ry(y), bw * sx, bh * sy, fill, stroke, lw)
    def ln(x1, y1, x2, y2, col, lw=1.2, dashed=False):
        adapter.line(rx(x1), ry(y1), rx(x2), ry(y2), col, lw, dashed)
    def txt(x, y, s, col=None, sz=9.0, bold=False, align="left"):
        adapter.text(rx(x), ry(y), s, FG_WHITE if col is None else col, sz * min(sx, sy), bold, align)

    box(0, 0, 480, 650, BG_BLACK, BORDER_CYAN, 1.0)
    chip_names = [
        "ST IIS2MDCTR (LGA-12)",
        "ST LIS3MDLTR (LGA-12L)",
        "Honeywell HMC1053 (LCC-16)",
        "MEMSIC MMC5983MA (LGA-16)",
        "TI 3×DRV425-Q1 (WQFN-20)",
        "PNI RM3100 (MagI2C + 3 Coils)",
        "Sensitec 3×AFF755B (SOIC-8)",
        "MDT 3×TMR2905D (DFN8L)",
    ]
    chip = chip_names[sensor_idx]
    if sensor_idx == 2:
        bus_label = "SPI ADC" if bus_iface == "SPI" else "ANALOG 3×INA"
    elif sensor_idx == 4:
        bus_label = "SPI ADC" if bus_iface == "SPI" else "ANALOG 3×VOUT"
    elif sensor_idx in (6, 7):
        bus_label = "SPI ADC 24-BIT" if bus_iface == "SPI" else "ANALOG 3×DIFF"
    else:
        bus_label = bus_iface
    hdr = f"СХЕМА ПОДКЛЮЧЕНИЯ: {chip} [{bus_label}]" if is_ru else f"WIRING SCHEMATIC: {chip} [{bus_label}]"
    box(8, 8, 464, 34, BG_PANEL, BORDER_LIME, 1.2)
    txt(240, 25, hdr, FG_LIME, 9.0, True, "center")

    # Sensor Head Module Box
    box(14, 54, 198, 420, BG_PANEL, BORDER_LIME, 1.3)
    txt(113, 72, "1. МОДУЛЬ МАГНИТОМЕТРА" if is_ru else "1. MAGNETOMETER HEAD", FG_LIME, 9.0, True, "center")
    if sensor_idx == 2:
        mech_sub = "АМг6 72×54×18.5 мм (без Ni)" if is_ru else "AMg6 72×54×18.5 mm (No Ni)"
    elif sensor_idx in (4, 6, 7):
        mech_sub = "АМг6 72×54×25.5 мм (Z-плата)" if is_ru else "AMg6 72×54×25.5 mm (Z-Board)"
    elif sensor_idx == 5:
        mech_sub = "АМг6 68×50×24.5 мм (3 катушки)" if is_ru else "AMg6 68×50×24.5 mm (3 Coils)"
    else:
        mech_sub = "АМг6 60×38×18.5 мм (без Ni)" if is_ru else "AMg6 60×38×18.5 mm (No Ni)"
    txt(113, 88, mech_sub, FG_DIM, 7.6, False, "center")

    # Sensor IC block inside head
    box(22, 106, 182, 152, BG_CARD, BORDER_CYAN, 1.2)
    txt(113, 122, chip, FG_CYAN, 7.8, True, "center")
    if sensor_idx == 0:
        chip_lines = [
            "P1:SCL/SPC  P10:VDD_IO",
            "P3:CS (1=I2C, 0=3wSPI)",
            "P4:SDA/SDIO P9:VDD",
            "P5:C1 220nF P7:INT/DRDY",
            "WHO_AM_I=0x40 | ±49.15G",
        ]
    elif sensor_idx == 1:
        chip_lines = [
            "P1:SCL/SPC  P10:CS",
            "P11:SDA/SDI P9:SDO/SA1",
            "P8:DRDY     P7:INT(TP)",
            "P4:C1 100nF P5,6:VDD",
            "WHO_AM_I=0x3D | ±4..16G",
        ]
    elif sensor_idx == 2:
        chip_lines = [
            "3×AMR Мост 1kΩ (V=5V)" if is_ru else "3×AMR Bridge 1kΩ (5V)",
            "S/R Strap 4.5Ω (0.5A/2µs)",
            "3×INA (G=80) + U3 ADC24",
            "Q1 Dual MOSFET + 10µF",
            "SEL-Immune | ±6.0 G",
        ]
    elif sensor_idx == 3:
        chip_lines = [
            "P1:SCL/SCK  P2:VDD(3.3V)",
            "P12:CS      P13:SDO",
            "P16:SDA/SDI P15:INT",
            "P10:CAP 10µF (SET/RST)",
            "ID1=0x30 | 18-bit ±8G",
        ]
    elif sensor_idx == 4:
        chip_lines = [
            "U1_X/Y (Main) + U1_Z (90°)",
            "R_SHUNT: 22Ω(±20G)/250Ω(±2G)",
            "G=12.2mA/mT | G_AMP=4",
            "U3 ADC24 + U4 2.5V VREF",
            "Fluxgate | 1.5 nT/√Hz",
        ]
    elif sensor_idx == 5:
        chip_lines = [
            "U1: MagI2C ASIC (QFN-28)",
            "2×Sen-XY + Vert. Sen-Z",
            "6×R_Bias 121Ω + R_EXT 33k",
            "I2CEN: 0=SPI / 1=I2C",
            "REVID=0x22 | 24-bit ±8G",
        ]
    elif sensor_idx == 6:
        chip_lines = [
            "U1_X/Y (Main) + U1_Z (90°)",
            "3×AMR Мост 2.5kΩ (5V)" if is_ru else "3×AMR Bridge 2.5kΩ (5V)",
            "Flip 3×1.5Ω (±150mA/1.5µs)",
            "U3 24-bit PGA=64/128 ADC",
            "SEL-Immune | 2 nT | ±5G",
        ]
    else:
        chip_lines = [
            "U1_X/Y (Main) + U1_Z (90°)",
            "3×MgO TMR (55 mV/V/G!)",
            "SD 5kΩ (1.5mA) / BD 45kΩ",
            "Ratiom. U4 2.5V -> U3 ADC",
            "No Flip | 0.17mA | ±5G",
        ]
    for i, cl in enumerate(chip_lines):
        txt(28, 144 + i * 21, cl, FG_WHITE if i < 4 else FG_LIME, 6.9, i == 4)

    # Non-magnetic Passives & LDO+SEL block
    box(26, 272, 174, 86, SOFT_BLUE_BOX, BORDER_CYAN, 1.0)
    if sensor_idx == 2:
        txt(113, 288, "U5: LDO +5V + U4 VREF 2.5V", FG_CYAN, 7.8, True, "center")
        txt(113, 308, "Q1 S/R MOSFET + C_SR 10µF", FG_WHITE, 7.4, False, "center")
        txt(113, 326, "Немагнитные C0G/X7R (1210)" if is_ru else "Non-mag C0G/X7R (1210)", FG_DIM, 7.2, False, "center")
        txt(113, 344, "U3: 24-бит ΣΔ АЦП (SPI)", FG_LIME, 7.4, True, "center")
    elif sensor_idx == 3:
        txt(113, 288, "U2: LDO +3.3 В + SEL eFuse", FG_CYAN, 8.2, True, "center")
        txt(113, 308, "C1=10µF (1206), C2=1µF, C3=0.1", FG_WHITE, 7.3, False, "center")
        txt(113, 326, "Low-ESR CAP для SET/RESET" if is_ru else "Low-ESR CAP for SET/RESET", FG_DIM, 7.2, False, "center")
        txt(113, 344, "R1..R4: 33 Ω SPI / 2.7k I²C", FG_LIME, 7.4, True, "center")
    elif sensor_idx == 4:
        txt(113, 288, "U2: LDO +5V + U4 VREF 2.5V", FG_CYAN, 7.8, True, "center")
        txt(113, 308, "3×R_SHUNT 0.05% + PEEK 90°", FG_WHITE, 7.3, False, "center")
        txt(113, 326, "Шаг ядер ≥20.7 мм (47 кГц)" if is_ru else "Core pitch >=20.7 mm (47 kHz)", FG_DIM, 7.2, False, "center")
        txt(113, 344, "U3: 24-bit ADC + OR#/ERR#", FG_LIME, 7.4, True, "center")
    elif sensor_idx == 5:
        txt(113, 288, "U2: LDO +3.3 В + SEL eFuse", FG_CYAN, 8.2, True, "center")
        txt(113, 308, "6×121Ω + R_EXT 33k (180kHz)", FG_WHITE, 7.3, False, "center")
        txt(113, 326, "PEEK седла XY + башня Sen-Z" if is_ru else "PEEK XY saddles + Sen-Z tower", FG_DIM, 7.1, False, "center")
        txt(113, 344, "TID 150 krad | SEL >75 MeV", FG_LIME, 7.4, True, "center")
    elif sensor_idx == 6:
        txt(113, 288, "U2: LDO +5V + U4 VREF 2.5V", FG_CYAN, 7.8, True, "center")
        txt(113, 308, "Q1 H-Bridge + C_FLIP 10µF", FG_WHITE, 7.3, False, "center")
        txt(113, 326, "Кронштейн PEEK 90° (Z-плата)" if is_ru else "PEEK 90° Bracket (Z-Board)", FG_DIM, 7.2, False, "center")
        txt(113, 344, "U3: 24-bit PGA ADC + FLIP", FG_LIME, 7.4, True, "center")
    elif sensor_idx == 7:
        txt(113, 288, "U2: LDO +3.3V + U4 2.500V", FG_CYAN, 7.8, True, "center")
        txt(113, 308, "C_F/C_E EMI + Без Q1 Flip!" if is_ru else "C_F/C_E EMI + No Q1 Flip!", FG_WHITE, 7.3, False, "center")
        txt(113, 326, "Ратиометр. U4 -> Мост & АЦП" if is_ru else "Ratiometric U4 -> Bridge & ADC", FG_DIM, 7.2, False, "center")
        txt(113, 344, "U3: 24-bit ΣΔ ADC (PGA=2)", FG_LIME, 7.4, True, "center")
    else:
        txt(113, 288, "U2: LDO +3.3 В + SEL eFuse", FG_CYAN, 8.2, True, "center")
        txt(113, 308, "C1=220nF, C2=1µF, C3=0.1µF" if sensor_idx == 0 else "C1=100nF, C2=1µF, C3=100nF", FG_WHITE, 7.5, False, "center")
        txt(113, 326, "Немагнитные MLCC (C0G/X7R)" if is_ru else "Non-magnetic MLCCs (Cu term.)", FG_DIM, 7.2, False, "center")
        txt(113, 344, "R1..R4: 33 Ω SPI / 2.2k I²C", FG_LIME, 7.4, True, "center")

    # External Pt1000 RTD block
    box(26, 372, 174, 86, SOFT_GREEN_BOX, BORDER_LIME, 1.0)
    pt_coords = [
        "(-8.5,+6.5)", "(-8.5,+6.5)", "(-12.5,+13.5)", "(-7.5,+6.5)",
        "(0.0,+14.5)", "(-7.0,+3.5)", "(0.0,+14.5)", "(0.0,+14.5)",
    ]
    txt(113, 390, f"Pt1000 RTD (0805, {pt_coords[sensor_idx]})", FG_LIME, 7.8, True, "center")
    txt(113, 412, "IEC 60751: 842..1330 Ω", FG_WHITE, 7.8, False, "center")
    txt(113, 434, "Термокомпенсация TCOff/TCSo" if is_ru else "Thermal drift reference", FG_DIM, 7.3, False, "center")

    # MDM-9P Connector column
    box(228, 70, 56, 392, BG_CARD, FG_WHITE, 1.2)
    txt(256, 86, "J1", FG_LIME, 9.5, True, "center")
    txt(256, 102, "MDM-9P", FG_CYAN, 7.8, True, "center")
    txt(256, 116, "(Al)", FG_DIM, 7.2, False, "center")

    if sensor_idx == 0:
        pins = [
            ("P1", "SCL / SPC", FG_LIME), ("P2", "CS (SPI/I2C)", FG_CYAN),
            ("P3", "SDA / SDIO", FG_LIME), ("P4", "INT / DRDY", FG_WHITE),
            ("P5", "NC / RES", FG_DIM), ("P6", "PT1000+", FG_LIME),
            ("P7", "GND_SIG", FG_WHITE), ("P8", "GND_PWR", FG_WHITE), ("P9", "+5V_IN (LCL)", FG_CYAN),
        ]
    elif sensor_idx == 1:
        pins = [
            ("P1", "SCL / SPC", FG_LIME), ("P2", "CS (0=SPI)", FG_CYAN),
            ("P3", "SDI / SDA", FG_LIME), ("P4", "SDO / SA1", FG_CYAN),
            ("P5", "DRDY", FG_WHITE), ("P6", "PT1000+", FG_LIME),
            ("P7", "GND_SIG", FG_WHITE), ("P8", "GND_PWR", FG_WHITE), ("P9", "+5V_IN (LCL)", FG_CYAN),
        ]
    elif sensor_idx == 2:
        pins = [
            ("P1", "SCLK / VOUT_X", FG_LIME), ("P2", "CS# / VOUT_Y", FG_CYAN),
            ("P3", "MOSI / VOUT_Z", FG_LIME), ("P4", "MISO / PT1000+", FG_CYAN),
            ("P5", "DRDY", FG_WHITE), ("P6", "SR_TRIG", FG_LIME),
            ("P7", "GND_SIG", FG_WHITE), ("P8", "GND_PWR", FG_WHITE), ("P9", "+5V_IN (LCL)", FG_CYAN),
        ]
    elif sensor_idx == 3:
        pins = [
            ("P1", "CS (0=SPI)", FG_CYAN), ("P2", "SDO (SPI)", FG_CYAN),
            ("P3", "SCK / SCL", FG_LIME), ("P4", "SDI / SDA", FG_LIME),
            ("P5", "INT / DRDY", FG_WHITE), ("P6", "PT1000+", FG_LIME),
            ("P7", "GND_SIG", FG_WHITE), ("P8", "GND_PWR", FG_WHITE), ("P9", "+5V_IN (LCL)", FG_CYAN),
        ]
    elif sensor_idx == 4:
        pins = [
            ("P1", "SCLK / VOUT_X", FG_LIME), ("P2", "CS# / VOUT_Y", FG_CYAN),
            ("P3", "MOSI / VOUT_Z", FG_LIME), ("P4", "MISO / VREFIN", FG_CYAN),
            ("P5", "OR# / ERR#", FG_WHITE), ("P6", "PT1000+", FG_LIME),
            ("P7", "GND_SIG", FG_WHITE), ("P8", "GND_PWR", FG_WHITE), ("P9", "+5V_IN (LCL)", FG_CYAN),
        ]
    elif sensor_idx == 5:
        pins = [
            ("P1", "SSN / SA1", FG_CYAN), ("P2", "MISO / SA0", FG_CYAN),
            ("P3", "SCLK / SCL", FG_LIME), ("P4", "MOSI / SDA", FG_LIME),
            ("P5", "DRDY (High)", FG_WHITE), ("P6", "PT1000+", FG_LIME),
            ("P7", "GND_SIG", FG_WHITE), ("P8", "GND_PWR", FG_WHITE), ("P9", "+5V_IN (LCL)", FG_CYAN),
        ]
    elif sensor_idx == 6:
        pins = [
            ("P1", "SCLK / VX_DIFF", FG_LIME), ("P2", "CS# / VY_DIFF", FG_CYAN),
            ("P3", "MOSI / VZ_DIFF", FG_LIME), ("P4", "MISO / VREF2.5", FG_CYAN),
            ("P5", "DRDY#", FG_WHITE), ("P6", "FLIP_TRIG", FG_LIME),
            ("P7", "GND_SIG", FG_WHITE), ("P8", "GND_PWR", FG_WHITE), ("P9", "+5V_IN (LCL)", FG_CYAN),
        ]
    else:
        pins = [
            ("P1", "SCLK / VX_DIFF", FG_LIME), ("P2", "CS# / VY_DIFF", FG_CYAN),
            ("P3", "MOSI / VZ_DIFF", FG_LIME), ("P4", "MISO / VREF2.5", FG_CYAN),
            ("P5", "DRDY#", FG_WHITE), ("P6", "PT1000+ / SYNC", FG_LIME),
            ("P7", "GND_SIG", FG_WHITE), ("P8", "GND_PWR", FG_WHITE), ("P9", "+5V_IN (LCL)", FG_CYAN),
        ]

    # S/C OBC / MCU Block
    box(306, 54, 160, 420, BG_PANEL, BORDER_CYAN, 1.3)
    txt(386, 72, "2. БЦВМ / МК КА" if is_ru else "2. S/C OBC / MCU", FG_CYAN, 9.0, True, "center")
    txt(386, 88, "STM32 / 1906ВМ + ADS122C04", FG_DIM, 7.3, False, "center")

    for i, (pnum, pname, col) in enumerate(pins):
        py = 136 + i * 35
        ln(212, py, 228, py, col, 1.3)
        ln(284, py, 306, py, col, 1.3)
        txt(256, py, pnum, col, 8.2, True, "center")
        box(314, py - 11, 144, 22, BG_CARD, col if i < 6 or i == 8 else BORDER_WHITE, 0.9)
        txt(386, py, pname, col, 7.6, i in (0, 1, 2, 3, 5, 8), "center")

    # Bottom Summary / Keepout Rules Panel
    box(14, 488, 452, 148, BG_PANEL, BORDER_LIME, 1.1)
    txt(24, 506, "ТРЕБОВАНИЯ МАГНИТНОЙ ЧИСТОТЫ И ШИНЫ:" if is_ru else "MAGNETIC CLEANLINESS & BUS DESIGN RULES:", FG_LIME, 8.6, True)
    if sensor_idx == 2:
        rules = (
            [
                "• Корпус АМг6 72×54×18.5 мм без Ni; 6× M2 титан. винтов крепления платы 48×44 мм.",
                "• Зона запрета меди (Keepout) 12×12 мм под керамическим корпусом LCC-16.",
                "• Импульсы Set/Reset 0.5 А / 2 мкс через C_SR 10 мкФ (1210) и Q1 Dual MOSFET.",
                "• Переключение Set/Reset устраняет смещение нуля моста (±10 ppm/°C) и DF > 20 Гс.",
                "• 3× MSOP-8 INA (G=80) -> 24-бит ΣΔ АЦП U3 (SPI) или прямой аналог. выход.",
                "• Пассивные AMR-мосты NiFe без КМОП-логики — полная стойкость к SEL.",
            ]
            if is_ru
            else [
                "• Non-mag AMg6 72×54×18.5 mm housing (no Ni); 6× M2 Ti screws for 48×44 mm PCB.",
                "• Strict 12×12 mm copper keepout beneath ceramic LCC-16 package at (0, +13.5).",
                "• 0.5 A / 2 µs Set/Reset pulses via 1210 10 µF C_SR & Q1 Dual MOSFET.",
                "• Set/Reset flipping cancels bridge offset drift (±10 ppm/°C) and clears DF > 20 G.",
                "• 3× MSOP-8 INA (G=80) -> 24-bit ΣΔ ADC U3 (SPI) or direct analog outputs.",
                "• Passive NiFe AMR bridge triad contains zero active CMOS — inherently SEL-immune.",
            ]
        )
    elif sensor_idx == 3:
        rules = (
            [
                "• Унифицир. корпус АМг6 60×38×18.5 мм без Ni; титановый крепёж Ti-6Al-4V.",
                "• Зона запрета меди (Keepout) 7×7 мм под корпусом LGA-16 (Pin 1 Top-Right +X/+Y).",
                "• Обязательный Low-ESR конденсатор C1_CAP = 10 мкФ (1206) на Pin 10 для SET/RESET.",
                "• 18-бит (16384 LSB/Гс = 6.25 нТл/LSB), шум 0.4 мГс RMS (BW=00, 100 Гц).",
                "• Интерфейсы: 4-проводный SPI (10 МГц) или I²C 400 кГц (адрес 0x30, 2.7 кОм).",
                "• Встроен. Tout (0x07, −75…+125 °C) + внешний Pt1000 через ADS122C04.",
            ]
            if is_ru
            else [
                "• Unified AMg6 60×38×18.5 mm housing (no Ni); Ti-6Al-4V fasteners.",
                "• Strict 7×7 mm copper keepout beneath LGA-16 package (Pin 1 Top-Right +X/+Y).",
                "• Mandatory 1206 10 µF Low-ESR CAP on Pin 10 for 500 ns SET/RESET pulses.",
                "• 18-bit output (16384 LSB/G = 6.25 nT/LSB), 0.4 mG RMS noise (BW=00, 100 Hz).",
                "• Interfaces: 4-wire SPI (10 MHz) or 400 kHz I²C (fixed 0x30, 2.7 kΩ pull-ups).",
                "• Internal Tout (0x07, -75..+125 °C) + external Pt1000 via TI ADS122C04.",
            ]
        )
    elif sensor_idx == 4:
        rules = (
            [
                "• Корпус АМг6 72×54×25.5 мм; ортогональная Z-плата 16×14 мм на кронштейне PEEK.",
                "• Расстояние между сердечниками X/Y/Z ≥20.7 мм исключает биения возбуждения 47 кГц.",
                "• Шунт R_SHUNT (0.05%, ±5 ppm/°C): 22 Ом (±20 Гс) или 250 Ом (±2 Гс НОО).",
                "• Внутренний замкнутый контур (12.2 мА/мТл) — нулевой гистерезис, 1.5 нТл/√Гц.",
                "• Выход VOUT−VREFIN (2.5 В) -> 24-бит ΣΔ АЦП U3 (SPI) + флаги OR#/ERROR#.",
                "• Встроенное размагничивание при подаче +5 В; внешний Pt1000 в центре триады.",
            ]
            if is_ru
            else [
                "• AMg6 72×54×25.5 mm housing; vertical 16×14 mm Z-board on CNC PEEK 90° bracket.",
                "• Fluxgate core spacing >=20.7 mm prevents 47 kHz excitation beat-note crosstalk.",
                "• Precision R_SHUNT (0.05%, ±5 ppm/°C): 22 Ω (±20 G) or 250 Ω (±2 G LEO).",
                "• Closed-loop compensation (12.2 mA/mT) yields zero hysteresis & 1.5 nT/√Hz noise.",
                "• VOUT−VREFIN (2.5 V) -> U3 24-bit ΣΔ ADC (SPI) + wire-OR'd OR#/ERROR# flags.",
                "• Automatic power-up degauss; external Pt1000 centered between X/Y/Z cores.",
            ]
        )
    elif sensor_idx == 5:
        rules = (
            [
                "• Корпус АМг6 68×50×24.5 мм; PEEK-седла Sen-X/Y и башня Sen-Z (без Ni, титан M2).",
                "• Термопад QFN-28 MagI2C НЕ паять к GND (оставить плавающим по datasheet PNI).",
                "• 6× R_Bias 121 Ом (1%) в цепях катушек + R_EXT 33 кОм задают частоту LR ~180 кГц.",
                "• Счётчик циклов CC=200/100/50: 75/38/20 LSB/мкТл (15/20/30 нТл RMS), 24-бит.",
                "• 4-wire SPI (1 МГц, I2CEN=0) или I²C 1 МГц (I2CEN=1, 0x20–0x23); REVID = 0x22.",
                "• Нет пермаллоевого перемагничивания AMR; радиац. наследие 150 крад TID, SEL >75.",
            ]
            if is_ru
            else [
                "• AMg6 68×50×24.5 mm housing; CNC PEEK saddles (Sen-X/Y) & bolted Sen-Z tower.",
                "• Leave MagI2C QFN-28 exposed pad UNSOLDERED/FLOATING per PNI datasheet.",
                "• 6× 121 Ω (1%) bias resistors + 33 kΩ R_EXT set LR oscillator freq (~180 kHz).",
                "• Cycle Count CC=200/100/50: 75/38/20 LSB/µT (15/20/30 nT RMS), 24-bit signed.",
                "• 4-wire SPI (1 MHz, I2CEN=0) or I²C 1 MHz (I2CEN=1, 0x20–0x23); REVID = 0x22.",
                "• Immune to AMR permalloy domain flip; NASA/UMich heritage 150 krad TID, SEL >75.",
            ]
        )
    elif sensor_idx == 6:
        rules = (
            [
                "• Унифицир. корпус АМг6 72×54×25.5 мм; Z-плата 16×14 мм на кронштейне PEEK 90°.",
                "• 3× пассивных AMR-моста SOIC-8 (R_B=2.5 кОм, без КМОП) — полная стойкость к SEL.",
                "• Последовательная катушка Flip (3×1.5 Ом): ±150 мА / 1.5 мкс от Q1 H-Bridge + 10 мкФ.",
                "• Разностный опрос (V_+Flip − V_-Flip)/2 снижает дрейф нуля в 100×; разрешение 2 нТл.",
                "• Прямой дифф. вход в 24-бит PGA ΣΔ АЦП U3: PGA=64 (±5 Гс) или PGA=128 (±2 Гс НОО).",
                "• Внешний Pt1000 (0, +14.5) компенсирует TC_S = −0.36 %/K в диапазоне −40…+125 °C.",
            ]
            if is_ru
            else [
                "• Unified AMg6 72×54×25.5 mm housing; vertical 16×14 mm Z-board on CNC PEEK 90°.",
                "• 3× passive SOIC-8 AMR bridges (2.5 kΩ, zero CMOS) — inherently SEL-immune.",
                "• Series Flip coils (3×1.5 Ω): ±150 mA / 1.5 µs via Q1 H-Bridge & 10 µF 1210 C_FLIP.",
                "• Dual ±Flip readout cuts offset drift 100×; 10 nV/√Hz noise -> 2 nT resolution.",
                "• Direct diff bridge to 24-bit PGA ΣΔ ADC U3: PGA=64 (±5 G) or PGA=128 (±2 G LEO).",
                "• External Pt1000 (0, +14.5) compensates TC_S = -0.36 %/K across -40..+125 °C.",
            ]
        )
    elif sensor_idx == 7:
        rules = (
            [
                "• Унифицир. корпус АМг6 72×54×25.5 мм; 3× DFN8L (X/Y + Z-плата PEEK, шаг ≥20.7 мм).",
                "• Сверхвысокая чувствительность MgO TMR: 55 мВ/В/Гс (~50× выше AMR!), 137.5 мВ/Гс @ 2.5В.",
                "• Ратиометрическое питание от U4 2.500 В (мосты + опорное АЦП) убирает дрейф VREF.",
                "• Без катушки Set/Reset и Q1: нет импульсных ЭМИ-помех; BD (45 кОм) = 0.17 мА триада!",
                "• Пассивный TMR-мост без КМОП (SEL-иммунитет), выдерживает поля до 4000 Гс (0.4 Тл).",
                "• Низкий PGA=2 в 24-бит АЦП оставляет запас под ±30 мВ/В смещения; Pt1000 (−1100 ppm/°C).",
            ]
            if is_ru
            else [
                "• Unified AMg6 72×54×25.5 mm; 3× DFN8L (X/Y + PEEK Z-board, pitch >= 20.7 mm).",
                "• Ultra-high MgO TMR sensitivity: 55 mV/V/G (~50× AMR!), 137.5 mV/G @ 2.5 V ref.",
                "• Ratiometric U4 2.500 V excitation (bridges + ADC VREF) cancels reference drift.",
                "• Zero Set/Reset coil or Q1 driver: zero EMI spikes; BD (45 kΩ) = 0.17 mA triad!",
                "• Passive zero-CMOS TMR bridge (SEL-immune), survives 4,000 G (0.4 T) exposure.",
                "• Low PGA=2 in 24-bit ADC preserves ±30 mV/V offset headroom; Pt1000 (-1100 ppm/°C).",
            ]
        )
    else:
        rules = (
            [
                "• Корпус АМг6/6061-T6 без Ni-покрытия; титановый крепёж M2.5/M2 (Ti-6Al-4V).",
                "• Зона запрета меди (Keepout) 6×6 мм под и напротив корпуса LGA-12.",
                "• Витая пара питания (+5V / GND_PWR) с малым контуром тока (< 2 мм²).",
                "• В режиме I²C (CS=VDD_IO): изолятор ISO1540 + подтяжки 2.2 кОм к VDD_IO.",
                "• В режиме SPI (CS=0): 3-проводный (IIS2MDC) или 4-проводный (LIS3MDL), 33 Ω.",
                "• Опрос Pt1000 через 24-бит АЦП TI ADS122C04 (IDAC 250 мкА, R_REF 2.49 кОм).",
            ]
            if is_ru
            else [
                "• Non-magnetic AMg6/6061-T6 housing (zero Ni plating); Ti-6Al-4V fasteners.",
                "• Strict 6×6 mm copper keepout zone beneath & opposite LGA-12 package.",
                "• Tightly twisted +5V / GND_PWR return pair (< 2 mm² loop area).",
                "• I²C mode (CS=VDD_IO): ISO1540 isolator + 2.2 kΩ pull-ups to VDD_IO.",
                "• SPI mode (CS=0): 3-wire (IIS2MDC) or 4-wire (LIS3MDL), 33 Ω series R.",
                "• External Pt1000 read via 24-bit TI ADS122C04 (250 µA IDAC, 2.49 kΩ R_REF).",
            ]
        )
    for i, r_ln in enumerate(rules):
        txt(24, 528 + i * 18, r_ln, FG_WHITE if i < 4 else FG_CYAN, 7.5, False)


# =============================================================================
# FULL ELECTRICAL CIRCUIT SCHEMATIC (E3) GENERATOR (SPI vs I2C / ANALOG)
# =============================================================================
def get_e3_notes(sensor_idx, bus_iface, lang):
    is_ru = (lang == "RU")
    if sensor_idx == 0:
        if is_ru:
            return [
                f"1. Датчик U1: ST IIS2MDCTR (LGA-12, 2×2×0.7 мм), шина {bus_iface}, WHO_AM_I = 0x40, ±49.152 Гс (1.5 мГс/LSB).",
                "2. Обязательный конденсатор C1 = 220 нФ (ESR ≤ 200 мОм, немагнитный X7R) вплотную между Pin 5 (C1) и Pin 6 (GND).",
                "3. Питание U2: малошумящий LDO +3.3 В с ограничителем тока SEL (eFuse 30 мА / 200 мс) + фильтры C4/C5 = 4.7 мкФ.",
                "4. При SPI используется 3-проводный режим (CS=0, I2C_DIS=1 в CFG_REG_C); при I²C фиксированный адрес 0x1E (CS=VDD_IO).",
            ]
        return [
            f"1. Sensor U1: ST IIS2MDCTR (LGA-12, 2×2×0.7 mm), {bus_iface} bus, WHO_AM_I = 0x40, ±49.152 G (1.5 mG/LSB).",
            "2. Mandatory pulse capacitor C1 = 220 nF (ESR <= 200 mΩ, non-mag X7R) placed tight across Pin 5 (C1) & Pin 6 (GND).",
            "3. Power U2: Low-noise +3.3 V LDO with SEL eFuse limiter (30 mA / 200 ms) + non-magnetic C4/C5 = 4.7 µF.",
            "4. SPI mode uses 3-wire half-duplex (CS=0, I2C_DIS=1 in CFG_REG_C); I²C uses fixed 7-bit address 0x1E (CS=VDD_IO).",
        ]
    elif sensor_idx == 1:
        if is_ru:
            return [
                f"1. Датчик U1: ST LIS3MDLTR (LGA-12L, 2×2×1.0 мм), шина {bus_iface}, WHO_AM_I = 0x3D, FS = ±4/8/12/16 Гс.",
                "2. Обязательный конденсатор C1 = 100 нФ (немагнитный X7R) между Pin 4 (C1) и Pin 3 (GND); RES (Pin 2, 12) -> GND.",
                "3. Рекомендуемый диапазон НОО: ±4 Гс (6842 LSB/Гс = 14.6 нТл/LSB), UHP по осям X/Y/Z, TEMP_EN=1, BDU=1.",
                "4. При SPI — полнодуплексный 4-проводный SPI (10 МГц, SIM=0); при I²C — адрес 0x1C (SA1=0) или 0x1E (SA1=1).",
            ]
        return [
            f"1. Sensor U1: ST LIS3MDLTR (LGA-12L, 2×2×1.0 mm), {bus_iface} bus, WHO_AM_I = 0x3D, FS = ±4/8/12/16 G.",
            "2. Mandatory capacitor C1 = 100 nF (non-mag X7R) across Pin 4 (C1) & Pin 3 (GND); tie RES pins (2, 12) to GND.",
            "3. Optimal LEO mode: ±4 G FS (6842 LSB/G = 14.6 nT/LSB), UHP on XY & Z axes, TEMP_EN=1, BDU=1.",
            "4. SPI mode uses full-duplex 4-wire SPI (10 MHz, SIM=0); I²C selects 0x1C (SA1=0) or 0x1E (SA1=1).",
        ]
    elif sensor_idx == 2:
        mode_s = "SPI АЦП 24-бит" if bus_iface == "SPI" else "Аналог. 3×INA"
        mode_en = "24-bit ADC SPI" if bus_iface == "SPI" else "Analog 3×INA"
        if is_ru:
            return [
                f"1. Датчик U1: Honeywell HMC1053 (керамич. LCC-16 7.11×7.11×3.2 мм), режим {mode_s}, ±6.0 Гс, 1.0 мВ/В/Гс.",
                "2. Три пассивных AMR-моста 1000 Ом (без КМОП-логики — SEL-иммунитет) питаются от малошумящего LDO +5 В (5 мВ/Гс).",
                "3. Драйвер Q1 (Dual MOSFET) + C_SR = 10 мкФ (1210) формируют импульсы Set/Reset 0.5 А / 2 мкс через шину 4.5 Ом.",
                "4. 3× инструментальных ОУ (G=80) -> U3 24-бит ΣΔ АЦП (VREF U4 = 2.5 В, 1.34M LSB/Гс) и Pt1000 для термокомпенсации.",
            ]
        return [
            f"1. Sensor U1: Honeywell HMC1053 (ceramic LCC-16 7.11×7.11×3.2 mm), {mode_en}, ±6.0 G, 1.0 mV/V/G.",
            "2. Three passive 1000 Ω NiFe AMR bridges (zero CMOS — SEL-immune) driven by low-noise +5 V LDO (5 mV/G).",
            "3. Q1 Dual MOSFET + C_SR 10 µF (1210) generate 0.5 A / 2 µs Set/Reset pulses via 4.5 Ω strap (offset ±10 ppm/°C).",
            "4. 3× precision MSOP-8 INAs (G=80) feed U3 24-bit ΣΔ ADC (U4 2.5 V VREF, 1.34M LSB/G) + Pt1000 RTD.",
        ]
    elif sensor_idx == 3:
        if is_ru:
            return [
                f"1. Датчик U1: MEMSIC MMC5983MA (LGA-16, 3.0×3.0×1.0 мм), шина {bus_iface}, Product ID1 (0x2F) = 0x30, ±8.0 Гс.",
                "2. Обязательный конденсатор C1_CAP = 10 мкФ (1206 Low-ESR немагнитный) на Pin 10 для импульсов SET/RESET (500 нс).",
                "3. 18-бит (16384 LSB/Гс = 6.25 нТл/LSB) или 16-бит выход, шум 0.4 мГс RMS (BW=00, 100 Гц), дрейф нуля ±3 мГс.",
                "4. При SPI — 4-проводный SPI (10 МГц); при I²C — Fast 400 кГц (фиксир. адрес 0x30, подтяжки 2.7 кОм).",
            ]
        return [
            f"1. Sensor U1: MEMSIC MMC5983MA (LGA-16, 3.0×3.0×1.0 mm), {bus_iface} bus, Product ID1 (0x2F) = 0x30, ±8.0 G.",
            "2. Mandatory C1_CAP = 10 µF (1206 Low-ESR non-mag) on Pin 10 powering 500 ns internal SET/RESET pulses.",
            "3. 18-bit (16384 LSB/G = 6.25 nT/LSB) or 16-bit unsigned output, 0.4 mG RMS noise (BW=00, 100 Hz), ±3 mG null drift.",
            "4. SPI mode uses 4-wire SPI (10 MHz); I²C uses 400 kHz Fast-mode (fixed 7-bit address 0x30, 2.7 kΩ pull-ups).",
        ]
    elif sensor_idx == 4:
        mode_s = "SPI АЦП 24-бит" if bus_iface == "SPI" else "Аналог 3×VOUT"
        mode_en = "24-bit ADC SPI" if bus_iface == "SPI" else "Analog 3×VOUT"
        if is_ru:
            return [
                f"1. Датчики U1_X/Y/Z: 3× TI DRV425-Q1 (WQFN-20 4×4×0.75 мм + Z-плата), режим {mode_s}, 1.5 нТл/√Гц.",
                "2. Прецизионные шунты R_SHUNT (0.05%, ±5 ppm/°C): 22 Ом (±20 Гс, 107.36 мВ/Гс) или 250 Ом (±2 Гс НОО, 1.22 В/Гс).",
                "3. Расстояние между сердечниками ≥20.7 мм предотвращает перекрёстные биения 47 кГц; PEEK-кронштейн 90° для оси Z.",
                "4. U3 24-бит ΣΔ АЦП + U4 VREF 2.500 В (совпадает с REFIN) + объединение open-drain OR#/ERROR# + Pt1000.",
            ]
        return [
            f"1. Triad U1_X/Y/Z: 3× TI DRV425-Q1 (WQFN-20 4×4×0.75 mm + Z-board), {mode_en}, 1.5 nT/√Hz noise density.",
            "2. Precision R_SHUNT (0.05%, ±5 ppm/°C): 22 Ω (±20 G, 107.36 mV/G) or 250 Ω (±2 G LEO, 1.22 V/G).",
            "3. Core spacing >=20.7 mm prevents 47 kHz excitation crosstalk; CNC PEEK 90° bracket holds vertical Z-axis PCB.",
            "4. U3 24-bit ΣΔ ADC + U4 2.500 V VREF (shared with REFIN) + wire-OR'd OR#/ERROR# fault monitor + Pt1000.",
        ]
    elif sensor_idx == 5:
        if is_ru:
            return [
                f"1. Датчик U1: PNI RM3100 (MagI2C QFN-28 + 2×Sen-XY + верт. Sen-Z), шина {bus_iface}, REVID = 0x22, ±8.0 Гс.",
                "2. Термопад QFN-28 MagI2C оставить неподключённым (плавающим); 6× R_Bias 121 Ом + R_EXT 33 кОм (~180 кГц LR).",
                "3. Выбираемый Cycle Count: CC=200 (75 LSB/мкТл, 15 нТл RMS), CC=100 (38 LSB/мкТл), CC=50 (20 LSB/мкТл), 24-бит.",
                "4. I2CEN=0: 4-проводный SPI (1 МГц); I2CEN=1: I²C 1 МГц (адрес 0x20–0x23 через SA1/SA0); TID 150 крад, SEL >75.",
            ]
        return [
            f"1. Suite U1: PNI RM3100 (MagI2C QFN-28 + 2×Sen-XY + vert. Sen-Z), {bus_iface} bus, REVID = 0x22, ±8.0 G.",
            "2. Leave MagI2C QFN-28 exposed pad floating/unsoldered; 6× 121 Ω R_Bias + 33 kΩ R_EXT (~180 kHz LR osc).",
            "3. Selectable Cycle Count: CC=200 (75 LSB/µT, 15 nT RMS), CC=100 (38 LSB/µT), CC=50 (20 LSB/µT), 24-bit.",
            "4. I2CEN=0: 4-wire SPI (1 MHz); I2CEN=1: I²C 1 MHz (addr 0x20–0x23 via SA1/SA0); 150 krad TID, SEL >75 MeV.",
        ]
    elif sensor_idx == 6:
        mode_s = "SPI АЦП 24-бит (PGA=64/128)" if bus_iface == "SPI" else "Аналог 3×Дифф."
        mode_en = "24-bit PGA ADC SPI" if bus_iface == "SPI" else "Analog 3×Diff"
        if is_ru:
            return [
                f"1. Триада U1_X/Y/Z: 3× Sensitec AFF755B (SOIC-8 + Z-плата PEEK 90°), режим {mode_s}, 1.194 мВ/В/Гс, 2 нТл.",
                "2. Пассивные AMR-мосты (R_B=2.5 кОм, 10 нВ/√Гц, без КМОП — SEL-иммунитет) подключаются напрямую к PGA ΣΔ АЦП U3.",
                "3. Катушки Flip (Pins 1,8; 3×1.5 Ом) соединены последовательно: Q1 H-Bridge + C_FLIP 10 мкФ дают ±150 мА / 1.5 мкс.",
                "4. Разностный опрос ±Flip подавляет дрейф нуля в 100×; внешний Pt1000 (0, +14.5) компенсирует TC_S = −0.36 %/K.",
            ]
        return [
            f"1. Triad U1_X/Y/Z: 3× Sensitec AFF755B (SOIC-8 + PEEK 90° Z-board), {mode_en}, 1.194 mV/V/G, 2 nT resolution.",
            "2. Passive NiFe AMR bridges (2.5 kΩ, 10 nV/√Hz, zero CMOS — SEL-immune) directly feed U3 24-bit PGA ΣΔ ADC.",
            "3. Flip coils (Pins 1,8; 3×1.5 Ω) wired in series: Q1 H-Bridge + 10 µF C_FLIP drive ±150 mA / 1.5 µs pulses.",
            "4. Dual ±Flip readout suppresses offset drift 100×; external Pt1000 (0, +14.5) compensates TC_S = -0.36 %/K.",
        ]
    else:
        mode_s = "SPI АЦП 24-бит (Ратиометр.)" if bus_iface == "SPI" else "Аналог 3×Дифф."
        mode_en = "Ratiometric 24-bit ADC SPI" if bus_iface == "SPI" else "Analog 3×Diff"
        if is_ru:
            return [
                f"1. Триада U1_X/Y/Z: 3× MDT TMR2905D (DFN8L 3×3 мм + Z-плата PEEK 90°), режим {mode_s}, 55 мВ/В/Гс (~50× AMR!).",
                "2. Ратиометрическая схема: U4 2.500 В питает три моста TMR и опорный вход АЦП U3 — дрейф VREF полностью исключён.",
                "3. Не требует катушек Set/Reset и драйвера Q1 (нулевые ЭМИ-помехи): ток 1.50 мА (SD 5 кОм) или 0.17 мА (BD 45 кОм).",
                "4. Низкий PGA=2 в АЦП U3 обеспечивает запас под ±30 мВ/В смещения нуля; Pt1000 компенсирует TC_S = −1100 ppm/°C.",
            ]
        return [
            f"1. Triad U1_X/Y/Z: 3× MDT TMR2905D (DFN8L 3×3 mm + PEEK 90° Z-board), {mode_en}, 55 mV/V/G (~50× AMR!).",
            "2. Ratiometric topology: U4 2.500 V excites all 3 TMR bridges & U3 ADC VREF — VREF drift cancels identically.",
            "3. Zero Set/Reset coils or Q1 driver (zero EMI pulses): total triad current 1.50 mA (SD 5 kΩ) or 0.17 mA (BD 45 kΩ).",
            "4. Low PGA=2 in U3 24-bit ADC reserves headroom for ±30 mV/V zero offset; Pt1000 compensates TC_S = -1100 ppm/°C.",
        ]


def draw_circuit_schematic(adapter, sensor_idx, bus_iface, lang, w, h):
    """Draw full vector Electrical Circuit Schematic (E3) in active theme palette."""
    adapter.clear()
    sx, sy = w / 1180.0, h / 748.0
    is_ru = (lang == "RU")

    def rx(v): return v * sx
    def ry(v): return v * sy
    def box(x, y, bw, bh, fill, stroke, lw=1.2):
        adapter.rect(rx(x), ry(y), bw * sx, bh * sy, fill, stroke, lw)
    def ln(x1, y1, x2, y2, col, lw=1.3, dashed=False):
        adapter.line(rx(x1), ry(y1), rx(x2), ry(y2), col, lw, dashed)
    def dot(cx, cy, col, r=2.6):
        adapter.circle(rx(cx), ry(cy), r * min(sx, sy), col, col, 0.8)
    def txt(x, y, s, col=None, sz=9.0, bold=False, align="left"):
        adapter.text(rx(x), ry(y), s, FG_WHITE if col is None else col, sz * min(sx, sy), bold, align)
    def resistor(x, y, rw, rh, col=None):
        box(x, y - rh * 0.5, rw, rh, BG_BLACK, FG_LIME if col is None else col, 1.2)
    def cap(cx, cy, horiz=False, col=None):
        c_use = FG_CYAN if col is None else col
        if horiz:
            ln(cx - 3, cy - 8, cx - 3, cy + 8, c_use, 1.6)
            ln(cx + 3, cy - 8, cx + 3, cy + 8, c_use, 1.6)
        else:
            ln(cx - 8, cy - 3, cx + 8, cy - 3, c_use, 1.6)
            ln(cx - 8, cy + 3, cx + 8, cy + 3, c_use, 1.6)

    box(0, 0, 1180, 748, BG_BLACK, BORDER_LIME, 1.0)
    chip_fulls = [
        "ST IIS2MDCTR (±49.152 G)",
        "ST LIS3MDLTR (±4/8/12/16 G)",
        "Honeywell HMC1053 (±6.0 G AMR)",
        "MEMSIC MMC5983MA (±8.0 G 18-bit)",
        "TI 3×DRV425-Q1 (±20/±2 G FLUXGATE)",
        "PNI RM3100 (±8.0 G MAG-INDUCTIVE)",
        "Sensitec 3×AFF755B (±5/±2 G AMR + FLIP)",
        "MDT 3×TMR2905D (±5.0 G MgO TMR 55 mV/V/G)",
    ]
    chip_full = chip_fulls[sensor_idx]
    if sensor_idx in (2, 4, 6, 7):
        if bus_iface == "SPI":
            iface_title = (
                "SPI PGA ADC 24-BIT" if sensor_idx == 6
                else ("SPI RATIOMETRIC ADC 24-BIT" if sensor_idx == 7 else "SPI ADC 24-BIT")
            )
        else:
            iface_title = (
                "ANALOG 3×INA" if sensor_idx == 2
                else ("ANALOG 3×VOUT + VREF" if sensor_idx == 4 else "ANALOG 3×DIFF BRIDGE")
            )
    elif bus_iface == "SPI":
        iface_title = "3-WIRE SPI" if sensor_idx == 0 else ("4-WIRE SPI (1 MHz)" if sensor_idx == 5 else "4-WIRE SPI")
    else:
        iface_title = (
            "I²C 0x1E" if sensor_idx == 0
            else ("I²C 0x1C / 0x1E" if sensor_idx == 1
                  else ("I²C 0x30 (400 kHz)" if sensor_idx == 3 else "I²C 0x20–0x23 (1 MHz)"))
        )

    # Title Banner
    box(16, 12, 1148, 52, BG_PANEL, BORDER_LIME, 1.4)
    t_main = (
        f"ЭЛЕКТРИЧЕСКАЯ ПРИНЦИПИАЛЬНАЯ СХЕМА (Э3) — {chip_full} | ШИНА: {iface_title}"
        if is_ru
        else f"ELECTRICAL CIRCUIT SCHEMATIC (E3) — {chip_full} | INTERFACE: {iface_title}"
    )
    txt(590, 30, t_main, FG_LIME, 10.6, True, "center")
    if sensor_idx == 2:
        t_sub = (
            "Пассивный мост AMR (LCC-16) · 3×ИУ (G=80) · Q1 S/R 0.5 А · 24-бит Σ-Δ АЦП · Pt1000 · БЦВМ КА"
            if is_ru
            else "Passive AMR Triad (LCC-16) · 3×INA (G=80) · Q1 S/R 0.5A · 24-bit Σ-Δ ADC · Pt1000 · S/C OBC"
        )
    elif sensor_idx == 4:
        t_sub = (
            "Триада 3×DRV425-Q1 (X/Y + верт. плата Z PEEK) · 3×R_SHUNT · U4 VREF 2.5В · U3 24-бит АЦП · OR#/ERR#"
            if is_ru
            else "3×DRV425-Q1 Fluxgate Triad (X/Y + PEEK Z-Board) · 3×R_SHUNT · U4 2.5V VREF · U3 24-bit ADC · OR#/ERR#"
        )
    elif sensor_idx == 5:
        t_sub = (
            "MagI2C ASIC (QFN-28) · 2×Sen-XY + верт. Sen-Z (PEEK) · 6×121Ω R_Bias · 33k R_EXT · Pt1000 · БЦВМ КА"
            if is_ru
            else "MagI2C ASIC (QFN-28) · 2×Sen-XY + Vert. Sen-Z (PEEK) · 6×121Ω R_Bias · 33k R_EXT · Pt1000 · S/C OBC"
        )
    elif sensor_idx == 6:
        t_sub = (
            "Триада 3×AFF755B (SOIC-8 + Z-плата PEEK) · Q1 H-Bridge ±150мА Flip · U3 24-бит PGA АЦП · Pt1000 · БЦВМ"
            if is_ru
            else "3×AFF755B AMR Triad (SOIC-8 + PEEK Z-Board) · Q1 H-Bridge ±150mA Flip · U3 24-bit PGA ADC · Pt1000 · OBC"
        )
    elif sensor_idx == 7:
        t_sub = (
            "Триада 3×TMR2905D (DFN8L + Z-плата PEEK) · Ратиометрич. U4 2.500В · U3 24-бит АЦП · Без Q1 Flip · Pt1000"
            if is_ru
            else "3×TMR2905D MgO TMR Triad (DFN8L + PEEK Z-Board) · Ratiometric U4 2.500V · U3 24-bit ADC · Zero Flip · Pt1000"
        )
    else:
        t_sub = (
            "Немагнитная головка (АМг6) · LDO+SEL eFuse · Pt1000 (ADS122C04) · БЦВМ КА (НОО ≤ 800 км, 5 лет)"
            if is_ru
            else "Non-Magnetic Head (AMg6) · LDO+SEL eFuse · Pt1000 (ADS122C04) · S/C OBC (LEO <= 800 km, 5 yr)"
        )
    txt(590, 50, t_sub, FG_CYAN, 8.6, False, "center")

    # 1. Magnetometer Sensor IC U1 + Non-magnetic Decoupling
    box(18, 80, 314, 344, BG_PANEL, BORDER_LIME, 1.4)
    txt(175, 100, "1. МАГНИТОМЕТР U1 (МАГНИТОЧИСТАЯ ЗОНА)" if is_ru else "1. MAGNETOMETER IC U1 (QUIET ZONE)", FG_LIME, 9.5, True, "center")
    box(52, 120, 212, 224, BG_CARD, BORDER_CYAN, 1.4)
    u1_titles = [
        "U1: IIS2MDCTR",
        "U1: LIS3MDLTR",
        "U1: HMC1053",
        "U1: MMC5983MA",
        "U1_X/Y/Z: 3×DRV425",
        "U1: RM3100 MagI2C",
        "U1_X/Y/Z: 3×AFF755B",
        "U1_X/Y/Z: 3×TMR2905D",
    ]
    u1_pkgs = [
        "LGA-12 (2.0×2.0×0.7 мм)",
        "LGA-12L (2.0×2.0×1.0 мм)",
        "LCC-16 (7.11×7.11×3.2 мм)",
        "LGA-16 (3.0×3.0×1.0 мм)",
        "3× WQFN-20 (Шаг ≥20.7 мм)",
        "QFN-28 + Sen-X/Y/Z Coils",
        "3× SOIC-8 (4.9×3.9×1.5 мм)",
        "3× DFN8L (3.0×3.0×0.75 мм)",
    ]
    txt(158, 140, u1_titles[sensor_idx], FG_LIME, 10.0, True, "center")
    txt(158, 158, u1_pkgs[sensor_idx], FG_DIM, 8.0, False, "center")

    c1_sub = "Low-ESR Non-Mag X7R"
    if sensor_idx == 0:
        u1_pins = [
            ("1: SCL/SPC", 184, FG_LIME),
            ("3: CS (0=SPI/1=I2C)", 216, FG_CYAN),
            ("4: SDA/SDI/SDO", 248, FG_LIME),
            ("7: INT/DRDY", 280, FG_WHITE),
            ("9,10: VDD / VDD_IO", 312, FG_CYAN),
        ]
        c1_lbl = "C1 220nF (Pin5-6)"
        c2_lbl = "C2 1.0µF + C3 0.1µF"
    elif sensor_idx == 1:
        u1_pins = [
            ("1: SCL/SPC", 184, FG_LIME),
            ("10: CS (0=SPI/1=I2C)", 212, FG_CYAN),
            ("11: SDA/SDI", 240, FG_LIME),
            ("9: SDO/SA1", 268, FG_CYAN),
            ("8: DRDY (7:TP_INT)", 296, FG_WHITE),
            ("5,6: VDD / VDD_IO", 324, FG_CYAN),
        ]
        c1_lbl = "C1 100nF (Pin4-3)"
        c2_lbl = "C2 1.0µF + C3 100nF"
    elif sensor_idx == 2:
        u1_pins = [
            ("OUT_X+ / OUT_X-", 184, FG_LIME),
            ("OUT_Y+ / OUT_Y-", 212, FG_CYAN),
            ("OUT_Z+ / OUT_Z-", 240, FG_LIME),
            ("SR+ / SR- (4.5Ω)", 268, FG_CYAN),
            ("OFF+ / OFF- Strap", 296, FG_WHITE),
            ("VBRIDGE (+5V / GND)", 324, FG_CYAN),
        ]
        c1_lbl = "C_SR 10µF (1210)"
        c2_lbl = "Q1 Dual MOSFET"
        c1_sub = "0.5A / 2µs S/R Loop"
    elif sensor_idx == 3:
        u1_pins = [
            ("1: SCL/SCK", 184, FG_LIME),
            ("4: SPI_CS (0=SPI)", 212, FG_CYAN),
            ("16: SDA/SDI", 240, FG_LIME),
            ("5: SPI_SDO (4wSPI)", 268, FG_CYAN),
            ("15: INT / DRDY", 296, FG_WHITE),
            ("2,13: VDD / VDD_IO", 324, FG_CYAN),
        ]
        c1_lbl = "C1_CAP 10µF (Pin10)"
        c2_lbl = "C2 1.0µF + C3 0.1µF"
    elif sensor_idx == 4:
        u1_pins = [
            ("11: VOUT_X (Bx)", 184, FG_LIME),
            ("11: VOUT_Y (By)", 212, FG_CYAN),
            ("11: VOUT_Z (Bz)", 240, FG_LIME),
            ("12: REFIN (2.500V)", 268, FG_CYAN),
            ("8,9: OR# / ERROR#", 296, FG_WHITE),
            ("14,17: VDD(+5V)/GND", 324, FG_CYAN),
        ]
        c1_lbl = "3× R_SHUNT 22/250Ω"
        c2_lbl = "CX/CY/CZ 1µF"
        c1_sub = "0.05%, ±5 ppm/°C Foil"
    elif sensor_idx == 5:
        u1_pins = [
            ("1: SCLK / SCL", 184, FG_LIME),
            ("4: SSN / SA0", 212, FG_CYAN),
            ("3: MOSI / SDA", 240, FG_LIME),
            ("2: MISO / SA1", 268, FG_CYAN),
            ("5: DRDY (IRQ)", 296, FG_WHITE),
            ("6: I2CEN (0=SPI)", 324, FG_CYAN),
        ]
        c1_lbl = "6× R_Bias 121Ω (1%)"
        c2_lbl = "C1/C2 0.1 + C3 1µF"
        c1_sub = "R_EXT 33kΩ (180kHz)"
    elif sensor_idx == 6:
        u1_pins = [
            ("2,5: Vout±_X (Diff)", 184, FG_LIME),
            ("2,5: Vout±_Y (Diff)", 212, FG_CYAN),
            ("2,5: Vout±_Z (Diff)", 240, FG_LIME),
            ("1,8: FLIP_X->Y->Z", 268, FG_CYAN),
            ("3,7: TEST COIL (Opt)", 296, FG_WHITE),
            ("6,4: VCC(+5V) / GND", 324, FG_CYAN),
        ]
        c1_lbl = "C_FLIP 10µF (1210)"
        c2_lbl = "Q1 H-Bridge ±150mA"
        c1_sub = "1.5µs Series Flip Loop"
    else:
        u1_pins = [
            ("5,4: V+ / V-_X (Diff)", 184, FG_LIME),
            ("5,4: V+ / V-_Y (Diff)", 212, FG_CYAN),
            ("5,4: V+ / V-_Z (Diff)", 240, FG_LIME),
            ("6: VCC_EX (2.500V)", 268, FG_CYAN),
            ("3: GND (Star AGND)", 296, FG_WHITE),
            ("1,2,7,8: N/A (NoCoil)", 324, FG_DIM),
        ]
        c1_lbl = "C_FX/Y/Z 10nF C0G"
        c2_lbl = "C_EX/Y/Z 100nF"
        c1_sub = "Zero Flip Coil / EMI"

    for p_txt, py, col in u1_pins:
        txt(256, py, p_txt, col, 7.9, True, "right")
        ln(264, py, 332, py, col, 1.4)
        dot(264, py, col, 2.4)

    # Mandatory pulse cap / bias network and VDD decoupling shown below U1
    ln(100, 344, 100, 370, FG_CYAN, 1.3)
    cap(100, 374, False, FG_CYAN)
    ln(100, 378, 100, 404, FG_WHITE, 1.3)
    txt(116, 374, c1_lbl, FG_CYAN, 7.6, True)
    txt(116, 392, c1_sub, FG_DIM, 7.2)

    ln(220, 344, 220, 370, FG_LIME, 1.3)
    cap(220, 374, False, FG_LIME)
    ln(220, 378, 220, 404, FG_WHITE, 1.3)
    txt(234, 374, c2_lbl, FG_LIME, 7.2, True)

    # 2. Local Pt1000 & Power Conditioning
    box(18, 438, 314, 162, BG_PANEL, BORDER_CYAN, 1.3)
    txt(175, 456, "2. ПИТАНИЕ (LDO + SEL) И Pt1000" if is_ru else "2. POWER (LDO + SEL) & Pt1000", FG_CYAN, 9.2, True, "center")
    box(32, 474, 136, 112, BG_CARD, BORDER_CYAN, 1.1)
    if sensor_idx == 2:
        txt(100, 492, "U5: +5.0V LDO", FG_CYAN, 8.8, True, "center")
        txt(100, 510, "+ U4 VREF 2.5V", FG_WHITE, 7.8, False, "center")
        txt(100, 530, "SEL eFuse (50mA)", FG_DIM, 7.6, False, "center")
        txt(100, 548, "C_IN / C_OUT 10µF", FG_DIM, 7.6, False, "center")
        txt(100, 568, "+5V_IN -> VBRIDGE", FG_LIME, 7.8, True, "center")
    elif sensor_idx == 4:
        txt(100, 492, "U2: +5.0V LDO", FG_CYAN, 8.8, True, "center")
        txt(100, 510, "+ SEL eFuse (60mA)", FG_WHITE, 7.8, False, "center")
        txt(100, 530, "C4 4.7µF (IN)", FG_DIM, 7.6, False, "center")
        txt(100, 548, "C5 4.7µF (OUT)", FG_DIM, 7.6, False, "center")
        txt(100, 568, "+5V_IN -> 3×FG+ADC", FG_LIME, 7.6, True, "center")
    elif sensor_idx == 6:
        txt(100, 492, "U2: +5.0V LDO", FG_CYAN, 8.8, True, "center")
        txt(100, 510, "+ SEL eFuse (40mA)", FG_WHITE, 7.8, False, "center")
        txt(100, 530, "C_FLIP 10µF (1210)", FG_DIM, 7.6, False, "center")
        txt(100, 548, "I_bridge ~6 mA (3×)", FG_DIM, 7.6, False, "center")
        txt(100, 568, "+5V -> AMR + Q1", FG_LIME, 7.6, True, "center")
    elif sensor_idx == 7:
        txt(100, 492, "U2: +3.3V LDO", FG_CYAN, 8.8, True, "center")
        txt(100, 510, "+ U4 VREF 2.500V", FG_WHITE, 7.8, False, "center")
        txt(100, 530, "SEL eFuse (20mA)", FG_DIM, 7.6, False, "center")
        txt(100, 548, "SD:1.5mA / BD:0.17mA", FG_DIM, 7.3, False, "center")
        txt(100, 568, "Ratiometric 2.5V", FG_LIME, 7.8, True, "center")
    else:
        txt(100, 492, "U2: +3.3V LDO", FG_CYAN, 8.8, True, "center")
        txt(100, 510, "+ SEL eFuse (30mA)", FG_WHITE, 7.8, False, "center")
        txt(100, 530, "C4 4.7µF (IN)", FG_DIM, 7.6, False, "center")
        txt(100, 548, "C5 4.7µF (OUT)", FG_DIM, 7.6, False, "center")
        txt(100, 568, "+5V_IN -> +3.3V", FG_LIME, 8.0, True, "center")

    box(182, 474, 136, 112, SOFT_GREEN_BOX, BORDER_LIME, 1.1)
    txt(250, 494, "RT1: Pt1000", FG_LIME, 9.0, True, "center")
    txt(250, 516, "0805 Non-Mag", FG_WHITE, 8.0, False, "center")
    txt(250, 538, "842..1330 Ω", FG_CYAN, 8.2, True, "center")
    txt(250, 562, "(-40..+125 °C)" if sensor_idx in (2, 4, 6, 7) else "(-40..+85 °C)", FG_DIM, 7.8, False, "center")

    # 3. Conditioning / Damping / ESD + MDM-9P Wall Feedthrough
    box(352, 80, 274, 520, BG_PANEL, BORDER_WHITE, 1.3)
    if sensor_idx == 2:
        txt(489, 100, "3. 3×INA, S/R, АЦП U3 И J1" if is_ru else "3. 3×INA, S/R, U3 ADC & J1", FG_WHITE, 9.2, True, "center")
        for idx_ch, (cy_a, ch_lbl, col_a) in enumerate([(184, "INA_X (G=80)", FG_LIME), (212, "INA_Y (G=80)", FG_CYAN), (240, "INA_Z (G=80)", FG_LIME)]):
            ln(332, cy_a, 366, cy_a, col_a, 1.4)
            box(366, cy_a - 11, 116, 22, SOFT_BLUE_BOX, col_a, 1.1)
            txt(424, cy_a, ch_lbl, col_a, 7.6, True, "center")
            ln(482, cy_a, 506, cy_a, col_a, 1.4)
        ln(332, 268, 366, 268, FG_CYAN, 1.4)
        box(366, 256, 116, 48, FG_LIME_DARK, FG_LIME, 1.1)
        txt(424, 272, "Q1: S/R Driver", FG_LIME, 8.0, True, "center")
        txt(424, 290, "0.5 A / 2 µs Pulse", FG_WHITE, 7.4, False, "center")
        ln(482, 280, 506, 280, FG_LIME, 1.3)

        box(366, 326, 120, 74, FG_CYAN_DARK if bus_iface == "SPI" else FG_LIME_DARK, FG_CYAN if bus_iface == "SPI" else FG_LIME, 1.1)
        if bus_iface == "SPI":
            txt(426, 344, "U3: 24-bit ΣΔ ADC", FG_CYAN, 8.2, True, "center")
            txt(426, 362, "3-Ch Diff -> SPI", FG_WHITE, 7.6, False, "center")
            txt(426, 380, "VREF = 2.500 V", FG_LIME, 7.6, True, "center")
        else:
            txt(426, 344, "Direct Analog Out", FG_LIME, 8.2, True, "center")
            txt(426, 362, "0.40 V/G (±2.4V)", FG_WHITE, 7.6, False, "center")
            txt(426, 380, "U3 Bypassed", FG_CYAN, 7.6, True, "center")
    elif sensor_idx == 4:
        txt(489, 100, "3. ШУНТЫ, VREF, АЦП U3 И J1" if is_ru else "3. SHUNTS, VREF, U3 ADC & J1", FG_WHITE, 9.2, True, "center")
        box(362, 130, 128, 124, BG_CARD, FG_LIME, 1.2)
        txt(426, 148, "3× R_SHUNT & RC", FG_LIME, 8.0, True, "center")
        txt(426, 168, "22 Ω (±20G, 47kHz)", FG_WHITE, 7.2, False, "center")
        txt(426, 188, "250 Ω (±2G LEO)", FG_CYAN, 7.3, True, "center")
        txt(426, 208, "Vout-Vref=B·12.2·R·4", FG_WHITE, 6.8, False, "center")
        txt(426, 232, "G_AMP = 4 V/V Int.", FG_LIME, 7.3, True, "center")

        box(362, 264, 128, 86, FG_LIME_DARK, FG_LIME, 1.2)
        txt(426, 282, "U4: 2.500V VREF", FG_LIME, 8.0, True, "center")
        txt(426, 302, "MSOP-8 (3 ppm/°C)", FG_WHITE, 7.3, False, "center")
        txt(426, 324, "REFIN + ADC Ref", FG_CYAN, 7.3, True, "center")

        box(362, 360, 128, 104, BG_CARD, FG_CYAN, 1.2)
        txt(426, 378, "U3: 24-bit Σ-Δ ADC", FG_CYAN, 8.0, True, "center")
        txt(426, 398, "LFCSP-32 (4-Ch Diff)", FG_WHITE, 7.3, False, "center")
        txt(426, 418, "Ch1-3: VOUT_X/Y/Z", FG_LIME, 7.3, False, "center")
        txt(426, 438, "Ch4: Pt1000 Temp", FG_LIME, 7.3, False, "center")

        for yw in (184, 212, 240):
            ln(332, yw, 362, yw, FG_CYAN if yw == 212 else FG_LIME, 1.4)
        ln(332, 268, 362, 296, FG_CYAN, 1.4)
        ln(332, 296, 346, 296, FG_WHITE, 1.2, dashed=True)
        ln(346, 296, 346, 355, FG_WHITE, 1.2, dashed=True)
        ln(346, 355, 496, 355, FG_WHITE, 1.2, dashed=True)
        ln(496, 355, 496, 396, FG_WHITE, 1.2, dashed=True)
        ln(496, 396, 506, 396, FG_WHITE, 1.2, dashed=True)
        ln(490, 194, 506, 194, FG_LIME, 1.4)
        ln(490, 412, 506, 270, FG_CYAN, 1.4)
    elif sensor_idx == 6:
        txt(489, 100, "3. FLIP Q1, PGA АЦП U3 И J1" if is_ru else "3. FLIP Q1, PGA ADC U3 & J1", FG_WHITE, 9.2, True, "center")
        for cy_a, ch_lbl, col_a in [(184, "Diff X (5.97mV/G)", FG_LIME), (212, "Diff Y (5.97mV/G)", FG_CYAN), (240, "Diff Z (5.97mV/G)", FG_LIME)]:
            ln(332, cy_a, 366, cy_a, col_a, 1.4)
            box(366, cy_a - 11, 120, 22, SOFT_BLUE_BOX, col_a, 1.1)
            txt(426, cy_a, ch_lbl, col_a, 7.2, True, "center")
            ln(486, cy_a, 506, cy_a, col_a, 1.4)
        ln(332, 268, 366, 268, FG_CYAN, 1.4)
        box(366, 256, 120, 56, FG_LIME_DARK, FG_LIME, 1.2)
        txt(426, 272, "Q1: H-Bridge Flip", FG_LIME, 7.8, True, "center")
        txt(426, 290, "±150 mA / 1.5 µs", FG_WHITE, 7.3, False, "center")
        txt(426, 304, "3×1.5Ω Series", FG_CYAN, 7.0, False, "center")
        ln(486, 282, 506, 282, FG_LIME, 1.3)

        box(366, 326, 120, 74, FG_CYAN_DARK if bus_iface == "SPI" else FG_LIME_DARK, FG_CYAN if bus_iface == "SPI" else FG_LIME, 1.2)
        if bus_iface == "SPI":
            txt(426, 344, "U3: 24-bit PGA ADC", FG_CYAN, 7.8, True, "center")
            txt(426, 362, "PGA=64(±5G)/128(±2G)", FG_WHITE, 6.9, False, "center")
            txt(426, 380, "U4 VREF = 2.500 V", FG_LIME, 7.4, True, "center")
        else:
            txt(426, 344, "Direct Diff Bridges", FG_LIME, 7.8, True, "center")
            txt(426, 362, "5.97 mV/G @ 5V", FG_WHITE, 7.4, False, "center")
            txt(426, 380, "U3 Bypassed", FG_CYAN, 7.4, True, "center")
    elif sensor_idx == 7:
        txt(489, 100, "3. VREF U4, АЦП U3 И J1" if is_ru else "3. VREF U4, U3 ADC & J1", FG_WHITE, 9.2, True, "center")
        for cy_a, ch_lbl, col_a in [(184, "TMR X (137.5mV/G)", FG_LIME), (212, "TMR Y (137.5mV/G)", FG_CYAN), (240, "TMR Z (137.5mV/G)", FG_LIME)]:
            ln(332, cy_a, 366, cy_a, col_a, 1.4)
            box(366, cy_a - 11, 120, 22, SOFT_BLUE_BOX, col_a, 1.1)
            txt(426, cy_a, ch_lbl, col_a, 7.1, True, "center")
            ln(486, cy_a, 506, cy_a, col_a, 1.4)
        ln(332, 268, 366, 280, FG_CYAN, 1.4)
        box(366, 258, 120, 56, FG_LIME_DARK, FG_LIME, 1.2)
        txt(426, 274, "U4: 2.500V VREF", FG_LIME, 7.8, True, "center")
        txt(426, 290, "Ratiometric Excit.", FG_WHITE, 7.2, False, "center")
        txt(426, 304, "No Flip / Zero EMI!", FG_CYAN, 7.0, True, "center")

        box(366, 326, 120, 74, FG_CYAN_DARK if bus_iface == "SPI" else FG_LIME_DARK, FG_CYAN if bus_iface == "SPI" else FG_LIME, 1.2)
        if bus_iface == "SPI":
            txt(426, 344, "U3: 24-bit ΣΔ ADC", FG_CYAN, 7.8, True, "center")
            txt(426, 362, "PGA=2 (Offset Safe)", FG_WHITE, 7.1, False, "center")
            txt(426, 380, "922k LSB/G (Ratiom.)", FG_LIME, 7.1, True, "center")
        else:
            txt(426, 344, "Direct Diff TMR", FG_LIME, 7.8, True, "center")
            txt(426, 362, "±687.5 mV @ ±5 G", FG_WHITE, 7.3, False, "center")
            txt(426, 380, "U3 Bypassed", FG_CYAN, 7.4, True, "center")
    else:
        txt(489, 100, "3. СОГЛАСОВАНИЕ, ESD И РАЗЪЁМ J1" if is_ru else "3. DAMPING, ESD & MDM-9P HARNESS", FG_WHITE, 9.4, True, "center")
        sig_ys = [184, 216, 248, 280] if sensor_idx == 0 else [184, 212, 240, 268, 296]
        for idx_s, sy_p in enumerate(sig_ys):
            col = FG_LIME if idx_s in (0, 2) else (FG_CYAN if idx_s in (1, 3) else FG_WHITE)
            ln(332, sy_p, 376, sy_p, col, 1.4)
            resistor(376, sy_p, 42, 11, col)
            txt(397, sy_p - 12, f"R{idx_s+1} 33Ω" if bus_iface == "SPI" else f"R{idx_s+1} 100Ω", col, 7.2, True, "center")
            ln(418, sy_p, 496, sy_p, col, 1.4)
            dot(496, sy_p, col, 2.4)

        if bus_iface == "I2C":
            box(366, 336, 120, 62, FG_CYAN_DARK, BORDER_CYAN, 1.1)
            txt(426, 354, "I²C Pull-Ups", FG_CYAN, 8.4, True, "center")
            txt(426, 372, "2.7 kΩ -> VDD" if sensor_idx == 3 else "2.2 kΩ -> VDD_IO", FG_WHITE, 7.8, False, "center")
            pull_lbl = (
                "CS -> VDD (Addr 0x30)" if sensor_idx == 3
                else ("I2CEN -> HIGH (1)" if sensor_idx == 5 else "CS -> VDD_IO (1)")
            )
            txt(426, 388, pull_lbl, FG_LIME, 7.3, True, "center")
        else:
            box(366, 336, 120, 62, FG_LIME_DARK, BORDER_LIME, 1.1)
            txt(426, 354, "SPI Mode Active", FG_LIME, 8.4, True, "center")
            txt(426, 372, "3-Wire (I2C_DIS)" if sensor_idx == 0 else "4-Wire SPI", FG_WHITE, 7.8, False, "center")
            txt(426, 388, "f_SCLK <= 1 MHz" if sensor_idx == 5 else "f_SCLK <= 10 MHz", FG_CYAN, 7.6, True, "center")

    # ESD Protection block (for digital chips & passive bridges)
    if sensor_idx != 4:
        box(366, 412, 120, 48, BG_CARD, BORDER_WHITE, 1.0)
        txt(426, 430, "D1..D4: BAV199", FG_WHITE, 8.2, True, "center")
        txt(426, 446, "Low-Cap ESD Guard", FG_DIM, 7.4, False, "center")

    # MDM-9P Connector column
    box(506, 124, 102, 456, BG_CARD, BORDER_LIME, 1.4)
    txt(557, 142, "J1: MDM-9P", FG_LIME, 9.2, True, "center")
    txt(557, 158, "(Non-Mag Al)", FG_CYAN, 7.6, False, "center")
    if sensor_idx == 0:
        j_pins = ["P1 SCL/SPC", "P2 CS", "P3 SDA/SDIO", "P4 INT/DRDY", "P5 NC", "P6 PT1000+", "P7 GND_S", "P8 GND_P", "P9 +5V_IN"]
    elif sensor_idx == 1:
        j_pins = ["P1 SCL/SPC", "P2 CS", "P3 SDI/SDA", "P4 SDO/SA1", "P5 DRDY", "P6 PT1000+", "P7 GND_S", "P8 GND_P", "P9 +5V_IN"]
    elif sensor_idx == 2:
        j_pins = (
            ["P1 SCLK", "P2 CS#", "P3 MOSI", "P4 MISO", "P5 DRDY#", "P6 SR_TRIG", "P7 GND_S", "P8 GND_P", "P9 +5V_IN"]
            if bus_iface == "SPI"
            else ["P1 VOUT_X", "P2 VOUT_Y", "P3 VOUT_Z", "P4 VREF2.5", "P5 PT1000+", "P6 SR_TRIG", "P7 GND_A", "P8 GND_P", "P9 +5V_IN"]
        )
    elif sensor_idx == 3:
        j_pins = ["P1 CS", "P2 SDO", "P3 SCK/SCL", "P4 SDI/SDA", "P5 INT", "P6 PT1000+", "P7 GND_S", "P8 GND_P", "P9 +5V_IN"]
    elif sensor_idx == 4:
        j_pins = (
            ["P1 SCLK", "P2 CS#", "P3 MOSI", "P4 MISO", "P5 DRDY#", "P6 OR#/ERR#", "P7 GND_S", "P8 GND_P", "P9 +5V_IN"]
            if bus_iface == "SPI"
            else ["P1 VOUT_X", "P2 VOUT_Y", "P3 VOUT_Z", "P4 VREF2.5", "P5 PT1000+", "P6 OR#/ERR#", "P7 GND_A", "P8 GND_P", "P9 +5V_IN"]
        )
    elif sensor_idx == 5:
        j_pins = (
            ["P1 SCLK", "P2 SSN/CS#", "P3 MOSI", "P4 MISO", "P5 DRDY", "P6 PT1000+", "P7 GND_S", "P8 GND_P", "P9 +5V_IN"]
            if bus_iface == "SPI"
            else ["P1 SCL", "P2 SA0/SA1", "P3 SDA", "P4 I2CEN", "P5 DRDY", "P6 PT1000+", "P7 GND_S", "P8 GND_P", "P9 +5V_IN"]
        )
    elif sensor_idx == 6:
        j_pins = (
            ["P1 SCLK", "P2 CS#", "P3 MOSI", "P4 MISO", "P5 DRDY#", "P6 FLIP_TRIG", "P7 GND_S", "P8 GND_P", "P9 +5V_IN"]
            if bus_iface == "SPI"
            else ["P1 VX_DIFF", "P2 VY_DIFF", "P3 VZ_DIFF", "P4 VREF2.5", "P5 PT1000+", "P6 FLIP_TRIG", "P7 GND_A", "P8 GND_P", "P9 +5V_IN"]
        )
    else:
        j_pins = (
            ["P1 SCLK", "P2 CS#", "P3 MOSI", "P4 MISO", "P5 DRDY#", "P6 PT1000+", "P7 GND_S", "P8 GND_P", "P9 +5V_IN"]
            if bus_iface == "SPI"
            else ["P1 VX_DIFF", "P2 VY_DIFF", "P3 VZ_DIFF", "P4 VREF2.5", "P5 SYNC#", "P6 PT1000+", "P7 GND_A", "P8 GND_P", "P9 +5V_IN"]
        )

    for jp_i, jp_lbl in enumerate(j_pins):
        jy = 186 + jp_i * 42
        col = FG_LIME if jp_i in (0, 2, 5) else (FG_CYAN if jp_i in (1, 3, 8) else FG_WHITE)
        txt(557, jy, jp_lbl, col, 7.6, True, "center")
        ln(608, jy, 650, jy, col, 1.4)
        dot(650, jy, col, 2.4)

    # Orthogonal L-routed dashed connections for Pt1000+ and +5V_IN
    if sensor_idx == 4:
        ln(318, 526, 426, 526, FG_LIME, 1.3, dashed=True)
        ln(426, 526, 426, 464, FG_LIME, 1.3, dashed=True)
    else:
        ln(318, 526, 492, 526, FG_LIME, 1.3, dashed=True)
        ln(492, 526, 492, 396, FG_LIME, 1.3, dashed=True)
        ln(492, 396, 506, 396, FG_LIME, 1.3, dashed=True)

    ln(168, 568, 498, 568, FG_CYAN, 1.4, dashed=True)
    ln(498, 568, 498, 522, FG_CYAN, 1.4, dashed=True)
    ln(498, 522, 506, 522, FG_CYAN, 1.4, dashed=True)

    # 4. Spacecraft Bay Interface: Isolator / Bus Transceiver + ADS122C04 / Fault Monitor
    box(650, 80, 250, 520, BG_PANEL, BORDER_CYAN, 1.4)
    sec4_title = (
        ("4. ИЗОЛЯТОР И КОНТРОЛЬ OR#/ERR#" if is_ru else "4. ISOLATOR & OR#/ERR# GUARD")
        if sensor_idx == 4
        else ("4. ИНТЕРФЕЙС И АЦП Pt1000 (БОРТ)" if is_ru else "4. BUS ISOLATOR & Pt1000 ADC")
    )
    txt(775, 100, sec4_title, FG_CYAN, 9.2, True, "center")

    box(666, 126, 218, 198, BG_CARD, BORDER_LIME if bus_iface == "SPI" else BORDER_CYAN, 1.3)
    if sensor_idx == 2:
        if bus_iface == "SPI":
            txt(775, 146, "U6: ISO7741 / ADC SPI", FG_LIME, 9.2, True, "center")
            txt(775, 166, "24-bit Signed 3-Ch Data", FG_WHITE, 8.2, False, "center")
            txt(775, 192, "SCLK: 1–4 MHz + DRDY#", FG_CYAN, 7.8, False, "center")
            txt(775, 216, "SR_TRIG: 2 µs Set/Reset", FG_LIME, 8.0, True, "center")
            txt(775, 240, "Set/Reset Diff Cancels Offset", FG_WHITE, 7.6, False, "center")
            txt(775, 270, "Resolution: 120 µG @ 50 Hz", FG_DIM, 7.6, False, "center")
            txt(775, 294, "Galvanic / EMI Isolation", FG_DIM, 7.6, False, "center")
        else:
            txt(775, 146, "OBC 3-Ch Diff ADC Input", FG_CYAN, 9.2, True, "center")
            txt(775, 166, "Analog 0.40 V/G (±2.4 V)", FG_WHITE, 8.2, False, "center")
            txt(775, 194, "Anti-Alias LPF: f_c = 50 Hz", FG_LIME, 8.0, True, "center")
            txt(775, 218, "SR_TRIG GPIO Pulse Driver", FG_WHITE, 7.8, False, "center")
            txt(775, 242, "Bridge R = 1000 Ω (5 V)", FG_CYAN, 7.8, False, "center")
            txt(775, 270, "BW up to 5 MHz native", FG_DIM, 7.6, False, "center")
            txt(775, 294, "Zero Active CMOS in Die", FG_LIME, 7.6, True, "center")
    elif sensor_idx == 4:
        if bus_iface == "SPI":
            txt(775, 146, "U6: ISO7741 / ADC SPI", FG_LIME, 9.2, True, "center")
            txt(775, 166, "4-Wire SPI (24-bit ADC)", FG_WHITE, 8.2, False, "center")
            txt(775, 192, "SCLK: 1–10 MHz (Mode 3)", FG_CYAN, 7.8, False, "center")
            txt(775, 216, "CS#: Active Low + DRDY#", FG_WHITE, 7.8, False, "center")
            txt(775, 240, "3×24-bit + Pt1000 Frame", FG_LIME, 8.0, True, "center")
            txt(775, 270, "1.5 nT/√Hz Noise Floor", FG_DIM, 7.6, False, "center")
            txt(775, 294, "Galvanic / EMI Isolation", FG_DIM, 7.6, False, "center")
        else:
            txt(775, 146, "OBC 16/24-bit ADC Mux", FG_CYAN, 9.0, True, "center")
            txt(775, 166, "3× Fluxgate VOUT - VREF", FG_WHITE, 8.0, False, "center")
            txt(775, 194, "107.4 mV/G or 1.22 V/G", FG_LIME, 8.0, True, "center")
            txt(775, 218, "VREF Mid-Scale: 2.500 V", FG_WHITE, 7.8, False, "center")
            txt(775, 242, "BW: 47 kHz (22Ω) / 16 kHz", FG_CYAN, 7.8, False, "center")
            txt(775, 270, "1.5 nT/√Hz Noise Floor", FG_LIME, 7.8, True, "center")
            txt(775, 294, "Shielded Twisted Pairs", FG_DIM, 7.6, False, "center")
    elif sensor_idx == 6:
        if bus_iface == "SPI":
            txt(775, 146, "U6: ISO7741 / PGA SPI", FG_LIME, 9.2, True, "center")
            txt(775, 166, "24-bit Signed 3-Ch PGA", FG_WHITE, 8.2, False, "center")
            txt(775, 192, "PGA=64 (±5G) / 128 (±2G)", FG_CYAN, 7.8, False, "center")
            txt(775, 216, "FLIP_TRIG: ±150mA / 1.5µs", FG_LIME, 7.8, True, "center")
            txt(775, 240, "±Flip Cancels Offset 100×", FG_WHITE, 7.6, False, "center")
            txt(775, 270, "Resolution: 2.0 nT @ 50 Hz", FG_DIM, 7.6, False, "center")
            txt(775, 294, "Zero CMOS -> SEL-Immune", FG_LIME, 7.6, True, "center")
        else:
            txt(775, 146, "OBC 3-Ch Diff PGA Input", FG_CYAN, 9.0, True, "center")
            txt(775, 166, "3× AFF755B 5.97 mV/G", FG_WHITE, 8.0, False, "center")
            txt(775, 194, "R_B = 2.5 kΩ (10 nV/√Hz)", FG_LIME, 7.8, True, "center")
            txt(775, 218, "FLIP_TRIG GPIO -> Q1", FG_WHITE, 7.8, False, "center")
            txt(775, 242, "BW up to 1 MHz Native", FG_CYAN, 7.8, False, "center")
            txt(775, 270, "TC_S = -0.36 %/K (Pt1000)", FG_DIM, 7.6, False, "center")
            txt(775, 294, "Shielded Twisted Pairs", FG_DIM, 7.6, False, "center")
    elif sensor_idx == 7:
        if bus_iface == "SPI":
            txt(775, 146, "U6: ISO7741 / ADC SPI", FG_LIME, 9.2, True, "center")
            txt(775, 166, "24-bit Ratiometric SPI", FG_WHITE, 8.2, False, "center")
            txt(775, 192, "SEN = 55 mV/V/G (~50× AMR)", FG_CYAN, 7.6, False, "center")
            txt(775, 216, "SD 1.50mA / BD 0.17mA!", FG_LIME, 8.0, True, "center")
            txt(775, 240, "V_EXC == V_REF = 2.500 V", FG_WHITE, 7.6, False, "center")
            txt(775, 270, "Noise < 2 nT/√Hz @ 1 Hz", FG_DIM, 7.6, False, "center")
            txt(775, 294, "Zero Flip Pulses / Zero EMI", FG_LIME, 7.6, True, "center")
        else:
            txt(775, 146, "OBC 3-Ch Diff ADC Input", FG_CYAN, 9.0, True, "center")
            txt(775, 166, "3× TMR2905D 137.5 mV/G", FG_WHITE, 8.0, False, "center")
            txt(775, 194, "±687.5 mV @ ±5 G Linear", FG_LIME, 7.8, True, "center")
            txt(775, 218, "Ratiometric 2.500 V Ref", FG_WHITE, 7.8, False, "center")
            txt(775, 242, "Max Exposure: 4,000 G", FG_CYAN, 7.8, False, "center")
            txt(775, 270, "TC_S = -1100 ppm/°C", FG_DIM, 7.6, False, "center")
            txt(775, 294, "Zero CMOS -> SEL-Immune", FG_LIME, 7.6, True, "center")
    elif bus_iface == "SPI":
        txt(775, 146, "U3: ISO7741 / SPI Buffer", FG_LIME, 9.2, True, "center")
        txt(775, 166, "3-Wire BiDir SDIO" if sensor_idx == 0 else "4-Wire Full-Duplex SPI", FG_WHITE, 8.2, False, "center")
        txt(775, 192, "SCLK: <= 1 MHz (Mode 0)" if sensor_idx == 5 else "SCLK: 1–10 MHz (SPI Mode 3)", FG_CYAN, 7.8, False, "center")
        txt(775, 216, "SSN#: Active Low (I2CEN=0)" if sensor_idx == 5 else "CS#: Active Low (0 = SPI)", FG_WHITE, 7.8, False, "center")
        txt(775, 240, "DRDY/INT -> EXTI Interrupt", FG_LIME, 8.0, True, "center")
        burst_txt = "7-byte Burst (18b)" if sensor_idx == 3 else ("9-byte Burst (0xA4, 24b)" if sensor_idx == 5 else "6-byte Burst Read")
        txt(775, 270, burst_txt, FG_DIM, 7.6, False, "center")
        txt(775, 294, "Galvanic / EMI Isolation", FG_DIM, 7.6, False, "center")
    else:
        txt(775, 146, "U3: TI ISO1540 (I²C Isolator)", FG_CYAN, 9.2, True, "center")
        txt(775, 166, "BiDir SDA / SCL Isolation", FG_WHITE, 8.2, False, "center")
        addr_s = (
            "7-bit Addr: 0x1E (Fixed)" if sensor_idx == 0
            else ("7-bit Addr: 0x1C / 0x1E" if sensor_idx == 1
                  else ("7-bit Addr: 0x30 (Fixed)" if sensor_idx == 3 else "7-bit Addr: 0x20–0x23"))
        )
        txt(775, 194, addr_s, FG_LIME, 8.2, True, "center")
        txt(775, 218, "Speed: 400 kHz / 1 MHz" if sensor_idx == 5 else "Speed: 400 kHz Fast-Mode", FG_WHITE, 7.8, False, "center")
        txt(775, 242, "Pull-ups: 2.7 kΩ" if sensor_idx == 3 else "Pull-ups: 2.2 kΩ + ESD", FG_CYAN, 7.8, False, "center")
        txt(775, 270, "DRDY/INT -> EXTI Interrupt", FG_LIME, 8.0, True, "center")
        txt(775, 294, "Bus Recovery: 9× SCL Clocks", FG_DIM, 7.6, False, "center")

    box(666, 344, 218, 152, SOFT_TEAL_BOX, BORDER_LIME, 1.3)
    if sensor_idx == 4:
        txt(775, 364, "DRV425 Fault & Degauss", FG_LIME, 9.0, True, "center")
        txt(775, 384, "OR# (Overrange) Open-Drain", FG_WHITE, 7.6, False, "center")
        txt(775, 408, "ERROR# (Core > 3.6 mT)", FG_CYAN, 7.8, True, "center")
        txt(775, 430, "Auto Degauss on Power-Up", FG_LIME, 7.8, True, "center")
        txt(775, 452, "10 kΩ Pull-up -> +3.3V OBC", FG_WHITE, 7.6, False, "center")
        txt(775, 474, "Zero Hysteresis Fluxgate", FG_DIM, 7.6, False, "center")
    else:
        txt(775, 364, "U4: TI ADS122C04 (24-bit)", FG_LIME, 9.2, True, "center")
        txt(775, 384, "Ratiometric Pt1000 Channel", FG_WHITE, 8.0, False, "center")
        txt(775, 408, "IDAC1 = 250 µA -> R_REF 2.49k", FG_CYAN, 7.8, True, "center")
        txt(775, 430, "R_REF (0.05%, 5 ppm/°C) -> Pt1000", FG_WHITE, 7.5, False, "center")
        txt(775, 452, "I²C Addr: 0x40 + CRC-16", FG_LIME, 8.0, True, "center")
        txt(775, 474, "Thermal Calib: ±0.05 °C", FG_DIM, 7.6, False, "center")

    box(666, 510, 218, 76, BG_CARD, BORDER_CYAN, 1.2)
    txt(775, 530, "U5: S/C +5V LCL Switch", FG_CYAN, 8.8, True, "center")
    txt(775, 550, "FB1 600Ω + 10 µF + SEL Trip", FG_WHITE, 7.8, False, "center")
    lcl_txt = (
        "I_nom ~18 mA | Trip 50 mA" if sensor_idx == 2
        else ("I_nom ~23 mA | Trip 60 mA" if sensor_idx == 4
              else ("I_nom ~8 mA | Trip 40 mA" if sensor_idx == 6
                    else ("I_nom ~0.5..2 mA | Trip 20 mA" if sensor_idx == 7
                          else "I_nom < 2.5 mA | Trip 30 mA")))
    )
    txt(775, 570, lcl_txt, FG_LIME, 7.8, True, "center")

    # Bus lines to MCU
    for py_m, col_m in [(180, FG_LIME), (220, FG_CYAN), (260, FG_WHITE), (410, FG_LIME), (545, FG_CYAN)]:
        ln(900, py_m, 956, py_m, col_m, 1.5)
        dot(956, py_m, col_m, 2.6)

    # 5. Spacecraft OBC / ADCS MCU
    box(956, 80, 206, 520, BG_PANEL, BORDER_LIME, 1.4)
    txt(1059, 102, "5. БЦВМ / СОС КА" if is_ru else "5. S/C ADCS OBC", FG_LIME, 10.0, True, "center")
    txt(1059, 122, "STM32 / 1906ВМ / FPGA", FG_CYAN, 8.6, True, "center")
    obc_line2_ru = (
        "• Импульс SET/RESET (Q1)" if sensor_idx == 2
        else ("• Монитор OR#/ERROR#" if sensor_idx == 4
              else ("• Тест катушек BIST (0x33)" if sensor_idx == 5
                    else ("• Разностный ±Flip (Q1)" if sensor_idx == 6
                          else ("• Ратиометр. вычитание V0" if sensor_idx == 7 else "• Set/Reset или Auto_SR"))))
    )
    obc_line2_en = (
        "• Dual SET/RESET Pulse" if sensor_idx == 2
        else ("• Monitor OR#/ERROR#" if sensor_idx == 4
              else ("• Coil BIST Self-Test (0x33)" if sensor_idx == 5
                    else ("• Dual ±Flip Readout (Q1)" if sensor_idx == 6
                          else ("• Ratiometric Zero Calib." if sensor_idx == 7 else "• Set/Reset or Auto_SR"))))
    )
    obc_items = (
        [
            "• Опрос B(x,y,z) @ 20 Гц",
            obc_line2_ru,
            "• Калибровка Hard/Soft-Iron",
            "• Компенсация TCOff / TCSo",
            "• Модель IGRF-14 на орбите",
            "• B-dot демпфирование (МТК)",
            "• Контроль DF / насыщения",
            "• Защита SEL (перезапуск U5)",
        ]
        if is_ru
        else [
            "• Sample B(x,y,z) @ 20 Hz",
            obc_line2_en,
            "• Hard/Soft-Iron Calibration",
            "• Thermal Drift Comp.",
            "• Onboard IGRF-14 Reference",
            "• B-dot Detumbling (MTQ)",
            "• Saturation / DF Guard",
            "• SEL Power-Cycle Watchdog",
        ]
    )
    for oi, otxt in enumerate(obc_items):
        txt(968, 162 + oi * 46, otxt, FG_WHITE if oi % 2 == 0 else FG_CYAN, 8.2, oi in (0, 2, 5))

    # Bottom Engineering Design Notes Box
    box(18, 614, 1144, 122, BG_PANEL, BORDER_LIME, 1.2)
    txt(32, 634, f"КЛЮЧЕВЫЕ ПРИНЦИПЫ СХЕМЫ Э3 ({u1_titles[sensor_idx]} + Pt1000):" if is_ru else f"KEY E3 CIRCUIT DESIGN PRINCIPLES ({u1_titles[sensor_idx]} + Pt1000):", FG_LIME, 9.6, True)
    for idx_n, n_txt in enumerate(get_e3_notes(sensor_idx, bus_iface, lang)):
        txt(32, 656 + idx_n * 20, n_txt, FG_WHITE if idx_n % 2 == 0 else FG_CYAN, 8.5, False)


# =============================================================================
# BILINGUAL TECHNICAL SPECIFICATIONS DATASET (8 MAGNETOMETERS)
# =============================================================================
SPEC_ROW_KEYS = {
    "RU": [
        ("classification", "Класс и назначение"),
        ("sensor_ic", "Микросхема и корпус"),
        ("full_scale", "Диапазон измерения (FS)"),
        ("sensitivity", "Чувствительность и АЦП"),
        ("noise", "Шум (RMS) и нелинейность"),
        ("offset_temp", "Смещение нуля и дрейф"),
        ("odr_power", "Частота (ODR) и ток"),
        ("interfaces", "Интерфейсы"),
        ("registers", "Регистры / ID / S/R"),
        ("passives", "Обязат. обвязка и Pt1000"),
        ("disturbance", "Стойкость к внеш. полю (DF / M_EF)"),
        ("mechanics", "Корпус, разъём, НОО 5 лет"),
    ],
    "EN": [
        ("classification", "Class & Role"),
        ("sensor_ic", "Sensor IC & Package"),
        ("full_scale", "Dynamic Range (FS)"),
        ("sensitivity", "Sensitivity & Resolution"),
        ("noise", "RMS Noise & Nonlinearity"),
        ("offset_temp", "Zero-Gauss Offset & Drift"),
        ("odr_power", "ODR / BW & Current"),
        ("interfaces", "Interfaces"),
        ("registers", "Registers / ID / S/R"),
        ("passives", "External Caps & Pt1000"),
        ("disturbance", "Disturbance / Max Field"),
        ("mechanics", "Housing, Harness & LEO 5 yr"),
    ],
}

SENSOR_TECH_SPECS = {
    "RU": [
        {
            "idx": 0,
            "short_name": "1. ST IIS2MDCTR",
            "full_name": "1. STMicroelectronics IIS2MDCTR — 3-осевой магнитометр (±49.152 Гс)",
            "model_code": "MAG-IIS2MDC-3D (DocID030986)",
            "values": {
                "classification": "Трёхосевой магнитометр КА высокого динамич. диапазона (устойчив к МТК)",
                "sensor_ic": "STMicroelectronics IIS2MDCTR, LGA-12 (2.00 × 2.00 × 0.70 мм, шаг 0.50 мм)",
                "full_scale": "Фиксированный ±49.152 Гс (±4915.2 мкТл); не насыщается рядом с МТК",
                "sensitivity": "Фиксированная 1.500 мГс/LSB (0.150 мкТл/LSB, 666.67 LSB/Гс), 16-бит",
                "noise": "3.0 мГс RMS (HR + LPF / OFF_CANC), 4.5 мГс (без LPF); ±7% допуск So",
                "offset_temp": "±60 мГс (с OFF_CANC), TCOff ±0.3 мГс/°C, TCSo ±0.03%/°C; встроен. T: 8 LSB/°C",
                "odr_power": "10 / 20 / 50 / 100 Гц (до 150 Гц LP); 100 мкА (HR 10 Гц), 1.13 мА (100 Гц)",
                "interfaces": "I²C (до 3.4 МГц, фикс. адрес 0x1E) или 3-проводный SPI (до 10 МГц)",
                "registers": "WHO_AM_I (4Fh)=0x40; OFFSET (45h–4Ah); CFG_A/B/C (60h–62h); OUT (68h–6Dh)",
                "passives": "C1 = 220 нФ (ESR ≤ 200 мОм, Pin 5–6), C2 = 1 мкФ, C3 = 0.1 мкФ + Pt1000 (0805)",
                "disturbance": "Максимальное внешнее поле M_EF = 10 000 Гс (1 Тл) без деградации; авто SET/RESET",
                "mechanics": "АМг6 60×38×18.5 мм (стенки 4.8 мм TID), плата 36×28 мм, MDM-9P, −40…+85 °C",
            },
        },
        {
            "idx": 1,
            "short_name": "2. ST LIS3MDLTR",
            "full_name": "2. STMicroelectronics LIS3MDLTR — 3-осевой магнитометр (±4/8/12/16 Гс)",
            "model_code": "MAG-LIS3MDL-3D (DS9463 Rev 7)",
            "values": {
                "classification": "Трёхосевой магнитометр КА высокого разрешения для точной ориентации на НОО",
                "sensor_ic": "STMicroelectronics LIS3MDLTR, LGA-12L (2.00 × 2.00 × 1.00 мм, шаг 0.50 мм)",
                "full_scale": "Выбираемый FS[1:0]: ±4 Гс (НОО), ±8 Гс, ±12 Гс, ±16 Гс",
                "sensitivity": "6842 (±4 Гс: 0.146 мГс/LSB = 14.6 нТл!), 3421 (±8), 2281 (±12), 1711 (±16) LSB/Гс",
                "noise": "3.2 мГс (X,Y) / 4.1 мГс (Z) в режиме UHP; нелинейность ±0.12 %FS",
                "offset_temp": "±1 Гс (калибр. регистрами 05h–0Ah, Rev 7); встроен. датчик T: 8 LSB/°C (TEMP_EN)",
                "odr_power": "0.625…80 Гц (FAST_ODR до 155 Гц UHP / 1000 Гц LP); 270 мкА (UHP 20 Гц)",
                "interfaces": "4-проводный SPI (10 МГц, по умолч.) / 3-wire (SIM=1) или I²C 400 кГц (0x1C/0x1E)",
                "registers": "WHO_AM_I (0Fh)=0x3D; OFFSET (05h–0Ah); CTRL1–5 (20h–24h); OUT (28h–2Dh)",
                "passives": "C1 = 100 нФ (Pin 4–3), C2 = 1 мкФ, C3 = 100 нФ, TP_INT + Pt1000 (0805)",
                "disturbance": "Порог возмущения DF = 50 Гс (деградация нуля); макс. поле M_EF = 1 000 Гс",
                "mechanics": "100% унифицир. корпус АМг6 60×38×18.5 мм, плата 36×28 мм, MDM-9P, −40…+85 °C",
            },
        },
        {
            "idx": 2,
            "short_name": "3. HMC1053",
            "full_name": "3. Honeywell HMC1053 — пассивный 3-осевой AMR-магнитометр (±6 Гс)",
            "model_code": "MAG-HMC1053-3D (900249 Rev E)",
            "values": {
                "classification": "Радиационно-стойкий пассивный 3-осевой AMR-мост (без КМОП в кристалле, SEL-иммун.)",
                "sensor_ic": "Honeywell HMC1053, керамический LCC-16 (7.11 × 7.11 × 3.20 мм, шаг 1.27 мм)",
                "full_scale": "±6.0 Гс (±600 мкТл), питание моста Vbridge = 1.8…20 В (ном. 5.0 В)",
                "sensitivity": "1.0 мВ/В/Гс (5 мВ/Гс @ 5 В) -> 3×INA (G=80) -> 24-бит АЦП (1.342M LSB/Гс)",
                "noise": "50 нВ/√Гц @ 1 кГц; разрешение 120 мкГс (12 нТл @ 50 Гц); нелин. 0.1/0.5/1.8 %FS",
                "offset_temp": "±1.25 мВ/В (с Set/Reset дрейф нуля ±10 ppm/°C!); TCSo −0.06 %/°C; −40…+125 °C",
                "odr_power": "Полоса DC…5 МГц (до АЦП); 3 моста по 1000 Ом (~15 мА @ 5 В) + импульс S/R 0.5 А / 2 мкс",
                "interfaces": "Аналоговые дифф. выходы 3×INA (0.40 В/Гс) или цифровой 24-бит ΣΔ АЦП (SPI)",
                "registers": "Пассивный AMR; обмотка Set/Reset 4.5 Ом (Q1 MOSFET) + Offset Strap 15 Ом",
                "passives": "3×INA MSOP-8 + RG, Q1 Dual MOSFET, C_SR 10 мкФ (1210), U3 ADC24, U4 2.5V VREF, Pt1000",
                "disturbance": "DF = 20 Гс (восстанавливается импульсом S/R 0.5 А / 2 мкс); M_EF = 10 000 Гс",
                "mechanics": "Увеличенный АМг6 72×54×18.5 мм, плата 48×44 мм (6× M2 Ti), MDM-9P, −40…+125 °C",
            },
        },
        {
            "idx": 3,
            "short_name": "4. MMC5983MA",
            "full_name": "4. MEMSIC MMC5983MA — 18-битный 3-осевой AMR-магнитометр (±8 Гс)",
            "model_code": "MAG-MMC5983MA-3D (Rev A)",
            "values": {
                "classification": "Сверхмалошумящий 18-битный 3-осевой AMR-магнитометр КА со встроенным SET/RESET",
                "sensor_ic": "MEMSIC MMC5983MA, LGA-16 (3.00 × 3.00 × 1.00 мм, шаг 0.50 мм, Pin 1 +X/+Y)",
                "full_scale": "Фиксированный ±8.0 Гс (±800 мкТл), беззнаковый формат (ноль 131072 / 32768)",
                "sensitivity": "18-бит: 16384 LSB/Гс (0.0625 мГс/LSB = 6.25 нТл!) или 16-бит: 4096 LSB/Гс",
                "noise": "0.4 мГс RMS (BW=00, 100 Гц); нелинейность 0.1 %FS; гистерезис 0.01 %FS; курс ±0.5°",
                "offset_temp": "Дрейф нуля ±3 мГс (−40…+105 °C) с Auto SET/RESET; Tout (0x07): −75…+125 °C (0.8 °C/LSB)",
                "odr_power": "BW 100/200/400/800 Гц, CMM до 1000 Гц; ток 100 мкА (7 Гц) / 0.5 мА (100 Гц)",
                "interfaces": "4-проводный SPI (до 10 МГц) или I²C Fast 400 кГц (фиксированный адрес 0x30)",
                "registers": "Product ID1 (2Fh)=0x30; X/Y/Zout (00h–06h); Tout (07h); Status (08h); Ctrl0–3 (09h–0Ch)",
                "passives": "C1_CAP = 10 мкФ (1206 Low-ESR на Pin 10), C2 = 1 мкФ, C3 = 0.1 мкФ + Pt1000 (0805)",
                "disturbance": "Встроенный SET/RESET (500 нс) снимает возмущение DF > 10 Гс; M_EF = 10 000 Гс",
                "mechanics": "100% унифицир. корпус АМг6 60×38×18.5 мм, плата 36×28 мм, MDM-9P, −40…+105 °C",
            },
        },
        {
            "idx": 4,
            "short_name": "5. TI 3×DRV425",
            "full_name": "5. Texas Instruments 3×DRV425-Q1 — Интегральная феррозондовая триада (±20/±2 Гс)",
            "model_code": "MAG-DRV425-3D (SBOS988A, Apr 2020)",
            "values": {
                "classification": "Прецизионный замкнутый феррозондовый (Fluxgate) магнитометр КА без гистерезиса",
                "sensor_ic": "3× TI DRV425-Q1, WQFN-20 (4.00 × 4.00 × 0.75 мм), X/Y на осн. плате + Z на верт. плате",
                "full_scale": "Задаётся шунтом R_SHUNT: 22 Ом -> ±20 Гс (±2 мТл) | 250 Ом -> ±2 Гс (±200 мкТл НОО)",
                "sensitivity": "G=12.2 мА/мТл, G_AMP=4: 107.36 мВ/Гс (22 Ом) или 1.22 В/Гс (250 Ом) -> АЦП 24-бит",
                "noise": "1.5 нТл/√Гц (17 нТл RMS @ 0.1–10 Гц); нелинейность ±0.1%, точность усиления ±0.04%",
                "offset_temp": "Смещение ±2 мкТл (макс. ±8 мкТл), дрейф ±5 нТл/°C, TC усиления ±7 ppm/°C",
                "odr_power": "Полоса до 47 кГц (BSEL=1); Iq = 7 мА/чип (~21 мА триада @ 5 В) + I_comp 1.22 мА/Гс",
                "interfaces": "Бортовой 24-бит Σ-Δ АЦП U3 (4-wire SPI + OR#/ERROR#) или 3×аналоговых выхода VOUT",
                "registers": "Аналоговый выход VOUT−VREFIN; флаги перегрузки OR# и ошибки ERROR# (open-drain)",
                "passives": "3× R_SHUNT (0.05%, ±5 ppm/°C), U3 АЦП 24-бит, U4 2.5В VREF, кронштейн PEEK 90°, Pt1000",
                "disturbance": "Устойчив к сильным полям; встроенное размагничивание при старте, ERROR# > 3.6 мТл",
                "mechanics": "АМг6 72×54×25.5 мм (шаг ядер ≥20.7 мм против биений 47 кГц), PEEK-стойка Z, −40…+125 °C",
            },
        },
        {
            "idx": 5,
            "short_name": "6. PNI RM3100",
            "full_name": "6. PNI RM3100 — 3-осевой магнито-индуктивный магнитометр (±8 Гс, 24-бит)",
            "model_code": "MAG-RM3100-3D (Doc 1017252 V15.0)",
            "values": {
                "classification": "Космический магнито-индуктивный магнитометр (наследие NASA/UMich: 150 крад TID)",
                "sensor_ic": "PNI MagI2C ASIC (QFN-28 4×4×0.85 мм) + 2×Sen-XY (12.5×3 мм) + верт. Sen-Z (5.5×5.5×12.6 мм)",
                "full_scale": "±8.0 Гс (±800 мкТл), линейная зона ±2.0 Гс (±200 мкТл), без ферромагнитного гистерезиса",
                "sensitivity": "Выбор CC: 75 LSB/мкТл (CC=200, 13 нТл), 38 (CC=100, 26 нТл), 20 (CC=50, 50 нТл), 24-бит",
                "noise": "15 нТл RMS (CC=200), 20 нТл (CC=100), 30 нТл (CC=50); плотность 1.2 нТл/√Гц, лин. 0.5%",
                "offset_temp": "Гистерезис 15 нТл; дрейф компенсируется по Pt1000; нет требования импульсов Set/Reset",
                "odr_power": "До 146 Гц (CC=200) / 283 Гц (CC=100) / 533 Гц (CC=50); 260 мкА (1 ось @ 24 Гц), 1 мкА сон",
                "interfaces": "4-проводный SPI до 1 МГц (I2CEN=0) или I²C до 1 МГц (I2CEN=1, адрес 0x20–0x23)",
                "registers": "REVID (36h)=0x22; POLL (00h); CMM (01h); CCX/Y/Z (04h–09h); TMRC (0Bh); MX–MZ (24h–2Ch); BIST (33h)",
                "passives": "6× R_Bias 121 Ом (1%), R_EXT 33 кОм (180 кГц LR), C1–C3, PEEK башня Sen-Z, Pt1000",
                "disturbance": "Нет перемагничивания пермаллоя (в отличие от AMR); стойкость TID 150 крад, SEL > 75 МэВ",
                "mechanics": "АМг6 68×50×24.5 мм, плата 44×40 мм, PEEK-седла Sen-X/Y и башня Sen-Z, MDM-9P, −40…+85 °C",
            },
        },
        {
            "idx": 6,
            "short_name": "7. Sensitec 3×AFF755B",
            "full_name": "7. Sensitec 3×AFF755B — Ультрамалошумящая пассивная AMR-триада + Flip (±5/±2 Гс)",
            "model_code": "MAG-AFF755B-3D (AFF755B.DSE.07, Mar 2024)",
            "values": {
                "classification": "Прецизионный радиационно-стойкий пассивный AMR-магнитометр (без КМОП -> нет SEL)",
                "sensor_ic": "3× Sensitec AFF755B, SOIC-8 (4.90 × 3.90 × 1.50 мм, шаг 1.27 мм), X/Y на осн. плате + Z на верт.",
                "full_scale": "Рабочий ±5.0 Гс (±400 А/м), ультралинейная зона НОО ±2.0 Гс (±160 А/м, PGA=128)",
                "sensitivity": "15.0 мВ/В/(кА/м) = 1.194 мВ/В/Гс (5.97 мВ/Гс @ 5 В) -> 24-бит PGA АЦП (2 нТл @ 50 Гц)",
                "noise": "10 нВ/√Гц (f > 100 Гц), B_RES = 2.0 нТл (0.02 мГс); лин. 0.15% (±80 А/м) / 0.8% (±240 А/м)",
                "offset_temp": "±0.5 мВ/В; TC_Voff ±1 мкВ/В/К (снижается в 100× методом ±Flip!); TC_S −0.36%/К (по Pt1000)",
                "odr_power": "Полоса 1 МГц; R_B = 2.5 кОм (~6 мА триада @ 5 В); Flip-катушка 1.5 Ом, импульс ±150 мА / 1–2 мкс",
                "interfaces": "Бортовой 24-бит PGA Σ-Δ АЦП U3 (4-wire SPI + FLIP_TRIG) или 3×дифф. выхода мостов",
                "registers": "Пассивный мост (без регистров); синхронное перемагничивание 3×Flip последовательно через Q1",
                "passives": "Q1 H-мост Flip + C_FLIP 10 мкФ (1210) + R_FLIP, U3 АЦП 24-бит, U4 2.5В VREF, PEEK 90°, Pt1000",
                "disturbance": "Встроенная Flip-катушка (изоляция ±250 В) полностью восстанавливает домен после >20 Гс; тест-катушка",
                "mechanics": "Унифицир. АМг6 72×54×25.5 мм, плата 48×44 мм + Z-плата на PEEK 90° (шаг ≥20.5 мм), −40…+125 °C",
            },
        },
        {
            "idx": 7,
            "short_name": "8. MDT 3×TMR2905D",
            "full_name": "8. MDT 3×TMR2905D — Сверхчувствительная пассивная TMR-триада (±5 Гс, 55 мВ/В/Гс)",
            "model_code": "MAG-TMR2905-3D (TMR2905 V2.0.2)",
            "values": {
                "classification": "Сверхчувствительный малопотребляющий пассивный TMR-магнитометр (MgO-барьер, без SEL и без Flip)",
                "sensor_ic": "3× MDT TMR2905D, DFN8L (3.00 × 3.00 × 0.75 мм, шаг 0.65 мм), X/Y на осн. плате + Z на верт.",
                "full_scale": "Линейный ±5.0 Гс (±500 мкТл), насыщение B_SAT = ±10 Гс; без катушки Set/Reset",
                "sensitivity": "55 мВ/В/Гс (45–65; в ~50× выше AMR!) -> 137.5 мВ/Гс @ рациометр. 2.5 В -> 24-бит АЦП (PGA=2)",
                "noise": "< 2 нТл/√Гц @ 1 Гц (0.020 мГс SD / 0.024 мГс BD); нелинейность 2 %FS, гистерезис ≤ 0.2 Гс (±2 Гс)",
                "offset_temp": "Смещение ±30 мВ/В; TC_S −1100 ppm/°C, TC_RB −500 ppm/°C (рациометр. питание VREF + Pt1000)",
                "odr_power": "Вариант SD (5 кОм): 1.50 мА триада | Вариант BD (45 кОм): всего 0.17 мА триада @ 2.5 В!",
                "interfaces": "Бортовой 24-бит Σ-Δ АЦП U3 (4-wire SPI + SYNC) или 3×дифф. выхода мостов (±687.5 мВ)",
                "registers": "Пассивный TMR-мост (без регистров и без драйвера Flip); прямое подключение к 24-бит АЦП U3",
                "passives": "RC-фильтры C_FX/Y/Z, U4 2.5В VREF (общий для питания мостов и АЦП), U3 АЦП 24-бит, PEEK 90°, Pt1000",
                "disturbance": "Макс. внешнее поле 4 000 Гс (0.4 Тл) без разрушения; нулевое потребление на размагничивание",
                "mechanics": "Унифицир. АМг6 72×54×25.5 мм, плата 48×44 мм + Z-плата на PEEK 90° (шаг ≥20.7 мм), −40…+125 °C",
            },
        },
    ],
    "EN": [
        {
            "idx": 0,
            "short_name": "1. ST IIS2MDCTR",
            "full_name": "1. STMicroelectronics IIS2MDCTR — 3-Axis Magnetometer (±49.152 G)",
            "model_code": "MAG-IIS2MDC-3D (DocID030986)",
            "values": {
                "classification": "High-dynamic-range spacecraft 3-axis magnetometer (MTQ-resilient)",
                "sensor_ic": "STMicroelectronics IIS2MDCTR, LGA-12 (2.00 × 2.00 × 0.70 mm, 0.50 mm pitch)",
                "full_scale": "Fixed ±49.152 gauss (±4915.2 µT); immune to MTQ saturation",
                "sensitivity": "Fixed 1.500 mG/LSB (0.150 µT/LSB, 666.67 LSB/G), 16-bit signed",
                "noise": "3.0 mG RMS (HR + LPF / OFF_CANC), 4.5 mG (no LPF); ±7% So tolerance",
                "offset_temp": "±60 mG (w/ OFF_CANC), TCOff ±0.3 mG/°C, TCSo ±0.03%/°C; int. T: 8 LSB/°C",
                "odr_power": "10 / 20 / 50 / 100 Hz (150 Hz LP); 100 µA (HR 10 Hz), 1.13 mA (100 Hz)",
                "interfaces": "I²C (up to 3.4 MHz, fixed addr 0x1E) or 3-wire SPI (up to 10 MHz)",
                "registers": "WHO_AM_I (4Fh)=0x40; OFFSET (45h–4Ah); CFG_A/B/C (60h–62h); OUT (68h–6Dh)",
                "passives": "C1 = 220 nF (ESR <= 200 mΩ, Pin 5–6), C2 = 1 µF, C3 = 0.1 µF + Pt1000 (0805)",
                "disturbance": "Max exposed field M_EF = 10,000 G (1 T) w/o damage; built-in SET/RESET",
                "mechanics": "AMg6 60×38×18.5 mm (4.8 mm TID walls), 36×28 mm PCB, MDM-9P, -40..+85 °C",
            },
        },
        {
            "idx": 1,
            "short_name": "2. ST LIS3MDLTR",
            "full_name": "2. STMicroelectronics LIS3MDLTR — 3-Axis Magnetometer (±4/8/12/16 G)",
            "model_code": "MAG-LIS3MDL-3D (DS9463 Rev 7)",
            "values": {
                "classification": "High-resolution selectable-range spacecraft LEO attitude magnetometer",
                "sensor_ic": "STMicroelectronics LIS3MDLTR, LGA-12L (2.00 × 2.00 × 1.00 mm, 0.50 mm pitch)",
                "full_scale": "Selectable FS[1:0]: ±4 G (LEO), ±8 G, ±12 G, ±16 G",
                "sensitivity": "6842 (±4 G: 0.146 mG/LSB = 14.6 nT!), 3421 (±8), 2281 (±12), 1711 (±16) LSB/G",
                "noise": "3.2 mG (X,Y) / 4.1 mG (Z) in UHP mode; ±0.12 %FS nonlinearity",
                "offset_temp": "±1 G (calibratable via regs 05h–0Ah, Rev 7); int. T: 8 LSB/°C (TEMP_EN)",
                "odr_power": "0.625..80 Hz (FAST_ODR 155 Hz UHP / 1000 Hz LP); 270 µA (UHP 20 Hz)",
                "interfaces": "4-wire SPI (10 MHz default) / 3-wire (SIM=1) or I²C 400 kHz (0x1C / 0x1E)",
                "registers": "WHO_AM_I (0Fh)=0x3D; OFFSET (05h–0Ah); CTRL1–5 (20h–24h); OUT (28h–2Dh)",
                "passives": "C1 = 100 nF (Pin 4–3), C2 = 1 µF, C3 = 100 nF, TP_INT + Pt1000 (0805)",
                "disturbance": "Disturbance threshold DF = 50 G (offset shifts); max field M_EF = 1,000 G",
                "mechanics": "100% unified AMg6 60×38×18.5 mm housing, 36×28 mm PCB, MDM-9P, -40..+85 °C",
            },
        },
        {
            "idx": 2,
            "short_name": "3. HMC1053",
            "full_name": "3. Honeywell HMC1053 — Passive 3-Axis AMR Magnetometer (±6 G)",
            "model_code": "MAG-HMC1053-3D (900249 Rev E)",
            "values": {
                "classification": "Radiation-tolerant passive 3-axis NiFe AMR bridge triad (zero CMOS, SEL-immune)",
                "sensor_ic": "Honeywell HMC1053, ceramic LCC-16 (7.11 × 7.11 × 3.20 mm, 1.27 mm pitch)",
                "full_scale": "±6.0 gauss (±600 µT), bridge supply Vbridge = 1.8..20 V (5.0 V nom.)",
                "sensitivity": "1.0 mV/V/G (5 mV/G @ 5 V) -> 3×INA (G=80) -> 24-bit ADC (1.342M LSB/G)",
                "noise": "50 nV/√Hz @ 1 kHz; 120 µG resolution (12 nT @ 50 Hz); 0.1/0.5/1.8 %FS lin.",
                "offset_temp": "±1.25 mV/V (±10 ppm/°C offset w/ Set/Reset); TCSo -0.06 %/°C; -40..+125 °C",
                "odr_power": "DC..5 MHz native BW; 3× 1000 Ω bridges (~15 mA @ 5 V) + 0.5 A / 2 µs S/R pulse",
                "interfaces": "Differential analog 3×INA (0.40 V/G) or onboard 24-bit ΣΔ ADC (SPI)",
                "registers": "Passive AMR; 4.5 Ω Set/Reset strap (Q1 MOSFET) + 15 Ω Offset strap",
                "passives": "3×INA MSOP-8 + RG, Q1 Dual MOSFET, C_SR 10 µF (1210), U3 ADC24, U4 2.5V VREF, Pt1000",
                "disturbance": "DF = 20 G (cleared by 0.5 A / 2 µs S/R pulse); max field M_EF = 10,000 G",
                "mechanics": "Extended AMg6 72×54×18.5 mm, 48×44 mm PCB (6× M2 Ti), MDM-9P, -40..+125 °C",
            },
        },
        {
            "idx": 3,
            "short_name": "4. MMC5983MA",
            "full_name": "4. MEMSIC MMC5983MA — 18-Bit 3-Axis AMR Magnetometer (±8 G)",
            "model_code": "MAG-MMC5983MA-3D (Rev A)",
            "values": {
                "classification": "Ultra-low-noise 18-bit spacecraft AMR magnetometer with built-in SET/RESET",
                "sensor_ic": "MEMSIC MMC5983MA, LGA-16 (3.00 × 3.00 × 1.00 mm, 0.50 mm pitch, Pin 1 +X/+Y)",
                "full_scale": "Fixed ±8.0 gauss (±800 µT), unsigned output (null 131072 / 32768)",
                "sensitivity": "18-bit: 16384 LSB/G (0.0625 mG/LSB = 6.25 nT!) or 16-bit: 4096 LSB/G",
                "noise": "0.4 mG RMS (BW=00, 100 Hz); 0.1 %FS lin.; 0.01 %FS hysteresis; ±0.5° heading",
                "offset_temp": "±3 mG null drift (-40..+105 °C) w/ Auto SET/RESET; Tout (0x07): -75..+125 °C",
                "odr_power": "BW 100/200/400/800 Hz, CMM up to 1000 Hz; 100 µA (7 Hz) / 0.5 mA (100 Hz)",
                "interfaces": "4-wire SPI (up to 10 MHz) or I²C Fast 400 kHz (fixed 7-bit addr 0x30)",
                "registers": "Product ID1 (2Fh)=0x30; X/Y/Zout (00h–06h); Tout (07h); Status (08h); Ctrl0–3 (09h–0Ch)",
                "passives": "C1_CAP = 10 µF (1206 Low-ESR on Pin 10), C2 = 1 µF, C3 = 0.1 µF + Pt1000 (0805)",
                "disturbance": "Built-in SET/RESET (500 ns) clears DF > 10 G disturbance; M_EF = 10,000 G",
                "mechanics": "100% unified AMg6 60×38×18.5 mm housing, 36×28 mm PCB, MDM-9P, -40..+105 °C",
            },
        },
        {
            "idx": 4,
            "short_name": "5. TI 3×DRV425",
            "full_name": "5. Texas Instruments 3×DRV425-Q1 — Integrated Fluxgate Triad (±20/±2 G)",
            "model_code": "MAG-DRV425-3D (SBOS988A, Apr 2020)",
            "values": {
                "classification": "Precision closed-loop integrated fluxgate spacecraft triad (zero hysteresis)",
                "sensor_ic": "3× TI DRV425-Q1, WQFN-20 (4.00 × 4.00 × 0.75 mm), X/Y on main PCB + Z on vertical board",
                "full_scale": "Set by external R_SHUNT: 22 Ω -> ±20 G (±2 mT) | 250 Ω -> ±2 G (±200 µT LEO)",
                "sensitivity": "G=12.2 mA/mT, G_AMP=4: 107.36 mV/G (22 Ω) or 1.22 V/G (250 Ω) -> 24-bit ADC",
                "noise": "1.5 nT/√Hz (17 nT rms @ 0.1–10 Hz); ±0.1% linearity, ±0.04% gain accuracy",
                "offset_temp": "±2 µT typ offset (±8 µT max), ±5 nT/°C offset drift, ±7 ppm/°C gain drift",
                "odr_power": "Up to 47 kHz BW (BSEL=1); Iq = 7 mA/IC (~21 mA triad @ 5V) + I_comp 1.22 mA/G",
                "interfaces": "On-board 24-bit Σ-Δ ADC U3 (4-wire SPI + OR#/ERROR#) or 3×Analog VOUT channels",
                "registers": "Analog VOUT−VREFIN; open-drain Overrange (OR#) & Fluxgate Error (ERROR#) flags",
                "passives": "3× R_SHUNT (0.05%, ±5 ppm/°C), U3 24-bit ADC, U4 2.5V VREF, CNC PEEK 90° bracket, Pt1000",
                "disturbance": "Built-in power-up degauss; high-field recovery; ERROR# asserts above 3.6 mT",
                "mechanics": "AMg6 72×54×25.5 mm (core pitch >=20.7 mm vs 47 kHz beats), PEEK Z-bracket, -40..+125 °C",
            },
        },
        {
            "idx": 5,
            "short_name": "6. PNI RM3100",
            "full_name": "6. PNI RM3100 — 3-Axis Magneto-Inductive Magnetometer (±8 G, 24-bit)",
            "model_code": "MAG-RM3100-3D (Doc 1017252 V15.0)",
            "values": {
                "classification": "Flight-proven magneto-inductive suite (NASA/UMich heritage: 150 krad TID)",
                "sensor_ic": "PNI MagI2C ASIC (QFN-28 4×4×0.85 mm) + 2×Sen-XY (12.5×3 mm) + vert. Sen-Z (5.5×5.5×12.6 mm)",
                "full_scale": "±8.0 G (±800 µT), linear regime ±2.0 G (±200 µT), no AMR permalloy flip upset",
                "sensitivity": "Selectable CC: 75 LSB/µT (CC=200, 13 nT), 38 (CC=100, 26 nT), 20 (CC=50, 50 nT), 24-bit",
                "noise": "15 nT RMS (CC=200), 20 nT (CC=100), 30 nT (CC=50); 1.2 nT/√Hz noise density, 0.5% lin.",
                "offset_temp": "15 nT hysteresis; zero Set/Reset pulse overhead; Pt1000 thermal compensation",
                "odr_power": "Up to 146 Hz (CC=200) / 283 Hz (CC=100) / 533 Hz (CC=50); 260 µA (1-ax @ 24 Hz), 1 µA idle",
                "interfaces": "4-wire SPI up to 1 MHz (I2CEN=0) or I²C up to 1 MHz (I2CEN=1, addr 0x20–0x23)",
                "registers": "REVID (36h)=0x22; POLL (00h); CMM (01h); CCX/Y/Z (04h–09h); TMRC (0Bh); MX–MZ (24h–2Ch); BIST (33h)",
                "passives": "6× R_Bias 121 Ω (1%), R_EXT 33 kΩ (180 kHz LR), C1–C3, bolted PEEK Sen-Z tower, Pt1000",
                "disturbance": "Immune to AMR domain flip; flight-tested 150 krad (Si) TID, SEL-free > 75 MeV·cm²/mg",
                "mechanics": "AMg6 68×50×24.5 mm, 44×40 mm PCB, PEEK Sen-X/Y saddles & Sen-Z tower, MDM-9P, -40..+85 °C",
            },
        },
        {
            "idx": 6,
            "short_name": "7. Sensitec 3×AFF755B",
            "full_name": "7. Sensitec 3×AFF755B — Ultra-Low-Noise Passive AMR Triad + Flip (±5/±2 G)",
            "model_code": "MAG-AFF755B-3D (AFF755B.DSE.07, Mar 2024)",
            "values": {
                "classification": "Ultra-low-noise rad-hard passive AMR Wheatstone bridge triad (zero CMOS -> SEL-immune)",
                "sensor_ic": "3× Sensitec AFF755B, SOIC-8 (4.90 × 3.90 × 1.50 mm, 1.27 mm pitch), X/Y main PCB + vert. Z",
                "full_scale": "Operating ±5.0 G (±400 A/m), ultra-linear LEO zone ±2.0 G (±160 A/m, PGA=128)",
                "sensitivity": "15.0 mV/V/(kA/m) = 1.194 mV/V/G (5.97 mV/G @ 5V) -> 24-bit PGA ADC (2 nT @ 50 Hz)",
                "noise": "10 nV/√Hz (f > 100 Hz), B_RES = 2.0 nT (0.02 mG); lin. 0.15% (±80 A/m) / 0.8% (±240 A/m)",
                "offset_temp": "±0.5 mV/V; TC_Voff ±1 µV/V/K (cut 100× by ±Flip readout!); TC_S -0.36%/K (Pt1000 comp)",
                "odr_power": "1 MHz bridge BW; R_B = 2.5 kΩ (~6 mA triad @ 5V); Flip coil 1.5 Ω, ±150 mA / 1–2 µs pulse",
                "interfaces": "On-board 24-bit PGA Σ-Δ ADC U3 (4-wire SPI + FLIP_TRIG) or 3×Diff Analog bridge outputs",
                "registers": "Passive bridge (no internal regs); 3× series flip coils driven by Q1 H-bridge via FLIP_TRIG",
                "passives": "Q1 H-bridge Flip + C_FLIP 10 µF (1210) + R_FLIP, U3 24-bit ADC, U4 2.5V VREF, PEEK 90°, Pt1000",
                "disturbance": "Integrated flip coil (±250 V isolation) restores domain after >20 G; on-chip test coil (Pins 3,7)",
                "mechanics": "Unified AMg6 72×54×25.5 mm, 48×44 mm PCB + PEEK 90° Z-board (pitch >=20.5 mm), -40..+125 °C",
            },
        },
        {
            "idx": 7,
            "short_name": "8. MDT 3×TMR2905D",
            "full_name": "8. MDT 3×TMR2905D — Ultra-High-Sensitivity Passive TMR Triad (±5 G, 55 mV/V/G)",
            "model_code": "MAG-TMR2905-3D (TMR2905 V2.0.2)",
            "values": {
                "classification": "Ultra-high-sensitivity low-power passive MgO TMR triad (zero CMOS -> SEL-immune, no flip)",
                "sensor_ic": "3× MDT TMR2905D, DFN8L (3.00 × 3.00 × 0.75 mm, 0.65 mm pitch), X/Y main PCB + vert. Z",
                "full_scale": "Linear ±5.0 G (±500 µT), saturation B_SAT = ±10 G; zero Set/Reset coil overhead",
                "sensitivity": "55 mV/V/G (45–65; ~50× higher than AMR!) -> 137.5 mV/G @ ratiometric 2.5V -> 24-bit ADC",
                "noise": "< 2 nT/√Hz @ 1 Hz (0.020 mG SD / 0.024 mG BD); 2 %FS nonlinearity, hyst. <= 0.2 G (±2 G)",
                "offset_temp": "±30 mV/V offset; TC_S -1100 ppm/°C, TC_RB -500 ppm/°C (ratiometric VREF + Pt1000 comp)",
                "odr_power": "SD variant (5 kΩ): 1.50 mA triad | BD variant (45 kΩ): ultra-low 0.17 mA triad @ 2.5 V!",
                "interfaces": "On-board 24-bit Σ-Δ ADC U3 (4-wire SPI + SYNC) or 3×Diff Analog bridge outputs (±687.5 mV)",
                "registers": "Passive TMR bridge (no internal regs, no flip driver); direct ratiometric input to 24-bit ADC",
                "passives": "EMI caps C_FX/Y/Z, U4 2.5V VREF (shared bridge & ADC ref), U3 24-bit ADC, PEEK 90°, Pt1000",
                "disturbance": "Max exposure 4,000 G (0.4 T) without damage; zero demagnetization pulse current spikes",
                "mechanics": "Unified AMg6 72×54×25.5 mm, 48×44 mm PCB + PEEK 90° Z-board (pitch >=20.7 mm), -40..+125 °C",
            },
        },
    ],
}


def get_sensor_tech_specs(lang):
    key = "RU" if lang == "RU" else "EN"
    return SPEC_ROW_KEYS[key], SENSOR_TECH_SPECS[key]


# =============================================================================
# FULL PURE-BLACK VECTOR PDF REPORT EXPORTER
# =============================================================================
def export_full_pdf_report(
    pdf_path, active_idx, lat_deg, yaw_deg, tilt_deg, b_mag_gauss, temp_c,
    lang, bus_iface="SPI", lis3_fs_idx=0, mmc_res_idx=0, drv_shunt_idx=0, rm_cc_idx=0,
    aff_pga_idx=0, tmr_var_idx=0
):
    prev_theme = CURRENT_THEME
    set_active_theme("dark")
    try:
        _render_full_pdf_report(
            pdf_path, active_idx, lat_deg, yaw_deg, tilt_deg, b_mag_gauss, temp_c,
            lang, bus_iface, lis3_fs_idx, mmc_res_idx, drv_shunt_idx, rm_cc_idx,
            aff_pga_idx, tmr_var_idx
        )
    finally:
        set_active_theme(prev_theme)


def _render_full_pdf_report(
    pdf_path, active_idx, lat_deg, yaw_deg, tilt_deg, b_mag_gauss, temp_c,
    lang, bus_iface="SPI", lis3_fs_idx=0, mmc_res_idx=0, drv_shunt_idx=0, rm_cc_idx=0,
    aff_pga_idx=0, tmr_var_idx=0
):
    ttf = _find_system_ttf()
    if ttf is None:
        raise RuntimeError("System TrueType font (Arial/SegoeUI/DejaVuSans) not found.")

    pdf = VectorUnicodePDF(ttf)
    is_ru = (lang == "RU")
    res = simulate_magnetometer(
        active_idx, lat_deg, yaw_deg, tilt_deg, b_mag_gauss, temp_c,
        lis3_fs_idx, mmc_res_idx, drv_shunt_idx, rm_cc_idx, aff_pga_idx, tmr_var_idx
    )
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def rgb_lime(): return (0.518, 1.0, 0.0)
    def rgb_cyan(): return (0.220, 0.741, 0.973)

    page_counter = [0]

    def next_page_with_header(title_str):
        page_counter[0] += 1
        pdf.new_page()
        pdf.fill_rgb(0.03, 0.05, 0.06)
        pdf.stroke_rgb(*rgb_lime())
        pdf.line_w(1.2)
        pdf.rect(24, 18, 547, 42, fill=True, stroke=True)
        pdf.fill_rgb(*rgb_lime())
        pdf.text(34, 36, title_str, size=10.0)
        pdf.fill_rgb(*rgb_cyan())
        sub = (
            f"Автор: {APP_AUTHOR} ({APP_EMAIL_1}) | v{APP_VERSION} | {ts} | Стр. {page_counter[0]}"
            if is_ru
            else f"Author: {APP_AUTHOR} ({APP_EMAIL_1}) | v{APP_VERSION} | {ts} | Page {page_counter[0]}"
        )
        pdf.text(34, 51, sub, size=7.6)

    # PAGE 1: SIMULATION SUMMARY & LIVE TELEMETRY
    next_page_with_header(
        "ИНЖЕНЕРНЫЙ ОТЧЁТ: СИМУЛЯТОР МАГНИТОМЕТРОВ КА (8 МОДЕЛЕЙ)"
        if is_ru
        else "ENGINEERING REPORT: SPACECRAFT MAGNETOMETER SIMULATOR (8 MODELS)"
    )

    pdf.fill_rgb(0.04, 0.06, 0.07)
    pdf.stroke_rgb(*rgb_cyan())
    pdf.line_w(1.0)
    pdf.rect(24, 76, 547, 186, fill=True, stroke=True)
    pdf.fill_rgb(*rgb_lime())
    pdf.text(34, 96, "ПАРАМЕТРЫ СИМУЛЯЦИИ И РЕЗУЛЬТАТЫ РАСЧЁТА" if is_ru else "SIMULATION PARAMETERS & COMPUTED RESULTS", size=10.0)

    mg_str = f"{res['mg_per_lsb']:.4f}" if res["mg_per_lsb"] < 0.01 else f"{res['mg_per_lsb']:.3f}"
    if active_idx in (2, 4, 6, 7):
        if bus_iface == "SPI":
            bus_str = "SPI ADC 24-bit"
        elif active_idx == 2:
            bus_str = "Analog 3×INA"
        elif active_idx == 4:
            bus_str = "Analog 3×VOUT"
        else:
            bus_str = "Analog 3×Diff"
    else:
        bus_str = bus_iface
    kv_rows = [
        ("Активный датчик:" if is_ru else "Active Sensor:", TEXTS[lang]["sensors"][active_idx]),
        ("Шина / Диапазон:" if is_ru else "Interface / FS:", f"{bus_str} | ±{res['fs_gauss']:g} G ({mg_str} mG/LSB) | ID={res['who_am_i']}"),
        ("Орбита и ориентация:" if is_ru else "Orbit & Attitude:", f"λ={lat_deg:+.1f}°, ψ={yaw_deg:+.1f}°, θ={tilt_deg:+.1f}°, |B|_in={b_mag_gauss:.2f} G (LEO nom {res['b_leo_nom']:.2f} G)"),
        ("Измеренный вектор B:" if is_ru else "Measured Vector B:", f"Bx={res['bx_meas']*1000:+.1f} mG, By={res['by_meas']*1000:+.1f} mG, Bz={res['bz_meas']*1000:+.1f} mG"),
        ("Модуль и углы:" if is_ru else "Magnitude & Angles:", f"|B|={res['b_meas_mag']:.4f} G ({res['b_meas_mag']*100:.2f} µT) | Heading={res['hdg_meas']:+.2f}° | Dip I={res['inc_meas']:+.2f}°"),
        ("Погрешность / Темп.:" if is_ru else "Error & Thermal:", f"ΔB={res['err_b_mg']:.2f} mG | Δψ={res['err_hdg']:+.3f}° | T={temp_c:+.1f} °C (Pt1000={res['r_pt']:.2f} Ω)"),
        ("Режим работы:" if is_ru else "Operating Zone:", res["status"]),
    ]
    for idx_r, (k_s, v_s) in enumerate(kv_rows):
        yr = 118 + idx_r * 20
        pdf.fill_rgb(*rgb_cyan())
        pdf.text(34, yr, k_s, size=8.6)
        pdf.fill_rgb(1.0, 1.0, 1.0)
        pdf.text(168, yr, v_s, size=8.4)

    # Telemetry bars panel
    pdf.fill_rgb(0.04, 0.06, 0.07)
    pdf.stroke_rgb(*rgb_lime())
    pdf.line_w(1.0)
    pdf.rect(24, 274, 547, 244, fill=True, stroke=True)
    pdf.fill_rgb(*rgb_lime())
    pdf.text(34, 294, "ПОКАЗАНИЯ РЕГИСТРОВ И ТЕЛЕМЕТРИИ" if is_ru else "REGISTER COUNTS & TELEMETRY CHANNELS", size=10.0)

    for ci, (cname, cval, creg, cfrac, bipolar, sat) in enumerate(res["channels"]):
        cy = 312 + ci * 34
        pdf.fill_rgb(1.0, 1.0, 1.0)
        pdf.text(34, cy + 10, cname, size=8.4)
        pdf.fill_rgb(*rgb_lime())
        pdf.text(175, cy + 10, cval, size=8.4)
        pdf.fill_rgb(*rgb_cyan())
        pdf.text(452, cy + 10, creg, size=8.0)
        pdf.fill_rgb(0.08, 0.12, 0.14)
        pdf.stroke_rgb(0.28, 0.36, 0.40)
        pdf.line_w(0.6)
        pdf.rect(34, cy + 16, 405, 10, fill=True, stroke=True)
        if bipolar:
            mid = 34 + 202.5
            pdf.stroke_rgb(0.7, 0.8, 0.85)
            pdf.line(mid, cy + 15, mid, cy + 27)
            f_c = max(-1.0, min(1.0, cfrac))
            bw = abs(f_c) * 201.0
            bx0 = mid if f_c >= 0 else mid - bw
            pdf.fill_rgb(1.0, 1.0, 1.0) if sat else (pdf.fill_rgb(*rgb_lime()) if f_c >= 0 else pdf.fill_rgb(*rgb_cyan()))
            if bw > 1.0:
                pdf.rect(bx0, cy + 17, bw, 8, fill=True, stroke=False)
        else:
            f_c = max(0.0, min(1.0, cfrac))
            pdf.fill_rgb(1.0, 1.0, 1.0) if sat else pdf.fill_rgb(*rgb_cyan())
            if f_c > 0.005:
                pdf.rect(35, cy + 17, 403.0 * f_c, 8, fill=True, stroke=False)

    # Architecture comparison summary box (all 8 models)
    pdf.fill_rgb(0.04, 0.06, 0.07)
    pdf.stroke_rgb(*rgb_cyan())
    pdf.rect(24, 528, 547, 294, fill=True, stroke=True)
    pdf.fill_rgb(*rgb_lime())
    pdf.text(34, 544, "ОБЗОР ВОСЬМИ АРХИТЕКТУР МАГНИТОМЕТРОВ КА" if is_ru else "EIGHT SPACECRAFT MAGNETOMETER ARCHITECTURES OVERVIEW", size=9.2)
    notes_p1 = (
        [
            ("1. ST IIS2MDCTR (MAG-IIS2MDC-3D, 60×38 мм)",
             "Фикс. ±49.152 Гс (1.5 мГс/LSB), шум 3.0 мГс, OFF_CANC, M_EF=10 000 Гс, 3-wire SPI / I²C 0x1E. Устойчив к МТК."),
            ("2. ST LIS3MDLTR (MAG-LIS3MDL-3D, 60×38 мм)",
             "Выбираемый ±4/±8/±12/±16 Гс; на ±4 Гс — 6842 LSB/Гс (14.6 нТл/LSB), 4-wire SPI / I²C 0x1C/0x1E, DF=50 Гс."),
            ("3. Honeywell HMC1053 (MAG-HMC1053-3D, 72×54 мм)",
             "Пассивный 3-осевой AMR-мост (LCC-16, без КМОП — SEL-иммунитет), ±6 Гс, 3×INA + Q1 S/R + 24-бит АЦП, 120 мкГс."),
            ("4. MEMSIC MMC5983MA (MAG-MMC5983MA-3D, 60×38 мм)",
             "18-битный AMR (±8 Гс, 16384 LSB/Гс = 6.25 нТл/LSB), 0.4 мГс RMS, встроенный SET/RESET (10 мкФ), SPI / I²C 0x30."),
            ("5. TI 3×DRV425-Q1 (MAG-DRV425-3D, 72×54×25.5 мм)",
             "Интегральный замкнутый феррозонд (X/Y + верт. плата Z на PEEK), R_SHUNT 22Ω (±20 Гс) / 250Ω (±2 Гс), 1.5 нТл/√Гц."),
            ("6. PNI RM3100 (MAG-RM3100-3D, 68×50×24.5 мм)",
             "Магнито-индуктивный (MagI2C + Sen-X/Y/Z в PEEK), ±8 Гс, 24-бит, CC=200/100/50 (до 15 нТл), 150 крад TID, SPI/I²C."),
            ("7. Sensitec 3×AFF755B (MAG-AFF755B-3D, 72×54×25.5 мм)",
             "Пассивная AMR-триада SOIC-8 (SEL-иммун., PEEK 90° Z), ±5/±2 Гс (PGA 64/128), 2 нТл, H-мост Flip ±150 мА + 24-бит АЦП."),
            ("8. MDT 3×TMR2905D (MAG-TMR2905-3D, 72×54×25.5 мм)",
             "Пассивная MgO TMR-триада DFN8L (55 мВ/В/Гс, ±5 Гс, без Flip), SD (1.5 мА) / BD (0.17 мА @ 2.5В), <2 нТл/√Гц, 24-бит АЦП."),
        ]
        if is_ru
        else [
            ("1. ST IIS2MDCTR (MAG-IIS2MDC-3D, 60×38 mm)",
             "Fixed ±49.152 G (1.5 mG/LSB), 3.0 mG RMS, OFF_CANC, M_EF=10,000 G, 3-wire SPI / I²C 0x1E. Immune to MTQ saturation."),
            ("2. ST LIS3MDLTR (MAG-LIS3MDL-3D, 60×38 mm)",
             "Selectable ±4/±8/±12/±16 G; at ±4 G delivers 6842 LSB/G (14.6 nT/LSB), 4-wire SPI / I²C 0x1C/0x1E, DF=50 G."),
            ("3. Honeywell HMC1053 (MAG-HMC1053-3D, 72×54 mm)",
             "Passive 3-axis NiFe AMR bridge (LCC-16, zero CMOS — SEL-immune), ±6 G, 3×INA + Q1 S/R + 24-bit ADC, 120 µG."),
            ("4. MEMSIC MMC5983MA (MAG-MMC5983MA-3D, 60×38 mm)",
             "18-bit AMR (±8 G, 16384 LSB/G = 6.25 nT/LSB), 0.4 mG RMS, built-in SET/RESET (10 µF CAP), 4-wire SPI / I²C 0x30."),
            ("5. TI 3×DRV425-Q1 (MAG-DRV425-3D, 72×54×25.5 mm)",
             "Closed-loop fluxgate triad (X/Y + PEEK vertical Z board), R_SHUNT 22Ω (±20 G) / 250Ω (±2 G LEO), 1.5 nT/√Hz."),
            ("6. PNI RM3100 (MAG-RM3100-3D, 68×50×24.5 mm)",
             "Magneto-inductive (MagI2C + PEEK Sen-X/Y/Z), ±8 G, 24-bit, CC=200/100/50 (15 nT RMS), 150 krad TID, SPI/I²C."),
            ("7. Sensitec 3×AFF755B (MAG-AFF755B-3D, 72×54×25.5 mm)",
             "Passive SOIC-8 AMR triad (SEL-immune, PEEK 90° Z), ±5/±2 G (PGA 64/128), 2 nT res, ±150 mA Flip H-bridge + 24-bit ADC."),
            ("8. MDT 3×TMR2905D (MAG-TMR2905-3D, 72×54×25.5 mm)",
             "Passive MgO TMR DFN8L triad (55 mV/V/G, ±5 G, no flip), SD (1.5 mA) / BD (0.17 mA @ 2.5V), <2 nT/√Hz + 24-bit ADC."),
        ]
    )
    yn = 558
    for h_s, b_s in notes_p1:
        pdf.fill_rgb(*rgb_cyan())
        pdf.text(34, yn, h_s, size=7.0)
        pdf.fill_rgb(0.92, 0.96, 0.98)
        yl = yn + 8.8
        for wln in pdf.wrap_text(b_s, 520, size=6.3)[:2]:
            pdf.text(42, yl, wln, size=6.3)
            yl += 7.8
        yn = yl + 3.8

    # PAGE 2: SIDE-BY-SIDE TECHNICAL SPECIFICATIONS TABLE (ALL 8 MODELS)
    next_page_with_header(
        "СРАВНИТЕЛЬНАЯ ТАБЛИЦА ТТХ (8 МАГНИТОМЕТРОВ)"
        if is_ru
        else "TECHNICAL SPECIFICATIONS COMPARISON (8 MAGNETOMETERS)"
    )
    row_keys, all_specs = get_sensor_tech_specs(lang)
    tx0, ty0, tw = 24.0, 74.0, 547.0
    param_w = 67.0
    val_w = (tw - param_w) / 8.0
    hdr_h = 34.0
    row_h = 59.0

    pdf.fill_rgb(0.05, 0.08, 0.10)
    pdf.stroke_rgb(*rgb_lime())
    pdf.line_w(1.0)
    pdf.rect(tx0, ty0, tw, hdr_h, fill=True, stroke=True)
    pdf.fill_rgb(*rgb_lime())
    pdf.text(tx0 + 3, ty0 + 20, "Параметр" if is_ru else "Parameter", size=6.2)
    for ci, sp in enumerate(all_specs):
        cx = tx0 + param_w + ci * val_w
        pdf.stroke_rgb(*rgb_cyan())
        pdf.line(cx, ty0, cx, ty0 + hdr_h)
        pdf.fill_rgb(*rgb_lime()) if sp["idx"] == active_idx else pdf.fill_rgb(1.0, 1.0, 1.0)
        pdf.text(cx + 2, ty0 + 13, sp["short_name"][:14], size=5.1)
        pdf.fill_rgb(*rgb_cyan())
        pdf.text(cx + 2, ty0 + 25, sp["model_code"][:14], size=4.4)

    for ri, (rk_id, rk_lbl) in enumerate(row_keys):
        ry = ty0 + hdr_h + ri * row_h
        pdf.fill_rgb(0.03, 0.04, 0.05) if ri % 2 == 0 else pdf.fill_rgb(0.05, 0.07, 0.08)
        pdf.rect(tx0, ry, tw, row_h, fill=True, stroke=False)
        pdf.fill_rgb(*rgb_cyan())
        for li, ln_t in enumerate(pdf.wrap_text(rk_lbl, param_w - 5, size=5.3)[:6]):
            pdf.text(tx0 + 2.5, ry + 10 + li * 7.6, ln_t, size=5.3)
        for ci, sp in enumerate(all_specs):
            cx = tx0 + param_w + ci * val_w
            pdf.stroke_rgb(0.18, 0.25, 0.30)
            pdf.line_w(0.5)
            pdf.line(cx, ry, cx, ry + row_h)
            pdf.fill_rgb(1.0, 1.0, 1.0) if sp["idx"] == active_idx else pdf.fill_rgb(0.86, 0.92, 0.95)
            for vi, vln in enumerate(pdf.wrap_text(sp["values"][rk_id], val_w - 4, size=4.5)[:8]):
                pdf.text(cx + 2.2, ry + 8.5 + vi * 6.4, vln, size=4.5)
        pdf.stroke_rgb(0.20, 0.28, 0.32)
        pdf.line(tx0, ry + row_h, tx0 + tw, ry + row_h)

    pdf.stroke_rgb(*rgb_lime())
    pdf.line_w(1.0)
    pdf.rect(tx0, ty0, tw, hdr_h + len(row_keys) * row_h, fill=False, stroke=True)

    # PAGE 3: VECTOR 3D MODELS + EARTH MAGNETIC DIPOLE FOR ALL 8 SENSORS (2x4 GRID)
    next_page_with_header(
        "3D МОДЕЛИ МАГНИТОМЕТРОВ, ЗЕМЛЯ И ВЕКТОР МАГНИТНОГО ПОЛЯ B (8 МОДЕЛЕЙ)"
        if is_ru
        else "3D MAGNETOMETER MODELS, EARTH DIPOLE & MAGNETIC FLUX VECTOR B (8 MODELS)"
    )
    grid_3d = [
        (24, 74, 268, 180), (303, 74, 268, 180),
        (24, 260, 268, 180), (303, 260, 268, 180),
        (24, 446, 268, 180), (303, 446, 268, 180),
        (24, 632, 268, 180), (303, 632, 268, 180),
    ]
    for s_i, (bx, by, bw, bh) in enumerate(grid_3d):
        pdf.fill_rgb(0.02, 0.03, 0.04)
        pdf.stroke_rgb(*rgb_lime()) if s_i == active_idx else pdf.stroke_rgb(*rgb_cyan())
        pdf.line_w(1.1)
        pdf.rect(bx, by, bw, bh, fill=True, stroke=True)
        pdf.fill_rgb(*rgb_lime())
        pdf.text(bx + 8, by + 13, all_specs[s_i]["short_name"] + " — " + all_specs[s_i]["model_code"][:26], size=6.6)
        pdf.save_state()
        pdf.clip_rect(bx + 2, by + 18, bw - 4, bh - 20)
        prims = build_3d_scene_primitives(s_i, lat_deg, yaw_deg, tilt_deg, b_mag_gauss, show_lid=False, theme="dark")
        zoom_3d = 1.72 if s_i in (2, 4, 5, 6, 7) else 2.02
        rlist = prepare_3d_render_list(prims, 35.0, 26.0, zoom_3d, bx + bw * 0.45, by + bh * 0.70)
        for it in rlist:
            if it[1] == "poly":
                _, _, pts2, fcol, ecol, lw = it
                pdf.line_w(lw * 0.48)
                if fcol:
                    pdf.fill_rgb(*PdfDrawAdapter._hex_to_rgb(fcol))
                if ecol:
                    pdf.stroke_rgb(*PdfDrawAdapter._hex_to_rgb(ecol))
                pdf.polygon(pts2, fill=bool(fcol), stroke=bool(ecol))
            elif it[1] == "line":
                _, _, q1, q2, lcol, lw = it
                pdf.line_w(lw * 0.48)
                pdf.stroke_rgb(*PdfDrawAdapter._hex_to_rgb(lcol))
                pdf.line(q1[0], q1[1], q2[0], q2[1])
            elif it[1] == "earth":
                _, _, qe, er2 = it
                pdf.fill_rgb(0.03, 0.16, 0.25)
                pdf.stroke_rgb(*rgb_cyan())
                pdf.line_w(0.8)
                pdf.circle(qe[0], qe[1], er2, fill=True, stroke=True)
                pdf.fill_rgb(*rgb_lime())
                pdf.text(qe[0] - 11, qe[1] - er2 - 3, "EARTH", size=5.2)
            elif it[1] == "sat":
                _, _, qs, sr2 = it
                pdf.fill_rgb(*rgb_lime())
                pdf.stroke_rgb(1.0, 1.0, 1.0)
                pdf.circle(qs[0], qs[1], sr2, fill=True, stroke=True)
        pdf.restore_state()

    # PAGES 4-7: WIRING SCHEMATICS FOR ALL 8 SENSORS (2 PER PAGE)
    pair_names = [
        "IIS2MDCTR / LIS3MDLTR",
        "HMC1053 / MMC5983MA",
        "TI 3×DRV425 / PNI RM3100",
        "Sensitec 3×AFF755B / MDT 3×TMR2905D",
    ]
    for pair_idx, pair in enumerate([(0, 1), (2, 3), (4, 5), (6, 7)]):
        next_page_with_header(
            f"ЭЛЕКТРИЧЕСКИЕ СХЕМЫ ПОДКЛЮЧЕНИЯ ({pair_names[pair_idx]})"
            if is_ru
            else f"ELECTRICAL WIRING SCHEMATICS ({pair_names[pair_idx]})"
        )
        for k, s_i in enumerate(pair):
            adapter = PdfDrawAdapter(pdf, 24, 74 + k * 372)
            draw_wiring_schematic(adapter, s_i, bus_iface, lang, 547, 360)

    # PAGE 7: FULL E3 CIRCUIT SCHEMATIC + BOM FOR ACTIVE SENSOR
    next_page_with_header(
        f"ЭЛЕКТРИЧЕСКАЯ ПРИНЦИПИАЛЬНАЯ СХЕМА (Э3) — {all_specs[active_idx]['short_name']} [{bus_str}]"
        if is_ru
        else f"ELECTRICAL CIRCUIT SCHEMATIC (E3) — {all_specs[active_idx]['short_name']} [{bus_str}]"
    )
    e3_adapter = PdfDrawAdapter(pdf, 24, 74)
    draw_circuit_schematic(e3_adapter, active_idx, bus_iface, lang, 547, 348)

    pdf.fill_rgb(0.04, 0.06, 0.07)
    pdf.stroke_rgb(*rgb_lime())
    pdf.line_w(1.0)
    pdf.rect(24, 434, 547, 384, fill=True, stroke=True)
    pdf.fill_rgb(*rgb_lime())
    pdf.text(34, 454, "СПЕЦИФИКАЦИЯ КОМПОНЕНТОВ (Э3) И ПРИМЕЧАНИЯ" if is_ru else "E3 COMPONENT BOM & ENGINEERING NOTES", size=9.8)
    bom_ru = [
        [
            "• U1: ST IIS2MDCTR (LGA-12, 2.0×2.0×0.7 мм, ±49.152 Гс, WHO_AM_I = 0x40)",
            "• C1 (обязат. импульсн.): 220 нФ (0603, ESR ≤ 200 мОм, Pin 5–6) — немагнитный MLCC",
            "• C2/C3: 1.0 мкФ (0805, VDD) + 0.1 мкФ (0603, VDD_IO) — немагнитные с медными выводами",
            "• U2: Малошумящий LDO +3.3 В + SEL eFuse (DFN-8 4×3 мм, 30 мА / 200 мс) + C4,C5 = 4.7 мкФ",
            "• RT1: Pt1000 (0805) -> 24-бит АЦП TI ADS122C04 (I²C 0x40, IDAC1 = 250 мкА, R_REF = 2.49 кОм)",
            "• Разъём J1: Немагнитный алюминиевый Micro-D MDM-9P (9 контактов, без Ni-подслоя)",
        ],
        [
            "• U1: ST LIS3MDLTR (LGA-12L, 2.0×2.0×1.0 мм, ±4/8/12/16 Гс, WHO_AM_I = 0x3D)",
            "• C1 (обязат.): 100 нФ (0603, X7R, Pin 4–3) — немагнитный MLCC",
            "• C2/C3: 1.0 мкФ (0805, VDD) + 100 нФ (0603, VDD_IO) + TP_INT",
            "• U2: Малошумящий LDO +3.3 В + SEL eFuse (DFN-8 4×3 мм, 30 мА / 200 мс) + C4,C5 = 4.7 мкФ",
            "• RT1: Pt1000 (0805) -> 24-бит АЦП TI ADS122C04 (I²C 0x40, IDAC1 = 250 мкА, R_REF = 2.49 кОм)",
            "• Разъём J1: Немагнитный алюминиевый Micro-D MDM-9P (9 контактов, без Ni-подслоя)",
        ],
        [
            "• U1: Honeywell HMC1053 (керамич. LCC-16, 7.11×7.11×3.20 мм, 3×AMR моста 1 кОм, ±6 Гс)",
            "• 3×INA: Прецизионные инструментальные ОУ MSOP-8 (G = 80, RG 0.1%) + фильтр 50 Гц",
            "• Q1 / C_SR: Dual MOSFET SOIC-8 + 10 мкФ (1210 X7R) — импульсы Set/Reset 0.5 А / 2 мкс",
            "• U3 / U4 / U5: 24-бит ΣΔ АЦП (SPI), ИОН VREF 2.500 В, LDO +5.0 В + SEL eFuse (50 мА)",
            "• RT1: Pt1000 (0805, −12.5, +13.5) -> 24-бит АЦП ADS122C04 (компенсация −0.06 %/°C)",
            "• Разъём J1: Немагнитный алюминиевый Micro-D MDM-9P (корпус АМг6 72×54×18.5 мм)",
        ],
        [
            "• U1: MEMSIC MMC5983MA (LGA-16, 3.0×3.0×1.0 мм, ±8 Гс, 18-бит, ID1 = 0x30)",
            "• C1_CAP (обязат. SET/RESET): 10 мкФ (1206 Low-ESR немагнитный, Pin 10)",
            "• C2/C3: 1.0 мкФ (0805, VDD) + 0.1 мкФ (0603, VDD_IO) + R_I2C 2.7 кОм",
            "• U2: Малошумящий LDO +3.3 В + SEL eFuse (DFN-8 4×3 мм, 30 мА / 200 мс) + C4,C5 = 4.7 мкФ",
            "• RT1: Pt1000 (0805, −7.5, +6.5) -> 24-бит АЦП ADS122C04 + встроенный Tout (0x07)",
            "• Разъём J1: Немагнитный алюминиевый Micro-D MDM-9P (унифицир. АМг6 60×38×18.5 мм)",
        ],
        [
            "• U1_X/Y/Z: 3× TI DRV425-Q1 (WQFN-20 4×4×0.75 мм, шаг сердечников ≥ 20.7 мм против биений 47 кГц)",
            "• Плата Z + стойка: Верт. дочерняя плата 16×14 мм в кронштейне CNC PEEK 90° (±0.1° ортогональность)",
            "• 3× R_SHUNT: Прецизионные фольговые 22 Ом (±20 Гс) или 250 Ом (±2 Гс НОО), 0.05%, ±5 ppm/°C",
            "• U3 / U4 / U2: 24-бит Σ-Δ АЦП (SPI), ИОН VREF 2.500 В (3 ppm/°C), LDO +5.0 В + SEL eFuse (60 мА)",
            "• RT1: Pt1000 (0805, 0, +14.5) + монтажная шина отказов OR#/ERROR# (open-drain, 10 кОм)",
            "• Разъём J1: Немагнитный алюминиевый Micro-D MDM-9P (высокий корпус АМг6 72×54×25.5 мм)",
        ],
        [
            "• U1: PNI RM3100 MagI2C ASIC (QFN-28 4×4×0.85 мм, термопад НЕ ПАЯТЬ по даташиту!, REVID = 0x22)",
            "• Катушки: 2× гориз. Sen-XY (12.5×3×3 мм) в седлах PEEK + 1× верт. Sen-Z (5.5×5.5×12.6 мм) в башне PEEK",
            "• Обвязка LR: 6× R_Bias = 121 Ом (1%), R_EXT = 33 кОм (контур 180 кГц), немагнитные C1–C3",
            "• U2: Малошумящий LDO +3.3 В + SEL eFuse (30 мА) + C4,C5 = 4.7 мкФ; 4-wire SPI 1 МГц / I²C 0x20–0x23",
            "• RT1: Pt1000 (0805, −7.0, +3.5) -> 24-бит АЦП ADS122C04; встроенный самотест BIST (0x33)",
            "• Разъём J1: Немагнитный алюминиевый Micro-D MDM-9P (высокий корпус АМг6 68×50×24.5 мм, 150 крад TID)",
        ],
        [
            "• U1_X/Y/Z: 3× Sensitec AFF755B (SOIC-8 4.9×3.9×1.5 мм, пассивные AMR-мосты 2.5 кОм, без КМОП -> SEL-иммун.)",
            "• Плата Z + стойка: Верт. дочерняя плата 16×14 мм в кронштейне CNC PEEK 90° (шаг ядер ≥ 20.5 мм)",
            "• Драйвер Flip Q1: H-мост + C_FLIP 10 мкФ (1210) + R_FLIP -> импульс ±150 мА / 1–2 мкс на 3×катушки Flip (посл.)",
            "• U3 / U4 / U2: 24-бит PGA Σ-Δ АЦП (PGA=64/128, SPI), ИОН VREF 2.500 В, LDO +5.0 В + SEL eFuse (50 мА)",
            "• RT1: Pt1000 (0805, 0, +14.5) -> компенсация TC_S −0.36%/К; метод ±Flip снижает TC_Voff в 100×",
            "• Разъём J1: Немагнитный алюминиевый Micro-D MDM-9P (унифицир. высокий корпус АМг6 72×54×25.5 мм)",
        ],
        [
            "• U1_X/Y/Z: 3× MDT TMR2905D (DFN8L 3.0×3.0×0.75 мм, MgO TMR-мосты 55 мВ/В/Гс, без КМОП и без Flip)",
            "• Плата Z + стойка: Верт. дочерняя плата 16×14 мм в кронштейне CNC PEEK 90° (шаг ядер ≥ 20.7 мм)",
            "• Мощность: Вариант SD (5 кОм, 1.50 мА) или BD (45 кОм, всего 0.17 мА триада @ рациометр. 2.5 В)",
            "• U3 / U4 / U2: 24-бит Σ-Δ АЦП (PGA=2, SPI), общий ИОН VREF 2.500 В (питание мостов + ref), LDO +3.3 В + eFuse",
            "• Фильтры и RT1: RC EMI C_FX/Y/Z + Pt1000 (0805, 0, +14.5) -> компенсация TC_S −1100 ppm/°C",
            "• Разъём J1: Немагнитный алюминиевый Micro-D MDM-9P (унифицир. высокий корпус АМг6 72×54×25.5 мм)",
        ],
    ]
    bom_en = [
        [
            "• U1: ST IIS2MDCTR (LGA-12, 2.0×2.0×0.7 mm, ±49.152 G, WHO_AM_I = 0x40)",
            "• C1 (Mandatory pulse cap): 220 nF (0603, ESR <= 200 mΩ, Pin 5–6) — non-mag MLCC",
            "• C2/C3: 1.0 µF (0805, VDD) + 0.1 µF (0603, VDD_IO) — non-magnetic Cu-terminated MLCCs",
            "• U2: Low-noise +3.3 V LDO + SEL eFuse (DFN-8 4×3 mm, 30 mA / 200 ms) + C4,C5 = 4.7 µF",
            "• RT1: Pt1000 (0805) -> 24-bit TI ADS122C04 (I²C 0x40, IDAC1 = 250 µA, R_REF = 2.49 kΩ)",
            "• Connector J1: Non-magnetic Aluminum Micro-D MDM-9P (9 pins, zero nickel underplate)",
        ],
        [
            "• U1: ST LIS3MDLTR (LGA-12L, 2.0×2.0×1.0 mm, ±4/8/12/16 G, WHO_AM_I = 0x3D)",
            "• C1 (Mandatory cap): 100 nF (0603, X7R, Pin 4–3) — non-magnetic MLCC",
            "• C2/C3: 1.0 µF (0805, VDD) + 100 nF (0603, VDD_IO) + TP_INT",
            "• U2: Low-noise +3.3 V LDO + SEL eFuse (DFN-8 4×3 mm, 30 mA / 200 ms) + C4,C5 = 4.7 µF",
            "• RT1: Pt1000 (0805) -> 24-bit TI ADS122C04 (I²C 0x40, IDAC1 = 250 µA, R_REF = 2.49 kΩ)",
            "• Connector J1: Non-magnetic Aluminum Micro-D MDM-9P (9 pins, zero nickel underplate)",
        ],
        [
            "• U1: Honeywell HMC1053 (ceramic LCC-16, 7.11×7.11×3.20 mm, 3×1 kΩ AMR bridges, ±6 G)",
            "• 3×INA: Precision MSOP-8 instrumentation amps (G = 80, 0.1% RG) + 50 Hz LPF",
            "• Q1 / C_SR: Dual MOSFET SOIC-8 + 10 µF (1210 X7R) — 0.5 A / 2 µs Set/Reset pulse",
            "• U3 / U4 / U5: 24-bit ΣΔ ADC (SPI), 2.500 V VREF, +5.0 V LDO + SEL eFuse (50 mA)",
            "• RT1: Pt1000 (0805, -12.5, +13.5) -> 24-bit ADS122C04 (-0.06 %/°C tempco comp.)",
            "• Connector J1: Non-magnetic Aluminum Micro-D MDM-9P (AMg6 72×54×18.5 mm housing)",
        ],
        [
            "• U1: MEMSIC MMC5983MA (LGA-16, 3.0×3.0×1.0 mm, ±8 G, 18-bit, ID1 = 0x30)",
            "• C1_CAP (Mandatory SET/RESET): 10 µF (1206 Low-ESR non-magnetic on Pin 10)",
            "• C2/C3: 1.0 µF (0805, VDD) + 0.1 µF (0603, VDD_IO) + 2.7 kΩ I²C pull-ups",
            "• U2: Low-noise +3.3 V LDO + SEL eFuse (DFN-8 4×3 mm, 30 mA / 200 ms) + C4,C5 = 4.7 µF",
            "• RT1: Pt1000 (0805, -7.5, +6.5) -> 24-bit ADS122C04 + internal Tout (0x07)",
            "• Connector J1: Non-magnetic Aluminum Micro-D MDM-9P (unified AMg6 60×38×18.5 mm)",
        ],
        [
            "• U1_X/Y/Z: 3× TI DRV425-Q1 (WQFN-20 4×4×0.75 mm, core pitch >= 20.7 mm vs 47 kHz beats)",
            "• Z-Board & Bracket: Vertical 16×14 mm daughterboard in CNC PEEK 90° datum (±0.1°)",
            "• 3× R_SHUNT: Precision foil 22 Ω (±20 G) or 250 Ω (±2 G LEO), 0.05%, ±5 ppm/°C",
            "• U3 / U4 / U2: 24-bit Σ-Δ ADC (SPI), 2.500 V VREF (3 ppm/°C), +5.0 V LDO + SEL eFuse (60 mA)",
            "• RT1: Pt1000 (0805, 0, +14.5) + wire-OR open-drain OR#/ERROR# fault bus (10 kΩ pull-up)",
            "• Connector J1: Non-magnetic Aluminum Micro-D MDM-9P (tall AMg6 72×54×25.5 mm housing)",
        ],
        [
            "• U1: PNI RM3100 MagI2C ASIC (QFN-28 4×4×0.85 mm, leave exposed pad UNSOLDERED!, REVID=0x22)",
            "• Coils: 2× horiz. Sen-XY (12.5×3×3 mm) in PEEK saddles + 1× vert. Sen-Z (5.5×5.5×12.6 mm) tower",
            "• LR Network: 6× R_Bias = 121 Ω (1%), R_EXT = 33 kΩ (180 kHz LR osc), non-mag C1–C3",
            "• U2: Low-noise +3.3 V LDO + SEL eFuse (30 mA) + C4,C5 = 4.7 µF; 4-wire SPI 1 MHz / I²C 0x20–0x23",
            "• RT1: Pt1000 (0805, -7.0, +3.5) -> 24-bit ADS122C04; built-in coil BIST (0x33)",
            "• Connector J1: Non-magnetic Aluminum Micro-D MDM-9P (tall AMg6 68×50×24.5 mm, 150 krad TID)",
        ],
        [
            "• U1_X/Y/Z: 3× Sensitec AFF755B (SOIC-8 4.9×3.9×1.5 mm, passive 2.5 kΩ AMR bridges, zero CMOS -> SEL-immune)",
            "• Z-Board & Bracket: Vertical 16×14 mm daughterboard in CNC PEEK 90° datum (core pitch >= 20.5 mm)",
            "• Flip Driver Q1: H-bridge + C_FLIP 10 µF (1210) + R_FLIP -> ±150 mA / 1–2 µs pulse to 3× series flip coils",
            "• U3 / U4 / U2: 24-bit PGA Σ-Δ ADC (PGA=64/128, SPI), 2.500 V VREF, +5.0 V LDO + SEL eFuse (50 mA)",
            "• RT1: Pt1000 (0805, 0, +14.5) -> TC_S -0.36%/K comp; ±Flip alternating readout cuts TC_Voff by 100×",
            "• Connector J1: Non-magnetic Aluminum Micro-D MDM-9P (unified tall AMg6 72×54×25.5 mm housing)",
        ],
        [
            "• U1_X/Y/Z: 3× MDT TMR2905D (DFN8L 3.0×3.0×0.75 mm, passive MgO TMR 55 mV/V/G, zero CMOS, no flip)",
            "• Z-Board & Bracket: Vertical 16×14 mm daughterboard in CNC PEEK 90° datum (core pitch >= 20.7 mm)",
            "• Power Options: SD (5 kΩ, 1.50 mA) or BD (45 kΩ, ultra-low 0.17 mA triad @ ratiometric 2.5 V supply)",
            "• U3 / U4 / U2: 24-bit Σ-Δ ADC (PGA=2, SPI), shared 2.500 V VREF (bridge & ADC ref), +3.3 V LDO + eFuse",
            "• Filters & RT1: EMI caps C_FX/Y/Z + Pt1000 (0805, 0, +14.5) -> TC_S -1100 ppm/°C compensation",
            "• Connector J1: Non-magnetic Aluminum Micro-D MDM-9P (unified tall AMg6 72×54×25.5 mm housing)",
        ],
    ]
    bom = bom_ru[active_idx] if is_ru else bom_en[active_idx]
    yb = 476
    for bl in bom:
        pdf.fill_rgb(0.95, 0.98, 1.0)
        for wln in pdf.wrap_text(bl, 520, size=8.0):
            pdf.text(36, yb, wln, size=8.0)
            yb += 12.2
        yb += 3.5
    pdf.fill_rgb(*rgb_cyan())
    pdf.text(34, yb + 8, "ПРИМЕЧАНИЯ ПО ПРОЕКТИРОВАНИЮ:" if is_ru else "DESIGN NOTES:", size=8.8)
    yn2 = yb + 22
    for nl in get_e3_notes(active_idx, bus_iface, lang):
        pdf.fill_rgb(0.85, 0.92, 0.96)
        for wln in pdf.wrap_text(nl, 520, size=7.8):
            if yn2 <= 810:
                pdf.text(36, yn2, wln, size=7.8)
            yn2 += 11.2
        yn2 += 3.0

    # PAGE 9+: FLIGHT C SOURCE CODE LISTINGS FOR ALL 8 SENSORS
    next_page_with_header(
        "АЛГОРИТМЫ И КОД ВЫЧИСЛЕНИЯ МАГНИТНОГО ПОЛЯ И КУРСА (8 МОДЕЛЕЙ)"
        if is_ru
        else "MAGNETIC FIELD & HEADING CALCULATION SOURCE CODE (8 MODELS)"
    )
    y_code = 76.0
    code_fs = 6.9
    code_lh = 8.2
    for s_i in range(len(CODE_LISTINGS)):
        lines = CODE_LISTINGS[s_i].strip().splitlines()
        box_h = len(lines) * code_lh + 14.0
        if y_code + box_h > 822.0:
            next_page_with_header(
                "КОД ВЫЧИСЛЕНИЯ МАГНИТНОГО ПОЛЯ (ПРОДОЛЖЕНИЕ)" if is_ru else "MAGNETIC FIELD CODE (CONT.)"
            )
            y_code = 76.0
        pdf.fill_rgb(0.03, 0.05, 0.06)
        pdf.stroke_rgb(*rgb_cyan())
        pdf.line_w(0.8)
        pdf.rect(24, y_code, 547, box_h, fill=True, stroke=True)
        yy = y_code + 10.0
        for raw_ln in lines:
            if raw_ln.strip().startswith("//"):
                pdf.fill_rgb(*rgb_lime())
            elif raw_ln.strip().startswith("#"):
                pdf.fill_rgb(*rgb_cyan())
            else:
                pdf.fill_rgb(0.95, 0.98, 1.0)
            pdf.text(32, yy, raw_ln[:106], size=code_fs)
            yy += code_lh
        y_code += box_h + 10.0

    pdf.save(pdf_path)


# =============================================================================
# MAIN WINDOWS TKINTER GUI APPLICATION
# =============================================================================
class MagnetometerSimulatorApp:
    def __init__(self, root):
        self.root = root
        self.lang = "RU"
        self.theme = "dark"
        set_active_theme(self.theme)
        self.sensor_idx = 0
        self.bus_iface = "SPI"
        self.lis3_fs_idx = 0
        self.mmc_res_idx = 0
        self.drv_shunt_idx = 0
        self.rm_cc_idx = 0
        self.aff_pga_idx = 0
        self.tmr_var_idx = 0
        self.show_lid = False
        self.sweeping = False
        self.sweep_phase = 0.0
        self._sch_dlg = None
        self._sch_canvas = None
        self._sch_btn_spi = None
        self._sch_btn_i2c = None

        # 3D Camera orbit state
        self.cam_yaw = 35.0
        self.cam_pitch = 26.0
        self.cam_zoom = 4.9
        self._drag_last = None

        # Configure standard non-resizable Windows window at exact (10, 10)
        self.root.overrideredirect(False)
        self.root.resizable(False, False)
        self.root.geometry(f"{WIN_W}x{WIN_H}+{WIN_X}+{WIN_Y}")
        self.root.configure(bg=BG_BLACK)
        self.root.title(TEXTS[self.lang]["win_title"])

        # Tkinter simulation variables
        self.var_lat = tk.DoubleVar(value=51.6)
        self.var_yaw = tk.DoubleVar(value=35.0)
        self.var_tilt = tk.DoubleVar(value=12.0)
        self.var_bmag = tk.DoubleVar(value=0.41)
        self.var_temp = tk.DoubleVar(value=25.0)
        self._sync_b_with_lat = True

        self._setup_ttk_styles()
        self._build_ui()
        self._apply_language()
        self._update_simulation()

        # Guarantee exact (10, 10) window coordinates after layout calculation
        self.root.update_idletasks()
        self.root.geometry(f"{WIN_W}x{WIN_H}+{WIN_X}+{WIN_Y}")

    def _setup_ttk_styles(self):
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure(
            "Black.TCombobox",
            fieldbackground=BG_INPUT,
            background=BG_CARD,
            foreground=FG_CYAN,
            arrowcolor=FG_LIME,
            bordercolor=BORDER_LIME,
            lightcolor=BORDER_LIME,
            darkcolor=BORDER_LIME,
            selectbackground=BG_INPUT,
            selectforeground=FG_CYAN,
        )
        style.map(
            "Black.TCombobox",
            fieldbackground=[("readonly", BG_INPUT), ("disabled", BG_CARD)],
            foreground=[("readonly", FG_CYAN), ("active", FG_LIME), ("focus", FG_CYAN)],
            selectbackground=[("readonly", BG_INPUT)],
            selectforeground=[("readonly", FG_CYAN)],
        )
        self.root.option_add("*TCombobox*Listbox.background", BG_CARD)
        self.root.option_add("*TCombobox*Listbox.foreground", FG_CYAN)
        self.root.option_add("*TCombobox*Listbox.selectBackground", FG_CYAN_DARK)
        self.root.option_add("*TCombobox*Listbox.selectForeground", FG_LIME)

        style.configure("Black.TNotebook", background=BG_BLACK, borderwidth=1, bordercolor=BORDER_LIME)
        style.configure(
            "Black.TNotebook.Tab",
            background=BG_CARD,
            foreground=FG_WHITE,
            padding=[12, 5],
            font=("Segoe UI", 9, "bold"),
            bordercolor=BORDER_CYAN,
        )
        style.map(
            "Black.TNotebook.Tab",
            background=[("selected", FG_CYAN_DARK), ("active", SOFT_BLUE_BOX)],
            foreground=[("selected", FG_LIME), ("active", FG_CYAN)],
        )

    def _make_btn(self, parent, text, cmd, fg=None, bg=None, border=None, width=None):
        fg = FG_LIME if fg is None else fg
        bg = BG_CARD if bg is None else bg
        border = BORDER_LIME if border is None else border
        btn = tk.Button(
            parent,
            text=text,
            command=cmd,
            fg=fg,
            bg=bg,
            activeforeground=FG_LIME_ON,
            activebackground=FG_LIME,
            relief=tk.FLAT,
            bd=0,
            highlightthickness=1,
            highlightbackground=border,
            highlightcolor=FG_CYAN,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
            padx=9,
            pady=3,
        )
        if width is not None:
            btn.configure(width=width)
        return btn

    def _build_ui(self):
        # TOP HEADER BAR
        top_bar = tk.Frame(self.root, bg=BG_PANEL, highlightbackground=BORDER_LIME, highlightthickness=1)
        top_bar.pack(side=tk.TOP, fill=tk.X, padx=6, pady=(6, 4))

        self.lbl_header = tk.Label(top_bar, text="", bg=BG_PANEL, fg=FG_LIME, font=("Segoe UI", 11, "bold"))
        self.lbl_header.pack(side=tk.LEFT, padx=10, pady=5)

        btn_box = tk.Frame(top_bar, bg=BG_PANEL)
        btn_box.pack(side=tk.RIGHT, padx=8, pady=4)

        self.btn_exit = self._make_btn(btn_box, "", self._on_exit, fg=FG_WHITE, bg=FG_CYAN_DARK, border=FG_CYAN)
        self.btn_exit.pack(side=tk.RIGHT, padx=(6, 0))

        self.btn_pdf = self._make_btn(btn_box, "", self._on_export_pdf, fg=FG_LIME, bg=FG_LIME_DARK, border=FG_LIME)
        self.btn_pdf.pack(side=tk.RIGHT, padx=4)

        self.btn_lang = self._make_btn(btn_box, "", self._on_toggle_lang, fg=FG_WHITE, bg=BG_CARD, border=FG_WHITE)
        self.btn_lang.pack(side=tk.RIGHT, padx=4)

        self.btn_theme = self._make_btn(btn_box, "", self._on_toggle_theme, fg=FG_LIME, bg=BG_CARD, border=BORDER_LIME)
        self.btn_theme.pack(side=tk.RIGHT, padx=4)

        self.btn_about = self._make_btn(btn_box, "", self._on_about, fg=FG_CYAN, bg=BG_CARD, border=FG_CYAN)
        self.btn_about.pack(side=tk.RIGHT, padx=4)

        # SENSOR & INTERFACE SUB-BAR
        sel_bar = tk.Frame(self.root, bg=BG_BLACK)
        sel_bar.pack(side=tk.TOP, fill=tk.X, padx=6, pady=(0, 4))

        self.lbl_sensor = tk.Label(sel_bar, text="", bg=BG_BLACK, fg=FG_WHITE, font=("Segoe UI", 9, "bold"))
        self.lbl_sensor.pack(side=tk.LEFT, padx=(4, 6))

        self.cmb_sensor = ttk.Combobox(
            sel_bar, state="readonly", width=50, style="Black.TCombobox",
            foreground=FG_CYAN, font=("Segoe UI", 9, "bold")
        )
        self.cmb_sensor.pack(side=tk.LEFT, padx=2)
        self.cmb_sensor.bind("<<ComboboxSelected>>", self._on_sensor_changed)

        self.lbl_bus = tk.Label(sel_bar, text="", bg=BG_BLACK, fg=FG_DIM, font=("Segoe UI", 9, "bold"))
        self.lbl_bus.pack(side=tk.LEFT, padx=(10, 4))

        self.btn_bus_spi = self._make_btn(sel_bar, "", lambda: self._set_bus_iface("SPI"), fg=FG_LIME_ON, bg=FG_LIME, border=FG_LIME)
        self.btn_bus_spi.pack(side=tk.LEFT, padx=2)

        self.btn_bus_i2c = self._make_btn(sel_bar, "", lambda: self._set_bus_iface("I2C"), fg=FG_WHITE, bg=BG_CARD, border=FG_CYAN)
        self.btn_bus_i2c.pack(side=tk.LEFT, padx=2)

        self.lbl_fs = tk.Label(sel_bar, text="", bg=BG_BLACK, fg=FG_DIM, font=("Segoe UI", 9, "bold"))
        self.lbl_fs.pack(side=tk.LEFT, padx=(10, 4))

        self.lbl_fs_fixed = tk.Label(sel_bar, text="", bg=FG_LIME_DARK, fg=FG_LIME, font=("Consolas", 8, "bold"), padx=6, pady=3)
        self.fs_btn_frame = tk.Frame(sel_bar, bg=BG_BLACK)
        self.fs_btns = []
        for fi in range(4):
            b_fs = self._make_btn(self.fs_btn_frame, "", lambda idx=fi: self._set_lis3_fs(idx), fg=FG_WHITE, bg=BG_CARD, border=FG_CYAN)
            b_fs.configure(padx=5, pady=2, font=("Consolas", 8, "bold"))
            b_fs.pack(side=tk.LEFT, padx=1)
            self.fs_btns.append(b_fs)

        self.mmc_btn_frame = tk.Frame(sel_bar, bg=BG_BLACK)
        self.mmc_btns = []
        for mi in range(2):
            b_mmc = self._make_btn(self.mmc_btn_frame, "", lambda idx=mi: self._set_mmc_res(idx), fg=FG_WHITE, bg=BG_CARD, border=FG_CYAN)
            b_mmc.configure(padx=6, pady=2, font=("Consolas", 8, "bold"))
            b_mmc.pack(side=tk.LEFT, padx=1)
            self.mmc_btns.append(b_mmc)

        self.drv_btn_frame = tk.Frame(sel_bar, bg=BG_BLACK)
        self.drv_btns = []
        for di in range(2):
            b_drv = self._make_btn(self.drv_btn_frame, "", lambda idx=di: self._set_drv_shunt(idx), fg=FG_WHITE, bg=BG_CARD, border=FG_CYAN)
            b_drv.configure(padx=6, pady=2, font=("Consolas", 8, "bold"))
            b_drv.pack(side=tk.LEFT, padx=1)
            self.drv_btns.append(b_drv)

        self.rm_btn_frame = tk.Frame(sel_bar, bg=BG_BLACK)
        self.rm_btns = []
        for ri in range(3):
            b_rm = self._make_btn(self.rm_btn_frame, "", lambda idx=ri: self._set_rm_cc(idx), fg=FG_WHITE, bg=BG_CARD, border=FG_CYAN)
            b_rm.configure(padx=5, pady=2, font=("Consolas", 8, "bold"))
            b_rm.pack(side=tk.LEFT, padx=1)
            self.rm_btns.append(b_rm)

        self.aff_btn_frame = tk.Frame(sel_bar, bg=BG_BLACK)
        self.aff_btns = []
        for ai in range(2):
            b_aff = self._make_btn(self.aff_btn_frame, "", lambda idx=ai: self._set_aff_pga(idx), fg=FG_WHITE, bg=BG_CARD, border=FG_CYAN)
            b_aff.configure(padx=6, pady=2, font=("Consolas", 8, "bold"))
            b_aff.pack(side=tk.LEFT, padx=1)
            self.aff_btns.append(b_aff)

        self.tmr_btn_frame = tk.Frame(sel_bar, bg=BG_BLACK)
        self.tmr_btns = []
        for ti in range(2):
            b_tmr = self._make_btn(self.tmr_btn_frame, "", lambda idx=ti: self._set_tmr_var(idx), fg=FG_WHITE, bg=BG_CARD, border=FG_CYAN)
            b_tmr.configure(padx=6, pady=2, font=("Consolas", 8, "bold"))
            b_tmr.pack(side=tk.LEFT, padx=1)
            self.tmr_btns.append(b_tmr)

        self.btn_specs = self._make_btn(sel_bar, "", self._on_open_specs, fg=FG_WHITE, bg=BG_CARD, border=FG_CYAN)
        self.btn_specs.pack(side=tk.RIGHT, padx=(4, 2))

        self.btn_schematic = self._make_btn(sel_bar, "", self._on_open_schematic, fg=FG_LIME, bg=FG_LIME_DARK, border=FG_LIME)
        self.btn_schematic.pack(side=tk.RIGHT, padx=(4, 4))

        # MAIN 3-COLUMN WORKSPACE
        workspace = tk.Frame(self.root, bg=BG_BLACK)
        workspace.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=6, pady=2)

        # === COLUMN 1 (LEFT): 3D Sensor + Earth Viewport & Magnetic Field Controls ===
        col_left = tk.Frame(workspace, bg=BG_BLACK, width=506)
        col_left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 5))
        col_left.pack_propagate(False)

        self.frm_3d = tk.LabelFrame(
            col_left, text="", bg=BG_PANEL, fg=FG_LIME, font=("Segoe UI", 9, "bold"),
            bd=1, relief=tk.SOLID, highlightbackground=BORDER_LIME, highlightthickness=1
        )
        self.frm_3d.pack(side=tk.TOP, fill=tk.X, pady=(0, 5))

        self.cv_3d = tk.Canvas(self.frm_3d, width=492, height=382, bg=BG_BLACK, highlightthickness=0)
        self.cv_3d.pack(padx=4, pady=(4, 2))
        self.cv_3d.bind("<ButtonPress-1>", self._on_3d_press)
        self.cv_3d.bind("<B1-Motion>", self._on_3d_drag)
        self.cv_3d.bind("<MouseWheel>", self._on_3d_wheel)

        cam_bar = tk.Frame(self.frm_3d, bg=BG_PANEL)
        cam_bar.pack(fill=tk.X, padx=4, pady=(2, 4))

        self.btn_cam_iso = self._make_btn(cam_bar, "ISO", lambda: self._set_cam(35.0, 26.0, 4.9), width=6)
        self.btn_cam_iso.pack(side=tk.LEFT, padx=2)
        self.btn_cam_top = self._make_btn(cam_bar, "TOP", lambda: self._set_cam(0.0, 89.0, 5.2), width=7)
        self.btn_cam_top.pack(side=tk.LEFT, padx=2)
        self.btn_cam_side = self._make_btn(cam_bar, "SIDE", lambda: self._set_cam(0.0, 4.0, 4.9), width=7)
        self.btn_cam_side.pack(side=tk.LEFT, padx=2)
        self.btn_cam_lid = self._make_btn(cam_bar, "", self._toggle_lid, fg=FG_WHITE, border=FG_CYAN)
        self.btn_cam_lid.pack(side=tk.LEFT, padx=2)
        self.btn_cam_rst = self._make_btn(cam_bar, "", lambda: self._set_cam(35.0, 26.0, 4.9), fg=FG_LIME)
        self.btn_cam_rst.pack(side=tk.RIGHT, padx=2)

        # Earth Magnetic Field & Environment Controls Frame
        self.frm_field = tk.LabelFrame(
            col_left, text="", bg=BG_PANEL, fg=FG_CYAN, font=("Segoe UI", 9, "bold"),
            bd=1, relief=tk.SOLID, highlightbackground=BORDER_CYAN, highlightthickness=1
        )
        self.frm_field.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.lbl_lat = self._add_slider_row(self.frm_field, self.var_lat, -90.0, 90.0, 0.5, FG_CYAN, on_change=self._on_lat_slider)
        self.lbl_yaw = self._add_slider_row(self.frm_field, self.var_yaw, -180.0, 180.0, 1.0, FG_LIME)
        self.lbl_tilt = self._add_slider_row(self.frm_field, self.var_tilt, -90.0, 90.0, 1.0, FG_LIME)
        self.lbl_bmag = self._add_slider_row(self.frm_field, self.var_bmag, 0.10, 55.00, 0.05, FG_WHITE)
        self.lbl_temp = self._add_slider_row(self.frm_field, self.var_temp, -40.0, 85.0, 1.0, FG_WHITE)

        self.preset_bar = tk.Frame(self.frm_field, bg=BG_PANEL)
        self.preset_bar.pack(fill=tk.X, padx=6, pady=(4, 4))
        self.preset_btns = []
        for idx_p in range(4):
            pb = self._make_btn(self.preset_bar, "", lambda i=idx_p: self._apply_preset(i), fg=FG_WHITE, border=BORDER_WHITE)
            pb.configure(padx=6, pady=2, font=("Segoe UI", 8, "bold"))
            pb.pack(side=tk.LEFT, padx=2)
            self.preset_btns.append(pb)

        self.btn_sweep = self._make_btn(self.preset_bar, "", self._toggle_sweep, fg=FG_LIME, bg=FG_CYAN_DARK, border=FG_CYAN)
        self.btn_sweep.configure(padx=7, pady=2, font=("Segoe UI", 8, "bold"))
        self.btn_sweep.pack(side=tk.RIGHT, padx=2)

        # === COLUMN 2 (CENTER): Computed Field & Live 16-bit Telemetry ===
        col_mid = tk.Frame(workspace, bg=BG_BLACK, width=352)
        col_mid.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 5))
        col_mid.pack_propagate(False)

        self.frm_calc = tk.LabelFrame(
            col_mid, text="", bg=BG_PANEL, fg=FG_LIME, font=("Segoe UI", 9, "bold"),
            bd=1, relief=tk.SOLID, highlightbackground=BORDER_LIME, highlightthickness=1
        )
        self.frm_calc.pack(side=tk.TOP, fill=tk.X, pady=(0, 5))

        grid_c = tk.Frame(self.frm_calc, bg=BG_PANEL)
        grid_c.pack(fill=tk.X, padx=8, pady=6)

        self.lbl_bxyz_t = tk.Label(grid_c, text="", bg=BG_PANEL, fg=FG_WHITE, font=("Segoe UI", 9, "bold"))
        self.lbl_bxyz_t.grid(row=0, column=0, sticky="w", pady=2)
        self.lbl_bxyz_v = tk.Label(grid_c, text="0, 0, 0 mG", bg=BG_PANEL, fg=FG_LIME, font=("Consolas", 9, "bold"))
        self.lbl_bxyz_v.grid(row=0, column=1, sticky="e", padx=4)

        self.lbl_bmag_t = tk.Label(grid_c, text="", bg=BG_PANEL, fg=FG_WHITE, font=("Segoe UI", 9, "bold"))
        self.lbl_bmag_t.grid(row=1, column=0, sticky="w", pady=2)
        self.lbl_bmag_v = tk.Label(grid_c, text="0.410 G / 41.0 µT", bg=BG_PANEL, fg=FG_CYAN, font=("Consolas", 11, "bold"))
        self.lbl_bmag_v.grid(row=1, column=1, sticky="e", padx=4)

        self.lbl_hdg_t = tk.Label(grid_c, text="", bg=BG_PANEL, fg=FG_DIM, font=("Segoe UI", 9))
        self.lbl_hdg_t.grid(row=2, column=0, sticky="w", pady=2)
        self.lbl_hdg_v = tk.Label(grid_c, text="+35.0°, +68.4°", bg=BG_PANEL, fg=FG_WHITE, font=("Consolas", 10, "bold"))
        self.lbl_hdg_v.grid(row=2, column=1, sticky="e", padx=4)

        self.lbl_err_t = tk.Label(grid_c, text="", bg=BG_PANEL, fg=FG_DIM, font=("Segoe UI", 9))
        self.lbl_err_t.grid(row=3, column=0, sticky="w", pady=2)
        self.lbl_err_v = tk.Label(grid_c, text="0.00 mG / 0.00°", bg=BG_PANEL, fg=FG_LIME, font=("Consolas", 9, "bold"))
        self.lbl_err_v.grid(row=3, column=1, sticky="e", padx=4)

        self.lbl_zone_t = tk.Label(grid_c, text="", bg=BG_PANEL, fg=FG_DIM, font=("Segoe UI", 9))
        self.lbl_zone_t.grid(row=4, column=0, sticky="w", pady=(4, 2))
        self.lbl_zone_v = tk.Label(grid_c, text="", bg=FG_LIME_DARK, fg=FG_LIME, font=("Segoe UI", 9, "bold"), padx=6, pady=2)
        self.lbl_zone_v.grid(row=4, column=1, sticky="e", padx=4, pady=(4, 2))
        grid_c.columnconfigure(1, weight=1)

        self.frm_telem = tk.LabelFrame(
            col_mid, text="", bg=BG_PANEL, fg=FG_CYAN, font=("Segoe UI", 9, "bold"),
            bd=1, relief=tk.SOLID, highlightbackground=BORDER_CYAN, highlightthickness=1
        )
        self.frm_telem.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.cv_telem = tk.Canvas(self.frm_telem, width=338, height=480, bg=BG_BLACK, highlightthickness=0)
        self.cv_telem.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        # === COLUMN 3 (RIGHT): Notebook (Wiring Schematic + Calculation Code) ===
        col_right = tk.Frame(workspace, bg=BG_BLACK)
        col_right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.nb = ttk.Notebook(col_right, style="Black.TNotebook")
        self.nb.pack(fill=tk.BOTH, expand=True)

        self.tab_wire_frm = tk.Frame(self.nb, bg=BG_BLACK)
        self.nb.add(self.tab_wire_frm, text="")

        self.cv_wire = tk.Canvas(self.tab_wire_frm, width=480, height=650, bg=BG_BLACK, highlightthickness=0)
        self.cv_wire.pack(fill=tk.BOTH, expand=True, padx=3, pady=3)

        self.tab_code_frm = tk.Frame(self.nb, bg=BG_BLACK)
        self.nb.add(self.tab_code_frm, text="")

        code_top = tk.Frame(self.tab_code_frm, bg=BG_PANEL)
        code_top.pack(fill=tk.X, padx=4, pady=(4, 2))
        self.btn_copy_code = self._make_btn(code_top, "", self._copy_code, fg=FG_LIME, border=FG_LIME)
        self.btn_copy_code.pack(side=tk.RIGHT, padx=4, pady=2)

        self.txt_code = tk.Text(
            self.tab_code_frm,
            bg=BG_BLACK, fg=FG_WHITE, insertbackground=FG_LIME,
            selectbackground=FG_CYAN_DARK, selectforeground=FG_LIME,
            font=("Consolas", 9), wrap=tk.NONE, bd=1, relief=tk.SOLID,
            highlightbackground=BORDER_CYAN, highlightthickness=1,
        )
        self.txt_code.pack(fill=tk.BOTH, expand=True, padx=4, pady=(0, 4))
        self._configure_code_tags()

        # BOTTOM STATUS BAR
        self.lbl_status = tk.Label(
            self.root, text="", bg=BG_PANEL, fg=FG_WHITE, anchor="w",
            font=("Segoe UI", 8), padx=10, pady=3,
            highlightbackground=BORDER_CYAN, highlightthickness=1,
        )
        self.lbl_status.pack(side=tk.BOTTOM, fill=tk.X, padx=6, pady=(2, 6))

    def _add_slider_row(self, parent, var, vmin, vmax, res, val_color, on_change=None):
        row = tk.Frame(parent, bg=BG_PANEL)
        row.pack(fill=tk.X, padx=6, pady=2)

        lbl = tk.Label(row, text="", width=23, anchor="w", bg=BG_PANEL, fg=FG_WHITE, font=("Segoe UI", 8, "bold"))
        lbl.pack(side=tk.LEFT)

        val_lbl = tk.Label(row, textvariable=var, width=7, anchor="e", bg=BG_INPUT, fg=val_color, font=("Consolas", 9, "bold"))
        val_lbl.pack(side=tk.RIGHT, padx=(4, 0))

        cb = on_change if on_change is not None else (lambda _v: self._update_simulation())
        scl = tk.Scale(
            row, variable=var, from_=vmin, to=vmax, resolution=res,
            orient=tk.HORIZONTAL, showvalue=False, bg=BG_PANEL, fg=FG_LIME,
            troughcolor=BG_INPUT, activebackground=FG_CYAN,
            highlightthickness=0, bd=0, sliderlength=16, command=cb,
        )
        scl.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=4)
        return lbl

    def _configure_code_tags(self):
        self.txt_code.tag_configure("comment", foreground=FG_LIME)
        self.txt_code.tag_configure("keyword", foreground=FG_CYAN, font=("Consolas", 9, "bold"))
        self.txt_code.tag_configure("normal", foreground=FG_WHITE)

    def _populate_code_viewer(self):
        code = CODE_LISTINGS[self.sensor_idx]
        self.txt_code.configure(state=tk.NORMAL)
        self.txt_code.delete("1.0", tk.END)
        keywords = {"def", "return", "if", "else", "for", "float", "int", "void", "typedef", "struct", "#include", "#define", "static", "const", "uint8_t", "int16_t", "uint16_t", "int32_t", "uint32_t"}
        for line in code.splitlines():
            stripped = line.strip()
            if stripped.startswith("//"):
                self.txt_code.insert(tk.END, line + "\n", "comment")
            else:
                tokens = line.split(" ")
                for idx_t, tok in enumerate(tokens):
                    tag = "keyword" if tok.strip("():*,") in keywords else "normal"
                    self.txt_code.insert(tk.END, tok + (" " if idx_t < len(tokens) - 1 else ""), tag)
                self.txt_code.insert(tk.END, "\n")
        self.txt_code.configure(state=tk.DISABLED)

    def _apply_language(self):
        t = TEXTS[self.lang]
        self.root.title(t["win_title"])
        self.lbl_header.configure(text=t["header_title"])
        self.lbl_sensor.configure(text=t["sensor_lbl"])
        self.btn_about.configure(text=t["btn_about"])
        self.btn_theme.configure(text=t["btn_theme_light"] if self.theme == "dark" else t["btn_theme_dark"])
        self.btn_lang.configure(text=t["btn_lang"])
        self.btn_pdf.configure(text=t["btn_pdf"])
        self.btn_exit.configure(text=t["btn_exit"])
        self.lbl_bus.configure(text=t["bus_lbl"])
        self.lbl_fs.configure(text=t["fs_lbl"])
        self.lbl_fs_fixed.configure(text=t["fs_fixed_iis"])
        self.btn_schematic.configure(text=t["btn_schematic"])
        self.btn_specs.configure(text=t["btn_specs"])

        self.cmb_sensor["values"] = t["sensors"]
        self.cmb_sensor.current(self.sensor_idx)
        self._refresh_bus_and_fs_controls()

        self.frm_3d.configure(text=t["grp_3d"])
        self.btn_cam_iso.configure(text=t["cam_iso"])
        self.btn_cam_top.configure(text=t["cam_top"])
        self.btn_cam_side.configure(text=t["cam_side"])
        self.btn_cam_lid.configure(text=t["cam_lid"] if self.show_lid else t["cam_lid_off"])
        self.btn_cam_rst.configure(text=t["cam_reset"])

        self.frm_field.configure(text=t["grp_field"])
        self.lbl_lat.configure(text=t["lbl_lat"])
        self.lbl_yaw.configure(text=t["lbl_yaw"])
        self.lbl_tilt.configure(text=t["lbl_tilt"])
        self.lbl_bmag.configure(text=t["lbl_bmag"])
        self.lbl_temp.configure(text=t["lbl_temp"])
        for i, p_item in enumerate(t["presets"]):
            self.preset_btns[i].configure(text=p_item[0])
        self.btn_sweep.configure(text=t["btn_sweep_stop"] if self.sweeping else t["btn_sweep"])

        self.frm_calc.configure(text=t["grp_calc"])
        self.lbl_bxyz_t.configure(text=t["lbl_bxyz"])
        self.lbl_bmag_t.configure(text=t["lbl_bmag_out"])
        self.lbl_hdg_t.configure(text=t["lbl_hdg_inc"])
        self.lbl_err_t.configure(text=t["lbl_err"])
        self.lbl_zone_t.configure(text=t["lbl_zone"])

        self.frm_telem.configure(text=t["grp_telem"])
        self.nb.tab(0, text=t["tab_wire"])
        self.nb.tab(1, text=t["tab_code"])
        self.btn_copy_code.configure(text=t["btn_copy_code"])
        self.lbl_status.configure(text=t["status_ready"])

        self._populate_code_viewer()
        self._redraw_wiring()
        self._update_simulation()

    def _refresh_bus_and_fs_controls(self):
        t = TEXTS[self.lang]
        spi_keys = [
            "bus_spi_iis", "bus_spi_lis", "bus_spi_hmc", "bus_spi_mmc",
            "bus_spi_drv", "bus_spi_rm", "bus_spi_aff", "bus_spi_tmr",
        ]
        i2c_keys = [
            "bus_i2c_iis", "bus_i2c_lis", "bus_i2c_hmc", "bus_i2c_mmc",
            "bus_i2c_drv", "bus_i2c_rm", "bus_i2c_aff", "bus_i2c_tmr",
        ]
        spi_txt = t[spi_keys[self.sensor_idx]]
        i2c_txt = t[i2c_keys[self.sensor_idx]]
        self.btn_bus_spi.configure(text=spi_txt)
        self.btn_bus_i2c.configure(text=i2c_txt)

        if self.bus_iface == "SPI":
            self.btn_bus_spi.configure(fg=FG_LIME_ON, bg=FG_LIME)
            self.btn_bus_i2c.configure(fg=FG_WHITE, bg=BG_CARD)
        else:
            self.btn_bus_spi.configure(fg=FG_WHITE, bg=BG_CARD)
            self.btn_bus_i2c.configure(fg=FG_CYAN_ON, bg=FG_CYAN)

        for frm in (
            self.lbl_fs_fixed, self.fs_btn_frame, self.mmc_btn_frame,
            self.drv_btn_frame, self.rm_btn_frame, self.aff_btn_frame, self.tmr_btn_frame,
        ):
            frm.pack_forget()

        if self.sensor_idx in (0, 2):
            self.lbl_fs_fixed.configure(text=t["fs_fixed_iis"] if self.sensor_idx == 0 else t["fs_fixed_hmc"])
            self.lbl_fs_fixed.pack(side=tk.LEFT, padx=2)
        elif self.sensor_idx == 1:
            self.fs_btn_frame.pack(side=tk.LEFT, padx=2)
            for fi, b_fs in enumerate(self.fs_btns):
                lbl_txt = LIS3_FS_OPTIONS[fi][2] if self.lang == "RU" else LIS3_FS_OPTIONS[fi][3]
                b_fs.configure(
                    text=lbl_txt,
                    bg=FG_LIME if fi == self.lis3_fs_idx else BG_CARD,
                    fg=FG_LIME_ON if fi == self.lis3_fs_idx else FG_WHITE,
                )
        elif self.sensor_idx == 3:
            self.mmc_btn_frame.pack(side=tk.LEFT, padx=2)
            for mi, b_mmc in enumerate(self.mmc_btns):
                lbl_txt = MMC_RES_OPTIONS[mi][4] if self.lang == "RU" else MMC_RES_OPTIONS[mi][5]
                b_mmc.configure(
                    text=lbl_txt,
                    bg=FG_LIME if mi == self.mmc_res_idx else BG_CARD,
                    fg=FG_LIME_ON if mi == self.mmc_res_idx else FG_WHITE,
                )
        elif self.sensor_idx == 4:
            self.drv_btn_frame.pack(side=tk.LEFT, padx=2)
            for di, b_drv in enumerate(self.drv_btns):
                lbl_txt = DRV_SHUNT_OPTIONS[di][5] if self.lang == "RU" else DRV_SHUNT_OPTIONS[di][6]
                b_drv.configure(
                    text=lbl_txt,
                    bg=FG_LIME if di == self.drv_shunt_idx else BG_CARD,
                    fg=FG_LIME_ON if di == self.drv_shunt_idx else FG_WHITE,
                )
        elif self.sensor_idx == 5:
            self.rm_btn_frame.pack(side=tk.LEFT, padx=2)
            for ri, b_rm in enumerate(self.rm_btns):
                lbl_txt = RM3100_CC_OPTIONS[ri][4] if self.lang == "RU" else RM3100_CC_OPTIONS[ri][5]
                b_rm.configure(
                    text=lbl_txt,
                    bg=FG_LIME if ri == self.rm_cc_idx else BG_CARD,
                    fg=FG_LIME_ON if ri == self.rm_cc_idx else FG_WHITE,
                )
        elif self.sensor_idx == 6:
            self.aff_btn_frame.pack(side=tk.LEFT, padx=2)
            for ai, b_aff in enumerate(self.aff_btns):
                lbl_txt = AFF_PGA_OPTIONS[ai][2] if self.lang == "RU" else AFF_PGA_OPTIONS[ai][3]
                b_aff.configure(
                    text=lbl_txt,
                    bg=FG_LIME if ai == self.aff_pga_idx else BG_CARD,
                    fg=FG_LIME_ON if ai == self.aff_pga_idx else FG_WHITE,
                )
        else:
            self.tmr_btn_frame.pack(side=tk.LEFT, padx=2)
            for ti, b_tmr in enumerate(self.tmr_btns):
                lbl_txt = TMR_VARIANT_OPTIONS[ti][4] if self.lang == "RU" else TMR_VARIANT_OPTIONS[ti][5]
                b_tmr.configure(
                    text=lbl_txt,
                    bg=FG_LIME if ti == self.tmr_var_idx else BG_CARD,
                    fg=FG_LIME_ON if ti == self.tmr_var_idx else FG_WHITE,
                )

        if self._sch_dlg is not None and self._sch_dlg.winfo_exists():
            self._sch_dlg.title(t["sch_win_title"])
            self._sch_btn_spi.configure(text=spi_txt)
            self._sch_btn_i2c.configure(text=i2c_txt)
            if self.bus_iface == "SPI":
                self._sch_btn_spi.configure(fg=FG_LIME_ON, bg=FG_LIME)
                self._sch_btn_i2c.configure(fg=FG_WHITE, bg=BG_CARD)
            else:
                self._sch_btn_spi.configure(fg=FG_WHITE, bg=BG_CARD)
                self._sch_btn_i2c.configure(fg=FG_CYAN_ON, bg=FG_CYAN)

    def _on_lat_slider(self, _v=None):
        # When user drags latitude while field is in nominal Earth LEO range (<= 0.65 G),
        # keep |B| synchronized to the true LEO dipole magnitude!
        cur_b = float(self.var_bmag.get())
        if cur_b <= 0.65:
            b_leo, _ = earth_dipole_leo(float(self.var_lat.get()))
            self.var_bmag.set(round(b_leo, 2))
        self._update_simulation()

    def _update_simulation(self):
        lat = float(self.var_lat.get())
        yaw = float(self.var_yaw.get())
        tilt = float(self.var_tilt.get())
        bmag = float(self.var_bmag.get())
        temp = float(self.var_temp.get())

        res = simulate_magnetometer(
            self.sensor_idx, lat, yaw, tilt, bmag, temp,
            self.lis3_fs_idx, self.mmc_res_idx, self.drv_shunt_idx, self.rm_cc_idx,
            self.aff_pga_idx, self.tmr_var_idx
        )
        t = TEXTS[self.lang]

        self.lbl_bxyz_v.configure(text=f"{res['bx_meas']*1000:+.0f}, {res['by_meas']*1000:+.0f}, {res['bz_meas']*1000:+.0f} mG")
        self.lbl_bmag_v.configure(text=f"{res['b_meas_mag']:.3f} G / {res['b_meas_mag']*100:.1f} µT")
        self.lbl_hdg_v.configure(text=f"{res['hdg_meas']:+6.1f}°, {res['inc_meas']:+5.1f}°")
        self.lbl_err_v.configure(text=f"{res['err_b_mg']:.2f} mG / {res['err_hdg']:+.2f}°")

        if res["status"] == "OK":
            self.lbl_zone_v.configure(text=t["zone_ok"], fg=FG_LIME, bg=FG_LIME_DARK)
        elif res["status"] == "HIGH":
            self.lbl_zone_v.configure(text=t["zone_high"], fg=FG_CYAN, bg=FG_CYAN_DARK)
        else:
            self.lbl_zone_v.configure(text=t["zone_sat"], fg=SAT_FG, bg=SAT_BG)

        self._draw_telemetry_bars(res["channels"])
        self._draw_3d_viewport(lat, yaw, tilt, bmag)

    def _draw_telemetry_bars(self, channels):
        cv = self.cv_telem
        cv.delete("all")
        w = int(cv.winfo_reqwidth())
        h = int(cv.winfo_reqheight())
        n = len(channels)
        step = max(56, (h - 14) // n)
        card_out = "#1C2C36" if self.theme == "dark" else "#CBD5E1"

        for idx, (name, val_txt, reg_txt, frac, bipolar, sat) in enumerate(channels):
            y0 = 8 + idx * step
            cv.create_rectangle(4, y0, w - 6, y0 + step - 8, fill=BG_PANEL, outline=card_out, width=1)
            cv.create_text(12, y0 + 13, text=name, fill=FG_WHITE, anchor="w", font=("Consolas", 8, "bold"))
            cv.create_text(w - 12, y0 + 13, text=val_txt, fill=FG_LIME if not sat else SAT_BG, anchor="e", font=("Consolas", 8, "bold"))

            bx0, bx1 = 12, w - 108
            by0, by1 = y0 + 26, y0 + 40
            cv.create_rectangle(bx0, by0, bx1, by1, fill=BG_INPUT, outline=BORDER_WHITE, width=1)

            if bipolar:
                mid = (bx0 + bx1) * 0.5
                cv.create_line(mid, by0 - 1, mid, by1 + 1, fill=FG_WHITE, width=1)
                f_c = max(-1.0, min(1.0, frac))
                bw = abs(f_c) * ((bx1 - bx0) * 0.5 - 2)
                bar_col = SAT_BG if sat else (FG_LIME if f_c >= 0 else FG_CYAN)
                if bw > 1.0:
                    if f_c >= 0:
                        cv.create_rectangle(mid + 1, by0 + 1, mid + 1 + bw, by1 - 1, fill=bar_col, outline="")
                    else:
                        cv.create_rectangle(mid - 1 - bw, by0 + 1, mid - 1, by1 - 1, fill=bar_col, outline="")
            else:
                f_c = max(0.0, min(1.0, frac))
                bar_col = SAT_BG if sat else FG_CYAN
                if f_c > 0.005:
                    cv.create_rectangle(bx0 + 1, by0 + 1, bx0 + 1 + (bx1 - bx0 - 2) * f_c, by1 - 1, fill=bar_col, outline="")

            cv.create_text(w - 12, (by0 + by1) // 2, text=reg_txt, fill=FG_CYAN, anchor="e", font=("Consolas", 8, "bold"))

    def _draw_3d_viewport(self, lat_deg, yaw_deg, tilt_deg, b_mag_gauss):
        cv = self.cv_3d
        cv.delete("all")
        w = int(cv.winfo_reqwidth())
        h = int(cv.winfo_reqheight())
        cx2, cy2 = w * 0.44, h * 0.72
        grid_col = "#122028" if self.theme == "dark" else "#CBD5E1"
        earth_fill = "#062233" if self.theme == "dark" else "#BAE6FD"

        cv.create_line(12, cy2, w - 12, cy2, fill=grid_col, dash=(3, 4))
        cv.create_line(cx2, 12, cx2, h - 12, fill=grid_col, dash=(3, 4))

        prims = build_3d_scene_primitives(self.sensor_idx, lat_deg, yaw_deg, tilt_deg, b_mag_gauss, show_lid=self.show_lid, theme=self.theme)
        render_list = prepare_3d_render_list(prims, self.cam_yaw, self.cam_pitch, self.cam_zoom, cx2, cy2)

        for it in render_list:
            if it[1] == "poly":
                _, _, pts2, fcol, ecol, lw = it
                flat = [coord for xy in pts2 for coord in xy]
                cv.create_polygon(*flat, fill=fcol, outline=ecol, width=lw)
            elif it[1] == "line":
                _, _, q1, q2, lcol, lw = it
                cv.create_line(q1[0], q1[1], q2[0], q2[1], fill=lcol, width=lw)
            elif it[1] == "earth":
                _, _, qe, er2 = it
                ex, ey = qe
                cv.create_oval(ex - er2, ey - er2, ex + er2, ey + er2, fill=earth_fill, outline=FG_CYAN, width=1.8)
                # Equator & meridian arcs on Earth globe
                cv.create_oval(ex - er2, ey - er2 * 0.35, ex + er2, ey + er2 * 0.35, outline=FG_LIME, width=1.0)
                cv.create_oval(ex - er2 * 0.42, ey - er2, ex + er2 * 0.42, ey + er2, outline=FG_CYAN, width=1.0)
                cv.create_text(ex, ey - er2 - 11, text="EARTH (DIPOLE)", fill=FG_CYAN, font=("Consolas", 8, "bold"))
                cv.create_text(ex + er2 + 8, ey - er2 * 0.7, text="N", fill=FG_LIME, font=("Consolas", 8, "bold"))
                cv.create_text(ex + er2 + 8, ey + er2 * 0.7, text="S", fill=FG_WHITE, font=("Consolas", 8, "bold"))
            elif it[1] == "sat":
                _, _, qs, sr2 = it
                cv.create_oval(qs[0] - sr2, qs[1] - sr2, qs[0] + sr2, qs[1] + sr2, fill=FG_LIME, outline=FG_WHITE, width=1.4)
                cv.create_text(qs[0] + 10, qs[1] - 8, text="LEO S/C", fill=FG_LIME, anchor="w", font=("Consolas", 7, "bold"))

        t = TEXTS[self.lang]
        cv.create_text(10, 12, text=f"YAW:{self.cam_yaw:5.1f}°  PITCH:{self.cam_pitch:4.1f}°  ZOOM:{self.cam_zoom:.1f}x", fill=FG_DIM, anchor="w", font=("Consolas", 8))
        cv.create_text(10, h - 12, text=t["hud_hint"], fill=FG_DIM, anchor="w", font=("Segoe UI", 8))
        cv.create_text(w - 10, 12, text="X:LIME  Y:CYAN  Z:WHT  B:LIME", fill=FG_WHITE, anchor="e", font=("Consolas", 8, "bold"))

    def _redraw_wiring(self):
        adapter = TkCanvasDrawAdapter(self.cv_wire)
        draw_wiring_schematic(adapter, self.sensor_idx, self.bus_iface, self.lang, 480, 650)

    def _on_sensor_changed(self, _event=None):
        self.sensor_idx = max(0, self.cmb_sensor.current())
        self.cmb_sensor.selection_clear()
        self._refresh_bus_and_fs_controls()
        self._populate_code_viewer()
        self._redraw_wiring()
        self._redraw_circuit_dialog()
        self._update_simulation()

    def _set_bus_iface(self, iface):
        self.bus_iface = "I2C" if iface == "I2C" else "SPI"
        self._refresh_bus_and_fs_controls()
        self._redraw_wiring()
        self._redraw_circuit_dialog()

    def _set_lis3_fs(self, fs_idx):
        self.lis3_fs_idx = max(0, min(3, fs_idx))
        self._refresh_bus_and_fs_controls()
        self._update_simulation()

    def _set_mmc_res(self, res_idx):
        self.mmc_res_idx = max(0, min(1, res_idx))
        self._refresh_bus_and_fs_controls()
        self._update_simulation()

    def _set_drv_shunt(self, shunt_idx):
        self.drv_shunt_idx = max(0, min(1, shunt_idx))
        self._refresh_bus_and_fs_controls()
        self._update_simulation()

    def _set_rm_cc(self, cc_idx):
        self.rm_cc_idx = max(0, min(2, cc_idx))
        self._refresh_bus_and_fs_controls()
        self._update_simulation()

    def _set_aff_pga(self, pga_idx):
        self.aff_pga_idx = max(0, min(1, pga_idx))
        self._refresh_bus_and_fs_controls()
        self._update_simulation()

    def _set_tmr_var(self, var_idx):
        self.tmr_var_idx = max(0, min(1, var_idx))
        self._refresh_bus_and_fs_controls()
        self._update_simulation()

    def _apply_preset(self, idx_p):
        _lbl, lat, yaw, tilt, bmag = TEXTS[self.lang]["presets"][idx_p]
        self.var_lat.set(lat)
        self.var_yaw.set(yaw)
        self.var_tilt.set(tilt)
        self.var_bmag.set(bmag)
        self._update_simulation()

    def _on_3d_press(self, event):
        self._drag_last = (event.x, event.y)

    def _on_3d_drag(self, event):
        if self._drag_last is not None:
            dx = event.x - self._drag_last[0]
            dy = event.y - self._drag_last[1]
            self.cam_yaw = (self.cam_yaw + dx * 0.6) % 360.0
            self.cam_pitch = max(-89.0, min(89.0, self.cam_pitch + dy * 0.5))
            self._drag_last = (event.x, event.y)
            self._draw_3d_viewport(float(self.var_lat.get()), float(self.var_yaw.get()), float(self.var_tilt.get()), float(self.var_bmag.get()))

    def _on_3d_wheel(self, event):
        step = 0.35 if event.delta > 0 else -0.35
        self.cam_zoom = max(2.2, min(10.5, self.cam_zoom + step))
        self._draw_3d_viewport(float(self.var_lat.get()), float(self.var_yaw.get()), float(self.var_tilt.get()), float(self.var_bmag.get()))

    def _set_cam(self, yaw, pitch, zoom):
        self.cam_yaw = yaw
        self.cam_pitch = pitch
        self.cam_zoom = zoom
        self._draw_3d_viewport(float(self.var_lat.get()), float(self.var_yaw.get()), float(self.var_tilt.get()), float(self.var_bmag.get()))

    def _toggle_lid(self):
        self.show_lid = not self.show_lid
        t = TEXTS[self.lang]
        self.btn_cam_lid.configure(text=t["cam_lid"] if self.show_lid else t["cam_lid_off"])
        self._draw_3d_viewport(float(self.var_lat.get()), float(self.var_yaw.get()), float(self.var_tilt.get()), float(self.var_bmag.get()))

    def _toggle_sweep(self):
        self.sweeping = not self.sweeping
        t = TEXTS[self.lang]
        self.btn_sweep.configure(text=t["btn_sweep_stop"] if self.sweeping else t["btn_sweep"])
        if self.sweeping:
            self._run_sweep_step()

    def _run_sweep_step(self):
        if not self.sweeping:
            return
        self.sweep_phase += 0.06
        lat = round(82.0 * math.sin(self.sweep_phase), 1)
        yaw = round(((math.degrees(self.sweep_phase * 0.7) + 180.0) % 360.0) - 180.0, 1)
        tilt = round(18.0 * math.sin(self.sweep_phase * 0.5), 1)
        b_leo, _ = earth_dipole_leo(lat)
        self.var_lat.set(lat)
        self.var_yaw.set(yaw)
        self.var_tilt.set(tilt)
        self.var_bmag.set(round(b_leo, 2))
        self._update_simulation()
        self.root.after(45, self._run_sweep_step)

    def _copy_code(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(CODE_LISTINGS[self.sensor_idx])
        self.lbl_status.configure(text=TEXTS[self.lang]["copied_msg"], fg=FG_LIME)

    def _on_toggle_lang(self):
        self.lang = "EN" if self.lang == "RU" else "RU"
        self._apply_language()

    def _on_toggle_theme(self):
        self.theme = "light" if self.theme == "dark" else "dark"
        tab_idx = self.nb.index(self.nb.select())
        reopen_sch = (self._sch_dlg is not None and self._sch_dlg.winfo_exists())
        if reopen_sch:
            self._sch_dlg.destroy()
            self._sch_dlg = None
            self._sch_canvas = None
        set_active_theme(self.theme)
        self.root.configure(bg=BG_BLACK)
        for child in self.root.winfo_children():
            child.destroy()
        self._setup_ttk_styles()
        self._build_ui()
        self.nb.select(tab_idx)
        self._apply_language()
        if reopen_sch:
            self._on_open_schematic()

    def _redraw_circuit_dialog(self):
        if self._sch_dlg is not None and self._sch_dlg.winfo_exists() and self._sch_canvas is not None:
            adapter = TkCanvasDrawAdapter(self._sch_canvas)
            draw_circuit_schematic(adapter, self.sensor_idx, self.bus_iface, self.lang, 1140, 722)

    def _on_open_schematic(self):
        if self._sch_dlg is not None and self._sch_dlg.winfo_exists():
            self._sch_dlg.lift()
            self._refresh_bus_and_fs_controls()
            self._redraw_circuit_dialog()
            return
        t = TEXTS[self.lang]
        dlg = tk.Toplevel(self.root)
        dlg.title(t["sch_win_title"])
        dlg.resizable(False, False)
        dlg.configure(bg=BG_BLACK)
        dlg.geometry(f"1170x785+{WIN_X + 60}+{WIN_Y + 20}")
        self._sch_dlg = dlg

        bar = tk.Frame(dlg, bg=BG_PANEL, highlightbackground=BORDER_LIME, highlightthickness=1)
        bar.pack(side=tk.TOP, fill=tk.X, padx=8, pady=(8, 4))
        tk.Label(bar, text=t["bus_lbl"], bg=BG_PANEL, fg=FG_DIM, font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT, padx=(8, 4))
        self._sch_btn_spi = self._make_btn(bar, "", lambda: self._set_bus_iface("SPI"), fg=FG_LIME_ON, bg=FG_LIME, border=FG_LIME)
        self._sch_btn_spi.pack(side=tk.LEFT, padx=3, pady=4)
        self._sch_btn_i2c = self._make_btn(bar, "", lambda: self._set_bus_iface("I2C"), fg=FG_WHITE, bg=BG_CARD, border=FG_CYAN)
        self._sch_btn_i2c.pack(side=tk.LEFT, padx=3, pady=4)

        self._make_btn(bar, t["btn_close"], dlg.destroy, fg=FG_WHITE, bg=FG_CYAN_DARK, border=FG_CYAN).pack(side=tk.RIGHT, padx=6, pady=4)
        self._make_btn(bar, t["btn_pdf"], self._on_export_pdf, fg=FG_LIME, bg=FG_LIME_DARK, border=FG_LIME).pack(side=tk.RIGHT, padx=4, pady=4)

        self._sch_canvas = tk.Canvas(dlg, width=1140, height=722, bg=BG_BLACK, highlightthickness=1, highlightbackground=BORDER_CYAN)
        self._sch_canvas.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))
        self._refresh_bus_and_fs_controls()
        self._redraw_circuit_dialog()

    def _on_about(self):
        t = TEXTS[self.lang]
        dlg = tk.Toplevel(self.root)
        dlg.title(t["about_title"])
        dlg.resizable(False, False)
        dlg.configure(bg=BG_BLACK)
        dlg.transient(self.root)
        dlg.grab_set()
        dlg.geometry(f"490x295+{WIN_X + 430}+{WIN_Y + 220}")

        frame = tk.Frame(dlg, bg=BG_PANEL, highlightbackground=BORDER_LIME, highlightthickness=2)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        tk.Label(frame, text=t["about_prog"], bg=BG_PANEL, fg=FG_LIME, font=("Segoe UI", 11, "bold")).pack(pady=(12, 6))
        tk.Frame(frame, bg=FG_CYAN, height=2).pack(fill=tk.X, padx=16, pady=4)

        info_f = tk.Frame(frame, bg=BG_PANEL)
        info_f.pack(fill=tk.X, padx=20, pady=6)
        rows = [
            (t["about_author_lbl"], APP_AUTHOR, FG_WHITE),
            (t["about_email_lbl"], f"{APP_EMAIL_1}  |  {APP_EMAIL_2}", FG_LIME),
            (t["about_ver_lbl"], APP_VERSION, FG_CYAN),
        ]
        for r_i, (k_txt, v_txt, v_col) in enumerate(rows):
            tk.Label(info_f, text=k_txt, bg=BG_PANEL, fg=FG_DIM, font=("Segoe UI", 9, "bold")).grid(row=r_i, column=0, sticky="w", pady=3)
            tk.Label(info_f, text=v_txt, bg=BG_PANEL, fg=v_col, font=("Consolas", 9, "bold")).grid(row=r_i, column=1, sticky="w", padx=10, pady=3)

        tk.Label(frame, text=t["about_desc"], bg=BG_PANEL, fg=FG_WHITE, font=("Segoe UI", 9), justify=tk.CENTER).pack(pady=(6, 10))

        btns = tk.Frame(frame, bg=BG_PANEL)
        btns.pack(pady=(2, 10))

        def copy_mail():
            self.root.clipboard_clear()
            self.root.clipboard_append(f"{APP_EMAIL_1}, {APP_EMAIL_2}")

        self._make_btn(btns, t["btn_copy_mail"], copy_mail, fg=FG_LIME, border=FG_LIME).pack(side=tk.LEFT, padx=6)
        self._make_btn(btns, t["btn_close"], dlg.destroy, fg=FG_WHITE, bg=FG_CYAN_DARK, border=FG_CYAN).pack(side=tk.LEFT, padx=6)

    def _on_open_specs(self):
        t = TEXTS[self.lang]
        row_keys, all_specs = get_sensor_tech_specs(self.lang)
        active_spec = all_specs[self.sensor_idx]

        dlg = tk.Toplevel(self.root)
        dlg.title(t["specs_win_title"])
        dlg.resizable(False, False)
        dlg.configure(bg=BG_BLACK)
        dlg.geometry(f"1320x660+{WIN_X + 20}+{WIN_Y + 50}")
        dlg.transient(self.root)

        hdr = tk.Frame(dlg, bg=BG_PANEL, highlightbackground=BORDER_LIME, highlightthickness=1)
        hdr.pack(side=tk.TOP, fill=tk.X, padx=8, pady=(8, 4))
        tk.Label(hdr, text=t["specs_win_title"], bg=BG_PANEL, fg=FG_LIME, font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT, padx=10, pady=6)

        body = tk.Frame(dlg, bg=BG_BLACK, highlightbackground=BORDER_CYAN, highlightthickness=1)
        body.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))
        mode = {"value": "all"}

        def render_table():
            for child in body.winfo_children():
                child.destroy()
            canvas = tk.Canvas(body, bg=BG_BLACK, highlightthickness=0)
            vbar = tk.Scrollbar(body, orient=tk.VERTICAL, command=canvas.yview)
            hbar = tk.Scrollbar(body, orient=tk.HORIZONTAL, command=canvas.xview)
            inner = tk.Frame(canvas, bg=BG_BLACK)
            inner.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
            canvas.create_window((0, 0), window=inner, anchor="nw")
            canvas.configure(yscrollcommand=vbar.set, xscrollcommand=hbar.set)
            vbar.pack(side=tk.RIGHT, fill=tk.Y)
            hbar.pack(side=tk.BOTTOM, fill=tk.X)
            canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

            if mode["value"] == "active":
                btn_act.configure(bg=FG_LIME, fg=FG_LIME_ON)
                btn_all.configure(bg=BG_CARD, fg=FG_WHITE)
                tk.Label(inner, text=t["specs_col_param"], bg=BG_CARD, fg=FG_LIME, font=("Segoe UI", 9, "bold"), anchor="w", padx=10, pady=6, width=32, relief=tk.SOLID, bd=1).grid(row=0, column=0, sticky="nsew")
                tk.Label(inner, text=f"{active_spec['full_name']} ({active_spec['model_code']})", bg=BG_CARD, fg=FG_CYAN, font=("Segoe UI", 9, "bold"), anchor="w", padx=10, pady=6, width=106, relief=tk.SOLID, bd=1).grid(row=0, column=1, sticky="nsew")
                for r_i, (rk_id, rk_lbl) in enumerate(row_keys):
                    bg_r = BG_PANEL if r_i % 2 == 0 else BG_CARD
                    tk.Label(inner, text=rk_lbl, bg=bg_r, fg=FG_CYAN, font=("Segoe UI", 9, "bold"), anchor="nw", justify=tk.LEFT, padx=10, pady=6, wraplength=240, relief=tk.SOLID, bd=1).grid(row=r_i + 1, column=0, sticky="nsew")
                    tk.Label(inner, text=active_spec["values"][rk_id], bg=bg_r, fg=FG_WHITE, font=("Consolas", 9), anchor="nw", justify=tk.LEFT, padx=10, pady=6, wraplength=880, relief=tk.SOLID, bd=1).grid(row=r_i + 1, column=1, sticky="nsew")
            else:
                btn_act.configure(bg=BG_CARD, fg=FG_WHITE)
                btn_all.configure(bg=FG_LIME, fg=FG_LIME_ON)
                tk.Label(inner, text=t["specs_col_param"], bg=BG_CARD, fg=FG_LIME, font=("Segoe UI", 8, "bold"), anchor="w", padx=5, pady=5, width=20, relief=tk.SOLID, bd=1).grid(row=0, column=0, sticky="nsew")
                for c_i, sp in enumerate(all_specs):
                    is_cur = (sp["idx"] == self.sensor_idx)
                    tk.Label(inner, text=f"{sp['short_name']}\n{sp['model_code']}", bg=FG_LIME_DARK if is_cur else BG_CARD, fg=FG_LIME if is_cur else FG_CYAN, font=("Segoe UI", 8, "bold"), anchor="nw", justify=tk.LEFT, padx=5, pady=5, width=24, relief=tk.SOLID, bd=1).grid(row=0, column=c_i + 1, sticky="nsew")
                for r_i, (rk_id, rk_lbl) in enumerate(row_keys):
                    bg_r = BG_PANEL if r_i % 2 == 0 else BG_CARD
                    tk.Label(inner, text=rk_lbl, bg=BG_PANEL, fg=FG_CYAN, font=("Segoe UI", 8, "bold"), anchor="nw", justify=tk.LEFT, padx=5, pady=5, wraplength=145, relief=tk.SOLID, bd=1).grid(row=r_i + 1, column=0, sticky="nsew")
                    for c_i, sp in enumerate(all_specs):
                        is_cur = (sp["idx"] == self.sensor_idx)
                        c_bg = (ACTIVE_COL_A if r_i % 2 == 0 else ACTIVE_COL_B) if is_cur else bg_r
                        tk.Label(inner, text=sp["values"][rk_id], bg=c_bg, fg=FG_WHITE, font=("Consolas", 8), anchor="nw", justify=tk.LEFT, padx=5, pady=5, wraplength=180, relief=tk.SOLID, bd=1).grid(row=r_i + 1, column=c_i + 1, sticky="nsew")

        def set_mode(new_mode):
            mode["value"] = new_mode
            render_table()

        self._make_btn(hdr, t["btn_close"], dlg.destroy, fg=FG_WHITE, bg=FG_CYAN_DARK, border=FG_CYAN).pack(side=tk.RIGHT, padx=(4, 8), pady=4)
        self._make_btn(hdr, t["btn_pdf"], self._on_export_pdf, fg=FG_LIME, bg=FG_LIME_DARK, border=FG_LIME).pack(side=tk.RIGHT, padx=4, pady=4)
        btn_all = self._make_btn(hdr, t["specs_tab_all"], lambda: set_mode("all"), fg=FG_LIME_ON, bg=FG_LIME, border=FG_LIME)
        btn_all.pack(side=tk.RIGHT, padx=3, pady=4)
        btn_act = self._make_btn(hdr, t["specs_tab_active"], lambda: set_mode("active"), fg=FG_WHITE, bg=BG_CARD, border=FG_CYAN)
        btn_act.pack(side=tk.RIGHT, padx=3, pady=4)
        render_table()

    def _on_export_pdf(self):
        t = TEXTS[self.lang]
        default_name = f"VRXFILE_MSensor_Report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        out_path = filedialog.asksaveasfilename(
            parent=self.root, title=t["pdf_title"], defaultextension=".pdf",
            initialfile=default_name, filetypes=[("PDF Documents", "*.pdf")],
        )
        if not out_path:
            return
        try:
            export_full_pdf_report(
                out_path, self.sensor_idx,
                float(self.var_lat.get()), float(self.var_yaw.get()),
                float(self.var_tilt.get()), float(self.var_bmag.get()),
                float(self.var_temp.get()), self.lang, self.bus_iface,
                self.lis3_fs_idx, self.mmc_res_idx, self.drv_shunt_idx, self.rm_cc_idx,
                self.aff_pga_idx, self.tmr_var_idx,
            )
            self.lbl_status.configure(text=f"PDF: {out_path}", fg=FG_LIME)
            messagebox.showinfo(t["pdf_title"], t["pdf_ok"] + out_path, parent=self.root)
        except Exception as exc:
            messagebox.showerror(t["pdf_title"], t["pdf_err"] + str(exc), parent=self.root)

    def _on_exit(self):
        self.sweeping = False
        self.root.destroy()


def main():
    root = tk.Tk()
    MagnetometerSimulatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
