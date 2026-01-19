from django.urls import path
from .views import submit_payment, pending, sms_webhook

urlpatterns = [
    path("", submit_payment, name="submit"),
    path("pending/", pending, name="pending"),
    path("webhook/", sms_webhook),
]
