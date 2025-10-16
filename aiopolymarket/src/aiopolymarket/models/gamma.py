from pydantic import BaseModel, RootModel, field_validator
import datetime
from typing import TypedDict, Literal, Any
import json


# Gamma API Models for markets

class Event(BaseModel):
    """Event information from Gamma API"""

    id: str | None = None
    slug: str | None = None
    title: str | None = None
    description: str | None = None
    startDate: str | None = None
    endDate: str | None = None
    createdAt: str | None = None
    updatedAt: str | None = None


class Category(BaseModel):
    """Category information"""

    id: int | None = None
    label: str | None = None


class Tag(BaseModel):
    """Tag information"""

    id: int | None = None
    label: str | None = None


class Collection(BaseModel):
    """Collection information"""

    id: str | None = None
    slug: str | None = None
    title: str | None = None


class Chat(BaseModel):
    """Chat information"""

    id: str | None = None
    url: str | None = None


class SeriesDetailed(BaseModel):
    """Detailed series information from Gamma API"""

    # Identifiers
    id: str | None = None
    ticker: str | None = None
    slug: str | None = None
    title: str | None = None
    subtitle: str | None = None

    # Metadata
    description: str | None = None
    image: str | None = None
    icon: str | None = None
    layout: str | None = None
    seriesType: str | None = None
    recurrence: str | None = None

    # Status
    active: bool | None = None
    closed: bool | None = None
    archived: bool | None = None
    new: bool | None = None
    featured: bool | None = None
    restricted: bool | None = None

    # Financial data
    volume24hr: float | None = None
    volume: float | None = None
    liquidity: float | None = None
    score: float | None = None

    # Timestamps (as strings to handle various datetime formats)
    createdAt: str | None = None
    updatedAt: str | None = None
    publishedAt: str | None = None
    startDate: str | None = None

    # Nested objects
    events: list[Event] | None = None
    collections: list[Collection] | None = None
    categories: list[Category] | None = None
    tags: list[Tag] | None = None
    chats: list[Chat] | None = None


class Series(BaseModel):
    """Series information from Gamma API (embedded in markets)"""

    id: str | None = None
    slug: str | None = None
    title: str | None = None
    description: str | None = None


class Market(BaseModel):
    """Market from Polymarket Gamma API"""

    id: str
    question: str
    slug: str | None = None
    category: str | None = None
    endDate: str | None = None  # Can be various datetime formats
    createdAt: str | None = None
    updatedAt: str | None = None
    closedTime: str | None = None
    outcomes: list[str] | str | None = None  # Can be JSON string or list
    outcomePrices: list[str] | str | None = None  # Can be JSON string or list
    volume: str | None = None
    liquidity: str | None = None
    volumeNum: float | None = None
    liquidityNum: float | None = None
    volume24hr: float | None = None
    volume1wk: float | None = None
    volume1mo: float | None = None
    volume1yr: float | None = None
    marketType: Literal["normal", "scalar"] | None = None
    closed: bool | None = None
    active: bool | None = None
    description: str | None = None
    resolutionSource: str | None = None
    conditionId: str | None = None
    clobTokenIds: list[str] | str | None = None  # Can be JSON string or list
    marketMakerAddress: str | None = None
    fpmmLive: bool | None = None
    bestBid: float | None = None
    bestAsk: float | None = None
    lastTradePrice: float | None = None

    # Scalar market specific fields
    lowerBound: float | None = None
    upperBound: float | None = None
    formatType: Literal["decimal", "number"] | None = None

    # Nested objects
    events: list[Event] | None = None
    series: list[Series] | None = None

    @field_validator('outcomes', 'outcomePrices', 'clobTokenIds', mode='before')
    @classmethod
    def parse_json_list(cls, v: Any) -> Any:
        """Parse JSON-encoded list strings"""
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return v
        return v


class GetMarketsRequest(TypedDict, total=False):
    """Query parameters for Get Markets endpoint"""

    limit: int | None  # Pagination limit
    offset: int | None  # Pagination offset
    next_cursor: str | None  # Pagination cursor
    category: str | None  # Filter by category
    closed: bool | None  # Filter by closed status
    active: bool | None  # Filter by active status
    archived: bool | None  # Filter by archived status
    order: Literal["volume", "liquidity", "created_at", "end_date"] | None  # Sort order
    ascending: bool | None  # Sort direction


class GetMarketsResponse(RootModel):
    """Response from Get Markets endpoint - returns array directly"""

    root: list[Market]


class GetMarketRequest(TypedDict, total=False):
    """Query parameters for Get Market endpoint"""

    ...


class GetMarketResponse(RootModel):
    """Response from Get Market endpoint - returns single market object"""

    root: Market


class EventMarkets(BaseModel):
    """Event with its associated markets"""

    event: Event
    markets: list[Market]


class GetEventsRequest(TypedDict, total=False):
    """Query parameters for Get Events endpoint"""

    limit: int | None
    offset: int | None
    next_cursor: str | None
    archived: bool | None


class GetEventsResponse(RootModel):
    """Response from Get Events endpoint - returns array directly"""

    root: list[SeriesDetailed]


class GetSeriesRequest(TypedDict, total=False):
    """Query parameters for Get Series endpoint"""

    limit: int | None  # Pagination limit
    offset: int | None  # Pagination offset
    order: str | None  # Comma-separated list of fields to order by
    ascending: bool | None  # Sort direction
    slug: list[str] | None  # Filter by series slugs
    categories_ids: list[int] | None  # Filter by category IDs
    categories_labels: list[str] | None  # Filter by category labels
    closed: bool | None  # Filter by closed status
    include_chat: bool | None  # Include chat data
    recurrence: str | None  # Filter by recurrence pattern


class GetSeriesResponse(RootModel):
    """Response from Get Series endpoint - returns array directly"""

    root: list[SeriesDetailed]
