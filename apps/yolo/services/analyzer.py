import cv2
from dataclasses import dataclass, field

from .ppe import PPEReading, read_ppe
from .compliance import record_reading
from .detector import detect, group_boxes
from .faces import FaceTracker, locate_faces, roster

GREEN = (89, 199, 52)
RED = (48, 59, 255)
WHITE = (255, 255, 255)
FONT = cv2.FONT_HERSHEY_SIMPLEX


def draw_label(frame, text, left, top, color):
    (width, height), _ = cv2.getTextSize(text, FONT, 0.45, 1)
    bottom = max(top, height + 10)

    cv2.rectangle(frame, (left, bottom - height - 10), (left + width + 8, bottom), color, -1)
    cv2.putText(frame, text, (left + 4, bottom - 5), FONT, 0.45, WHITE, 1, cv2.LINE_AA)


@dataclass
class Sighting:
    face: tuple
    worker: object
    reading: PPEReading

    @property
    def label(self):
        name = self.worker.name if self.worker else "Unknown"
        reading = self.reading
        return f"{name} | H:{reading.helmet} V:{reading.vest} G:{reading.glove}"


@dataclass
class Analysis:
    result: object
    sightings: list = field(default_factory=list)

    def draw(self, frame):
        annotated = self.result.plot(img=frame.copy())

        for sighting in self.sightings:
            left, top, right, bottom = sighting.face
            color = GREEN if sighting.reading.is_compliant else RED

            cv2.rectangle(annotated, (left, top), (right, bottom), color, 2)
            draw_label(annotated, sighting.label, left, top, color)
        return annotated


class FrameAnalyzer:

    def __init__(self):
        self.tracker = FaceTracker(roster)

    def analyze(self, frame):
        roster.refresh()

        result = detect(frame)
        analysis = Analysis(result)

        if not len(roster):
            return analysis

        boxes = group_boxes(result)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        faces = locate_faces(rgb)

        for face, worker in zip(faces, self.tracker.identify(rgb, faces)):
            reading = read_ppe(face, boxes)
            analysis.sightings.append(Sighting(face, worker, reading))

            if worker:
                record_reading(worker, reading)
        return analysis
