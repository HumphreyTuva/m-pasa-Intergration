import uuid
import logging
from payment.models import Payment
from .mpesa_provider import MPesaProvider

logger = logging.getLogger(__name__)

class PaymentService:
    
    @staticmethod
    def initiate_stk_push(phone_number: str, amount: float) -> Payment:
        # 1. Generate a unique reference for this transaction
        merchant_reference = f"REF-{uuid.uuid4().hex[:8].upper()}"
        
        # 2. Create a pending payment record in our database
        payment = Payment.objects.create(
            merchant_reference=merchant_reference,
            phone_number=phone_number,
            amount=amount,
            status='PENDING'
        )
        
        try:
            # 3. Trigger the real Safaricom Daraja API
            response = MPesaProvider.send_stk_push(
                phone_number=phone_number,
                amount=amount,
                merchant_reference=merchant_reference
            )
            
            # 4. Save Safaricom's identifiers to our database
            payment.checkout_request_id = response.get("CheckoutRequestID")
            payment.merchant_request_id = response.get("MerchantRequestID")
            payment.status = 'PROCESSING'
            payment.save()
            
            return payment
            
        except Exception as e:
            # If the API call fails, mark transaction as failed
            payment.status = 'FAILED'
            payment.save()
            raise e

    @staticmethod
    def process_callback(callback_data: dict) -> Payment:
        """
        Parses the JSON webhook payload Safaricom POSTs to your callback URL
        and updates the database transaction status.
        """
        # Safaricom's webhook wraps everything inside Body -> stkCallback
        stk_callback = callback_data.get('Body', {}).get('stkCallback', {})
        checkout_request_id = stk_callback.get('CheckoutRequestID')
        result_code = stk_callback.get('ResultCode') # 0 means payment succeeded
        
        if not checkout_request_id:
            logger.error("Callback received but 'CheckoutRequestID' is missing.")
            raise ValueError("Invalid callback payload: CheckoutRequestID missing.")

        try:
            # Find the pending transaction using the CheckoutRequestID
            payment = Payment.objects.get(checkout_request_id=checkout_request_id)
            
            # ResultCode 0 is a SUCCESSFUL transaction
            if result_code == 0:
                payment.status = 'SUCCESSFUL'
                
                # OPTIONAL: Extract the official M-Pesa Receipt Number (e.g., QHJ7...)
                metadata = stk_callback.get('CallbackMetadata', {}).get('Item', [])
                for item in metadata:
                    if item.get('Name') == 'MpesaReceiptNumber':
                        payment.receipt_number = item.get('Value')
                        break
                
                logger.info(f"Payment {payment.merchant_reference} marked SUCCESSFUL.")
            
            # ResultCode non-zero means cancellation or failure (e.g. 1032 = cancelled by user)
            else:
                payment.status = 'FAILED'
                payment.failure_reason = stk_callback.get('ResultDesc', 'Transaction failed.')
                logger.warning(f"Payment {payment.merchant_reference} marked FAILED. Reason: {payment.failure_reason}")

            payment.save()
            return payment

        except Payment.DoesNotExist:
            logger.error(f"Payment with checkout_id {checkout_request_id} not found in our database.")
            raise ValueError(f"Payment with CheckoutRequestID {checkout_request_id} does not exist.")

    @staticmethod
    def process_c2b_confirmation(callback_data: dict) -> Payment:
        """
        Handles a C2B Confirmation payload — sent when a customer pays the
        till directly (M-Pesa app / *234#) rather than through our STK Push
        checkout flow. This payload has no 'Body.stkCallback' wrapper and no
        CheckoutRequestID, since we never initiated it.
        """
        trans_id = callback_data.get('TransID')
        msisdn = callback_data.get('MSISDN', '')
        amount = callback_data.get('TransAmount', '0')

        if not trans_id:
            logger.error("C2B confirmation received but 'TransID' is missing.")
            raise ValueError("Invalid C2B payload: TransID missing.")

        # Avoid duplicate records if Safaricom retries the same confirmation
        existing = Payment.objects.filter(receipt_number=trans_id).first()
        if existing:
            logger.info(f"C2B confirmation for {trans_id} already recorded, skipping duplicate.")
            return existing

        payment = Payment.objects.create(
            merchant_reference=f"C2B-{trans_id}",
            phone_number=msisdn,
            amount=amount,
            status='SUCCESSFUL',
            receipt_number=trans_id,
        )
        logger.info(f"C2B direct-till payment recorded: {payment.merchant_reference} (KES {amount} from {msisdn}).")
        return payment