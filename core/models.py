from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Entry(models.Model):
    title = models.CharField("Название", max_length=180)
    ident = models.CharField("Идентификатор", max_length=60, unique=True)
    count = models.IntegerField("Количество", default=0, validators=[MinValueValidator(0)])
    enabled = models.BooleanField("Включено", default=False)
    when = models.DateField("Дата", default=timezone.localdate)
    created = models.DateTimeField("Создано", auto_now_add=True)

    class Meta:
        db_table = "entry"
        verbose_name = "Элемент"
        verbose_name_plural = "Элементы"
        ordering = ["-created"]

    def __str__(self):
        return f"{self.title} [{self.ident}]"

    def clean(self):
        title = (self.title or "").strip()
        if not title:
            raise ValidationError({"title": "Название не может быть пустым."})
        self.title = title
        if self.count is not None and self.count < 0:
            raise ValidationError({"count": "Количество не может быть отрицательным."})
        if self.when and self.when > timezone.localdate():
            raise ValidationError({"when": "Дата не может быть в будущем."})
