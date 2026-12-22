import json
import re
from pathlib import Path

root = Path(__file__).resolve().parent.parent
config = json.loads((root / "config.json").read_text(encoding="utf-8"))
problems = []

for name, p in config["providers"].items():
    if p["paid"] and p["enabled"]:
        problems.append(f"Paid provider is on: {name}")

for agent, order in config["agents"].items():
    for name in order:
        if name not in config["providers"]:
            problems.append(f"{agent} uses unknown provider: {name}")

if config["mode"] != "test":
    problems.append("Mode should be 'test' for now")

if ".env" not in (root / ".gitignore").read_text(encoding="utf-8").splitlines():
    problems.append(".env is not git-ignored")

for f in (root / "docs" / "data").glob("*.json"):
    try:
        json.loads(f.read_text(encoding="utf-8"))
    except ValueError as e:
        problems.append(f"Bad JSON in {f.name}: {e}")

key_pattern = re.compile(r"AIza[\w-]{30,}|gsk_\w{30,}|sk-[\w-]{30,}")
for f in root.rglob("*"):
    if f.is_file() and f.suffix in {".json", ".py", ".js", ".html", ".md"}:
        if key_pattern.search(f.read_text(encoding="utf-8", errors="ignore")):
            problems.append(f"Possible API key in {f.name}")

print("\n".join(problems) if problems else "STEP 1 OK")
raise SystemExit(1 if problems else 0)
