from aiopolymarket import GammaClient
import asyncio


async def main():
    async with GammaClient() as c:
        events = await c.get_events(
            active=True, closed=False, order="updatedAt", ascending=False
        )
        for event in events:
            for market in event.markets:
                if market.outcome_prices:
                    print(
                        float(market.outcome_prices[0])
                        + float(market.outcome_prices[1])
                    )

        event = events[0]


asyncio.run(main())
