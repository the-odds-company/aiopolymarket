"""
Simple CLOB API example demonstrating basic functionality.

This example shows how to use the CLOBClient without depending on
specific market states.
"""

import asyncio

from aiopolymarket import CLOBClient, OrderSide


async def main():
    """Demonstrate basic CLOB API usage."""

    async with CLOBClient() as client:
        print("CLOB API Client - Simple Example")
        print("=" * 50)

        # 1. Check server connectivity and time
        print("\n1. Server Status:")
        timestamp = await client.get_server_time()
        print(f"   Server timestamp: {timestamp}")

        # 2. Get markets
        print("\n2. Getting markets...")
        markets = await client.get_simplified_markets()
        print(f"   Total markets: {len(markets)}")

        # Count by status
        active = sum(1 for m in markets if m.active and not m.closed)
        closed = sum(1 for m in markets if m.closed)
        accepting = sum(1 for m in markets if m.accepting_orders)

        print(f"   Active markets: {active}")
        print(f"   Closed markets: {closed}")
        print(f"   Accepting orders: {accepting}")

        # 3. Show sample market details
        if markets:
            print("\n3. Sample Market:")
            market = markets[0]
            print(f"   Question: {market.question[:70]}...")
            print(f"   Condition ID: {market.condition_id[:20]}...")
            print(f"   Active: {market.active}")
            print(f"   Closed: {market.closed}")
            print(f"   Accepting Orders: {market.accepting_orders}")
            print(f"   Tokens: {len(market.tokens)}")

            if market.tokens:
                token = market.tokens[0]
                print(f"\n   Token 0:")
                print(f"     Outcome: {token.get('outcome', 'N/A')}")
                print(f"     Token ID: {str(token.get('token_id', 'N/A'))[:20]}...")
                if 'price' in token:
                    print(f"     Price: ${token['price']:.4f}")

        print("\n" + "=" * 50)
        print("Example complete!")


if __name__ == "__main__":
    asyncio.run(main())
