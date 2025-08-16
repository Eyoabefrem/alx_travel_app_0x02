from rest_framework import viewsets
from .models import Listing, Booking
from .serializers import ListingSerializer, BookingSerializer

class ListingViewSet(viewsets.ModelViewSet):
    """Provides CRUD operations for Listings"""
    queryset = Listing.objects.all()
    serializer_class = ListingSerializer

class BookingViewSet(viewsets.ModelViewSet):
    """Provides CRUD operations for Bookings"""
    queryset = Booking.objects.all()
    serializer_class = BookingSerializer


import requests
import uuid
from django.conf import settings
from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status
from .models import Booking, Payment

class InitiatePaymentView(APIView):
    def post(self, request, booking_id):
        booking = get_object_or_404(Booking, id=booking_id)
        amount = booking.price  # assuming Booking has a price field

        # Generate unique transaction reference
        tx_ref = str(uuid.uuid4())

        headers = {
            "Authorization": f"Bearer {settings.CHAPA_SECRET_KEY}",
            "Content-Type": "application/json",
        }

        payload = {
            "amount": str(amount),
            "currency": "ETB",
            "email": booking.user.email,  # assuming Booking has a user FK
            "first_name": booking.user.first_name,
            "last_name": booking.user.last_name,
            "tx_ref": tx_ref,
            "callback_url": "http://localhost:8000/api/payments/verify/",  # update for prod
        }

        response = requests.post(
            f"{settings.CHAPA_BASE_URL}/transaction/initialize",
            json=payload,
            headers=headers,
        )

        data = response.json()

        if data.get("status") == "success":
            # Save Payment record
            Payment.objects.create(
                booking=booking,
                amount=amount,
                transaction_id=tx_ref,
                status="Pending",
            )
            return Response(data, status=status.HTTP_200_OK)

        return Response(data, status=status.HTTP_400_BAD_REQUEST)


class VerifyPaymentView(APIView):
    def get(self, request, tx_ref):
        headers = {
            "Authorization": f"Bearer {settings.CHAPA_SECRET_KEY}",
        }

        response = requests.get(
            f"{settings.CHAPA_BASE_URL}/transaction/verify/{tx_ref}",
            headers=headers,
        )

        data = response.json()
        try:
            payment = Payment.objects.get(transaction_id=tx_ref)
        except Payment.DoesNotExist:
            return Response({"error": "Payment not found"}, status=status.HTTP_404_NOT_FOUND)

        if data.get("status") == "success" and data["data"]["status"] == "success":
            payment.status = "Completed"
            payment.save()
            # TODO: trigger Celery task for email confirmation
            return Response({"message": "Payment successful"}, status=status.HTTP_200_OK)

        payment.status = "Failed"
        payment.save()
        return Response({"message": "Payment failed"}, status=status.HTTP_400_BAD_REQUEST)
