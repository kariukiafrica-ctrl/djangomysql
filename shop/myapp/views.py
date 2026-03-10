from django.shortcuts import render, redirect
from .forms import ProductForm
from django_daraja.mpesa.core import MpesaClient
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

# Homepage
def index(request):
    return render(request, 'index.html')

# Add product
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('index')
    else:
        form = ProductForm()
    return render(request, 'addproduct.html', {'form': form})

# Payment page
def home(request):
    return render(request, 'pay.html')

# STK Push view


def lipa_na_mpesa_online(request):
    if request.method == 'POST':
        phone_number = request.POST.get("phone")
        amount = request.POST.get("amount")

        if not phone_number or not amount:
            return HttpResponse("Phone number or amount missing", status=400)

        try:
            amount = int(amount)
        except ValueError:
            return HttpResponse("Invalid amount", status=400)

        if phone_number.startswith("0"):
            phone_number = "254" + phone_number[1:]

        account_reference = "firefox"
        transaction_desc = "Payment of school fees"
        callback_url = "https://leafy-untorpidly-octavia.ngrok-free.dev/callback/"

        try:
            cl = MpesaClient()
            response = cl.stk_push(phone_number, amount, account_reference, transaction_desc, callback_url)

            # Extract fields from response to make JSON serializable
            data = {
                "message": "STK Push sent. Check your phone.",
                "response_code": response.response_code,
                "response_description": response.response_description,
                "merchant_request_id": response.merchant_request_id,
                "checkout_request_id": response.checkout_request_id,
                "customer_message": response.customer_message,
            }

            return JsonResponse(data)
        except Exception as e:
            return HttpResponse(f"Error sending STK Push: {str(e)}", status=500)

    return HttpResponse("Invalid request", status=400)

# Callback endpoint
@csrf_exempt
def callback(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            print("Callback data:", data)
        except Exception as e:
            return JsonResponse({"ResultCode": 1, "ResultDesc": f"Error: {str(e)}"})

        return JsonResponse({"ResultCode": 0, "ResultDesc": "Accepted"})
    return HttpResponse("Invalid request", status=400)