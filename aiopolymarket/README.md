# aiopolymarket

An asyncio-native Python client for the Polymarket API, supporting both the Gamma Markets API and CLOB API (unauthenticated endpoints only).

## Installation

```bash
pip install -e .
```

## Features

- **Gamma API**: Access market data, events, and metadata from Polymarket's Gamma service
- **CLOB API**: Access order book data, prices, price history, and market information
- **Async/Await**: Built on httpx for modern async Python
- **Type Safe**: Full Pydantic models for request/response validation
- **Unauthenticated Only**: Focuses on public data endpoints (no trading functionality)

## Usage

### Basic Setup

```python
from httpx import AsyncClient
from aiopolymarket import Polymarket

async with AsyncClient() as client:
    pm = Polymarket(client)

    # Access Gamma API
    markets = await pm.gamma.markets.list(category="Crypto", limit=10)

    # Access CLOB API
    orderbook = await pm.clob.orderbook.get(token_id="123456")
```

### Gamma API Examples

#### List Markets

```python
# Get all markets
markets = await pm.gamma.markets.list()

# Filter by category
markets = await pm.gamma.markets.list(category="Crypto")

# Filter by status
markets = await pm.gamma.markets.list(closed=False, active=True)

# Pagination
markets = await pm.gamma.markets.list(limit=50, next_cursor="cursor_string")
```

#### Get Specific Market

```python
# Get market by ID or slug
market = await pm.gamma.markets.get("0x123abc...")
```

#### List Events

```python
# Get all events with their markets
events = await pm.gamma.events.list()

# Pagination
events = await pm.gamma.events.list(limit=20, next_cursor="cursor_string")
```

#### List Series

```python
# Get all series
series = await pm.gamma.series.list()

# Filter by category
series = await pm.gamma.series.list(categories_labels=["Crypto"])

# Filter by closed status
series = await pm.gamma.series.list(closed=False)

# Filter by recurrence
series = await pm.gamma.series.list(recurrence="weekly")

# Include chat data
series = await pm.gamma.series.list(include_chat=True)

# Pagination
series = await pm.gamma.series.list(limit=50, offset=0)
```

### CLOB API Examples

#### Order Book

```python
# Get order book for a single token
orderbook = await pm.clob.orderbook.get(token_id="123456")

# Get multiple order books
orderbooks = await pm.clob.orderbook.get_many(token_ids=["123456", "789012"])
```

#### Prices

```python
# Get midpoint price
midpoint = await pm.clob.prices.get_midpoint(token_id="123456")

# Get price for a specific side
buy_price = await pm.clob.prices.get_price(token_id="123456", side="BUY")
sell_price = await pm.clob.prices.get_price(token_id="123456", side="SELL")

# Get price history
history = await pm.clob.prices.get_history(
    token_id="123456",
    interval="1h",
    start_ts=1234567890,
    end_ts=1234567900
)

# Get last trade price
last_price = await pm.clob.prices.get_last_trade_price(token_id="123456")
```

#### Markets

```python
# Get sampling markets
sampling = await pm.clob.markets.get_sampling_markets()

# Get simplified markets
markets = await pm.clob.markets.get_simplified_markets()

# Get tick size
tick_size = await pm.clob.markets.get_tick_size(token_id="123456")
```

## API Structure

### Gamma API

- `pm.gamma.markets.list(**params)` - List markets with filters
- `pm.gamma.markets.get(id)` - Get specific market
- `pm.gamma.events.list(**params)` - List events with markets
- `pm.gamma.series.list(**params)` - List series with filters

### CLOB API

- `pm.clob.orderbook.get(token_id)` - Get order book
- `pm.clob.orderbook.get_many(token_ids)` - Get multiple order books
- `pm.clob.prices.get_midpoint(token_id)` - Get midpoint price
- `pm.clob.prices.get_price(token_id, side)` - Get price for side
- `pm.clob.prices.get_history(token_id, **params)` - Get price history
- `pm.clob.prices.get_last_trade_price(token_id)` - Get last trade price
- `pm.clob.markets.get_sampling_markets()` - Get sampling markets
- `pm.clob.markets.get_simplified_markets(**params)` - Get simplified markets
- `pm.clob.markets.get_tick_size(token_id)` - Get tick size

## Models

All responses are typed using Pydantic models. Import from:

```python
from aiopolymarket.models.gamma import Market, Event, GetMarketsResponse
from aiopolymarket.models.clob import OrderBook, PriceLevel, SimplifiedMarket
```

## Requirements

- Python 3.12+
- httpx >= 0.28.1
- pydantic >= 2.12.0
- structlog >= 25.4.0
- yarl >= 1.22.0

## License

MIT
