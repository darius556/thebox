# TheBox

> **Status: 🚧 Work in progress. To be tested upon the arrival of hardware.**
>
> The software core (tracking, rules, alerts) runs and passes its tests on a laptop with a simulated camera. The Raspberry Pi AI Camera code is written and will be tested when the prototype hardware arrives.

A privacy-first AI camera box for businesses, built on Raspberry Pi. It watches a space, understands what happens on the device (people, cars, objects) and sends out **only counts and alerts, never video**.

## The problem

Small businesses want answers like *"how many customers came in today?"*, *"is anyone in the warehouse at night?"* or *"how full is the parking lot?"*. Today they get either CCTV that records everything (GDPR risk, and someone still has to watch it) or expensive analytics that stream video to the cloud.

TheBox does the analysis on the device. Frames are never stored; what leaves the box is a small JSON event.

## How it works

```
AI Camera ──► Tracker ──► Rules ──► Events (no video) ──► console / Telegram / webhook
(detection on    (stable IDs)  (lines, zones,
 the sensor)                    hours, limits)
```

1. **Detection** runs inside the Raspberry Pi AI Camera's Sony IMX500 sensor, so the Pi's CPU stays free.
2. **Tracking** gives each object a stable ID across frames.
3. **Rules** from a YAML file turn movement into business events: line crossings (in/out counts), zone occupancy, after-hours alerts, capacity limits.
4. **Events** are printed as JSON, optionally POSTed to a webhook, and alerts go to Telegram.

One platform, many use cases: a new use case is a new config file, not new code. See [`config/people-counter.yaml`](config/people-counter.yaml).

## Hardware

**First prototype (to be tested upon the arrival of hardware):** Raspberry Pi 5 + NVMe SSD + Raspberry Pi AI Camera. Planned product versions (a low-cost Lite box and a Hailo-based Pro box) are in [`docs/hardware.md`](docs/hardware.md).

## Business model (planned)

One-time purchase of the box + monthly subscription for the software (dashboard, alerts, updates, new use-case models).

## Run it

Any computer, simulated camera:

```bash
pip install -r requirements-dev.txt
pytest
python -m visionbox --config config/people-counter.yaml
```

On the Raspberry Pi (to be tested upon the arrival of hardware):

```bash
sudo apt install python3-picamera2 python3-yaml imx500-all
./scripts/check_hardware.sh
python3 -m visionbox --config config/people-counter.yaml --camera imx500
```

Telegram alerts: copy `.env.example` to `.env` and fill in the bot token and chat id. Start on boot: [`deploy/visionbox.service`](deploy/visionbox.service).

## Layout

```
visionbox/camera.py    detection sources: simulated, Raspberry Pi AI Camera
visionbox/tracker.py   IoU object tracker
visionbox/rules.py     line counter, zone occupancy and alerts
visionbox/__main__.py  main loop and event outputs
config/                one YAML file per use case
scripts/               first-run hardware check
docs/hardware.md       hardware specs
tests/                 unit tests
```

## Roadmap

- [x] Hardware plan and parts list
- [x] Core software: tracker, rules, alerts, simulated camera, tests
- [ ] Assemble the first prototype (Pi 5 + NVMe SSD + AI Camera)
- [ ] Test on real hardware: AI Camera, Telegram, boot service (to be tested upon the arrival of hardware)
- [ ] Setup page on the device to draw lines and zones on a snapshot
- [ ] Cloud dashboard for several boxes
- [ ] Remote updates
- [ ] First pilot at a real business

## Privacy

- No video recorded or uploaded.
- Only event metadata leaves the device: type, rule, label, count, timestamp.

## License

All rights reserved. Shared publicly as a portfolio project; see [LICENSE](LICENSE).
