# TheBox

Privacy-first AI camera box on Raspberry Pi (Python package `visionbox`), sold to businesses as a one-time box purchase + monthly software subscription. Repo: darius556/thebox. Status: work in progress, **to be tested upon the arrival of hardware**. Market/use case not chosen yet, so keep it generic: a new use case = a new YAML config, not new code.

## Hardware
- First prototype: Raspberry Pi 5 + NVMe SSD + Raspberry Pi AI Camera (Sony IMX500, detection on the sensor), `--camera imx500`.
- Planned Lite (Pi Zero 2 W + AI Camera) and Pro (Pi 5 + AI HAT+ Hailo-8) boxes: `docs/hardware.md`. No Hailo code yet; add a source in `camera.py` when that hardware exists.

## Layout
- `visionbox/camera.py` detection sources (`mock`, `imx500`), each yields `list[Detection]` per frame
- `visionbox/tracker.py` IoU tracker · `rules.py` `Line`, `Zone`, `build(config)` · `__main__.py` loop + outputs (console, webhook, Telegram)
- `config/*.yaml` per use case · `scripts/check_hardware.sh` · `deploy/visionbox.service` · `tests/`

## Run
```bash
pip install -r requirements-dev.txt
pytest
python -m visionbox --config config/people-counter.yaml   # simulated camera
```

## Rules
- Privacy-first: frames stay in memory and are discarded; only small JSON events leave the device. Never save or upload video or images.
- Never commit secrets, `.env`, video, images or model files; `.gitignore` covers them. Telegram token/chat id come from env vars.
- Config coordinates are normalised 0..1. A network error must never stop the camera loop.
- Anything not yet run on a device is labelled "To be tested upon the arrival of hardware".
- Keep it lean: smallest complete change, no features nobody asked for.

## To be tested upon the arrival of hardware
- `camera.imx500` (box order/normalisation from the model's intrinsics), `scripts/check_hardware.sh`, Telegram with a real bot, the systemd service, which line direction (+1/-1) is "in".
