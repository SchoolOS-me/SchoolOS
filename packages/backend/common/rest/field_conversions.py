"""REST serializer field helpers shared by domain applications."""

from rest_framework import serializers


class TextChoicesFieldType(serializers.ChoiceField):
    """A ChoiceField that preserves its Django TextChoices class."""

    def __init__(self, choices, choices_class, **kwargs):
        self.choices_class = choices_class
        super().__init__(choices, **kwargs)
