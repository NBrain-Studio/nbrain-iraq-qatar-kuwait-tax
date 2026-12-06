import unittest

from nbrain_iraq_qatar_kuwait_tax import (
    calculate_iraq_contract_settlement,
    calculate_kuwait_kwd_settlement,
    calculate_qatar_dhareeba_wht,
    validate_iq_qa_kw_iban,
    validate_tax_tin,
)


class TestIqQaKwFiscal(unittest.TestCase):
    def test_qatar_dhareeba_and_iban(self):
        res = calculate_qatar_dhareeba_wht("10000.00", non_resident_service=True)
        self.assertEqual(res["dhareeba_wht_5pct"], "500.00")
        self.assertEqual(res["net_payable_to_vendor"], "9500.00")
        self.assertTrue(validate_iq_qa_kw_iban("QA58DOHB00001234567890ABCDEFG")["valid"])
        self.assertTrue(validate_tax_tin("QA", "5001234567")["valid"])

    def test_kuwait_3decimal_fils_and_dmtt(self):
        pos = calculate_kuwait_kwd_settlement("12.3456")
        self.assertEqual(pos["amount_kwd"], "12.346")
        self.assertEqual(pos["exact_fils"], "12346")

        corp = calculate_kuwait_kwd_settlement("100000.000", is_corporate_profit_assessment=True, apply_dmtt_15pct=True)
        self.assertEqual(corp["dmtt_cit_15pct_kwd"], "15000.000")
        self.assertEqual(corp["total_statutory_levies_kwd"], "19500.000")
        self.assertTrue(validate_iq_qa_kw_iban("KW81CBKU0000000000001234560101")["valid"])

    def test_iraq_contract_wht_and_stamp_duty(self):
        iq = calculate_iraq_contract_settlement("100000000", government_contract=True)
        self.assertEqual(iq["gct_wht_retention_3_3pct_iqd"], "3300000")
        self.assertEqual(iq["stamp_duty_0_2pct_iqd"], "200000")
        self.assertEqual(iq["net_disbursed_iqd"], "96500000")
        self.assertTrue(validate_iq_qa_kw_iban("IQ98NBIQ850123456789012")["valid"])

    def test_float_forbidden(self):
        with self.assertRaises(TypeError):
            calculate_kuwait_kwd_settlement(12.345)


if __name__ == "__main__":
    unittest.main()
