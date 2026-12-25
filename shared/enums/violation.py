from django.db.models import TextChoices


class ViolationType(TextChoices):
    NO_HELMET = "NO_HELMET", "No Helmet"
    NO_VEST = "NO_VEST", "No Vest"
    NO_GLOVE = "NO_GLOVE", "No Glove"
    MULTIPLE = "MULTIPLE", "Multiple Violations"
