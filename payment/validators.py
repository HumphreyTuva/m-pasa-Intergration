import re
from rest_framework.exceptions import ValidationError

def validate_kenyan_phone(value):
    """
    Validates Kenyan phone numbers matching:
    07xxxxxxxx, 01xxxxxxxx, 2547xxxxxxxx, 2541xxxxxxxx
    Reduces them to standard 254 format.
    """
    cleaned = str(value).strip().replace(" ", "").replace("+", "")
    
    # Matching regex patterns
    pattern = r'^(^(2547|2541)\d{8}$|^(07|01)\d{8}$)'
    if not re.match(pattern, cleaned):
        raise ValidationError("Invalid Kenyan phone number format.")
        
    # Standardize to 254...
    if cleaned.startswith('07'):
        cleaned = '2547' + cleaned[2:]
    elif cleaned.startswith('01'):
        cleaned = '2541' + cleaned[2:]
        
    return cleaned