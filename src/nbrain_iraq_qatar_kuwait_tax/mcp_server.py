from __future__ import annotations

import json
import sys
from typing import Any

from .fiscal import (
    calculate_iraq_contract_settlement,
    calculate_kuwait_kwd_settlement,
    calculate_qatar_dhareeba_wht,
    validate_iq_qa_kw_iban,
    validate_tax_tin,
)

TOOLS = [
    {
        "name": "calculate_qatar_dhareeba_tax",
        "description": "Calculate exact Decimal Qatar GTA Dhareeba 5% Non-Resident WHT and 50%/100% Selective Excise Tax in QAR.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "gross_qar": {"type": "string"},
                "non_resident_service": {"type": "boolean", "default": True},
                "excise_category": {"type": "string", "enum": ["none", "carbonated", "energy_tobacco"], "default": "none"},
            },
            "required": ["gross_qar"],
        },
    },
    {
        "name": "calculate_kuwait_3decimal_kwd",
        "description": "Calculate exact 3-decimal Kuwait KWD (1,000 Fils) POS or MOF corporate levies (15% DMTT, 1% KFAS, 2.5% NLST, 1% Zakat).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "amount_kwd": {"type": "string"},
                "is_corporate_profit_assessment": {"type": "boolean", "default": False},
                "apply_dmtt_15pct": {"type": "boolean", "default": False},
            },
            "required": ["amount_kwd"],
        },
    },
    {
        "name": "calculate_iraq_gct_contract",
        "description": "Calculate Iraq GCT government contract 3.3% WHT retention, 0.2% Stamp Duty, and sector sales tax in IQD.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "contract_iqd": {"type": "string"},
                "government_contract": {"type": "boolean", "default": True},
                "sales_tax_rate_pct": {"type": "string", "default": "0"},
            },
            "required": ["contract_iqd"],
        },
    },
    {
        "name": "validate_qa_kw_iq_iban_and_tin",
        "description": "Validate ISO 13616 MOD-97 IBANs or Tax TINs for Qatar (QA), Kuwait (KW), and Iraq (IQ).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "iban": {"type": "string"},
                "country": {"type": "string", "enum": ["QA", "KW", "IQ"]},
                "tin": {"type": "string"},
            },
        },
    },
]


def handle_rpc(req: dict[str, Any]) -> dict[str, Any] | None:
    method = req.get("method")
    req_id = req.get("id")
    params = req.get("params") or {}
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "nbrain-iraq-qatar-kuwait-mcp", "version": "1.0.0"},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        try:
            if name == "calculate_qatar_dhareeba_tax":
                res = calculate_qatar_dhareeba_wht(
                    args["gross_qar"],
                    non_resident_service=bool(args.get("non_resident_service", True)),
                    excise_category=args.get("excise_category", "none"),
                )
            elif name == "calculate_kuwait_3decimal_kwd":
                res = calculate_kuwait_kwd_settlement(
                    args["amount_kwd"],
                    is_corporate_profit_assessment=bool(args.get("is_corporate_profit_assessment", False)),
                    apply_dmtt_15pct=bool(args.get("apply_dmtt_15pct", False)),
                )
            elif name == "calculate_iraq_gct_contract":
                res = calculate_iraq_contract_settlement(
                    args["contract_iqd"],
                    government_contract=bool(args.get("government_contract", True)),
                    sales_tax_rate_pct=str(args.get("sales_tax_rate_pct", "0")),
                )
            elif name == "validate_qa_kw_iq_iban_and_tin":
                res = {}
                if args.get("iban"):
                    res["iban_check"] = validate_iq_qa_kw_iban(args["iban"])
                if args.get("country") and args.get("tin"):
                    res["tin_check"] = validate_tax_tin(args["country"], args["tin"])
            else:
                raise ValueError(f"Unknown tool: {name}")
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False)}]},
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"isError": True, "content": [{"type": "text", "text": str(exc)}]},
            }
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main() -> None:
    for line in sys.stdin:
        if line.strip():
            resp = handle_rpc(json.loads(line))
            if resp is not None:
                sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
                sys.stdout.flush()


if __name__ == "__main__":
    main()
