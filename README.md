# LLM Router Gateway

Production-style LLM gateway: multi-provider routing, fallback, OpenTelemetry tracing, and automated evals across open-weight and hosted models.

![demo](./demo.gif)

## What this is

A self-hosted gateway (built on [LiteLLM](https://github.com/BerriAI/litellm)) that sits in front of multiple LLM providers and presents a single OpenAI-compatible API. Instead of a client hardcoding calls to one provider, requests go through the gateway, which handles routing, failover, and observability.

## Why

Running LLMs in production rarely means calling one model from one provider. Rate limits, latency spikes, and provider outages are routine — a gateway layer that can fail over cleanly, track cost/latency, and catch quality regressions is core AI infrastructure, not a nice-to-have.

## Features

- **Multi-provider routing** — requests are routed across Groq and Gemini through a single OpenAI-compatible endpoint
- **Bidirectional fallback** — if either provider times out or errors, the gateway automatically retries on the other, bounded by cooldown/retry limits to avoid infinite loops
- **Timeout-aware failover** — per-model timeouts trigger fallback on slow responses, not just hard failures
- **Dockerized** — `docker-compose up` runs the full stack (gateway + Postgres) locally
- _(in progress)_ Structured request logging, eval harness, self-hosted open-weight model via Ollama/vLLM

## Demo

The clip above shows a real run: the request targets Gemini, Gemini is slow, the gateway's timeout fires, and Groq serves the response instead — no client-side retry logic, no manual intervention.

## Architecture

```
Client → LiteLLM Proxy (routing + fallback) → Groq / Gemini
              ↓
          Postgres (config/key storage)
```

## Design decisions

- **Groq as primary, Gemini as fallback** — based on observed latency testing, Groq consistently responded faster; routing reflects that, rather than an arbitrary provider order.
- **Bidirectional fallback with bounded retries** — both providers can fall back to each other, guarded by `allowed_fails`/`cooldown_time` so a shared outage can't cause an infinite routing loop
- **Proxy server over SDK** — chose LiteLLM's standalone proxy rather than embedding the SDK in application code, since a gateway should be a separate service other clients can call, not logic baked into one app

## Running it locally

```bash
cp .env.example .env   # add your GROQ_API_KEY and GEMINI_API_KEY
docker-compose up
python src/client/demo_client.py
```

## Roadmap

- [ ] Self-hosted open-weight model (Ollama) as a third routed provider
- [ ] Request tracing (OpenTelemetry/Langfuse)
- [ ] Eval harness scoring responses across providers
- [ ] Log-based cost/latency summary script
