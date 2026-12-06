# `nbrain-iraq-qatar-kuwait-tax` — Qatar GTA Dhareeba, Kuwait 3-Decimal KWD & Iraq GCT Fiscal Engine

Zero-dependency Python 3.10+ SDK, native Rust x64 CLI, and **Model Context Protocol (MCP)** server completing NBrain's Pan-Arab fiscal coverage across **Qatar (`QAR`)**, **Kuwait (`KWD` 3-decimal Fils)**, and **Iraq (`IQD`)**.

- **Live Remote Streamable-HTTP MCP Endpoint:** `https://nbra.in/mcp`

## Core Capabilities

1. **Qatar General Tax Authority (GTA — `ضريبة Dhareeba`):**
   - 10-digit Qatar TIN validation, exact `Decimal` 5% Non-Resident Services WHT, 50%/100% Selective Excise Tax, and QCB `QA` 29-character IBAN MOD-97 verification.
2. **Kuwait Ministry of Finance (MOF) & KNET `0.001 KWD` (3-Decimal Fils) Engine:**
   - Strict `0.001` (`ROUND_HALF_UP`) minor-unit Fils settlement (`1 KWD = 1,000 Fils`), 15% DMTT / Foreign CIT, 1% KFAS, 2.5% NLST, 1% Zakat statutory corporate deductions, and CBK `KW` 30-character IBAN MOD-97 verification.
3. **Iraq General Commission for Taxes (GCT) & CBI Compliance:**
   - 9-digit Iraqi TIN validation, Government Contract `3.3%` Withholding Retention + `0.2%` (`2‰`) Stamp Duty (`رسم الطابع`), 10%/15% sector sales tax, and Central Bank of Iraq `IQ` 23-character IBAN MOD-97 verification.

## Supply-Chain Safe Installation

```bash
pip install "git+https://github.com/NBrain-Studio/nbrain-iraq-qatar-kuwait-tax.git@v1.0.0"
docker run -i --rm ghcr.io/nbrain-studio/nbrain-iraq-qatar-kuwait-tax:1.0.0
```

## License

MIT © 2026 Eng. Nadeem Mohamed Badr El-Din & NBrain (`https://nbra.in`).
