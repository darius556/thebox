# Hardware specs

## First prototype

Status: to be tested upon the arrival of hardware.

| Item | Spec |
| --- | --- |
| Board | Raspberry Pi 5 |
| Storage | NVMe SSD (via M.2 HAT/base), OS boots from the SSD |
| Camera | Raspberry Pi AI Camera (Sony IMX500, on-sensor detection) |
| Camera cable | Pi 5 camera cable, 22-pin (Pi side) to 15-pin (camera side) |
| Power | Official 27W USB-C (5.1V 5A) |
| Cooling | Official Active Cooler |
| OS | Raspberry Pi OS Lite 64-bit + `imx500-all` |

The NVMe slot is free because the AI runs in the camera, not on an AI HAT+. Run `scripts/check_hardware.sh` after assembly.

## Product versions (planned)

Prices are approximate (December 2026, EU shops) and change often.

### Lite box: Pi Zero 2 W + AI Camera (~€115)

| Item | Spec |
| --- | --- |
| Board | Raspberry Pi Zero 2 W (RP3A0, 4× Cortex-A53 1 GHz, 512MB, Wi-Fi) |
| Camera | Raspberry Pi AI Camera (Sony IMX500, 12.3 MP, on-sensor neural network) |
| Camera cable | 22-pin (Zero side) to 15-pin (camera side), 150–300 mm |
| Power | 5.1V 2.5A micro-USB |
| Storage | microSD 32GB, A1/A2, high endurance |
| Cooling | Small stick-on heatsink (AI runs in the camera, no fan) |
| Enclosure | Case with a window for the camera board, likely 3D-printed |
| Mounting | Tripod nut or wall bracket, camera tilted 30–45° down |
| Network | Wi-Fi; optional PoE/Ethernet HAT for Zero |
| OS | Raspberry Pi OS Lite 64-bit + `imx500-all` |

### Pro box: Pi 5 + AI HAT+ (~€350)

| Item | Spec |
| --- | --- |
| Board | Raspberry Pi 5, 4GB |
| AI accelerator | Raspberry Pi AI HAT+, 26 TOPS (Hailo-8) |
| Camera | Camera Module 3 Wide (IMX708, 120°); NoIR Wide for night |
| Camera cable | Pi 5 camera cable 22-pin to 15-pin, 300 mm, into CAM/DISP 0 |
| Power | Official 27W USB-C (5.1V 5A); field: PoE+ splitter to 5V 5A USB-C |
| Storage | microSD 64GB A2, high endurance (PCIe slot used by the AI HAT+) |
| Cooling | Official Active Cooler |
| Clock | Official Pi 5 RTC battery |
| Enclosure | Desk: spacers. Field: IP65 box ~200×120×75 mm with clear lid |
| OS | Raspberry Pi OS Lite 64-bit + `hailo-all` |

### Why these parts

- Raspberry Pi board prices rose several times in 2026 due to the memory shortage; the Zero family was not affected, which makes the Lite box much cheaper.
- The AI Camera runs detection on the sensor, so even a €17 Zero can handle counting.
- The newer AI HAT+ 2 targets language models; for vision the original AI HAT+ is cheaper with similar performance.
- Rockchip boards (RK3576, RV1106) are cheaper at volume but harder to develop on; to revisit at scale.
