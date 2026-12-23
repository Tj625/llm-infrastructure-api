# LLM Infrastructure API

A small LLM gateway service: one API in front of a model provider, with
response caching, per-client rate limiting, request IDs, and metrics.
Built by Tejaswini Chinthala as a portfolio project.

## Features
- **Provider abstraction** (`app/providers.py`) — a local `EchoProvider` for
  development/tests, and an `HttpProvider` for any OpenAI-compatible
  `/chat/completions` endpoint (set `LLM_BASE_URL` + `LLM_API_KEY`).
- **Caching** (`app/cache.py`) — TTL + LRU cache keyed by model + prompt.
- **Rate limiting** (`app/ratelimit.py`) — per-client token bucket (`X-Client-Id` header), HTTP 429 when exceeded.
- **Observability** — `X-Request-Id` on every response, `GET /metrics`
  (requests, errors, rate-limited, cache hits/misses, average latency),
  `GET /health`.

## Honest scope
Portfolio/demo service: cache, limiter, and metrics are in-memory and
per-process, and the default provider echoes instead of calling a model.
No API key is needed to run it; with env vars set it calls a real provider.

## Run
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
curl -X POST localhost:8000/chat -H 'content-type: application/json' \
  -H 'X-Client-Id: demo' -d '{"prompt":"hello"}'
curl localhost:8000/metrics
```

## Tests
```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

## License
MIT — see [LICENSE](LICENSE).
