# syntax=docker/dockerfile:1
#
# postgrest-py app image — the Python port of PostgREST.
#
# Why this image exists:
#   The port is developed and run inside Docker so nothing risky runs on the
#   host (see PORTING_PLAN.md). This image builds only the *runtime* deps
#   (the [project.dependencies], not the dev/io groups) and the `postgrest`
#   console script, then runs it.
#
# Reproducibility:
#   We install via `uv sync --frozen --no-default-groups`, which reads the
#   pinned `uv.lock` (no floating resolution) and installs only the main
#   dependency group. The `postgrest` console script lands in `.venv/bin/`.
#
# Internal port is 3000 (PostgREST default); compose maps it to the 40000-49999
# host range to avoid collisions with other host docker services.

FROM python:3.13-slim AS base

# uv: install once, cache the binary on PATH.
COPY --from=ghcr.io/astral-sh/uv:0.6.3 /uv /uvx /usr/local/bin/

WORKDIR /app

ENV UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/app/.venv \
    PATH=/app/.venv/bin:/usr/local/bin:/usr/bin:/bin \
    # Keep the host-exposed range concern in compose; inside the container we
    # bind 0.0.0.0:3000 so compose can publish it.
    PGRST_SERVER_HOST=0.0.0.0 \
    PGRST_SERVER_PORT=3000

# --- dependency layer (cached unless pyproject/lock change) -----------------
# Copy only the manifest + lock first so dependency resolution is cached
# separately from the application source.
COPY pyproject.toml uv.lock ./
# `--no-install-project` builds the dep layer without our own package, so
# source changes don't bust the dep cache.
RUN uv sync --frozen --no-default-groups --no-install-project

# --- application layer ------------------------------------------------------
# README.md + LICENSE are referenced by pyproject metadata; the package source
# is what we actually run.
COPY README.md LICENSE ./
COPY postgrest_py ./postgrest_py
# Second sync installs our package (produces the `postgrest` console script).
RUN uv sync --frozen --no-default-groups

# PostgREST listens on 3000 internally; compose publishes it to the 4xxxx range.
EXPOSE 3000

CMD [".venv/bin/postgrest"]