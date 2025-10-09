"""
Enums and constants for the Polymarket Gamma API.
"""

from enum import Enum


class MarketType(str, Enum):
    """Market type enumeration."""

    NORMAL = "normal"
    SCALAR = "scalar"
    # Add other market types as discovered


class SortBy(str, Enum):
    """Sort order for events."""

    ASCENDING = "ascending"
    DESCENDING = "descending"
    PRICE = "price"


class SeriesType(str, Enum):
    """Series type enumeration."""

    # Add series types as discovered
    pass


class OrderSide(str, Enum):
    """Order side enumeration for CLOB."""

    BUY = "BUY"
    SELL = "SELL"


class OrderType(str, Enum):
    """Order type enumeration for CLOB."""

    GTC = "GTC"  # Good Till Cancelled
    FOK = "FOK"  # Fill Or Kill
    GTD = "GTD"  # Good Till Date


class SignatureType(str, Enum):
    """Signature type enumeration for CLOB orders."""

    EOA = "0"  # Externally Owned Account (MetaMask)
    POLY_PROXY = "1"  # Polymarket Proxy Wallet
    POLY_GNOSIS_SAFE = "2"  # Polymarket Gnosis Safe
