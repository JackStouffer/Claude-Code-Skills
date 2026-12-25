import json
from decimal import Decimal
from urllib.error import URLError
from urllib.request import urlopen

from quotes import config


class QuoteError(Exception):
    """The upstream could not give a price for a symbol."""


class QuoteClient:
    def get_quote(self, symbol: str) -> Decimal:
        url = f"{config.UPSTREAM_URL}/quote/{symbol}"
        try:
            with urlopen(url, timeout=config.UPSTREAM_TIMEOUT_S) as resp:
                return Decimal(json.load(resp)["price"])
        except (URLError, TimeoutError, KeyError, ValueError) as e:
            raise QuoteError(symbol) from e
