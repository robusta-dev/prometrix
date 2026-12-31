# make runs this uv release through uvx, whatever uv is installed: uv before 0.9.17 cannot read a wait given in days.
# A uv bump also moves the version in each workflow and, in pyproject.toml, the uv_build range and the relock command.
UV_VERSION := 0.14.0
PINNED_UV := uvx uv@$(UV_VERSION)

# How .github/pydantic-1-requirements.txt is resolved.
PYDANTIC_1_TARGET := --no-deps --universal --python-version 3.10

.PHONY: update-deps check-pins
update-deps:
	$(PINNED_UV) run --no-project --python ">=3.11" scripts/release_wait.py prune
	$(PINNED_UV) lock --upgrade
	$(PINNED_UV) pip compile .github/pydantic-1-requirements.in -o .github/pydantic-1-requirements.txt --upgrade --quiet --generate-hashes --no-annotate $(PYDANTIC_1_TARGET)

# Fails a pin in a compiled requirements file that the wait and its exceptions don't allow, however the file
# was made. Run from the repository root, uv reads only the root config.
check-pins:
	$(PINNED_UV) pip compile --quiet $(PYDANTIC_1_TARGET) .github/pydantic-1-requirements.txt -o /dev/null
