"""
Comprehensive examples demonstrating all Polymarket API client features.

This file showcases the full capabilities of both the GammaClient (for market data)
and DataClient (for trading/position data).
"""

import asyncio

from polymarket import DataClient, GammaClient


async def gamma_client_examples():
    """Examples for GammaClient (Gamma Markets API)."""
    print("=" * 60)
    print("GAMMA CLIENT EXAMPLES")
    print("=" * 60)

    async with GammaClient() as client:
        # 1. Get markets with sorting and filtering
        print("\n1. Top markets by volume:")
        markets = await client.get_markets(
            active=True, order="volume", limit=3, enable_order_book=True
        )
        for market in markets:
            print(f"  - {market.question[:60]}...")
            print(f"    Volume: ${market.volume_num:,.2f}")

        # 2. Get events filtered by tag
        print("\n2. Events tagged with 'politics':")
        events = await client.get_events(tag="politics", active=True, limit=2)
        for event in events:
            print(f"  - {event.title}")
            print(f"    Markets: {len(event.markets)}")

        # 3. Get a specific market
        print("\n3. Specific market details:")
        if markets:
            market = await client.get_market(markets[0].id)
            print(f"  Question: {market.question}")
            print(f"  Outcomes: {market.outcomes}")
            print(f"  Prices: {market.outcome_prices}")
            print(f"  Best Bid: {market.best_bid}")
            print(f"  Best Ask: {market.best_ask}")

        # 4. Get all available tags
        print("\n4. Available tags (first 10):")
        tags = await client.get_tags(limit=10)
        for tag in tags:
            print(f"  - {tag.label} ({tag.slug})")

        # 5. Get price history for a market
        print("\n5. Price history sampling:")
        if markets:
            try:
                samplings = await client.get_samplings(
                    market=markets[0].condition_id, fidelity=10
                )
                if samplings:
                    print(f"  Got {len(samplings)} price samples")
                    print(f"  Latest price: {samplings[-1].p}")
                else:
                    print("  No samplings available for this market")
            except Exception as e:
                print(f"  Samplings not available: {e}")

        # 6. Paginate through markets with custom filters
        print("\n6. Closed markets (paginated):")
        count = 0
        async for market in client.get_all_markets(closed=True, archived=False):
            count += 1
            if count <= 3:
                print(f"  {count}. {market.question[:50]}...")
            if count >= 10:  # Limit for demo
                break
        print(f"  (Processed {count} markets)")

        # 7. Get events with sorting
        print("\n7. Events sorted by volume:")
        events = await client.get_events(
            active=True, order="volume", ascending=False, limit=3
        )
        for event in events:
            volume = event.volume or 0
            print(f"  - {event.title[:50]}...")
            print(f"    Volume: ${volume:,.2f}")


async def data_client_examples():
    """Examples for DataClient (Data API)."""
    print("\n" + "=" * 60)
    print("DATA CLIENT EXAMPLES")
    print("=" * 60)
    print("\nNote: These examples require valid user addresses and market IDs.")
    print("Replace with actual values to test.\n")

    async with DataClient() as client:
        # Note: These are example addresses - replace with real ones
        example_user = "0x0000000000000000000000000000000000000000"
        example_market = "0xe3b423dfad8c22ff75c9899c4e8176f628cf4ad4caa00481764d320e7415f7a9"

        # 1. Get user positions
        print("1. Get user positions:")
        print(f"   Would fetch positions for: {example_user[:10]}...")
        try:
            positions = await client.get_positions(
                user=example_user, size_threshold=100, limit=10
            )
            print(f"   Found {len(positions)} positions")
            for position in positions[:3]:
                print(f"   - Market: {position.market}")
                print(f"     Size: {position.size}")
        except Exception as e:
            print(f"   (Example address - Error: {type(e).__name__})")

        # 2. Get user trades
        print("\n2. Get user trades:")
        print(f"   Would fetch trades for: {example_user[:10]}...")
        try:
            trades = await client.get_trades(
                user=example_user, side="BUY", limit=10
            )
            print(f"   Found {len(trades)} trades")
            for trade in trades[:3]:
                print(f"   - {trade.side} {trade.size} @ {trade.price}")
        except Exception as e:
            print(f"   (Example address - Error: {type(e).__name__})")

        # 3. Get on-chain activity
        print("\n3. Get user activity:")
        print(f"   Would fetch activity for: {example_user[:10]}...")
        try:
            activity = await client.get_activity(
                user=example_user, activity_type="TRADE", limit=10
            )
            print(f"   Found {len(activity)} activities")
            for act in activity[:3]:
                print(f"   - Type: {act.type}, Timestamp: {act.timestamp}")
        except Exception as e:
            print(f"   (Example address - Error: {type(e).__name__})")

        # 4. Get market holders
        print("\n4. Get top holders:")
        print(f"   Would fetch holders for market: {example_market[:20]}...")
        try:
            holders = await client.get_holders(market=example_market, limit=10)
            print(f"   Found {len(holders)} holders")
            for holder in holders[:3]:
                print(f"   - User: {holder.user[:10]}..., Size: {holder.size}")
        except Exception as e:
            print(f"   (Example market - Error: {type(e).__name__})")

        # 5. Get portfolio value
        print("\n5. Get portfolio value:")
        print(f"   Would fetch value for: {example_user[:10]}...")
        try:
            value = await client.get_value(user=example_user)
            print(f"   Total portfolio value: ${value:,.2f}")
        except Exception as e:
            print(f"   (Example address - Error: {type(e).__name__})")


async def combined_example():
    """Example combining both clients."""
    print("\n" + "=" * 60)
    print("COMBINED EXAMPLE")
    print("=" * 60)

    # Use both clients together
    async with GammaClient() as gamma, DataClient() as data:
        # Get top markets
        print("\n1. Finding top markets by volume...")
        markets = await gamma.get_markets(
            active=True, order="volume", limit=5
        )

        print(f"\nTop {len(markets)} markets:")
        for i, market in enumerate(markets, 1):
            print(f"\n{i}. {market.question}")
            print(f"   Volume: ${market.volume_num:,.2f}")
            print(f"   Liquidity: ${market.liquidity_num:,.2f}")
            print(f"   Outcomes: {market.outcomes}")
            print(f"   Current Prices: {market.outcome_prices}")

            # Get holders for this market
            try:
                holders = await data.get_holders(
                    market=market.condition_id, limit=3
                )
                print(f"   Top holders: {len(holders)}")
            except Exception:
                print("   (Holder data not available)")


async def main():
    """Run all examples."""
    print("\n" + "=" * 60)
    print("COMPREHENSIVE POLYMARKET API CLIENT EXAMPLES")
    print("=" * 60)

    await gamma_client_examples()
    await data_client_examples()
    await combined_example()

    print("\n" + "=" * 60)
    print("ALL EXAMPLES COMPLETED!")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
