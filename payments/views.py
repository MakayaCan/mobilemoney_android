from decimal import Decimal, ROUND_HALF_UP
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import ClientPayment, MerchantTransaction
from .utils import parse_transaction


def normalize_amount(value):
    """
    Ensure amounts like 0.5 and 0.50 match reliably
    """
    return Decimal(value).quantize(Decimal("0.00"), rounding=ROUND_HALF_UP)


def submit_payment(request):
    if request.method == "POST":
        amount = normalize_amount(request.POST["amount"])

        # save the following information into database
        # name, amount, status

        ClientPayment.objects.create(
            approval_code=request.POST["approval_code"].strip(),
            amount=amount,
        )

        return redirect("pending")

    return render(request, "submit.html")


def pending(request):
    return render(request, "pending.html")


# @csrf_exempt
# def sms_webhook(request):
#     if request.method != "POST":
#         return JsonResponse({"error": "Invalid method"}, status=405)

#     sms_text = request.POST.get("sms_text")
#     if not sms_text:
#         return JsonResponse({"error": "Missing sms_text"}, status=400)

#     parsed = parse_transaction(sms_text)
#     if not parsed:
#         return JsonResponse({"error": "Invalid SMS format"}, status=400)

#     # Normalize parsed SMS amount
#     # parsed_amount = normalize_amount(parsed["amount"])
#     parsed_amount = parsed["amount"]

#     tx, created = MerchantTransaction.objects.get_or_create(
#         approval_code=parsed["approval_code"],
#         defaults={
#             "amount": parsed_amount,
#             "sender_name": parsed["sender"],
#             "raw_sms": sms_text,
#         },
#     )

#     # Auto-match only if this is a NEW merchant transaction
#     if created:
#         ClientPayment.objects.filter(
#             approval_code=tx.approval_code,
#             amount=parsed_amount,
#             status="PENDING",
#         ).update(status="VERIFIED")

#     return JsonResponse({"status": "ok"})

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def sms_webhook(request):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid method"}, status=405)

    sms_text = request.POST.get("sms_text")
    if not sms_text:
        return JsonResponse({"error": "Missing sms_text"}, status=400)

    parsed = parse_transaction(sms_text)
    if not parsed:
        return JsonResponse({"error": "Invalid SMS format"}, status=400)

    # Normalize parsed SMS amount
    parsed_amount = parsed["amount"]

    tx, created = MerchantTransaction.objects.get_or_create(
        approval_code=parsed["approval_code"],
        defaults={
            "amount": parsed_amount,
            "sender_name": parsed["sender"],
            "raw_sms": sms_text,
        },
    )

    response_payload = {
        "status": "ok",
        "created": created,
        "transaction": {
            "id": tx.id,
            "approval_code": tx.approval_code,
            "amount": str(tx.amount),
            "sender": tx.sender_name,
            "raw_sms": tx.raw_sms,
        },
        "parsed": parsed,
    }

    # expectedPaymentDetails = read name, amount where status = 'PENDING'

    # validate:
    # parsed[sender] == expectedPaymentDetails["name"]
    # parsed[amount] == expectedPaymentDetails["amount"]

    # if matched, display "Payment Process Successfully"

    return JsonResponse(response_payload, status=201 if created else 200)

