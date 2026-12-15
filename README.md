# fin-invoice-engine

Line-item invoice calculator handling per-line discounts, inclusive/exclusive VAT by tax code, credit notes, and payment terms. A Python package for fintech, ledgers, pricing, and risk mathematics that runs locally, with a test suite designed to pass completely offline.

## Problem

Invoice math must be penny-exact and explainable. This engine computes net/tax/total per line in Decimal, supports inclusive VAT extraction, and signs credit notes negative.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Compute an invoice:

```bash
fin-invoice-engine --items '[{"description":"Widget","qty":2,"unit_price":"50.00"}]' --json
```

3. Credit note with terms:

```bash
fin-invoice-engine --items '[{"qty":1,"unit_price":"10.00"}]' --credit-note --issue-date 2026-01-01
```

## Architecture

Line gross is qty×price minus line discount (falling back to the invoice discount). Exclusive VAT adds tax on net; inclusive VAT extracts `net − net/(1+rate)`. Rounding is half-up per line, so printed lines always sum to totals.

## Usage

```python
from fin_invoice_engine import compute_invoice

result = compute_invoice(items, tax_rates={"standard": 20})
print(result["total"])
```

CLI flags: required `--items JSON`, `--discount-pct`, `--tax-rates JSON`, `--tax-inclusive`, `--credit-note`, `--issue-date`, `--terms-days`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
