FROM ghcr.io/astral-sh/uv:trixie-slim AS builder
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy

# Configure the Python directory so it is consistent
ENV UV_PYTHON_INSTALL_DIR=/python

# Only use the managed Python version
ENV UV_PYTHON_PREFERENCE=only-managed

# Install project dependencies
RUN apt-get update && apt-get install -y \
    iproute2 \
    iputils-ping \
    ca-certificates

# Install Python before the project for caching
RUN uv python install 3.14

WORKDIR /app
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project

COPY src/ ./src
COPY tests ./tests
COPY pyproject.toml ./pyproject.toml
COPY uv.lock ./uv.lock

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked

CMD ["/bin/bash"]
