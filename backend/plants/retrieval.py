from .models import MedicinalPlant


def get_plant_information(class_label):
    """Resolve model output to curated database content; never invent missing records."""
    try:
        plant = MedicinalPlant.objects.get(class_label=class_label)
    except MedicinalPlant.DoesNotExist:
        return None

    return {
        "class_label": plant.class_label,
        "name": plant.name,
        "scientific_name": plant.scientific_name,
        "common_names": plant.common_names,
        "description": plant.description,
        "medicinal_uses": plant.medicinal_uses,
        "traditional_applications": plant.traditional_applications,
        "additional_information": plant.additional_information,
    }
