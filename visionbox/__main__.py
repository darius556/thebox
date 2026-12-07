"""TheBox: python -m visionbox --config config/people-counter.yaml [--camera mock|imx500]"""

import argparse
import json
import logging
import os
import queue
import threading
import time
import urllib.request
from datetime import datetime, timezone

import yaml

from . import camera, rules
from .tracker import Tracker

log = logging.getLogger("thebox")


def sender(url, name):
    """Background poster with its own queue, so a slow network never stalls the camera loop
    and a dead webhook can't block Telegram alerts."""
    # shortcut: drops new events after 1000 queued during an outage; add disk buffering if counts must survive long outages.
    q = queue.Queue(maxsize=1000)

    def run():
        while True:
            body = q.get()
            try:
                urllib.request.urlopen(urllib.request.Request(url, body, {"Content-Type": "application/json"}), timeout=10)
            except Exception as exc:
                log.error("send to %s failed: %s", name, exc)  # name, not url: the Telegram url holds the token

    threading.Thread(target=run, daemon=True).start()

    def send(payload):
        try:
            q.put_nowait(payload if isinstance(payload, bytes) else json.dumps(payload).encode())
        except queue.Full:
            log.warning("%s queue full, event dropped", name)

    return send


def main(argv=None):
    ap = argparse.ArgumentParser(description="TheBox: privacy-first AI camera box")
    ap.add_argument("--config", required=True)
    ap.add_argument("--camera", choices=camera.SOURCES)
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    with open(args.config) as f:
        cfg = yaml.safe_load(f)
    cam_cfg = cfg.get("camera") or {}
    cam_type = cam_cfg.get("type", "mock")
    options = cam_cfg.get("options") or {}
    if args.camera and args.camera != cam_type:  # options in the file belong to the other camera type
        cam_type, options = args.camera, {}
    source = camera.SOURCES[cam_type](**options)
    tracker, active = Tracker(), rules.build(cfg)
    device = cfg.get("device_id", "box-01")
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    telegram = sender(f"https://api.telegram.org/bot{token}/sendMessage", "telegram") if token and chat else None
    webhook = sender(cfg["webhook_url"], "webhook") if cfg.get("webhook_url") else None
    beat_every, last_beat = cfg.get("heartbeat_seconds", 300), float("-inf")

    def emit(event):
        # Only this small JSON leaves the box: no frames, no images.
        event |= {"device_id": device, "ts": datetime.now(timezone.utc).isoformat()}
        line = json.dumps(event)
        print(line, flush=True)
        if webhook:
            webhook(line.encode())
        if telegram and event["kind"] == "zone_alert":
            telegram({"chat_id": chat, "text": f"⚠️ {event['rule']}: {event['value']} × {event['label']}"})

    log.info("%s started, %d rules, Telegram %s", device, len(active), "on" if telegram else "off")
    for detections in source:
        tracks, now = tracker.update(detections), datetime.now()
        for rule in active:
            for event in rule.process(tracks, now):
                emit(event)
        mono = time.monotonic()
        if mono - last_beat >= beat_every:
            emit({"kind": "heartbeat", "rule": "system", "label": "", "value": 0})
            last_beat = mono


if __name__ == "__main__":
    main()
