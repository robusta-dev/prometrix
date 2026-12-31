# make runs this uv release through uvx, whatever uv is installed: uv before 0.9.17 cannot read a wait given in days.
# A uv bump also moves the version in each workflow and, in pyproject.toml, the uv_build range and the relock command.
UV_VERSION := 0.14.0
PINNED_UV := uvx uv@$(UV_VERSION)

# How .github/pydantic-1-requirements.txt is resolved.
PYDANTIC_1_TARGET := --no-deps --universal --python-version 3.10

# The lowest Python uv.lock supports, from its requires-python: check-pins resolves the lock from there up.
LOCK_PYTHON = $(shell sed -n 's/^requires-python = "[=>]=\([0-9.]*[0-9]\).*/\1/p' uv.lock)

.PHONY: update-deps check-pins
update-deps:
	$(PINNED_UV) run --no-project --python ">=3.11" scripts/release_wait.py prune
	$(PINNED_UV) lock --upgrade
	$(PINNED_UV) pip compile .github/pydantic-1-requirements.in -o .github/pydantic-1-requirements.txt --upgrade --quiet --generate-hashes --no-annotate $(PYDANTIC_1_TARGET)

# Fails a version in uv.lock or a pin in .github/pydantic-1-requirements.txt that the wait and its exceptions don't
# allow, however it was made. It resolves from the repository root, so a uv config in a subdirectory doesn't apply.
check-pins:
	pins=$$(mktemp) && trap 'rm -f "$$pins"' EXIT && \
	$(PINNED_UV) export --quiet --frozen --all-groups --all-extras --no-hashes --no-emit-project -o "$$pins" && \
	$(PINNED_UV) pip compile --quiet --universal --python-version $(LOCK_PYTHON) "$$pins" > /dev/null
	$(PINNED_UV) pip compile --quiet $(PYDANTIC_1_TARGET) .github/pydantic-1-requirements.txt > /dev/null
