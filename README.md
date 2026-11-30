# llm-router-gateway
A multi-provider LLM gateway with smart routing, tracing, and evals; built to operate like production infra, not a demo.

## Demo client

```bash
python -m pip install -r requirements.txt
docker compose up -d
python src/client/demo_client.py
```

The client loads the repo's `.env` automatically; exported environment variables take precedence. Set `LITELLM_BASE_URL` (default `http://localhost:4000`) and `LITELLM_MASTER_KEY` there. The second request uses a short per-request timeout for Gemini and a normal timeout for the Groq fallback to exercise failover without changing the gateway config.
