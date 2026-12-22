"""The only file that calls AI providers."""
import json, os, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).parent
URLS = {
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/openai/chat/completions", "GEMINI_API_KEY"),
    "groq": ("https://api.groq.com/openai/v1/chat/completions", "GROQ_API_KEY"),
    "openrouter": ("https://openrouter.ai/api/v1/chat/completions", "OPENROUTER_API_KEY"),
}

def load_env():
    f = ROOT / ".env"
    if f.exists():
        for line in f.read_text(encoding="utf-8-sig").splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())

def ask(agent, prompt, config, log):
    """Return a JSON reply as a dict, or None if no provider works."""
    load_env()
    for name in config["agents"][agent]:
        p = config["providers"][name]
        if not p["enabled"] or p["paid"] or name not in URLS:
            continue
        url, env = URLS[name]
        key, model = os.getenv(env), p["model"]
        if not key or not model:
            continue
        if name == "openrouter" and not model.endswith(":free"):
            continue
        body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}]}).encode()
        req = urllib.request.Request(url, body, {"Authorization": f"Bearer {key}",
              "Content-Type": "application/json", "User-Agent": "social-agent"})
        start = time.time()
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                text = json.load(r)["choices"][0]["message"]["content"]
            reply = json.loads(text[text.index("{"):text.rindex("}") + 1])
            log["providers_used"].append({"agent": agent, "provider": name, "seconds": round(time.time() - start, 1)})
            return reply
        except Exception as e:
            log["errors"].append(f"{agent}/{name}: {type(e).__name__} {getattr(e, 'code', '')}")
    return None
