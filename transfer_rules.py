"""Transfer hedefi HTML/API iş kuralları."""
from decimal import Decimal

TARGET_STATUSES = ('İzleniyor', 'Teklif Yapıldı', 'Anlaşıldı', 'Vazgeçildi')


def target_changes(body, *, creating=False):
    allowed = {'onerilen_bedel', 'durum', 'etiket'} | ({'oyuncu_id'} if creating else set())
    if not isinstance(body, dict) or not body or set(body) - allowed:
        raise ValueError
    values = {}
    if creating or 'onerilen_bedel' in body:
        raw = body.get('onerilen_bedel')
        amount = None if raw is None or raw == '' else Decimal(str(raw))
        if amount is not None and (not amount.is_finite() or not 0 <= amount <= Decimal('9999999999999.99')
                                   or amount != amount.quantize(Decimal('.01'))):
            raise ValueError
        values['Onerilen_Bedel'] = amount
    if creating or 'durum' in body:
        status = body.get('durum', 'İzleniyor')
        if status not in TARGET_STATUSES:
            raise ValueError
        values['Durum'] = status
    if creating or 'etiket' in body:
        label = body.get('etiket')
        if label is not None and (not isinstance(label, str) or len(label) > 100):
            raise ValueError
        values['Etiket'] = label.strip() or None if label is not None else None
    return values
