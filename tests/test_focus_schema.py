import unittest
from decimal import Decimal

from scripts.focus_schema import FOCUS_SCHEMA, decimal6


class FocusSchemaTests(unittest.TestCase):
    def test_focus_schema_has_required_fields(self):
        required = {
            "CloudProvider",
            "BillingAccountId",
            "SubAccountId",
            "BillingPeriodStart",
            "BillingPeriodEnd",
            "ChargePeriodStart",
            "ChargePeriodEnd",
            "ServiceName",
            "ServiceCategory",
            "ResourceId",
            "Region",
            "ConsumedQuantity",
            "ConsumedUnit",
            "EffectiveCost",
            "BillingCurrency",
        }
        self.assertTrue(required.issubset(set(FOCUS_SCHEMA.names)))

    def test_decimal6_normalizes_cost(self):
        value = decimal6("1.23456789")
        self.assertEqual(value, Decimal("1.234568"))

    def test_decimal6_rejects_invalid_value(self):
        self.assertIsNone(decimal6("not-a-number"))


if __name__ == "__main__":
    unittest.main()
