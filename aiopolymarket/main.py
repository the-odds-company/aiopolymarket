"""
Example usage of aiopolymarket
"""
import asyncio
from httpx import AsyncClient
from aiopolymarket import Polymarket


async def main():
    async with AsyncClient() as client:
        pm = Polymarket(client)

        # Example 1: Get events
        print("=== Gamma API: Events ===")
        events = await pm.gamma.events.list(limit=3)
        print(f"Found {len(events.root)} events")
        if events.root:
            first_event = events.root[0]
            print(f"First event: {first_event.title}")
            print(f"Active: {first_event.active}, Closed: {first_event.closed}")
            print()

        # Example 2: Get markets
        print("=== Gamma API: Markets ===")
        markets = await pm.gamma.markets.list(limit=5, active=True)
        print(f"Found {len(markets.root)} active markets")
        if markets.root:
            first_market = markets.root[0]
            print(f"First market: {first_market.question}")
            print(f"Category: {first_market.category}")
            print()

        # Example 3: Get series
        print("=== Gamma API: Series ===")
        series = await pm.gamma.series.list(limit=3)
        print(f"Found {len(series.root)} series")
        if series.root:
            first_series = series.root[0]
            print(f"First series: {first_series.title}")
            print(f"Volume: {first_series.volume}")
            print()


if __name__ == "__main__":
    asyncio.run(main())
