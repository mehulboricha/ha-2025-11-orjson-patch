# Security Policy

## Supply-Chain Integrity & Verification

This repository patches the critical `orjson` vulnerabilities (CVE-2026-111182, CVE-2026-111186, CVE-2026-111189, CVE-2026-120505, CVE-2026-120506) on stock `ghcr.io/home-assistant/home-assistant:2025.11` (`linux/arm/v7`) using Home Assistant `2026.12.2`'s upstream fix (`meteorjson==3.13.0` and `meteorjson-orjson==0.1.0`).

Key integrity guarantees:

1. **Unmodified Upstream Source:** `wheel-builder/Dockerfile` downloads the official `meteorjson-3.13.0.tar.gz` sdist from PyPI, verifies its pinned SHA-256 digest (`0e88f4df859e88580cda521e9c84a22260f35cddd94fe9be91b2938e6ba35cdd`), and compiles offline (`CARGO_NET_OFFLINE=true`) from Trail of Bits's vendored Rust crates.
2. **Verified Companion Wheel:** `meteorjson_orjson-0.1.0-py3-none-any.whl` is fetched directly from PyPI and verified against its pinned SHA-256 digest (`a6fb3a285d6a8388b5aaf9de3ff721acedcb3b195a98c9767f4ede9998e6db40`).
3. **Strict Startup Checksum Check:** `99-patch-orjson` verifies the SHA-256 digest of both `.whl` files via `sha256sum` **before** running `uv pip install` or `pip install`. Checksum mismatches abort installation immediately.
4. **GitHub Build Provenance:** Official release wheels published by `.github/workflows/release-wheels.yml` include `SHA256SUMS` and GitHub build provenance attestations (`actions/attest-build-provenance`).
5. **Zero-Trust Local Build Option:** Users do not have to trust prebuilt GitHub Release binaries. You can inspect `wheel-builder/Dockerfile` (around 45 lines), run `./scripts/build-armv7-wheel.sh` locally to compile the wheel yourself, and place the resulting `.whl` files in `/config/.orjson-patch-wheels`.

## Important Runtime Caveats

- Home Assistant `2025.11` is end-of-life on 32-bit ARM (`aiohttp 3.13.2`, Core, Frontend, and Alpine libraries receive no upstream patches). Trail of Bits commits to maintaining `meteorjson` through **May 31, 2027**, making this a practical security bridge rather than a permanent substitute for migrating to 64-bit hardware.
- Do not expose legacy Home Assistant `2025.11` instances directly to the public internet; restrict access to your LAN, Tailscale, WireGuard, or an authenticating edge such as Cloudflare Tunnel with mTLS client certificates.

## Reporting a Vulnerability

If you discover a security issue in `99-patch-orjson`, the wheel builder, or the release workflow, please open a GitHub Security Advisory on `mehulboricha/ha-2025-11-orjson-patch` (or contact the maintainer via GitHub) rather than posting exploit details publicly before a fix is available.
