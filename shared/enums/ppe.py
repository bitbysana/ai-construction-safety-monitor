from enum import StrEnum


class PPEItem(StrEnum):
    HELMET = "helmet"
    VEST = "vest"
    GLOVE = "glove"


class PPEStatus(StrEnum):
    YES = "YES"
    NO = "NO"
