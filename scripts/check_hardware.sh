#!/usr/bin/env bash
# First-run check for the prototype (Pi 5 + NVMe SSD + Raspberry Pi AI Camera).
# To be tested upon the arrival of hardware.
set -u
ok()   { echo "  [OK]   $1"; }
fail() { echo "  [FAIL] $1"; FAILED=1; }
FAILED=0

echo "TheBox hardware check"
grep -q "Raspberry Pi 5" /proc/device-tree/model 2>/dev/null && ok "Raspberry Pi 5 detected" || fail "Not a Raspberry Pi 5"
findmnt -n -o SOURCE / | grep -q nvme && ok "Booting from NVMe SSD" || echo "  [INFO] Root filesystem is not on NVMe (fine for testing)"
command -v rpicam-hello >/dev/null && ok "rpicam-apps installed" || fail "rpicam-apps missing: sudo apt install rpicam-apps"
dpkg -s imx500-all >/dev/null 2>&1 && ok "imx500-all installed" || fail "imx500-all missing: sudo apt install imx500-all"
python3 -c "import picamera2" 2>/dev/null && ok "picamera2 available" || fail "python3-picamera2 missing: sudo apt install python3-picamera2"
python3 -c "import yaml" 2>/dev/null && ok "PyYAML available" || fail "python3-yaml missing: sudo apt install python3-yaml"
if command -v rpicam-hello >/dev/null; then
  rpicam-hello --list-cameras 2>&1 | grep -qi imx500 && ok "AI Camera (IMX500) found" \
    || fail "AI Camera not found: check the 22-pin cable on the Pi 5 CAM port"
fi
ls /usr/share/imx500-models/*.rpk >/dev/null 2>&1 && ok "IMX500 models present" || fail "No models in /usr/share/imx500-models"

echo
[ "$FAILED" = 0 ] && echo "All checks passed. Next: python3 -m visionbox --config config/people-counter.yaml --camera imx500" \
  || echo "Some checks failed, see above."
