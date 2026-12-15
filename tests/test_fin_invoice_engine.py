import json

from fin_invoice_engine import compute_invoice, due_date
from fin_invoice_engine.cli import main

ITEMS = [
    {"description": "Widget", "qty": 2, "unit_price": "50.00"},
    {"description": "Service", "qty": 1, "unit_price": "100.00", "tax_code": "reduced"},
]


def test_exclusive_vat_and_discount():
    result = compute_invoice(ITEMS, discount_pct=10, tax_rates={"standard": 20, "reduced": 5})
    assert result["subtotal"] == 180.0
    assert result["tax_total"] == 22.5
    assert result["total"] == 202.5


def test_inclusive_vat_and_credit():
    inclusive = compute_invoice(
        [{"qty": 1, "unit_price": "120.00"}], tax_rates={"standard": 20}, tax_inclusive=True
    )
    assert inclusive["subtotal"] == 100.0
    assert inclusive["tax_total"] == 20.0
    credit = compute_invoice(ITEMS, credit_note=True)
    assert credit["total"] < 0
    assert due_date("2026-01-01", 30) == "2026-01-31"


def test_cli(capsys):
    items = json.dumps(ITEMS)
    assert main(["--items", items, "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["total"] == 240.0
