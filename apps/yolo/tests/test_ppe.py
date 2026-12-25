from django.test import SimpleTestCase

from ..services.ppe import read_ppe
from shared.enums import PPEItem, PPEStatus

FACE = (100, 100, 140, 150)
HELMET = (95, 70, 145, 105)
VEST = (70, 160, 170, 290)
GLOVE = (60, 270, 80, 295)


class ReadPPETests(SimpleTestCase):

    def test_full_equipment_is_compliant(self):
        reading = read_ppe(FACE, {"helmet": [HELMET], "vest": [VEST], "glove": [GLOVE]})

        self.assertTrue(reading.is_compliant)

    def test_missing_items_are_reported(self):
        reading = read_ppe(FACE, {"vest": [VEST]})

        self.assertEqual(reading.vest, PPEStatus.YES)
        self.assertEqual(reading.missing, [PPEItem.HELMET, PPEItem.GLOVE])

    def test_equipment_of_another_person_does_not_count(self):
        boxes = {
            "person": [(60, 60, 180, 420), (400, 60, 520, 420)],
            "helmet": [(435, 60, 485, 100)],
            "vest": [(410, 160, 510, 290)],
        }

        self.assertEqual(len(read_ppe(FACE, boxes).missing), 3)
