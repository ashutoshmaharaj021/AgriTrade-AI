from decimal import Decimal


def convert_price_to_quintal(price, unit):

    price = Decimal(str(price))

    unit = unit.lower().strip()

    conversions = {
        "kg": Decimal("100"),
        "quintal": Decimal("1"),
        "tonne": Decimal("0.1")
    }

    if unit not in conversions:
        raise ValueError("Unsupported price unit")

    return price * conversions[unit]


def convert_quantity_to_quintal(quantity, unit):

    quantity = Decimal(str(quantity))

    unit = unit.lower().strip()

    conversions = {
        "kg": Decimal("0.01"),
        "quintal": Decimal("1"),
        "tonne": Decimal("10")
    }

    if unit not in conversions:
        raise ValueError("Unsupported quantity unit")

    return quantity * conversions[unit]