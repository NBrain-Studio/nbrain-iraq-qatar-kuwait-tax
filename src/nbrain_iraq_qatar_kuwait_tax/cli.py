from __future__ import annotations

import argparse
import json
import sys

from .fiscal import (
    calculate_iraq_contract_settlement,
    calculate_kuwait_kwd_settlement,
    calculate_qatar_dhareeba_wht,
    validate_iq_qa_kw_iban,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="nbrain-iq-qa-kw", description="Qatar, Kuwait & Iraq Fiscal CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_qa = sub.add_parser("qatar")
    p_qa.add_argument("amount")

    p_kw = sub.add_parser("kuwait")
    p_kw.add_argument("amount")
    p_kw.add_argument("--corporate", action="store_true")
    p_kw.add_argument("--dmtt", action="store_true")

    p_iq = sub.add_parser("iraq")
    p_iq.add_argument("amount")

    p_ib = sub.add_parser("iban")
    p_ib.add_argument("iban")

    args = parser.parse_args(argv)
    if args.cmd == "qatar":
        print(json.dumps(calculate_qatar_dhareeba_wht(args.amount), indent=2))
        return 0
    if args.cmd == "kuwait":
        print(json.dumps(calculate_kuwait_kwd_settlement(args.amount, is_corporate_profit_assessment=args.corporate, apply_dmtt_15pct=args.dmtt), indent=2))
        return 0
    if args.cmd == "iraq":
        print(json.dumps(calculate_iraq_contract_settlement(args.amount), indent=2))
        return 0
    if args.cmd == "iban":
        res = validate_iq_qa_kw_iban(args.iban)
        print(json.dumps(res, indent=2))
        return 0 if res["valid"] else 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
