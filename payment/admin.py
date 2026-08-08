from django.contrib import admin
from .models import Payment

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    # Fixed: Changed 'reference' to 'merchant_reference' and 'transaction_code' to 'receipt_number'
    list_display = (
        'merchant_reference', 
        'phone_number', 
        'amount', 
        'receipt_number', 
        'status', 
        'created_at'
    )
    list_filter = ('status', 'created_at')
    search_fields = (
        'merchant_reference', 
        'phone_number', 
        'checkout_request_id', 
        'receipt_number'
    )
    readonly_fields = (
        'merchant_reference', 
        'checkout_request_id', 
        'merchant_request_id', 
        'created_at', 
        'updated_at'
    )