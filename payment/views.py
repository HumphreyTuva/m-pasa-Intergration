import logging
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Payment
from .serializers import STKPushSerializer, PaymentStatusSerializer
from .services.payment_service import PaymentService

# Initialize a logger to debug callback data in your terminal
logger = logging.getLogger(__name__)

class STKPushView(APIView):
    def post(self, request):
        serializer = STKPushSerializer(data=request.data)
        if serializer.is_valid():
            try:
                payment = PaymentService.initiate_stk_push(
                    phone_number=serializer.validated_data['phone_number'],
                    amount=serializer.validated_data['amount']
                )
                return Response(
                    PaymentStatusSerializer(payment).data, 
                    status=status.HTTP_202_ACCEPTED
                )
            except Exception as e:
                logger.error(f"STK Push initiation failed: {str(e)}")
                return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class MpesaCallbackView(APIView):
    """
    Safaricom pings this endpoint for two different things:
    1. STK Push results, after the user enters their PIN on our checkout flow.
    2. C2B Confirmations, if a customer pays the till directly (M-Pesa app /
       *234#) instead of going through our checkout — same URL is registered
       for both under Daraja's URL Management.
    We detect which shape arrived and route accordingly.
    """
    def post(self, request):
        # 1. Log the payload so you can debug what Safaricom sent
        logger.info(f"Incoming M-Pesa Callback Payload: {request.data}")

        is_stk_push = 'Body' in request.data and 'stkCallback' in request.data.get('Body', {})

        try:
            if is_stk_push:
                # 2a. STK Push checkout flow
                PaymentService.process_callback(request.data)
            else:
                # 2b. Direct C2B till payment (bypassed our checkout)
                PaymentService.process_c2b_confirmation(request.data)

            # 3. Safaricom expects this exact JSON response format
            return Response({
                "ResultCode": 0, 
                "ResultDesc": "Confirmation received successfully"
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Error processing M-Pesa Callback: {str(e)}")
            # Even if our processing fails, return a 200/400 explicitly with the error
            return Response({
                "ResultCode": 1, 
                "ResultDesc": f"Callback processing failed: {str(e)}"
            }, status=status.HTTP_400_BAD_REQUEST)


class PaymentStatusView(APIView):
    def get(self, request, checkout_request_id):
        # Ensure we fetch the most up-to-date payment object
        payment = get_object_or_404(Payment, checkout_request_id=checkout_request_id)
        return Response(PaymentStatusSerializer(payment).data, status=status.HTTP_200_OK)