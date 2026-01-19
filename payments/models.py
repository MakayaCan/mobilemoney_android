from django.db import models

class ClientPayment(models.Model):
    approval_code = models.CharField(max_length=50)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=10,
        choices=[
            ("PENDING", "Pending"),
            ("VERIFIED", "Verified"),
        ],
        default="PENDING",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.approval_code} - {self.status}"


class MerchantTransaction(models.Model):
    approval_code = models.CharField(max_length=50, unique=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    sender_name = models.CharField(max_length=100)
    raw_sms = models.TextField()
    received_at = models.DateTimeField(auto_now_add=True)
