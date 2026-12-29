import logging

from django.conf import settings
from rest_framework import status
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response

from plant_ml.predict import ModelUnavailableError, is_model_ready, predict_image
from .retrieval import get_plant_information
from .serializers import PlantImageSerializer


logger = logging.getLogger(__name__)


@api_view(["GET", "POST"])
@parser_classes([MultiPartParser, FormParser])
def identify_plant(request):
    if request.method == "GET":
        available = is_model_ready(settings.MODEL_PATH, settings.CLASS_LABELS_PATH)
        return Response({
            "available": available,
            "code": None if available else "model_not_trained",
            "message": (
                "A trained plant model is ready."
                if available
                else "The model has not been trained or its model and class-label files are not configured."
            ),
        })

    serializer = PlantImageSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(
            {"code": "invalid_image", "message": "The uploaded image could not be accepted.", "errors": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if not is_model_ready(settings.MODEL_PATH, settings.CLASS_LABELS_PATH):
        return Response(
            {
                "code": "model_not_trained",
                "message": "Plant identification is unavailable until a trained model and its class labels are installed.",
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    try:
        label, confidence = predict_image(
            serializer.validated_data["image"],
            settings.MODEL_PATH,
            settings.CLASS_LABELS_PATH,
        )
    except ModelUnavailableError as error:
        logger.error("Plant model could not be loaded: %s", error)
        return Response(
            {"code": "model_unavailable", "message": "The configured model could not be loaded. Check the model and class-label files."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    except Exception:
        logger.exception("Plant model prediction failed.")
        return Response(
            {"code": "prediction_failed", "message": "The model could not process this image."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    if confidence < settings.PREDICTION_CONFIDENCE_THRESHOLD:
        return Response({
            "status": "low_confidence",
            "predicted_label": label,
            "confidence": confidence,
            "plant": None,
            "message": "The model confidence is below the configured threshold. Try a clearer, well-lit photo of one leaf.",
        })

    plant = get_plant_information(label)
    if plant is None:
        return Response({
            "status": "information_unavailable",
            "predicted_label": label,
            "confidence": confidence,
            "plant": None,
            "message": "The model produced a confident label, but no matching plant information has been added to the database.",
        })

    return Response({
        "status": "identified",
        "predicted_label": label,
        "confidence": confidence,
        "plant": plant,
        "message": "Plant identified.",
    })
