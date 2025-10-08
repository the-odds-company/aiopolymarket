import asyncio

from aiopolymarket import GammaClient


async def basic_example():
    """Basic example: fetch and display active markets."""
    print("=== Basic Example: Active Markets ===\n")

    async with GammaClient() as client:
        markets = await client.get_markets(active=True, limit=5)

        for market in markets:
            print(f"Question: {market.question}")
            print(f"  ID: {market.id}")
            print(f"  Category: {market.category}")
            print(f"  Volume: ${market.volume_num:,.2f}")
            print(f"  Outcomes: {market.outcomes}")
            print(f"  Prices: {market.outcome_prices}")
            print()


async def pagination_example():
    """Example: iterate through all active markets with pagination."""
    print("=== Pagination Example ===\n")

    async with GammaClient() as client:
        count = 0
        total_volume = 0.0

        async for market in client.get_all_markets(active=True):
            count += 1
            total_volume += market.volume_num or 0

            if count <= 5:  # Print first 5
                print(f"{count}. {market.question[:60]}...")

            if count >= 20:  # Stop after 20 for demo
                break

        print(f"\nProcessed {count} markets")
        print(f"Total volume: ${total_volume:,.2f}")


async def events_example():
    """Example: fetch and display events with their markets."""
    print("\n=== Events Example ===\n")

    async with GammaClient() as client:
        events = await client.get_events(active=True, limit=3)

        for event in events:
            print(f"Event: {event.title}")
            print(f"  ID: {event.id}")
            print(f"  Category: {event.category}")
            print(
                f"  Volume: ${event.volume:,.2f}" if event.volume else "  Volume: N/A"
            )
            print(f"  Markets: {len(event.markets)}")

            # Show first market in event
            if event.markets:
                market = event.markets[0]
                print(f"  First Market: {market.question[:60]}...")
            print()


async def specific_market_example():
    """Example: get a specific market by ID."""
    print("\n=== Specific Market Example ===\n")

    async with GammaClient() as client:
        # Get a specific market (using ID from first active market)
        markets = await client.get_markets(active=True, limit=1)

        if markets:
            market_id = markets[0].id
            print(f"Fetching market with ID: {market_id}\n")

            market = await client.get_market(market_id)

            print(f"Question: {market.question}")
            print(
                f"Description: {market.description[:200]}..."
                if market.description
                else "Description: N/A"
            )
            print(f"Condition ID: {market.condition_id}")
            print(f"Market Type: {market.market_type}")
            print(f"Active: {market.active}")
            print(f"Closed: {market.closed}")
            print(
                f"Volume (24h): ${market.volume_24hr:,.2f}"
                if market.volume_24hr
                else "Volume (24h): N/A"
            )
            print(f"Best Bid: {market.best_bid}")
            print(f"Best Ask: {market.best_ask}")


async def filtering_example():
    """Example: filter markets by various criteria."""
    print("\n=== Filtering Example ===\n")

    async with GammaClient() as client:
        # Get closed markets
        closed_markets = await client.get_markets(closed=True, limit=3)
        print(f"Found {len(closed_markets)} closed markets")

        # Get active, non-archived markets
        active_markets = await client.get_markets(active=True, archived=False, limit=3)
        print(f"Found {len(active_markets)} active, non-archived markets")


async def error_handling_example():
    """Example: demonstrate error handling."""
    print("\n=== Error Handling Example ===\n")

    from aiopolymarket import MarketNotFoundError

    async with GammaClient() as client:
        try:
            market = await client.get_market("nonexistent_id_12345")
        except MarketNotFoundError as e:
            print(f"✓ Caught expected error: {e.message}")
            print(f"  Market ID: {e.market_id}")


async def main():
    """Run all examples."""
    await basic_example()
    await pagination_example()
    await events_example()
    await specific_market_example()
    await filtering_example()
    await error_handling_example()

    print("\n=== All examples completed! ===")


if __name__ == "__main__":
    asyncio.run(main())
