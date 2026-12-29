from django.db import migrations


PLANTS = [
    {
        "class_label": "Aloevera",
        "name": "Aloe vera",
        "scientific_name": "Aloe vera",
        "common_names": ["Aloe vera", "Indian aloe", "Aloevera"],
        "description": "A succulent perennial with thick, fleshy leaves, commonly grown in warm climates.",
        "medicinal_uses": "Contains a gel-rich leaf tissue that has been used in topical and household preparations.",
        "traditional_applications": "Traditionally used for skin care preparations and as a cultivated medicinal plant.",
        "additional_information": "Plant material and preparations vary. Information is for educational purposes and is not medical advice.",
    },
    {
        "class_label": "Amla",
        "name": "Indian gooseberry",
        "scientific_name": "Phyllanthus emblica",
        "common_names": ["Amla", "Indian gooseberry"],
        "description": "A deciduous tree valued for its small, edible, sour fruit.",
        "medicinal_uses": "Traditionally associated with food and botanical preparations in South Asian herbal practices.",
        "traditional_applications": "Used in traditional cuisines and wellness preparations.",
        "additional_information": "Information is for educational purposes and is not medical advice.",
    },
    {
        "class_label": "Betel",
        "name": "Betel",
        "scientific_name": "Piper betle",
        "common_names": ["Betel", "Betel leaf", "Paan"],
        "description": "A perennial climbing vine with aromatic heart-shaped leaves.",
        "medicinal_uses": "Traditionally used in culinary and cultural preparations.",
        "traditional_applications": "Leaves are used as a culinary wrap and in cultural traditions across South and Southeast Asia.",
        "additional_information": "Chewing preparations may contain other ingredients with separate health considerations.",
    },
    {
        "class_label": "Curry",
        "name": "Curry leaf",
        "scientific_name": "Murraya koenigii",
        "common_names": ["Curry leaf", "Curry patta", "Sweet neem"],
        "description": "An aromatic tropical and subtropical tree whose leaves are used in cooking.",
        "medicinal_uses": "Used mainly as a culinary herb; also recorded in traditional botanical practices.",
        "traditional_applications": "Common in South Indian cooking and traditional household preparations.",
        "additional_information": "Information is for educational purposes and is not medical advice.",
    },
    {
        "class_label": "Hibiscus",
        "name": "Hibiscus",
        "scientific_name": "Hibiscus rosa-sinensis",
        "common_names": ["China rose", "Shoe flower", "Hibiscus"],
        "description": "A flowering shrub with large, showy flowers, widely cultivated in tropical and subtropical gardens.",
        "medicinal_uses": "Used in traditional beauty and botanical preparations.",
        "traditional_applications": "Flowers and leaves have been used in traditional hair and skin preparations.",
        "additional_information": "Species and cultivars vary, and identification should be confirmed before use.",
    },
    {
        "class_label": "Mint",
        "name": "Mint",
        "scientific_name": "Mentha species",
        "common_names": ["Mint", "Pudina", "Mentha"],
        "description": "An aromatic perennial herb with square stems and strongly scented leaves.",
        "medicinal_uses": "Commonly used as a culinary herb and in traditional aromatic preparations.",
        "traditional_applications": "Leaves are used in foods, beverages, and household preparations.",
        "additional_information": "The broad \"Mint\" class may include more than one Mentha species.",
    },
    {
        "class_label": "Neem",
        "name": "Neem",
        "scientific_name": "Azadirachta indica",
        "common_names": ["Neem", "Indian lilac", "Margosa"],
        "description": "A fast-growing evergreen tree native to the Indian subcontinent.",
        "medicinal_uses": "Leaves, seeds, and bark have long histories in traditional botanical practices.",
        "traditional_applications": "Recorded in South Asian agricultural, household, and traditional wellness contexts.",
        "additional_information": "Neem products vary substantially; verified plant identification and safe use require care.",
    },
    {
        "class_label": "Nelavembu",
        "name": "King of bitters",
        "scientific_name": "Andrographis paniculata",
        "common_names": ["Nelavembu", "King of bitters", "Green chiretta"],
        "description": "An annual herb with slender stems and small two-lipped flowers.",
        "medicinal_uses": "Used in several traditional South and Southeast Asian botanical systems.",
        "traditional_applications": "Known in traditional preparations and herbal literature.",
        "additional_information": "Concentrated extracts and individual supplements can differ in composition.",
    },
    {
        "class_label": "Thumbe",
        "name": "Thumbai",
        "scientific_name": "Leucas aspera",
        "common_names": ["Thumbe", "Thumbai", "Common leucas"],
        "description": "A small, hairy annual herb found across tropical and subtropical regions.",
        "medicinal_uses": "Recorded in traditional South Asian plant practices.",
        "traditional_applications": "Used in traditional household and herbal contexts.",
        "additional_information": "Identification may require close examination of leaves and flowers.",
    },
    {
        "class_label": "Tulsi",
        "name": "Holy basil",
        "scientific_name": "Ocimum tenuiflorum",
        "common_names": ["Tulsi", "Holy basil", "Sacred basil"],
        "description": "An aromatic perennial herb in the mint family, widely grown for religious and traditional uses.",
        "medicinal_uses": "Used in traditional South Asian botanical practices and culinary preparations.",
        "traditional_applications": "Cultivated around homes and temples and used in traditional offerings and preparations.",
        "additional_information": "Multiple Ocimum species and cultivars are commonly called Tulsi.",
    },
]


def seed_plants(apps, schema_editor):
    MedicinalPlant = apps.get_model("plants", "MedicinalPlant")
    for plant in PLANTS:
        MedicinalPlant.objects.update_or_create(
            class_label=plant["class_label"],
            defaults=plant,
        )


def remove_plants(apps, schema_editor):
    MedicinalPlant = apps.get_model("plants", "MedicinalPlant")
    MedicinalPlant.objects.filter(
        class_label__in=[plant["class_label"] for plant in PLANTS]
    ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("plants", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_plants, remove_plants),
    ]
