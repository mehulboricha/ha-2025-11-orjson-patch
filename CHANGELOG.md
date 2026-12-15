# Changelog

All notable changes to this project will be documented in this file.

## [1.0.0] - 2026-12-15

### Added
- Auto-patch `s6-overlay` `cont-init.d` startup script `99-patch-orjson` for stock `ghcr.io/home-assistant/home-assistant:2025.11` (`linux/arm/v7`).
- Reproducible `wheel-builder/Dockerfile` and `scripts/build-armv7-wheel.sh` compiling Trail of Bits's `meteorjson==3.13.0` (`cp313-cp313-musllinux_1_2_armv7l`) from verified PyPI sdist sources and bundling verified `meteorjson-orjson==0.1.0`.
- Standalone verification script `scripts/verify_patch.py` validating `orjson is meteorjson`, runtime security checks (colliding-key hash protection, zero-padded microseconds, iterative deep parsing), Home Assistant JSON helpers, preserved `orjson==3.11.3` dist-info metadata, and `pip check`.
- GitHub Actions workflows for CI linting (`.github/workflows/ci.yml`) and reproducible wheel releases with attestation (`.github/workflows/release-wheels.yml`).
- Minimal `examples/docker-compose.yml`, `README.md`, `SECURITY.md`, `CONTRIBUTING.md`, and issue/PR templates.
