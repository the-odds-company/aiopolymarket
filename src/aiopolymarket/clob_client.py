"""
Async client for the Polymarket CLOB API.

This module provides a high-quality, type-safe async client for interacting
with Polymarket's CLOB (Central Limit Order Book) API.
"""

import asyncio
from typing import Any

import aiohttp
from pydantic import ValidationError as PydanticValidationError

from .enums import OrderSide
from .exceptions import (
    NetworkError,
    PolymarketAPIError,
    RateLimitError,
    ValidationError,
)
from .models import (
    CLOBOrder,
    CLOBTrade,
    LastTradePrice,
    MidpointResponse,
    OrderBook,
    PriceResponse,
    ServerTime,
    SimplifiedMarket,
)


class CLOBClient:
    """
    Async client for Polymarket's CLOB API.

    This client provides type-safe, async methods for fetching order book data,
    market information, and trade data from Polymarket's CLOB API.

    Example:
        ```python
        async with CLOBClient() as client:
            # Check API connectivity
            ok = await client.get_ok()
            print(f"API OK: {ok}")

            # Get markets
            markets = await client.get_simplified_markets()
            for market in markets:
                print(f"{market.question}")
        ```
    """

    BASE_URL = "https://clob.polymarket.com"

    def __init__(
        self,
        *,
        base_url: str | None = None,
        timeout: float = 30.0,
        max_retries: int = 3,
        retry_delay: float = 1.0,
    ):
        """
        Initialize the CLOB API client.

        Args:
            base_url: Base URL for the API (defaults to production URL)
            timeout: Request timeout in seconds
            max_retries: Maximum number of retry attempts for failed requests
            retry_delay: Initial delay between retries in seconds (exponential backoff)
        """
        self.base_url = base_url or self.BASE_URL
        self.timeout = aiohttp.ClientTimeout(total=timeout)
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self._session: aiohttp.ClientSession | None = None

    async def __aenter__(self) -> "CLOBClient":
        """Async context manager entry."""
        await self._ensure_session()
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Async context manager exit."""
        await self.close()

    async def _ensure_session(self) -> None:
        """Ensure aiohttp session is created."""
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(timeout=self.timeout)

    async def close(self) -> None:
        """Close the aiohttp session."""
        if self._session and not self._session.closed:
            await self._session.close()
            self._session = None

    async def _request(
        self,
        method: str,
        endpoint: str,
        params: dict[str, Any] | None = None,
    ) -> Any:
        """
        Make an HTTP request with retry logic and error handling.

        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint path
            params: Query parameters

        Returns:
            JSON response data

        Raises:
            PolymarketAPIError: For various API errors
            NetworkError: For network-related errors
            RateLimitError: When rate limit is exceeded
        """
        await self._ensure_session()
        assert self._session is not None

        url = f"{self.base_url}{endpoint}"
        last_exception: Exception | None = None

        for attempt in range(self.max_retries):
            try:
                async with self._session.request(method, url, params=params) as response:
                    # Handle rate limiting
                    if response.status == 429:
                        raise RateLimitError()

                    # Handle not found
                    if response.status == 404:
                        raise PolymarketAPIError("Resource not found", status_code=404)

                    # Handle other HTTP errors
                    if response.status >= 400:
                        text = await response.text()
                        raise PolymarketAPIError(
                            f"HTTP {response.status}: {text}",
                            status_code=response.status,
                        )

                    # Parse JSON response
                    try:
                        return await response.json()
                    except aiohttp.ContentTypeError as e:
                        raise PolymarketAPIError(f"Invalid JSON response: {e}")

            except aiohttp.ClientError as e:
                last_exception = NetworkError(str(e))
                if attempt < self.max_retries - 1:
                    delay = self.retry_delay * (2**attempt)
                    await asyncio.sleep(delay)
                    continue
                raise last_exception

            except (RateLimitError, PolymarketAPIError):
                # Don't retry these
                raise

        # If we exhausted retries
        if last_exception:
            raise last_exception
        raise NetworkError("Request failed after retries")

    async def get_ok(self) -> bool:
        """
        Check if the CLOB API is operational.

        Returns:
            True if API is operational

        Raises:
            PolymarketAPIError: For API errors
            NetworkError: For network-related errors

        Example:
            ```python
            async with CLOBClient() as client:
                ok = await client.get_ok()
                print(f"API OK: {ok}")
            ```
        """
        try:
            await self._request("GET", "/")
            return True
        except PolymarketAPIError:
            return False

    async def get_server_time(self) -> int:
        """
        Get the current server time.

        Returns:
            Unix timestamp in seconds

        Raises:
            ValidationError: If response validation fails
            PolymarketAPIError: For API errors

        Example:
            ```python
            async with CLOBClient() as client:
                timestamp = await client.get_server_time()
                print(f"Server time: {timestamp}")
            ```
        """
        await self._ensure_session()
        assert self._session is not None

        url = f"{self.base_url}/time"

        async with self._session.get(url) as response:
            if response.status != 200:
                raise PolymarketAPIError(f"HTTP {response.status}", status_code=response.status)

            # The /time endpoint returns plain text, not JSON
            text = await response.text()
            try:
                return int(text.strip())
            except ValueError as e:
                raise ValidationError(f"Failed to parse server time: {e}")

    async def get_simplified_markets(self) -> list[SimplifiedMarket]:
        """
        Get simplified market data from CLOB API.

        Returns:
            List of SimplifiedMarket objects

        Raises:
            ValidationError: If response validation fails
            PolymarketAPIError: For API errors

        Example:
            ```python
            async with CLOBClient() as client:
                markets = await client.get_simplified_markets()
                for market in markets:
                    print(f"{market.question}")
                    print(f"  Condition ID: {market.condition_id}")
                    print(f"  Active: {market.active}")
            ```
        """
        response = await self._request("GET", "/markets")

        # The response is wrapped in a "data" key
        data = response.get("data", []) if isinstance(response, dict) else response

        try:
            return [SimplifiedMarket.model_validate(market) for market in data]
        except PydanticValidationError as e:
            raise ValidationError(f"Failed to parse markets: {e}")

    async def get_midpoint(self, token_id: str) -> str | None:
        """
        Get the midpoint price for a token.

        Args:
            token_id: The token ID

        Returns:
            Midpoint price as a string, or None if not available

        Raises:
            ValidationError: If response validation fails
            PolymarketAPIError: For API errors

        Example:
            ```python
            async with CLOBClient() as client:
                mid = await client.get_midpoint("123456")
                if mid:
                    print(f"Midpoint: ${float(mid):.4f}")
            ```
        """
        data = await self._request("GET", f"/midpoint?token_id={token_id}")

        try:
            response = MidpointResponse.model_validate(data)
            return response.mid
        except PydanticValidationError as e:
            raise ValidationError(f"Failed to parse midpoint: {e}")

    async def get_price(self, token_id: str, side: OrderSide) -> str | None:
        """
        Get the price for a token on a specific side.

        Args:
            token_id: The token ID
            side: Order side (BUY or SELL)

        Returns:
            Price as a string, or None if not available

        Raises:
            ValidationError: If response validation fails
            PolymarketAPIError: For API errors

        Example:
            ```python
            from aiopolymarket import CLOBClient, OrderSide

            async with CLOBClient() as client:
                buy_price = await client.get_price("123456", OrderSide.BUY)
                sell_price = await client.get_price("123456", OrderSide.SELL)
                if buy_price and sell_price:
                    print(f"Buy: ${float(buy_price):.4f}")
                    print(f"Sell: ${float(sell_price):.4f}")
            ```
        """
        data = await self._request(
            "GET", f"/price?token_id={token_id}&side={side.value}"
        )

        try:
            response = PriceResponse.model_validate(data)
            return response.price
        except PydanticValidationError as e:
            raise ValidationError(f"Failed to parse price: {e}")

    async def get_order_book(self, token_id: str) -> OrderBook:
        """
        Get the order book for a token.

        Args:
            token_id: The token ID

        Returns:
            OrderBook object with bids and asks

        Raises:
            ValidationError: If response validation fails
            PolymarketAPIError: For API errors

        Example:
            ```python
            async with CLOBClient() as client:
                book = await client.get_order_book("123456")
                print(f"Best bid: {book.bids[0].price if book.bids else 'N/A'}")
                print(f"Best ask: {book.asks[0].price if book.asks else 'N/A'}")
            ```
        """
        data = await self._request("GET", f"/book?token_id={token_id}")

        try:
            return OrderBook.model_validate(data)
        except PydanticValidationError as e:
            raise ValidationError(f"Failed to parse order book: {e}")

    async def get_order_books(
        self, token_ids: list[str]
    ) -> dict[str, OrderBook]:
        """
        Get order books for multiple tokens.

        Args:
            token_ids: List of token IDs

        Returns:
            Dictionary mapping token IDs to OrderBook objects

        Raises:
            ValidationError: If response validation fails
            PolymarketAPIError: For API errors

        Example:
            ```python
            async with CLOBClient() as client:
                books = await client.get_order_books(["123", "456"])
                for token_id, book in books.items():
                    print(f"Token {token_id}:")
                    print(f"  Bids: {len(book.bids)}")
                    print(f"  Asks: {len(book.asks)}")
            ```
        """
        # Build query string with multiple token_id parameters
        params = {"token_id": token_ids}
        data = await self._request("GET", "/books", params=params)

        try:
            result = {}
            for token_id, book_data in data.items():
                result[token_id] = OrderBook.model_validate(book_data)
            return result
        except PydanticValidationError as e:
            raise ValidationError(f"Failed to parse order books: {e}")

    async def get_last_trade_price(self, token_id: str) -> str | None:
        """
        Get the last trade price for a token.

        Args:
            token_id: The token ID

        Returns:
            Last trade price as a string, or None if not available

        Raises:
            ValidationError: If response validation fails
            PolymarketAPIError: For API errors

        Example:
            ```python
            async with CLOBClient() as client:
                price = await client.get_last_trade_price("123456")
                if price:
                    print(f"Last trade: ${float(price):.4f}")
            ```
        """
        data = await self._request("GET", f"/last-trade-price?token_id={token_id}")

        try:
            response = LastTradePrice.model_validate(data)
            return response.price
        except PydanticValidationError as e:
            raise ValidationError(f"Failed to parse last trade price: {e}")

    async def get_trades(
        self,
        *,
        market: str | None = None,
        maker_address: str | None = None,
        before: int | None = None,
        after: int | None = None,
        limit: int | None = None,
    ) -> list[CLOBTrade]:
        """
        Get trades from CLOB.

        Args:
            market: Market condition ID filter
            maker_address: Maker address filter
            before: Get trades before this timestamp
            after: Get trades after this timestamp
            limit: Maximum number of trades to return

        Returns:
            List of CLOBTrade objects

        Raises:
            ValidationError: If response validation fails
            PolymarketAPIError: For API errors

        Example:
            ```python
            async with CLOBClient() as client:
                # Get recent trades for a market
                trades = await client.get_trades(
                    market="0x1234...",
                    limit=10
                )
                for trade in trades:
                    print(f"{trade.side} {trade.size} @ {trade.price}")
            ```
        """
        params: dict[str, Any] = {}
        if market is not None:
            params["market"] = market
        if maker_address is not None:
            params["maker_address"] = maker_address
        if before is not None:
            params["before"] = before
        if after is not None:
            params["after"] = after
        if limit is not None:
            params["limit"] = limit

        data = await self._request("GET", "/trades", params=params)

        try:
            return [CLOBTrade.model_validate(trade) for trade in data]
        except PydanticValidationError as e:
            raise ValidationError(f"Failed to parse trades: {e}")
