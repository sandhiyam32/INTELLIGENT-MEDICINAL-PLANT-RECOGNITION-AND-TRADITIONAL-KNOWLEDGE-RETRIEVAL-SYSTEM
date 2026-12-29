from django.db import models


class MedicinalPlant(models.Model):
    class_label = models.CharField(max_length=120, unique=True, help_text="Exact class label emitted by the trained model.")
    name = models.CharField(max_length=160)
    scientific_name = models.CharField(max_length=200, blank=True)
    common_names = models.JSONField(default=list, blank=True)
    description = models.TextField(blank=True)
    medicinal_uses = models.TextField(blank=True)
    traditional_applications = models.TextField(blank=True)
    additional_information = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name
