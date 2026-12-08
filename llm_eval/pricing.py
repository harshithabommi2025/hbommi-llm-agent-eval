"""Per-model prices in USD per 1M tokens (input, output). Update when prices change."""

PRICES = {
    "claude-opus-5-5": (4.00, 20.00),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),
    "mock-model": (0.00, 0.00),
}


def cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    """Return the dollar cost of one call. Unknown models cost 0 and are flagged in the report."""
    in_price, out_price = PRICES.get(model, (0.0, 0.0))
    return (input_tokens * in_price + output_tokens * out_price) / 1_000_000
