from httpx import AsyncClient
from yarl import URL
from aiopolymarket.models.clob import (
    GetOrderBookRequest,
    GetOrderBookResponse,
    GetOrderBooksRequest,
    GetOrderBooksResponse,
    GetMidpointRequest,
    GetMidpointResponse,
    GetPriceRequest,
    GetPriceResponse,
    GetPriceHistoryRequest,
    GetPriceHistoryResponse,
    GetTickSizeRequest,
    GetTickSizeResponse,
    GetLastTradePriceRequest,
    GetLastTradePriceResponse,
    GetSamplingMarketsRequest,
    GetSamplingMarketsResponse,
    GetSimplifiedMarketsRequest,
    GetSimplifiedMarketsResponse,
    Side,
)
from typing import Any, Unpack


def clean(query):
    clean_query: dict[str, Any] = {k: v for k, v in query.items() if v is not None}
    return clean_query


class OrderBook:
    BASE: URL = URL("https://clob.polymarket.com")

    def __init__(self, client: AsyncClient):
        self.client: AsyncClient = client

    async def get(self, token_id: str) -> GetOrderBookResponse:
        """Get order book for a specific token"""
        response = await self.client.get(str(self.BASE / "book"), params={"token_id": token_id})
        return GetOrderBookResponse(**response.json())

    async def get_many(self, token_ids: list[str]) -> GetOrderBooksResponse:
        """Get order books for multiple tokens"""
        response = await self.client.get(
            str(self.BASE / "books"),
            params={"token_ids": ",".join(token_ids)}
        )
        return GetOrderBooksResponse(**response.json())


class Prices:
    BASE: URL = URL("https://clob.polymarket.com")

    def __init__(self, client: AsyncClient):
        self.client: AsyncClient = client

    async def get_midpoint(self, token_id: str) -> GetMidpointResponse:
        """Get midpoint price for a token"""
        response = await self.client.get(
            str(self.BASE / "midpoint"),
            params={"token_id": token_id}
        )
        return GetMidpointResponse(**response.json())

    async def get_price(self, token_id: str, side: Side) -> GetPriceResponse:
        """Get price for a specific side (BUY or SELL)"""
        response = await self.client.get(
            str(self.BASE / "price"),
            params={"token_id": token_id, "side": side}
        )
        return GetPriceResponse(**response.json())

    async def get_history(
        self, token_id: str, **query: Unpack[GetPriceHistoryRequest]
    ) -> GetPriceHistoryResponse:
        """Get price history for a token"""
        params = {"token_id": token_id, **clean(query)}
        response = await self.client.get(str(self.BASE / "prices-history"), params=params)
        return GetPriceHistoryResponse(**response.json())

    async def get_last_trade_price(
        self, token_id: str
    ) -> GetLastTradePriceResponse:
        """Get last trade price for a token"""
        response = await self.client.get(
            str(self.BASE / "last-trade-price"),
            params={"token_id": token_id}
        )
        return GetLastTradePriceResponse(**response.json())


class Markets:
    BASE: URL = URL("https://clob.polymarket.com")

    def __init__(self, client: AsyncClient):
        self.client: AsyncClient = client

    async def get_sampling_markets(self) -> GetSamplingMarketsResponse:
        """Get sampling markets"""
        response = await self.client.get(str(self.BASE / "sampling-markets"))
        return GetSamplingMarketsResponse(**response.json())

    async def get_simplified_markets(
        self, **query: Unpack[GetSimplifiedMarketsRequest]
    ) -> GetSimplifiedMarketsResponse:
        """Get simplified markets list"""
        response = await self.client.get(
            str(self.BASE / "markets"),
            params=clean(query)
        )
        return GetSimplifiedMarketsResponse(**response.json())

    async def get_tick_size(self, token_id: str) -> GetTickSizeResponse:
        """Get tick size for a token"""
        response = await self.client.get(
            str(self.BASE / "tick-size"),
            params={"token_id": token_id}
        )
        return GetTickSizeResponse(**response.json())


class CLOB:
    """CLOB API resource aggregator"""

    def __init__(self, client: AsyncClient):
        self.client: AsyncClient = client
        self.orderbook: OrderBook = OrderBook(client)
        self.prices: Prices = Prices(client)
        self.markets: Markets = Markets(client)
