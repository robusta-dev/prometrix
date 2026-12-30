## Contributing
Contributions are welcome. Fork the project, make changes and create a PR. We can't wait to review and merge.

* [Coding Conventions](./CODING-CONVENTIONS.md)

Dependencies are managed with [uv](https://docs.astral.sh/uv/) 0.9.17 or newer, which reads the wait set in `pyproject.toml`:

* `uv sync --group test` installs Prometrix and its test dependencies from `uv.lock`.
* `make update-deps` updates `uv.lock` and `.github/pydantic-1-requirements.txt`. It also deletes the early exceptions that the wait has passed, so relock through it, except when taking a fix early (below).

New versions are picked up only after the wait that `exclude-newer` sets in `pyproject.toml`. To take a fix sooner, follow the comment under `[tool.uv.exclude-newer-package]` there.