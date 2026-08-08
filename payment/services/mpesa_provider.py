import base64
import logging
import requests
from datetime import datetime
from django.conf import settings

logger = logging.getLogger(__name__)

class MPesaProvider:

    @classmethod
    def get_base_url(cls) -> str:
        """
        Dynamically resolves the API base URL at runtime to prevent
        import-time module caching issues.
        """
        if hasattr(settings, "MPESA_BASE_URL"):
            return settings.MPESA_BASE_URL
        env = getattr(settings, "MPESA_ENV", getattr(settings, "MPESA_ENVIRONMENT", "production")).lower()
        return "https://api.safaricom.co.ke" if env == "production" else "https://sandbox.safaricom.co.ke"

    @classmethod
    def get_access_token(cls) -> str:
        """
        Generates OAuth access token from Safaricom Daraja API.
        """
        url = f"{cls.get_base_url()}/oauth/v1/generate?grant_type=client_credentials"
        consumer_key = getattr(settings, "MPESA_CONSUMER_KEY", "")
        consumer_secret = getattr(settings, "MPESA_CONSUMER_SECRET", "")

        response = requests.get(url, auth=(consumer_key, consumer_secret), timeout=30)
        response.raise_for_status()
        return response.json().get("access_token")

    @classmethod
    def generate_password(cls, shortcode: str, passkey: str, timestamp: str) -> str:
        """
        Generates base64 encoded password required for STK Push using the Online Shortcode.
        """
        data_to_encode = f"{shortcode}{passkey}{timestamp}"
        encoded_bytes = base64.b64encode(data_to_encode.encode("utf-8"))
        return encoded_bytes.decode("utf-8")

    @classmethod
    def send_stk_push(cls, phone_number: str, amount: float, merchant_reference: str) -> dict:
        """
        Initiates a Lipa na M-Pesa Buy Goods STK Push request.
        """
        access_token = cls.get_access_token()
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")

        # Load environment variables dynamically per request
        shortcode = getattr(settings, "MPESA_SHORTCODE", "4501989")
        till_number = getattr(settings, "MPESA_TILL_NUMBER", "1545717")
        passkey = getattr(settings, "MPESA_PASSKEY", "")
        callback_url = getattr(settings, "MPESA_CALLBACK_URL", "")

        password = cls.generate_password(shortcode, passkey, timestamp)

        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }

        # Payload mapped for Buy Goods / Till integration
        payload = {
            "BusinessShortCode": shortcode,            # 4501989 (Online Business Shortcode)
            "Password": password,
            "Timestamp": timestamp,
            "TransactionType": "CustomerBuyGoodsOnline", # Required for Buy Goods Tills
            "Amount": int(amount),
            "PartyA": phone_number,
            "PartyB": till_number,                     # 1545717 (Receiving Till Number)
            "PhoneNumber": phone_number,
            "CallBackURL": callback_url,
            "AccountReference": merchant_reference,
            "TransactionDesc": f"Payment for {merchant_reference}"
        }

        url = f"{cls.get_base_url()}/mpesa/stkpush/v1/processrequest"
        response = requests.post(url, json=payload, headers=headers, timeout=30)

        if response.status_code != 200:
            logger.error(f"Daraja API Error ({response.status_code}): {response.text}")

        response.raise_for_status()
        return response.json()