"""Detection sources. Each yields a list of Detection per frame; frames themselves are never kept."""

import time

from .tracker import Detection

IMX500_MODEL = "/usr/share/imx500-models/imx500_network_ssd_mobilenetv2_fpnlite_320x320_pp.rpk"


def mock(fps=10, people=2, frames=None):
    """Simulated people walking across and back, so everything runs on a laptop."""
    i = 0
    while frames is None or i < frames:
        dets = []
        for p in range(people):
            phase = (i * 0.02 + p * 0.37) % 2
            x, y = min(phase, 2 - phase), 0.3 + 0.3 * p
            dets.append(Detection("person", 0.9, (x - 0.05, y - 0.1, x + 0.05, y + 0.1)))
        yield dets
        i += 1
        if fps:
            time.sleep(1 / fps)


def imx500(model=IMX500_MODEL, threshold=0.5, fps=15):
    """Raspberry Pi AI Camera: the network runs on the sensor, the Pi only reads the results.

    STATUS: To be tested upon the arrival of hardware.
    Follows the official picamera2 IMX500 object detection example.
    """
    from picamera2 import Picamera2
    from picamera2.devices import IMX500
    from picamera2.devices.imx500 import NetworkIntrinsics

    cam = IMX500(model)
    info = cam.network_intrinsics or NetworkIntrinsics()
    info.update_with_defaults()
    labels = list(info.labels or [])
    in_h = cam.get_input_size()[1]

    picam2 = Picamera2(cam.camera_num)
    cam.show_network_fw_progress_bar()  # first start uploads the model to the camera and takes a while
    picam2.start(picam2.create_preview_configuration(controls={"FrameRate": fps}, buffer_count=12), show_preview=False)
    frame_w, frame_h = picam2.camera_configuration()["main"]["size"]
    while True:
        metadata = picam2.capture_metadata()
        out = cam.get_outputs(metadata, add_batch=True)
        if out is None:
            yield []
            continue
        dets = []
        for box, score, cls in zip(out[0][0], out[1][0], out[2][0]):
            if score < threshold:
                continue
            if info.bbox_normalization:  # model gives pixels of its (square) input, as in the official example
                box = box / in_h
            if info.bbox_order == "xy":
                box = box[[1, 0, 3, 2]]
            # Map from the model input to the full camera frame (handles the sensor crop), then to 0..1.
            x, y, w, h = cam.convert_inference_coords(tuple(box), metadata, picam2)
            name = labels[int(cls)] if int(cls) < len(labels) else str(int(cls))
            dets.append(Detection(name, float(score), (x / frame_w, y / frame_h, (x + w) / frame_w, (y + h) / frame_h)))
        yield dets


SOURCES = {"mock": mock, "imx500": imx500}
