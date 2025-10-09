"""
Example usage of the CLOB API client.

This example demonstrates how to use the CLOBClient to fetch
order book data, market information, and trade data.
"""

import asyncio

from aiopolymarket import CLOBClient, OrderSide


async def main():
    """Demonstrate CLOB API usage."""

    async with CLOBClient() as client:
        print("=" * 60)
        print("CLOB API Example")
        print("=" * 60)

        # Check API connectivity
        print("\n1. Checking API connectivity...")
        ok = await client.get_ok()
        print(f"   API OK: {ok}")

        # Get server time
        print("\n2. Getting server time...")
        timestamp = await client.get_server_time()
        print(f"   Server timestamp: {timestamp}")

        # Get simplified markets
        print("\n3. Getting simplified markets...")
        markets = await client.get_simplified_markets()
        print(f"   Found {len(markets)} markets")

        # Display first few markets
        print("\n   Top markets:")
        for i, market in enumerate(markets[:5], 1):
            status = "Active" if market.active else "Closed"
            accepting = "Yes" if market.accepting_orders else "No"
            print(f"   {i}. {market.question}")
            print(f"      Condition ID: {market.condition_id}")
            print(f"      Status: {status}")
            print(f"      Accepting Orders: {accepting}")
            print(f"      Tokens: {len(market.tokens)}")
            print()

        # Get details for first market that's accepting orders
        active_market = next(
            (m for m in markets if m.accepting_orders and m.tokens and not m.closed), None
        )

        if active_market and active_market.tokens:
            print(f"\n4. Getting details for: {active_market.question}")
            token_id = active_market.tokens[0].get("token_id")

            if token_id:
                # Get midpoint price
                print(f"\n   Getting midpoint for token {token_id[:8]}...")
                try:
                    mid = await client.get_midpoint(token_id)
                    if mid:
                        print(f"   Midpoint: ${float(mid):.4f}")
                    else:
                        print("   Midpoint: Not available")
                except Exception as e:
                    print(f"   Midpoint: Error - {e}")

                # Get buy and sell prices
                print(f"\n   Getting prices for token {token_id[:8]}...")
                try:
                    buy_price = await client.get_price(token_id, OrderSide.BUY)
                    if buy_price:
                        print(f"   Best bid: ${float(buy_price):.4f}")
                    else:
                        print("   Best bid: Not available")
                except Exception as e:
                    print(f"   Best bid: Error - {e}")

                try:
                    sell_price = await client.get_price(token_id, OrderSide.SELL)
                    if sell_price:
                        print(f"   Best ask: ${float(sell_price):.4f}")
                    else:
                        print("   Best ask: Not available")

                    # Calculate spread if we have both prices
                    if 'buy_price' in locals() and buy_price and sell_price:
                        spread = float(sell_price) - float(buy_price)
                        print(f"   Spread: ${spread:.4f}")
                except Exception as e:
                    print(f"   Best ask: Error - {e}")

                # Get order book
                print(f"\n   Getting order book for token {token_id[:8]}...")
                try:
                    book = await client.get_order_book(token_id)
                    print(f"   Bids: {len(book.bids)}")
                    print(f"   Asks: {len(book.asks)}")

                    if book.bids:
                        print(f"\n   Top 3 bids:")
                        for i, bid in enumerate(book.bids[:3], 1):
                            print(f"      {i}. ${float(bid.price):.4f} x {float(bid.size):.2f}")

                    if book.asks:
                        print(f"\n   Top 3 asks:")
                        for i, ask in enumerate(book.asks[:3], 1):
                            print(f"      {i}. ${float(ask.price):.4f} x {float(ask.size):.2f}")
                except Exception as e:
                    print(f"   Error getting order book: {e}")

                # Get last trade price
                print(f"\n   Getting last trade price for token {token_id[:8]}...")
                try:
                    last_price = await client.get_last_trade_price(token_id)
                    if last_price:
                        print(f"   Last trade: ${float(last_price):.4f}")
                    else:
                        print("   Last trade: Not available")
                except Exception as e:
                    print(f"   Last trade: Error - {e}")
        else:
            print("\n4. No markets currently accepting orders found.")

        # Get recent trades (note: this may require authentication depending on filters)
        print("\n5. Getting recent trades...")
        print("   Note: Some trade endpoints may require API authentication")
        try:
            trades = await client.get_trades(limit=5)
            print(f"   Found {len(trades)} recent trades")

            if trades:
                print("\n   Recent trades:")
                for i, trade in enumerate(trades, 1):
                    print(f"   {i}. {trade.side} {float(trade.size):.2f} @ ${float(trade.price):.4f}")
                    print(f"      Market: {trade.market[:16]}...")
                    print(f"      Timestamp: {trade.timestamp}")
        except Exception as e:
            if "401" in str(e) or "Unauthorized" in str(e):
                print("   Trades endpoint requires authentication (skipped)")
            else:
                print(f"   Error getting trades: {e}")

        print("\n" + "=" * 60)
        print("Example complete!")
        print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
