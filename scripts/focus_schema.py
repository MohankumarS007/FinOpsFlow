from decimal import Decimal

import pyarrow as pa


FOCUS_SCHEMA = pa.schema([
    ("CloudProvider", pa.string()),
    ("BillingAccountId", pa.string()),
    ("SubAccountId", pa.string()),
    ("BillingPeriodStart", pa.timestamp("us")),
    ("BillingPeriodEnd", pa.timestamp("us")),
    ("ChargePeriodStart", pa.timestamp("us")),
    ("ChargePeriodEnd", pa.timestamp("us")),
    ("ChargeCategory", pa.string()),
    ("ChargeDescription", pa.string()),
    ("ServiceName", pa.string()),
    ("ServiceCategory", pa.string()),
    ("ResourceId", pa.string()),
    ("Region", pa.string()),
    ("ConsumedQuantity", pa.float64()),
    ("ConsumedUnit", pa.string()),
    ("EffectiveCost", pa.decimal128(18, 6)),
    ("BilledCost", pa.decimal128(18, 6)),
    ("BillingCurrency", pa.string()),
    ("business_unit", pa.string()),
])


def decimal6(value):
    try:
        amount = Decimal(str(value)).quantize(Decimal("0.000001"))
        return amount
    except Exception:
        return None
