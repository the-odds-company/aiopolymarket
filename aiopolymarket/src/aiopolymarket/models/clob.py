from pydantic import BaseModel
from typing import TypedDict, Literal


# CLOB API Models (unauthenticated endpoints only)

Side = Literal["BUY", "SELL"]


class PriceLevel(BaseModel):
    """Price level in order book"""

    price: str
    size: str


class OrderBook(BaseModel):
    """Order book for a token"""

    asset_id: str | None = None
    market: str | None = None
    bids: list[PriceLevel] | None = None
    asks: list[PriceLevel] | None = None
    timestamp: int | None = None


class MidpointResponse(BaseModel):
    """Midpoint price response"""

    mid: str | None = None
    market: str | None = None


class PriceResponse(BaseModel):
    """Price response for a side"""

    price: str | None = None
    market: str | None = None


class GetOrderBookRequest(TypedDict, total=False):
    """Query parameters for Get Order Book endpoint"""

    token_id: str  # The token ID to get orderbook for


class GetOrderBooksRequest(TypedDict, total=False):
    """Query parameters for Get Order Books endpoint"""

    token_ids: str  # Comma-separated list of token IDs


class GetOrderBookResponse(BaseModel):
    """Response from Get Order Book endpoint"""

    orderbook: OrderBook


class GetOrderBooksResponse(BaseModel):
    """Response from Get Order Books endpoint"""

    orderbooks: list[OrderBook]


class GetMidpointRequest(TypedDict, total=False):
    """Query parameters for Get Midpoint endpoint"""

    token_id: str  # The token ID


class GetMidpointResponse(BaseModel):
    """Response from Get Midpoint endpoint"""

    mid: str


class GetPriceRequest(TypedDict, total=False):
    """Query parameters for Get Price endpoint"""

    token_id: str  # The token ID
    side: Side  # BUY or SELL


class GetPriceResponse(BaseModel):
    """Response from Get Price endpoint"""

    price: str


class TimeInterval(BaseModel):
    """Time interval for price history"""

    t: int  # Timestamp
    p: float  # Price


class GetPriceHistoryRequest(TypedDict, total=False):
    """Query parameters for Get Price History endpoint"""

    token_id: str  # The token ID
    interval: Literal["1m", "5m", "1h", "1d"] | None  # Time interval
    start_ts: int | None  # Start timestamp
    end_ts: int | None  # End timestamp


class GetPriceHistoryResponse(BaseModel):
    """Response from Get Price History endpoint"""

    history: list[TimeInterval]


class TickSize(BaseModel):
    """Tick size information"""

    tickSize: str
    minSize: str
    maxSize: str


class GetTickSizeRequest(TypedDict, total=False):
    """Query parameters for Get Tick Size endpoint"""

    token_id: str  # The token ID


class GetTickSizeResponse(BaseModel):
    """Response from Get Tick Size endpoint"""

    tickSize: TickSize


class LastTradePrice(BaseModel):
    """Last trade price for a market"""

    price: str
    timestamp: int


class GetLastTradePriceRequest(TypedDict, total=False):
    """Query parameters for Get Last Trade Price endpoint"""

    token_id: str  # The token ID


class GetLastTradePriceResponse(BaseModel):
    """Response from Get Last Trade Price endpoint"""

    lastTradePrice: LastTradePrice


class SamplingMarket(BaseModel):
    """Sampling market information"""

    asset_id: str
    question: str
    end_date_iso: str
    game_start_time: str | None = None


class GetSamplingMarketsRequest(TypedDict, total=False):
    """Query parameters for Get Sampling Markets endpoint"""

    ...


class GetSamplingMarketsResponse(BaseModel):
    """Response from Get Sampling Markets endpoint"""

    markets: list[SamplingMarket]


class SimplifiedMarket(BaseModel):
    """Simplified market information"""

    id: str
    question: str
    slug: str | None = None
    end_date_iso: str | None = None
    tokens: list[dict] | None = None


class GetSimplifiedMarketsRequest(TypedDict, total=False):
    """Query parameters for Get Simplified Markets endpoint"""

    next_cursor: str | None  # Pagination cursor


class GetSimplifiedMarketsResponse(BaseModel):
    """Response from Get Simplified Markets endpoint"""

    next_cursor: str | None = None
    data: list[SimplifiedMarket]
