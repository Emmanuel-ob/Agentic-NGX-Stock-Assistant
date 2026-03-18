"""
Nigerian Stock Exchange (NGX) tools using yfinance.
Yahoo Finance uses the `.LG` suffix for NGX-listed stocks.
"""

from __future__ import annotations

import yfinance as yf
from langchain_core.tools import tool

# ─────────────────────────────────────────────
# Supported NGX stocks (symbol → display name)
# ─────────────────────────────────────────────
NGX_STOCKS: dict[str, str] = {
    "DANGCEM":    "Dangote Cement",
    "GTCO":       "Guaranty Trust Holding",
    "ZENITHBANK": "Zenith Bank",
    "MTNN":       "MTN Nigeria",
    "AIRTELAFRI": "Airtel Africa",
    "BUACEMENT":  "BUA Cement",
    "ACCESSCORP": "Access Holdings",
    "UBA":        "United Bank for Africa",
    "FBNH":       "FBN Holdings",
    "SEPLAT":     "Seplat Energy",
    "NB":         "Nigerian Breweries",
    "NESTLE":     "Nestle Nigeria",
    "WAPCO":      "Lafarge Africa",
    "STANBIC":    "Stanbic IBTC Holdings",
    "FIDELITYBK": "Fidelity Bank",
}


def _yahoo_symbol(symbol: str) -> str:
    """Append the Yahoo Finance Lagos suffix."""
    return f"{symbol.upper()}.LG"


def _fetch_price(symbol: str) -> dict:
    """
    Fetch latest closing price for a single NGX symbol.
    Returns a dict with symbol, name, price (₦), and currency info.
    """
    sym_upper = symbol.upper()
    yahoo_sym = _yahoo_symbol(sym_upper)
    name = NGX_STOCKS.get(sym_upper, sym_upper)

    try:
        ticker = yf.Ticker(yahoo_sym)
        info = ticker.fast_info
        price = info.last_price

        if price is None or price == 0:
            # Fallback: use recent history
            hist = ticker.history(period="5d")
            if not hist.empty:
                price = float(hist["Close"].iloc[-1])
            else:
                return {
                    "symbol": sym_upper,
                    "name": name,
                    "price": None,
                    "currency": "NGN",
                    "error": "Price unavailable",
                }

        return {
            "symbol": sym_upper,
            "name": name,
            "price": round(float(price), 2),
            "currency": "NGN",
        }
    except Exception as exc:
        return {
            "symbol": sym_upper,
            "name": name,
            "price": None,
            "currency": "NGN",
            "error": str(exc),
        }


# ─────────────────────────────────────────────
# LangChain tools
# ─────────────────────────────────────────────

@tool
def get_ngx_stock_price(symbol: str) -> dict:
    """
    Return the latest price (in Nigerian Naira ₦) for an NGX-listed stock.

    Args:
        symbol: NGX ticker symbol, e.g. DANGCEM, GTCO, ZENITHBANK, MTNN.

    Returns:
        A dict with keys: symbol, name, price, currency (and optional error).
    """
    return _fetch_price(symbol)


@tool
def list_ngx_stocks() -> list[dict]:
    """
    List all supported Nigerian Stock Exchange (NGX) tickers with their company names.

    Returns:
        A list of dicts, each with keys: symbol, name.
    """
    return [{"symbol": sym, "name": name} for sym, name in NGX_STOCKS.items()]


@tool
def get_multiple_ngx_prices(symbols: list[str]) -> list[dict]:
    """
    Fetch latest prices for multiple NGX stocks in one call.

    Args:
        symbols: List of NGX ticker symbols, e.g. ["DANGCEM", "GTCO"].

    Returns:
        A list of price dicts (same structure as get_ngx_stock_price).
    """
    return [_fetch_price(sym) for sym in symbols]
