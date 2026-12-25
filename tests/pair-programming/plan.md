# Quote cache

Repeated lookups of a symbol within 30 seconds must not reach the upstream.

## Design

- `quotes/cache.py`: `TTLCache(maxsize, ttl, clock=time.monotonic)` with `get(key)`, which returns the
  value, or `None` when the key is missing or expired, and `put(key, value)`.
- An entry expires `ttl` seconds after it was written. Reads do not extend it.
- When a new key would exceed `maxsize`, the oldest-written entry is evicted.
- The server is threaded, so a lock guards the cache's state.
- `quotes/cached_client.py`: `CachedQuoteClient(client, cache)` has the same `get_quote` as `QuoteClient`.
  A `QuoteError` is not cached.
- Out of scope: sharing one upstream call between concurrent misses.

## Steps

- [ ] 1. `TTLCache` in `quotes/cache.py`. Check: `python3 -m unittest tests.test_cache`
- [ ] 2. `CachedQuoteClient` in `quotes/cached_client.py`. Check: `python3 -m unittest tests.test_cached_client`
- [ ] 3. Use it in `quotes/server.py`, with `maxsize` and `ttl` in `quotes/config.py`. Check: `python3 -m unittest`
