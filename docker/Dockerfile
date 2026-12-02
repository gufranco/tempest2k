FROM ghcr.io/astral-sh/uv:0.13.11@sha256:1ea230654c80de5037be1cee4885211349a1cbae3606d4d69c9bd975783759e1 AS uv

FROM debian:trixie-slim@sha256:8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0 AS base

ENV DEBIAN_FRONTEND=noninteractive \
    LC_ALL=C.UTF-8 \
    TZ=UTC

COPY docker/debian.sources /etc/apt/sources.list.d/debian.sources

FROM base AS toolchain

RUN apt-get -o Acquire::Check-Valid-Until=false update \
    && apt-get install -y --no-install-recommends \
        ca-certificates=20250419+deb13u1 \
        gcc=4:14.2.0-1 \
        git=1:2.47.3-0+deb13u1 \
        libc6-dev=2.41-12+deb13u5 \
        make=4.4.1-2 \
    && rm -rf /var/lib/apt/lists/*

COPY docker/toolchain.lock /opt/toolchain/toolchain.lock
COPY docker/fetch-pinned.sh /usr/local/bin/fetch-pinned

RUN chmod 0755 /usr/local/bin/fetch-pinned \
    && fetch-pinned /opt/toolchain/toolchain.lock rmac /opt/src/rmac \
        >> /opt/toolchain/fetched.txt \
    && fetch-pinned /opt/toolchain/toolchain.lock rln /opt/src/rln \
        >> /opt/toolchain/fetched.txt

RUN make -C /opt/src/rmac \
    && make -C /opt/src/rln \
    && install -m 0755 /opt/src/rmac/rmac /opt/src/rln/rln /usr/local/bin/

FROM base AS python

RUN apt-get -o Acquire::Check-Valid-Until=false update \
    && apt-get install -y --no-install-recommends \
        make=4.4.1-2 \
        python3=3.13.5-1 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=uv /uv /usr/local/bin/uv

ENV HOME=/tmp \
    UV_CACHE_DIR=/tmp/uv-cache \
    UV_PYTHON=/usr/bin/python3 \
    UV_PYTHON_DOWNLOADS=never \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_LINK_MODE=copy \
    PATH=/opt/venv/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    RUFF_CACHE_DIR=/tmp/ruff-cache \
    MYPY_CACHE_DIR=/tmp/mypy-cache \
    COVERAGE_FILE=/tmp/.coverage

WORKDIR /work

FROM python

COPY tools/pyproject.toml tools/uv.lock /opt/tools/

RUN uv sync --project /opt/tools --frozen --no-install-project \
    && rm -rf /tmp/uv-cache

COPY --from=toolchain /usr/local/bin/rmac /usr/local/bin/rln /usr/local/bin/
COPY --from=toolchain /opt/toolchain /opt/toolchain

USER 1000:1000
