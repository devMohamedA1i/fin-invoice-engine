"""CLI for fin-invoice-engine."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import compute_invoice, due_date


def build_parser():
    p = argparse.ArgumentParser(
        prog="fin-invoice-engine", description="Compute invoice totals with VAT handling."
    )
    p.add_argument("--items", required=True, help="JSON list of line items")
    p.add_argument("--discount-pct", type=float, default=0)
    p.add_argument("--tax-rates", default='{"standard": 20}', help="JSON map tax_code -> percent")
    p.add_argument("--tax-inclusive", action="store_true")
    p.add_argument("--credit-note", action="store_true")
    p.add_argument("--issue-date", default="2026-01-01")
    p.add_argument("--terms-days", type=int, default=30)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        items = json.loads(args.items)
        result = compute_invoice(
            items,
            discount_pct=args.discount_pct,
            tax_rates=json.loads(args.tax_rates),
            tax_inclusive=args.tax_inclusive,
            credit_note=args.credit_note,
        )
        result["due_date"] = due_date(args.issue_date, args.terms_days)
        print(
            json.dumps(result, indent=2)
            if args.json
            else f"total={result['total']} tax={result['tax_total']} due={result['due_date']}"
        )
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
