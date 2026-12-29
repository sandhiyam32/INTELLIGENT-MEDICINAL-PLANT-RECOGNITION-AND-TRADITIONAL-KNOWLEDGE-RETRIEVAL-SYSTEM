from PIL import Image, UnidentifiedImageError
from rest_framework import serializers
from django.conf import settings


class PlantImageSerializer(serializers.Serializer):
    image = serializers.ImageField()

    def validate_image(self, image):
        if image.size > settings.MAX_UPLOAD_SIZE:
            raise serializers.ValidationError("Image must be 10 MB or smaller.")

        try:
            image.seek(0)
            with Image.open(image) as decoded:
                if decoded.format not in {"JPEG", "PNG", "WEBP"}:
                    raise serializers.ValidationError("Use a JPEG, PNG, or WebP image.")
                if decoded.width * decoded.height > settings.MAX_IMAGE_PIXELS:
                    raise serializers.ValidationError("Image dimensions are too large to process.")
                decoded.verify()
            image.seek(0)
            with Image.open(image) as decoded:
                decoded.load()
        except serializers.ValidationError:
            raise
        except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError) as error:
            raise serializers.ValidationError("The uploaded file is not a valid, readable image.") from error
        finally:
            image.seek(0)
        return image
