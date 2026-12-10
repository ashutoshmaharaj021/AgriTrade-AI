import unittest

from backend.quote_parser import (
    parse_quote_response,
    normalize_expense_unit
)


class TestQuoteParser(unittest.TestCase):

    def test_valid_quotation(self):
        quote = parse_quote_response({
            "buyer_name": "Sharma Traders",
            "crop": "Onion",
            "price": 19,
            "price_unit": "kg",
            "grading_deduction_percent": 5
        })

        self.assertEqual(quote.buyer_name, "Sharma Traders")
        self.assertEqual(quote.price_unit, "kg")

    def test_not_applicable_commission(self):
        quote = parse_quote_response({
            "commission_amount": None,
            "commission_unit": "Not Applicable"
        })

        self.assertEqual(quote.commission_amount, 0)
        self.assertEqual(quote.commission_unit, "inr")

    def test_kg_expense_normalization(self):
        self.assertEqual(
            normalize_expense_unit("kg"),
            "inr_per_kg"
        )

    def test_quintal_expense_normalization(self):
        self.assertEqual(
            normalize_expense_unit("quintal"),
            "inr_per_quintal"
        )

    def test_rupee_expense_normalization(self):
        self.assertEqual(
            normalize_expense_unit("₹"),
            "inr"
        )

    def test_percentage_normalization(self):
        self.assertEqual(
            normalize_expense_unit("%"),
            "percent"
        )

    def test_invalid_price(self):
        with self.assertRaises(ValueError):
            parse_quote_response({
                "price": -10,
                "price_unit": "kg"
            })

    def test_invalid_expense_unit(self):
        with self.assertRaises(ValueError):
            parse_quote_response({
                "transport_amount": 100,
                "transport_unit": "litres"
            })


if __name__ == "__main__":
    unittest.main()