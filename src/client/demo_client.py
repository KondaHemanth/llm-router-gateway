import os
from pathlib import Path

from openai import OpenAI, OpenAIError


def load_env_file(path):
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_env_file(Path(__file__).resolve().parents[2] / ".env")

BASE_URL = os.environ.get("LITELLM_BASE_URL", "http://localhost:4000").rstrip("/")
API_KEY = os.environ.get("LITELLM_MASTER_KEY")
PRIMARY = os.environ.get("PRIMARY_MODEL", "gemini-3.8-flash")
BACKUP = os.environ.get("BACKUP_MODEL", "groq-gpt-oss-120b")
PROMPT = "Answer in one short sentence: what is 2+2?"


def chat(client, **kwargs):
    raw = client.chat.completions.with_raw_response.create(**kwargs)
    return raw.parse(), raw.headers


def serving_model(completion):
    extras = getattr(completion, "model_extra", None) or {}
    hidden = extras.get("_hidden_params") if isinstance(extras, dict) else None
    if isinstance(hidden, dict):
        for key in ("model_name", "model", "litellm_model"):
            value = hidden.get(key)
            if value:
                return str(value)
    return str(completion.model or "unknown")


def reply_text(completion):
    try:
        content = completion.choices[0].message.content
    except (AttributeError, IndexError, TypeError):
        return "<no content>"
    return " ".join(str(content).split())[:200]



def main():
    if not API_KEY:
        raise SystemExit("Set LITELLM_MASTER_KEY in the environment (see .env).")

    client = OpenAI(
        base_url=f"{BASE_URL}/v1",
        api_key=API_KEY,
        timeout=90.0,
        max_retries=0,
    )

    completion, headers = chat(
        client,
        model=PRIMARY,
        messages=[{"role": "user", "content": PROMPT}],
        max_tokens=64,
    )

    print(f"\nCall to LiteLLM server")
    print(f"  requested: {PRIMARY}")
    print(f"  served by: {serving_model(completion)}")
    print(f"  fallbacks: {headers.get('x-litellm-attempted-fallbacks', '0')}")
    print(f"  reply: {reply_text(completion)}")

    completion, headers = chat(
        client,
        model=PRIMARY,
        messages=[{"role": "user", "content": "This call should fail over to the backup."}],
        max_tokens=64,
        extra_body={
            "timeout": 0.05,
            "fallbacks": [{"model": BACKUP, "timeout": 15}],
        },
    )

if __name__ == "__main__":
    try:
        main()
    except OpenAIError as exc:
        raise SystemExit(str(exc)) from exc
