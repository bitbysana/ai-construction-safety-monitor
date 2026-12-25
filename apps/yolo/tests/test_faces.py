import numpy as np
from unittest.mock import patch
from types import SimpleNamespace
from django.test import SimpleTestCase

from ..services.geometry import overlap
from ..services.faces import FaceTracker

WORKER = SimpleNamespace(pk=1)
FIRST, SECOND = (0, 0, 50, 50), (200, 0, 250, 50)


class FakeRoster:
    version = 0

    def __init__(self, *matches):
        self.matches = list(matches)

    def identify(self, encoding):
        return self.matches.pop(0)


@patch("apps.yolo.services.faces.encode_face", return_value=np.zeros(128))
class FaceTrackerTests(SimpleTestCase):

    def test_a_face_that_stays_is_not_encoded_again(self, encode_face):
        tracker = FaceTracker(FakeRoster((WORKER, 0.3)))

        self.assertEqual(tracker.identify(None, [FIRST]), [WORKER])
        self.assertEqual(tracker.identify(None, [(5, 3, 55, 53)]), [WORKER])
        self.assertEqual(encode_face.call_count, 1)

    def test_one_worker_cannot_be_two_faces(self, _):
        tracker = FaceTracker(FakeRoster((WORKER, 0.5), (WORKER, 0.2)))
        self.assertEqual(tracker.identify(None, [FIRST, SECOND]), [None, WORKER])

    def test_roster_changes_clear_the_tracks(self, encode_face):
        roster = FakeRoster((WORKER, 0.3), (None, None))
        tracker = FaceTracker(roster)
        tracker.identify(None, [FIRST])
        roster.version += 1

        self.assertEqual(tracker.identify(None, [FIRST]), [None])
        self.assertEqual(encode_face.call_count, 2)

    def test_overlap(self, _):
        self.assertEqual(overlap(FIRST, FIRST), 1)
        self.assertEqual(overlap(FIRST, SECOND), 0)
