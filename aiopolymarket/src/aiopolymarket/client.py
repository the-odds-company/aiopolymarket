from aiopolymarket.resources.gamma import (
    Markets as GammaMarkets,
    Events as GammaEvents,
    SeriesResource as GammaSeries,
)
from aiopolymarket.resources.clob import CLOB
from httpx import AsyncClient


class Gamma:
    """Gamma API resources"""

    def __init__(self, client: AsyncClient):
        self.markets: GammaMarkets = GammaMarkets(client)
        self.events: GammaEvents = GammaEvents(client)
        self.series: GammaSeries = GammaSeries(client)


class Polymarket:
    """Main Polymarket API client"""

    def __init__(self, client: AsyncClient):
        self.gamma: Gamma = Gamma(client)
        self.clob: CLOB = CLOB(client)
