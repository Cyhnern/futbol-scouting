"""HTML formu ile API için aynı kimlik ve puan kuralları."""
from decimal import Decimal


def parse_id(text):
    if isinstance(text, bool) or not isinstance(text, (str, int)):
        raise ValueError
    value = int(text or '')
    if not 0 < value <= 2147483647:
        raise ValueError
    return value


def parse_score(text):
    value = Decimal(str(text))
    if not value.is_finite() or not 1 <= value <= 10 or value != value.quantize(Decimal('0.1')):
        raise ValueError
    return value
