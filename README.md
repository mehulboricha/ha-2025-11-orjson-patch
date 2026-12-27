# ha-2025-11-orjson-patch

> [!WARNING]
> **Superseded by [`ha-2025-11-lts`](https://github.com/mehulboricha/ha-2025-11-lts)**
>
> This repository has been consolidated into **[`ha-2025-11-lts`](https://github.com/mehulboricha/ha-2025-11-lts)**, which includes this exact `orjson` → `meteorjson` `3.13.0` patch alongside Alpine `3.22.x` security updates, `aiohttp 3.13.4`, backported Home Assistant Core CVE fixes (`CVE-2026-64824`, `CVE-2026-64825`, `CVE-2026-91129`), `async-upnp-client` SSDP/UPnP SSRF protection (`CVE-2026-91131`, `CVE-2026-75515`), and the `LG webOS TV` (`2026.12.3`) fix.
>
> Existing `/config/.orjson-patch-wheels` caches are automatically reused—see the [Migration Guide](https://github.com/mehulboricha/ha-2025-11-lts#migrating-from-ha-2025-11-orjson-patch).

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![CI](https://github.com/mehulboricha/ha-2025-11-orjson-patch/actions/workflows/ci.yml/badge.svg)](https://github.com/mehulboricha/ha-2025-11-orjson-patch/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/mehulboricha/ha-2025-11-orjson-patch)](https://github.com/mehulboricha/ha-2025-11-orjson-patch/releases)
[![Target](https://img.shields.io/badge/Target-HA%20Container%202025.11%20%C2%B7%20armv7l%20%C2%B7%20Python%203.13-41BDF5)](https://github.com/home-assistant/core/releases/tag/2025.11.0)

Automatic startup patch for stock **`ghcr.io/home-assistant/home-assistant:2025.11`** (`linux/arm/v7`) that fixes the five critical `orjson` vulnerabilities (**CVE-2026-111182**, **CVE-2026-111186**, **CVE-2026-111189**, **CVE-2026-120505**, **CVE-2026-120506**) using Home Assistant `2026.12.2`'s exact upstream fix (PR #197772: Trail of Bits's [`meteorjson==3.13.0`](https://github.com/trailofbits/meteorjson) + [`meteorjson-orjson==0.1.0`](https://pypi.org/project/meteorjson-orjson/)).

---

## Why This Exists

- Home Assistant `2025.12` dropped 32-bit ARM (`linux/arm/v7`) support, making **`2025.11`** the final official container release for Raspberry Pi 2 and other 32-bit ARM boards.
- Home Assistant `2026.12.2` resolved five critical `orjson` CVEs purely by swapping `orjson` at import time with Trail of Bits's drop-in security fork (`meteorjson` + `meteorjson-orjson`, PR #197772), requiring **zero changes to Home Assistant Core Python code**.
- Neither PyPI nor `https://wheels.home-assistant.io/musllinux-index/` publishes a `cp313-cp313-musllinux_1_2_armv7l` wheel for `meteorjson==3.13.0` (Alpine `3.22.2` / `musl 1.2.5` / Python `3.13.9`).
- This repository reproducibly compiles that wheel from Trail of Bits's verified `v3.13.0` source and provides a single auditable `s6-overlay` startup hook (`99-patch-orjson`) that keeps stock `home-assistant:2025.11` automatically patched across restarts and container recreations.

---

## How It Works

When the stock `home-assistant:2025.11` container starts, `s6-overlay` runs `/etc/cont-init.d/*` scripts **before** starting Home Assistant Core (`python3 -m homeassistant`):

```mermaid
flowchart LR
    A["Container Boot (s6-overlay)"] --> B["/etc/cont-init.d/99-patch-orjson"]
    B --> C{"Already patched?"}
    C -- "Yes (<1s)" --> F["Start Home Assistant Core"]
    C -- "No" --> D["Resolve wheels (local cache or GitHub Release) + verify SHA-256"]
    D --> E["uv/pip install --no-deps --no-index"]
    E --> F["Start Home Assistant Core"]
    F --> G["import orjson -> meteorjson 3.13.0"]
```

1. **Fast Idempotent Skip:** On normal container restarts (`docker restart`), `99-patch-orjson` checks `import orjson, meteorjson; assert orjson is meteorjson` and exits in under 1 second.
2. **Offline-First & SHA-256 Verified:** On a fresh or recreated container, it checks `/config/.orjson-patch-wheels` first. If missing, it downloads the wheels from GitHub Releases, verifies strict `sha256sum` digests before installing, and caches them into `/config/.orjson-patch-wheels` so future recreates work offline.
3. **Metadata Preserved:** Installs strictly `--no-deps --no-index` and leaves `orjson-3.11.3.dist-info` untouched so Home Assistant integrations checking package requirements continue working without dependency conflicts.
4. **Fail-Open Default:** If a container is recreated offline with no cached wheels, `99-patch-orjson` logs a loud warning and lets Home Assistant boot instead of boot-looping (override with `ORJSON_PATCH_STRICT=1`).

---

## Quick Start (3 Steps)

### Step 1: Download `99-patch-orjson`

```sh
curl -fsSL https://raw.githubusercontent.com/mehulboricha/ha-2025-11-orjson-patch/main/99-patch-orjson -o 99-patch-orjson
chmod +x 99-patch-orjson
```

### Step 2: Bind-Mount Into Stock `home-assistant:2025.11`

Add one volume line to your `docker-compose.yml` (see [`examples/docker-compose.yml`](examples/docker-compose.yml)):

```yaml
services:
  homeassistant:
    image: ghcr.io/home-assistant/home-assistant:2025.11
    volumes:
      - ./config:/config
      - ./99-patch-orjson:/etc/cont-init.d/99-patch-orjson:ro
```

Or with `docker run`:

```sh
docker run -d \
  --name homeassistant \
  --restart unless-stopped \
  --privileged \
  --network host \
  -v /path/to/config:/config \
  -v /path/to/99-patch-orjson:/etc/cont-init.d/99-patch-orjson:ro \
  -v /etc/localtime:/etc/localtime:ro \
  ghcr.io/home-assistant/home-assistant:2025.11
```

### Step 3: Recreate / Start the Container

```sh
docker compose up -d
```

Check startup logs to confirm `[orjson-patch]` ran before Home Assistant started:

```sh
docker logs homeassistant 2>&1 | grep -E 'cont-init|orjson-patch'
```

---

## Verify the Patch

### One-Line Check

```sh
docker exec homeassistant /usr/local/bin/python3 -c 'import orjson, meteorjson; assert orjson is meteorjson; print("OK:", orjson.__version__, meteorjson.meteorjson.__file__)'
```

### Full Verification Suite

Run [`scripts/verify_patch.py`](scripts/verify_patch.py) inside the running container (no repo clone required):

```sh
curl -fsSL https://raw.githubusercontent.com/mehulboricha/ha-2025-11-orjson-patch/main/scripts/verify_patch.py | docker exec -i homeassistant /usr/local/bin/python3 -
```

Or if you have cloned the repository locally:

```sh
docker exec -i homeassistant /usr/local/bin/python3 - < scripts/verify_patch.py
```

This checks:
- `orjson is meteorjson` (`3.13.0`) and prints the loaded `.so` path
- Preserved `orjson==3.11.3` dist-info metadata + `meteorjson` / `meteorjson-orjson` metadata
- Runtime security regression tests (colliding-key XXH3 hash protection, zero-padded `time` microseconds, iterative deep-JSON parsing)
- `homeassistant.util.json` & `homeassistant.helpers.json` round-trip serialization
- `pip check` reports zero broken requirements

---

## Configuration (Optional Environment Variables)

| Variable | Default | Description |
| :--- | :--- | :--- |
| `ORJSON_PATCH_WHEEL_DIR` | `/config/.orjson-patch-wheels` | Directory checked first for pre-downloaded `.whl` files. |
| `ORJSON_PATCH_BASE_URL` | `https://github.com/mehulboricha/ha-2025-11-orjson-patch/releases/download/v1.0.0` | Base URL used when downloading missing wheels. |
| `ORJSON_PATCH_CACHE_WHEELS` | `1` | Set to `1` to cache downloaded, SHA-256-verified wheels into `ORJSON_PATCH_WHEEL_DIR`; set to `0` to disable caching. |
| `ORJSON_PATCH_STRICT` | `0` | Set to `0` (default) to fail open if offline/missing wheels; set to `1` to abort container startup on any patch failure. |

---

## Offline Setup & Build-It-Yourself (Zero-Trust Option)

You do **not** have to download prebuilt `.whl` binaries from GitHub Releases. You can inspect [`wheel-builder/Dockerfile`](wheel-builder/Dockerfile) and compile the `armv7l` wheel yourself directly from Trail of Bits's SHA-256-verified PyPI source tarball:

```sh
# Requires Docker with buildx + QEMU arm emulation (on non-ARMv7 hosts)
./scripts/build-armv7-wheel.sh
```

This outputs both wheels and `SHA256SUMS` into `./dist/`:
- `meteorjson-3.13.0-cp313-cp313-musllinux_1_2_armv7l.whl`
- `meteorjson_orjson-0.1.0-py3-none-any.whl`

Copy `./dist/*.whl` into your Home Assistant config directory's `.orjson-patch-wheels` folder before starting the container:

```sh
mkdir -p /path/to/config/.orjson-patch-wheels
cp dist/*.whl /path/to/config/.orjson-patch-wheels/
```

On startup, `99-patch-orjson` will verify their SHA-256 checksums and install them completely offline with zero network calls.

---

## Rollback

To revert to completely stock `home-assistant:2025.11`:

1. Remove the `- ./99-patch-orjson:/etc/cont-init.d/99-patch-orjson:ro` line from `docker-compose.yml` (and optionally delete `/config/.orjson-patch-wheels`).
2. Recreate the container:
   ```sh
   docker compose up -d --force-recreate
   ```

---

## Important Limitations & Security Notes

- **Home Assistant UI Security Banner:** Home Assistant's UI security alert checks the Core version string (`<= 2026.12.1`) and will remain visible even after `orjson` is patched.
- **Nabu Casa Home Assistant Link:** Remote access restrictions for vulnerable Core versions are enforced server-side by Core version; this patch fixes the underlying `orjson` CVEs locally but does not re-enable blocked Nabu Casa services.
- **Support Horizon:** Trail of Bits commits to maintaining `meteorjson` through **May 31, 2027**. Treat this patch as a practical security bridge for legacy 32-bit ARM hardware, not a permanent alternative to migrating to 64-bit hardware.
- **Network Exposure:** `home-assistant:2025.11` freezes `aiohttp` (`3.13.2`), Core, Frontend, and Alpine system libraries at late-2025 versions. Do not expose `2025.11` directly to the public internet—keep access behind **LAN / Tailscale / WireGuard**, or an authenticating edge such as **Cloudflare Tunnel with mTLS client certificates** (natively supported by the Home Assistant Companion App).

---

## Troubleshooting / FAQ

<details>
<summary><strong>Docker created an empty directory named <code>99-patch-orjson</code> / <code>Is a directory</code> error</strong></summary>

If `docker compose up -d` ran before `99-patch-orjson` existed on the host, Docker auto-created an empty directory. Remove it, download the script, and recreate:
```sh
rm -rf 99-patch-orjson
curl -fsSL https://raw.githubusercontent.com/mehulboricha/ha-2025-11-orjson-patch/main/99-patch-orjson -o 99-patch-orjson
chmod +x 99-patch-orjson
docker compose up -d --force-recreate
```
</details>

<details>
<summary><strong>Container fails with <code>Permission denied</code> on <code>/etc/cont-init.d/99-patch-orjson</code></strong></summary>

Ensure the script has executable permissions on the host:
```sh
chmod +x 99-patch-orjson
```
</details>

<details>
<summary><strong><code>/etc/cont-init.d/99-patch-orjson: not found</code> or weird syntax errors (CRLF line endings)</strong></summary>

If `99-patch-orjson` was transferred through Windows with CRLF (`\r\n`) line endings, Alpine's `with-contenv` shebang fails. Strip `\r` or re-download with `curl`:
```sh
sed -i 's/\r$//' 99-patch-orjson
chmod +x 99-patch-orjson
```
</details>

<details>
<summary><strong><code>Expected armv7l architecture, detected 'aarch64'</code> (or <code>x86_64</code>)</strong></summary>

This script is specifically built for 32-bit ARM (`armv7l` on `home-assistant:2025.11`). If you are running 64-bit ARM (`aarch64`) or `x86_64`, use Home Assistant `2026.12.2+` directly rather than this patch.
</details>

<details>
<summary><strong>What happens if the container is recreated while my Pi is offline?</strong></summary>

If `/config/.orjson-patch-wheels` already contains the cached `.whl` files from a prior boot, patching succeeds offline. If the cache is empty and GitHub is unreachable, `99-patch-orjson` logs a `[orjson-patch] WARNING:` and exits `0` so Home Assistant still boots (unless `ORJSON_PATCH_STRICT=1` is set).
</details>
