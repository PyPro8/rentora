import re
from urllib.parse import quote


def normalize_nigerian_phone(phone):
    """Normalize a Nigerian phone number into international format without '+'
    (the format wa.me expects), e.g. '08012345678' -> '2348012345678'.

    Also tolerates numbers already in +234 / 234 format, and falls back
    to returning digits-only if the pattern isn't recognized.
    """
    digits = re.sub(r"\D", "", phone or "")

    if digits.startswith("234"):
        return digits
    if digits.startswith("0") and len(digits) == 11:
        return "234" + digits[1:]
    if len(digits) == 10:
        # Assume local number missing leading 0
        return "234" + digits

    return digits  # best effort fallback


def build_whatsapp_link(phone, property_title):
    normalized = normalize_nigerian_phone(phone)
    message = (
        f"Hello, I found \"{property_title}\" on Rentora and I'm interested in it. "
        "Is it still available?"
    )
    return f"https://wa.me/{normalized}?text={quote(message)}"


def format_price(value):
    try:
        return f"₦{value:,.0f}"
    except (TypeError, ValueError):
        return "₦0"
