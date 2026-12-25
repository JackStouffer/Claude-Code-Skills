from decimal import Decimal


def portfolio_value(holdings: dict[str, int], client) -> Decimal:
    """`client` is anything with get_quote(symbol) -> Decimal."""
    return sum((client.get_quote(s.upper()) * n for s, n in holdings.items()), Decimal(0))
