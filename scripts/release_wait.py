"""Check the wait on new package versions in pyproject.toml, that it is set only under
[tool.uv] with no uv.toml to override it, and that each early exception is a dated line
prune can delete. With "prune", also delete each exception line the wait has passed,
which would otherwise hold its package back at its date."""

import re
import sys
import tomllib
from datetime import UTC, datetime, timedelta
from pathlib import Path

DATE = r"\d{4}-\d\d-\d\dT00:00:00Z"
# An exception line, the form prune deletes; the check fails an exception in any other form.
LINE = rf"""(?m)^["']?[\w.-]+["']?[ \t]*=[ \t]*["']({DATE})["'].*\n?"""


def waits(node, where=()):
    """The path of every wait setting in the parsed file."""
    if isinstance(node, dict):
        pairs = node.items()
    elif isinstance(node, list):
        pairs = enumerate(node)
    else:
        return
    for key, value in pairs:
        if key in ("exclude-newer", "exclude-newer-package"):
            yield (*where, key)
        yield from waits(value, (*where, str(key)))


assert not Path("uv.toml").exists(), "move uv.toml's settings to pyproject.toml"
path = Path("pyproject.toml")
text = path.read_text()
config = tomllib.loads(text)
# uv also reads a wait in [tool.uv.pip], used by `uv pip compile`, and in each [[tool.uv.index]] entry, for the packages
# from that index, in place of the [tool.uv] one.
extra = [".".join(p) for p in waits(config) if p[:-1] != ("tool", "uv")]
assert not extra, f"set waits only directly under [tool.uv], not at: {', '.join(extra)}"
uv = config["tool"]["uv"]
days = int(uv["exclude-newer"].removesuffix(" days"))
assert days >= 7, "exclude-newer must be 7 days or more"
now = datetime.now(UTC)
for name, value in uv.get("exclude-newer-package", {}).items():
    date = str(value)
    ok = re.fullmatch(DATE, date) and datetime.fromisoformat(date) <= now + timedelta(1)
    assert ok, f"{name}: use a date no later than tomorrow, as YYYY-MM-DDT00:00:00Z"
left = tomllib.loads(re.sub(LINE, "", text))["tool"]["uv"].get("exclude-newer-package")
assert (
    not left
), f"{', '.join(left or ())}: write each exception as a line like the example"

if sys.argv[1:] == ["prune"]:
    cutoff = f"{now - timedelta(days):%Y-%m-%dT%H:%M:%SZ}"
    path.write_text(re.sub(LINE, lambda m: "" if m[1] <= cutoff else m[0], text))
