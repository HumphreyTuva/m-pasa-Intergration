from rest_framework import serializers
from .models import Payment
from .validators import validate_kenyan_phone

class STKPushSerializer(serializers.Serializer):
    phone_number = serializers.CharField(validators=[validate_kenyan_phone])
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=1.0)

    def validate_phone_number(self, value):
        return validate_kenyan_phone(value)

class PaymentStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            'checkout_request_id', 
            'merchant_reference', 
            'phone_number', 
            'amount', 
            'status', 
            'receipt_number',
            'created_at'
        ]