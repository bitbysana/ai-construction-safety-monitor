from dataclasses import dataclass

from .geometry import area, contains
from shared.enums import PPEItem, PPEStatus


@dataclass(frozen=True)
class PPEReading:
    helmet: PPEStatus = PPEStatus.NO
    vest: PPEStatus = PPEStatus.NO
    glove: PPEStatus = PPEStatus.NO

    @property
    def missing(self):
        return [item for item in PPEItem if getattr(self, item) == PPEStatus.NO]

    @property
    def is_compliant(self):
        return not self.missing


def head_region(face):
    left, top, right, bottom = face
    width, height = right - left, bottom - top
    return (left - width * 0.5, top - height * 1.2, right + width * 0.5, bottom)


def body_region(face, people):
    around_face = [person for person in people if contains(person, face)]

    if around_face:
        return min(around_face, key=area)

    left, top, right, bottom = face
    width, height = right - left, bottom - top
    return (left - width * 1.5, top - height, right + width * 1.5, bottom + height * 6)


def read_ppe(face, boxes):
    body = body_region(face, boxes.get("person", []))
    regions = {
        PPEItem.HELMET: head_region(face),
        PPEItem.VEST: body,
        PPEItem.GLOVE: body,
    }

    return PPEReading(
        **{
            item.value: (
                PPEStatus.YES
                if any(contains(region, box) for box in boxes.get(item, []))
                else PPEStatus.NO
            )
            for item, region in regions.items()
        }
    )
