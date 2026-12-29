from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="MedicinalPlant",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("class_label", models.CharField(help_text="Exact class label emitted by the trained model.", max_length=120, unique=True)),
                ("name", models.CharField(max_length=160)),
                ("scientific_name", models.CharField(blank=True, max_length=200)),
                ("common_names", models.JSONField(blank=True, default=list)),
                ("description", models.TextField(blank=True)),
                ("medicinal_uses", models.TextField(blank=True)),
                ("traditional_applications", models.TextField(blank=True)),
                ("additional_information", models.TextField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ["name"]},
        ),
    ]
