def count_of(amount: int, singular: str, plural: str) -> str:
    return f"{amount} {singular if amount == 1 else plural}"
