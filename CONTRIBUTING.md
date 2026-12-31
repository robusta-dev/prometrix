## Contributing
Contributions are welcome. Fork the project, make changes and create a PR. We can't wait to review and merge.

* [Coding Conventions](./CODING-CONVENTIONS.md)

Dependencies are managed with [uv](https://docs.astral.sh/uv/), in a version that `required-version` in `pyproject.toml` allows:

* `uv sync --locked --group test --group pydantic-2` installs Prometrix and its test dependencies from `uv.lock`. Use `--group pydantic-1` instead to work with pydantic 1.
* `uv lock --upgrade` updates `uv.lock`.

New versions are picked up only after the wait that `exclude-newer` sets in `pyproject.toml`. To take a CVE fix sooner, add a line for the package under `[tool.uv.exclude-newer-package]` there, and one for each dependency of it that is also too new, each dated to the first whole second after the upload of the release's last file and with a comment naming the CVE on that same line, then run `uv lock --upgrade-package <package>`.