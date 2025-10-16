from httpx import AsyncClient
from yarl import URL
from aiopolymarket.models.gamma import (
    GetMarketsRequest,
    GetMarketsResponse,
    GetMarketRequest,
    GetMarketResponse,
    GetEventsRequest,
    GetEventsResponse,
    GetSeriesRequest,
    GetSeriesResponse,
)
from typing import Any, Unpack


def clean(query):
    clean_query: dict[str, Any] = {k: v for k, v in query.items() if v is not None}
    return clean_query


class Markets:
    BASE: URL = URL("https://gamma-api.polymarket.com/markets")

    def __init__(self, client: AsyncClient):
        self.client: AsyncClient = client

    async def list(self, **query: Unpack[GetMarketsRequest]) -> GetMarketsResponse:
        """Get all markets with optional filters"""
        response = await self.client.get(str(self.BASE), params=clean(query))
        return GetMarketsResponse(response.json())

    async def get(self, id: str, **query: Unpack[GetMarketRequest]) -> GetMarketResponse:
        """Get a specific market by ID or slug"""
        response = await self.client.get(str(self.BASE / id), params=clean(query))
        return GetMarketResponse(response.json())


class Events:
    BASE: URL = URL("https://gamma-api.polymarket.com/events")

    def __init__(self, client: AsyncClient):
        self.client: AsyncClient = client

    async def list(self, **query: Unpack[GetEventsRequest]) -> GetEventsResponse:
        """Get all events with their associated markets"""
        response = await self.client.get(str(self.BASE), params=clean(query))
        return GetEventsResponse(response.json())


class SeriesResource:
    BASE: URL = URL("https://gamma-api.polymarket.com/series")

    def __init__(self, client: AsyncClient):
        self.client: AsyncClient = client

    async def list(self, **query: Unpack[GetSeriesRequest]) -> GetSeriesResponse:
        """Get all series with optional filters"""
        response = await self.client.get(str(self.BASE), params=clean(query))
        return GetSeriesResponse(response.json())
