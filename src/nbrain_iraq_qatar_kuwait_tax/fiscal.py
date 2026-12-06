from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any

IBAN_SPECS = {"QA": 29, "KW": 30, "IQ": 23}


def _dec(val: Any, quant: str = "0.01") -> Decimal:
    if isinstance(val, float):
        raise TypeError("Binary float is prohibited in fiscal calculations; pass str or Decimal.")
    try:
        return Decimal(str(val)).quantize(Decimal(quant), rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"Invalid decimal amount: {val!r}") from exc


def validate_tax_tin(country: str, tin: str) -> dict[str, Any]:
    cc = country.upper().strip()
    digits = "".join(c for c in str(tin) if c.isdigit())
    if cc == "QA":
        ok = len(digits) == 10 and not digits.startswith("0")
        return {"valid": ok, "country": "QA", "authority": "Qatar GTA (Dhareeba)", "normalized_tin": digits}
    if cc == "IQ":
        ok = len(digits) == 9 and not digits.startswith("0")
        return {"valid": ok, "country": "IQ", "authority": "Iraq General Commission for Taxes (GCT)", "normalized_tin": digits}
    if cc == "KW":
        ok = len(digits) in (10, 12) and not digits.startswith("0")
        return {"valid": ok, "country": "KW", "authority": "Kuwait Ministry of Finance (MOF)", "normalized_tin": digits}
    raise ValueError(f"Unsupported country code {cc!r}; expected QA, KW, or IQ.")


def validate_iq_qa_kw_iban(iban: str) -> dict[str, Any]:
    clean = re.sub(r"\s+", "", str(iban)).upper()
    cc = clean[:2]
    if cc not in IBAN_SPECS:
        return {"valid": False, "iban": clean, "error": f"Country {cc!r} not in QA/KW/IQ."}
    if len(clean) != IBAN_SPECS[cc] or not clean[2:4].isdigit() or not clean.isalnum():
        return {"valid": False, "iban": clean, "error": f"{cc} IBAN must be {IBAN_SPECS[cc]} alphanumeric characters."}
    rearranged = clean[4:] + clean[:4]
    numeric = "".join(str(ord(ch) - 55) if ch.isalpha() else ch for ch in rearranged)
    ok = int(numeric) % 97 == 1
    return {
        "valid": ok,
        "country": cc,
        "iban": clean,
        "bank_code": clean[4:8],
        "error": None if ok else "ISO 13616 Modulo-97 check failed.",
    }


def calculate_qatar_dhareeba_wht(
    gross_qar: str | Decimal,
    *,
    non_resident_service: bool = True,
    excise_category: str = "none",
) -> dict[str, str]:
    gross = _dec(gross_qar, "0.01")
    wht_rate = Decimal("0.05") if non_resident_service else Decimal("0.00")
    excise_map = {"none": Decimal("0"), "carbonated": Decimal("0.50"), "energy_tobacco": Decimal("1.00")}
    if excise_category not in excise_map:
        raise ValueError(f"Unknown excise_category: {excise_category}")
    wht = (gross * wht_rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    excise = (gross * excise_map[excise_category]).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    net_remittance = gross - wht
    return {
        "currency": "QAR",
        "minor_unit_decimals": "2",
        "gross_amount": f"{gross:.2f}",
        "dhareeba_wht_5pct": f"{wht:.2f}",
        "selective_excise_tax": f"{excise:.2f}",
        "total_with_excise": f"{(gross + excise):.2f}",
        "net_payable_to_vendor": f"{net_remittance:.2f}",
    }


def calculate_kuwait_kwd_settlement(
    amount_kwd: str | Decimal,
    *,
    is_corporate_profit_assessment: bool = False,
    apply_dmtt_15pct: bool = False,
) -> dict[str, str]:
    amt = _dec(amount_kwd, "0.001")
    fils = int((amt * Decimal("1000")).to_integral_value(rounding=ROUND_HALF_UP))
    if not is_corporate_profit_assessment:
        return {
            "currency": "KWD",
            "minor_unit_decimals": "3",
            "amount_kwd": f"{amt:.3f}",
            "exact_fils": str(fils),
            "vat_kwd": "0.000",
            "total_kwd": f"{amt:.3f}",
        }
    cit_rate = Decimal("0.15") if apply_dmtt_15pct else Decimal("0.00")
    cit = (amt * cit_rate).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)
    kfas = (amt * Decimal("0.01")).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)
    nlst = (amt * Decimal("0.025")).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)
    zakat = (amt * Decimal("0.01")).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)
    total_levies = cit + kfas + nlst + zakat
    return {
        "currency": "KWD",
        "minor_unit_decimals": "3",
        "taxable_profit_kwd": f"{amt:.3f}",
        "exact_fils": str(fils),
        "dmtt_cit_15pct_kwd": f"{cit:.3f}",
        "kfas_1pct_kwd": f"{kfas:.3f}",
        "nlst_2_5pct_kwd": f"{nlst:.3f}",
        "zakat_1pct_kwd": f"{zakat:.3f}",
        "total_statutory_levies_kwd": f"{total_levies:.3f}",
        "net_distributable_kwd": f"{(amt - total_levies):.3f}",
    }


def calculate_iraq_contract_settlement(
    contract_iqd: str | Decimal,
    *,
    government_contract: bool = True,
    sales_tax_rate_pct: str = "0",
) -> dict[str, str]:
    gross = _dec(contract_iqd, "1")
    sales_rate = _dec(sales_tax_rate_pct, "0.01") / Decimal("100")
    sales_tax = (gross * sales_rate).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    wht_3_3 = (gross * Decimal("0.033")).quantize(Decimal("1"), rounding=ROUND_HALF_UP) if government_contract else Decimal("0")
    stamp_0_2 = (gross * Decimal("0.002")).quantize(Decimal("1"), rounding=ROUND_HALF_UP) if government_contract else Decimal("0")
    net_disbursed = gross + sales_tax - wht_3_3 - stamp_0_2
    return {
        "currency": "IQD",
        "contract_amount_iqd": f"{gross:.0f}",
        "sector_sales_tax_iqd": f"{sales_tax:.0f}",
        "gct_wht_retention_3_3pct_iqd": f"{wht_3_3:.0f}",
        "stamp_duty_0_2pct_iqd": f"{stamp_0_2:.0f}",
        "net_disbursed_iqd": f"{net_disbursed:.0f}",
    }
