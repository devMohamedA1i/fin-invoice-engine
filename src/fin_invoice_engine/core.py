"""Invoice calculation: discounts, inclusive/exclusive VAT, credit notes."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")


def _dec(value):
    return Decimal(str(value))


def _money(value):
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def compute_invoice(items, discount_pct=0, tax_rates=None, tax_inclusive=False, credit_note=False):
    tax_rates = tax_rates or {}
    lines = []
    subtotal = Decimal("0")
    tax_total = Decimal("0")
    for item in items or []:
        qty = _dec(item.get("qty", 1))
        price = _dec(item.get("unit_price", 0))
        line_tax_rate = _dec(
            tax_rates.get(item.get("tax_code", "standard"), tax_rates.get("standard", 0))
        )
        gross = qty * price
        discount = gross * _dec(item.get("discount_pct", discount_pct)) / 100
        net = gross - discount
        if tax_inclusive:
            tax = net - net / (1 + line_tax_rate / 100)
            net_ex_tax = net - tax
        else:
            tax = net * line_tax_rate / 100
            net_ex_tax = net
        net_ex_tax = _money(net_ex_tax)
        tax = _money(tax)
        line_total = _money(net_ex_tax + tax)
        subtotal += net_ex_tax
        tax_total += tax
        lines.append(
            {
                "description": item.get("description", ""),
                "qty": float(qty),
                "unit_price": float(price),
                "net": float(net_ex_tax),
                "tax": float(tax),
                "total": float(line_total),
                "tax_code": item.get("tax_code", "standard"),
            }
        )
    total = subtotal + tax_total
    sign = -1 if credit_note else 1
    return {
        "lines": lines,
        "subtotal": float(subtotal * sign),
        "tax_total": float(tax_total * sign),
        "total": float(total * sign),
        "discount_pct": discount_pct,
        "tax_inclusive": tax_inclusive,
        "credit_note": credit_note,
    }


def due_date(issue_date, terms_days=30):
    start = issue_date if isinstance(issue_date, date) else date.fromisoformat(str(issue_date)[:10])
    return (start + timedelta(days=int(terms_days))).isoformat()
