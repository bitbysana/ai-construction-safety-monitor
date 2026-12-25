from django import forms
from django.core.validators import FileExtensionValidator

from ..models import Worker
from constants import MAX_PHOTO_SIZE_MB, PHOTO_EXTENSIONS


class WorkerForm(forms.ModelForm):
    image = forms.ImageField(validators=[FileExtensionValidator(PHOTO_EXTENSIONS)])

    class Meta:
        model = Worker
        fields = ["name", "worker_id", "location", "image"]
        error_messages = {"worker_id": {"unique": "Worker ID exists"}}

    def clean_image(self):
        image = self.cleaned_data["image"]

        if image.size > MAX_PHOTO_SIZE_MB * 1024 * 1024:
            raise forms.ValidationError(f"Photo must be smaller than {MAX_PHOTO_SIZE_MB} MB")
        return image

    @property
    def first_error(self):
        if any(self.has_error(field, "required") for field in self.fields):
            return "All fields required"
        return next(iter(self.errors.values()))[0]
