"""
Polymarket API Async Client

A high-quality, type-safe async client for Polymarket's APIs:
- Gamma Markets API (market data)
- Data API (positions, trades, activity)
- CLOB API (order books, trading)
"""

__version__ = "0.1.0"

from .client import GammaClient
from .clob_client import CLOBClient
from .data_client import DataClient
from .enums import MarketType, OrderSide, OrderType, SeriesType, SignatureType, SortBy
from .exceptions import (
    EventNotFoundError,
    MarketNotFoundError,
    NetworkError,
    PolymarketAPIError,
    RateLimitError,
    ValidationError,
)
from .models import (
    Activity,
    CLOBOrder,
    CLOBTrade,
    Event,
    Holder,
    LastTradePrice,
    Market,
    MidpointResponse,
    OrderBook,
    OrderBookLevel,
    Position,
    PriceResponse,
    Sampling,
    Series,
    ServerTime,
    SimplifiedMarket,
    Tag,
    Trade,
)

__all__ = [
    # Clients
    "GammaClient",
    "DataClient",
    "CLOBClient",
    # Gamma/Data API Models
    "Market",
    "Event",
    "Series",
    "Tag",
    "Sampling",
    "Position",
    "Trade",
    "Activity",
    "Holder",
    # CLOB API Models
    "SimplifiedMarket",
    "OrderBook",
    "OrderBookLevel",
    "CLOBOrder",
    "CLOBTrade",
    "ServerTime",
    "MidpointResponse",
    "PriceResponse",
    "LastTradePrice",
    # Enums
    "MarketType",
    "SeriesType",
    "SortBy",
    "OrderSide",
    "OrderType",
    "SignatureType",
    # Exceptions
    "PolymarketAPIError",
    "MarketNotFoundError",
    "EventNotFoundError",
    "RateLimitError",
    "ValidationError",
    "NetworkError",
]
