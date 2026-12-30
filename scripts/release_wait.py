"""Check the wait on new package versions in pyproject.toml, that it is set only under
[tool.uv], and the dates of its early exceptions. With "prune", also delete each exception
line the wait has passed, which would otherwise hold its package back at its date."""

import re
import sys
import tomllib
from datetime import UTC, datetime, timedelta
from pathlib import Path

DATE = r"\d{4}-\d\d-\d\dT00:00:00Z"


def waits(node, where=()):
    """The path of every wait setting in the parsed file."""
    pairs = node.items() if isinstance(node, dict) else enumerate(node) if isinstance(node, list) else ()
    for key, value in pairs:
        if key in ("exclude-newer", "exclude-newer-package"):
            yield (*where, key)
        yield from waits(value, (*where, str(key)))


path = Path("pyproject.toml")
text = path.read_text()
config = tomllib.loads(text)
extra = [".".join(p) for p in waits(config) if p[:-1] != ("tool", "uv")]
assert not extra, f"set a wait only directly under [tool.uv], remove: {', '.join(extra)}"
uv = config["tool"]["uv"]
days = int(uv["exclude-newer"].removesuffix(" days"))
assert days >= 7, "exclude-newer must be 7 days or more"
now = datetime.now(UTC)
for name, value in uv.get("exclude-newer-package", {}).items():
    date = str(value)
    ok = re.fullmatch(DATE, date) and datetime.fromisoformat(date) <= now + timedelta(1)
    assert ok, f"{name}: use a date no later than tomorrow, as YYYY-MM-DDT00:00:00Z"

if sys.argv[1:] == ["prune"]:
    cutoff = f"{now - timedelta(days):%Y-%m-%dT%H:%M:%SZ}"
    line = rf"""(?m)^[^#\n]*=\s*["']({DATE})["'].*\n?"""
    path.write_text(re.sub(line, lambda m: "" if m[1] <= cutoff else m[0], text))
