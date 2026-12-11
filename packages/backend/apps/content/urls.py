from django.urls import path

from . import views

urlpatterns = [
    path("contact/", views.ContactRequestAPI.as_view(), name="contact-request"),
]
