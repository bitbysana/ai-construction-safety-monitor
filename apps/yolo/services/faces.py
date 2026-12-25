import time
import logging
import numpy as np
from threading import RLock
from PIL import Image, ImageOps

from .geometry import area, overlap
from constants import (
    FACE_TOLERANCE,
    FACE_TRACK_SECONDS,
    WORKER_RELOAD_SECONDS,
    FACE_TRACK_GAP_SECONDS,
    FACE_TRACK_MIN_OVERLAP,
)

logger = logging.getLogger(__name__)
face_lock = RLock()


def locate_faces(rgb):
    import face_recognition

    with face_lock:
        return [
            (left, top, right, bottom)
            for top, right, bottom, left in face_recognition.face_locations(rgb)
        ]


def encode_face(rgb, face):
    import face_recognition

    left, top, right, bottom = face

    with face_lock:
        return face_recognition.face_encodings(rgb, [(top, right, bottom, left)])[0]


def encode_photo(photo):
    with Image.open(photo) as image:
        rgb = ImageOps.exif_transpose(image).convert("RGB")

    pixels = np.array(rgb)
    faces = locate_faces(pixels)
    return encode_face(pixels, max(faces, key=area)) if faces else None


class FaceRoster:

    def __init__(self):
        self.version = 0
        self._stale = True
        self._loaded_at = 0
        self._faces = []
        self._encodings = {}

    def invalidate(self):
        with face_lock:
            self._stale = True
            self.version += 1

    def refresh(self):
        with face_lock:
            expired = time.monotonic() - self._loaded_at > WORKER_RELOAD_SECONDS

            if self._stale or expired:
                self._load()

    def identify(self, encoding):
        with face_lock:
            if not self._faces:
                return None, None

            known = np.array([known_encoding for _, known_encoding in self._faces])
            distances = np.linalg.norm(known - encoding, axis=1)
            closest = int(distances.argmin())

            if distances[closest] > FACE_TOLERANCE:
                return None, None
            return self._faces[closest][0], distances[closest]

    def __len__(self):
        return len(self._faces)

    def _load(self):
        from ..models import Worker

        self._stale = False
        self._loaded_at = time.monotonic()

        workers = list(Worker.objects.all())
        self._encodings = {
            (worker.pk, worker.image.name): self._encode(worker) for worker in workers
        }
        self._faces = [
            (worker, self._encodings[(worker.pk, worker.image.name)])
            for worker in workers
            if self._encodings[(worker.pk, worker.image.name)] is not None
        ]

    def _encode(self, worker):
        key = (worker.pk, worker.image.name)

        if self._encodings.get(key) is not None:
            return self._encodings[key]

        try:
            with worker.image.open("rb") as photo:
                return encode_photo(photo)
        except (OSError, ValueError):
            logger.warning("Could not read the photo of worker %s", worker.pk)
            return None


class FaceTracker:

    def __init__(self, roster):
        self.roster = roster
        self._tracks = []
        self._version = roster.version

    def identify(self, rgb, faces):
        now = time.monotonic()
        previous = self._active_tracks(now)
        self._tracks = []

        for face in faces:
            track = self._match(face, previous)

            if track:
                previous.remove(track)
                self._tracks.append({**track, "face": face, "seen_at": now})
                continue

            worker, distance = self.roster.identify(encode_face(rgb, face))
            self._tracks.append(
                {
                    "face": face,
                    "worker": worker,
                    "distance": distance,
                    "seen_at": now,
                    "identified_at": now,
                }
            )

        self._keep_closest_faces()
        return [track["worker"] for track in self._tracks]

    def _keep_closest_faces(self):
        closest = {}

        for track in self._tracks:
            worker = track["worker"]
            best = closest.get(worker.pk) if worker else None

            if best and best["distance"] <= track["distance"]:
                track["worker"] = None
                continue
            if best:
                best["worker"] = None
            if worker:
                closest[worker.pk] = track

    def _active_tracks(self, now):
        if self._version != self.roster.version:
            self._version = self.roster.version
            return []

        return [
            track
            for track in self._tracks
            if track["worker"]
            and now - track["seen_at"] <= FACE_TRACK_GAP_SECONDS
            and now - track["identified_at"] <= FACE_TRACK_SECONDS
        ]

    def _match(self, face, tracks):
        best = max(tracks, key=lambda track: overlap(face, track["face"]), default=None)

        if best and overlap(face, best["face"]) >= FACE_TRACK_MIN_OVERLAP:
            return best
        return None


roster = FaceRoster()
