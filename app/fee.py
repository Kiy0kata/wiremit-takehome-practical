from decimal import Decimal, ROUND_HALF_UP

def calculate_fee(amount):
    amount = Decimal(str(amount))

    percentage_fee = (amount * Decimal("0.03")).quantize(
        Decimal("0.01"),
        rounding = ROUND_HALF_UP
    )

    minimum_fee = Decimal("2.00")

    return max(percentage_fee, minimum_fee)
