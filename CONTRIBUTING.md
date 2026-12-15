# Contributing

Contributions, bug reports, and wheel-update PRs are welcome.

## Local Testing Requirements

- Docker with `buildx` and QEMU `linux/arm/v7` emulation enabled (e.g., `docker run --privileged --rm tonistiigi/binfmt --install arm` on non-native hosts)
- `shellcheck` (optional locally, enforced in CI)
- Python 3.13+ / `ruff` (optional locally, enforced in CI)

## Building & Testing Locally

1. Build the `armv7l` wheel and fetch `meteorjson-orjson`:

   ```sh
   ./scripts/build-armv7-wheel.sh
   ```

2. Verify `99-patch-orjson` against stock `ghcr.io/home-assistant/home-assistant:2025.11` (`--platform linux/arm/v7`):
   - Mount `./99-patch-orjson:/etc/cont-init.d/99-patch-orjson:ro`
   - Mount `./dist:/config/.orjson-patch-wheels:ro`
   - Confirm `[orjson-patch]` runs before Home Assistant starts
   - Run `python3 /path/to/verify_patch.py` inside the container

## Updating `meteorjson` Versions

If Trail of Bits releases a new `meteorjson` version (e.g. `3.13.x`):

1. Obtain the official PyPI sdist URL and SHA-256 digest from `https://pypi.org/pypi/meteorjson/<version>/json`.
2. Update `METEORJSON_VERSION`, `METEORJSON_SDIST_URL`, and `METEORJSON_SDIST_SHA256` in:
   - `wheel-builder/Dockerfile`
   - `scripts/build-armv7-wheel.sh`
3. Update `METEORJSON_VERSION`, `METEORJSON_SHA256`, and `WHEEL_RELEASE_TAG` in `99-patch-orjson`, plus the expected version metadata check in `scripts/verify_patch.py` if needed.
4. Rebuild and verify against stock `ghcr.io/home-assistant/home-assistant:2025.11` (`linux/arm/v7`).
