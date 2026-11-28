from backend.unit_converter import (
    convert_price_to_quintal,
    convert_quantity_to_quintal
)

# Test 1: Price conversion

price = convert_price_to_quintal(19, "kg")

print("Price in quintal:", price)


# Test 2: Tonne price conversion

price2 = convert_price_to_quintal(21000, "tonne")

print("Price in quintal:", price2)


# Test 3: Quantity conversion

quantity = convert_quantity_to_quintal(12, "tonne")

print("Quantity in quintal:", quantity)