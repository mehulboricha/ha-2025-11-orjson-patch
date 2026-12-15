# syntax=docker/dockerfile:1

# Reproducible armv7l musllinux_1_2 wheel builder for Trail of Bits's meteorjson.
# Targets Alpine 3.22 / musl 1.2 / Python 3.13.9 (stock Home Assistant Container 2025.11).

FROM python:3.13.9-alpine3.22 AS builder

ARG METEORJSON_VERSION="3.13.0"
ARG METEORJSON_SDIST_URL="https://files.pythonhosted.org/packages/6b/5f/a1672c32245cba237bbd77c2fafbb07ca50fd5330c1268c694259ddbc947/meteorjson-3.13.0.tar.gz"
ARG METEORJSON_SDIST_SHA256="0e88f4df859e88580cda521e9c84a22260f35cddd94fe9be91b2938e6ba35cdd"

# meteorjson 3.13.0 requires Rust >= 1.95 (edition 2024).
# Alpine 3.22 ships Rust 1.87, so we pull rust/cargo/maturin from Alpine 3.24.
RUN apk add --no-cache \
        build-base \
        ca-certificates \
        curl \
        patchelf \
    && apk add --no-cache \
        --repository https://dl-cdn.alpinelinux.org/alpine/v3.24/main \
        --repository https://dl-cdn.alpinelinux.org/alpine/v3.24/community \
        cargo \
        maturin \
        rust

WORKDIR /build

RUN curl -fsSL "${METEORJSON_SDIST_URL}" -o meteorjson.tar.gz \
    && printf '%s  meteorjson.tar.gz\n' "${METEORJSON_SDIST_SHA256}" | sha256sum -c - \
    && tar -xzf meteorjson.tar.gz \
    && rm -f meteorjson.tar.gz

WORKDIR /build/meteorjson-${METEORJSON_VERSION}

ENV CARGO_NET_OFFLINE="true" \
    CFLAGS="-Os -fstrict-aliasing" \
    LDFLAGS="-Wl,--as-needed"

RUN maturin build \
        --release \
        --strip \
        --compatibility musllinux_1_2 \
        --features no_panic \
        --interpreter /usr/local/bin/python3 \
        --out /wheels \
    && ls -lh /wheels

FROM scratch AS export
COPY --from=builder /wheels/*.whl /
