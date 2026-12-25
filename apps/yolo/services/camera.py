import cv2
import logging
from django.conf import settings

from shared.enums import Camera
from .analyzer import FrameAnalyzer
from constants import (
    FRAME_WIDTH,
    FRAME_HEIGHT,
    JPEG_QUALITY,
    CAMERA_TIMEOUT_MS,
    DETECT_EVERY_N_FRAMES,
)

logger = logging.getLogger(__name__)


class CameraUnavailable(Exception):
    pass


def open_capture(camera):
    if camera == Camera.LAPTOP:
        return cv2.VideoCapture(settings.LAPTOP_CAMERA_INDEX)

    if not settings.ESP32_URL:
        raise CameraUnavailable("Set ESP32_URL in the .env file to use this camera")

    return cv2.VideoCapture(
        settings.ESP32_URL,
        cv2.CAP_FFMPEG,
        [
            cv2.CAP_PROP_OPEN_TIMEOUT_MSEC,
            CAMERA_TIMEOUT_MS,
            cv2.CAP_PROP_READ_TIMEOUT_MSEC,
            CAMERA_TIMEOUT_MS,
        ],
    )


def encode_part(frame):
    _, buffer = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY])
    jpeg = buffer.tobytes()
    headers = f"--frame\r\nContent-Type: image/jpeg\r\nContent-Length: {len(jpeg)}\r\n\r\n"
    return headers.encode() + jpeg + b"\r\n"


class CameraStream:

    def __init__(self, camera):
        self.camera = camera
        self.capture = open_capture(camera)

        if not self.capture.isOpened():
            self.close()
            logger.warning("Camera %s could not be opened", camera)
            raise CameraUnavailable("Camera is not connected or is used by another app")

        self.capture.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
        self.capture.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
        self.capture.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    def __iter__(self):
        analysis = None
        frame_number = 0
        analyzer = FrameAnalyzer()

        try:
            while True:
                received, frame = self.capture.read()

                if not received:
                    logger.warning("Camera %s stopped sending frames", self.camera)
                    break

                if frame_number % DETECT_EVERY_N_FRAMES == 0:
                    analysis = analyzer.analyze(frame)

                frame_number += 1
                yield encode_part(analysis.draw(frame))
        except Exception:
            logger.exception("Stream %s failed", self.camera)
        finally:
            self.close()

    def close(self):
        self.capture.release()
