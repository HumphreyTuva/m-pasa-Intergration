from rest_framework.throttling import SimpleRateThrottle


class PaymentConfirmThrottle(SimpleRateThrottle):
    """Rate-limits payment confirmation attempts per IP. Ready to enable."""

    scope = "payment_confirm"

    def get_cache_key(self, request, view):
        ident = self.get_ident(request)
        return self.cache_format % {"scope": self.scope, "ident": ident}


def success_response(data=None, message="Success", status_code=200):
    return {
        "success": True,
        "message": message,
        "data": data,
    }, status_code


def error_response(errors=None, message="Error", status_code=400):
    return {
        "success": False,
        "message": message,
        "errors": errors,
    }, status_code
