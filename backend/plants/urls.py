from django.urls import path

from .views import identify_plant


urlpatterns = [
    path("identify/", identify_plant, name="identify-plant"),
]
