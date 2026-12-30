# make runs this uv release through uvx, whatever uv is installed: uv before 0.9.17 cannot read a wait given in days.
# A uv bump also moves the version in each workflow and, in pyproject.toml, the uv_build range and the relock command.
UV_VERSION := 0.14.0
PINNED_UV := uvx uv@$(UV_VERSION)

# pip compile skips the user's uv config, whose [pip] settings would replace the wait in pyproject.toml.
.PHONY: update-deps
update-deps:
	$(PINNED_UV) run --no-project --python ">=3.11" scripts/release_wait.py prune
	$(PINNED_UV) lock --upgrade
	XDG_CONFIG_HOME=/dev/null $(PINNED_UV) pip compile .github/pydantic-1-requirements.in -o .github/pydantic-1-requirements.txt --upgrade --quiet --no-deps --generate-hashes --no-annotate --universal --python-version 3.10
