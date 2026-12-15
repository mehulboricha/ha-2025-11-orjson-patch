#!/usr/bin/env python3
"""Verify that Home Assistant 2025.11 is patched to use meteorjson via orjson."""

from __future__ import annotations

import importlib.metadata
import json
import subprocess
import sys
from datetime import time


def main() -> int:
    print("== Home Assistant orjson -> meteorjson Patch Verifier ==")

    # 1. Verify import aliasing (orjson is meteorjson)
    import meteorjson
    import orjson

    assert orjson is meteorjson, (
        f"Expected `orjson is meteorjson`, got {orjson!r} vs {meteorjson!r}"
    )
    ext_path = getattr(getattr(meteorjson, "meteorjson", None), "__file__", "<unknown>")
    print(
        f"[PASS] Import alias active: orjson is meteorjson ({meteorjson.__version__})"
    )
    print(f"       Native extension: {ext_path}")

    # 2. Verify dist-info metadata preservation
    orjson_meta_ver = importlib.metadata.version("orjson")
    meteorjson_meta_ver = importlib.metadata.version("meteorjson")
    compat_meta_ver = importlib.metadata.version("meteorjson-orjson")
    assert orjson_meta_ver == "3.11.3", (
        f"Expected preserved orjson dist-info version 3.11.3, got {orjson_meta_ver}"
    )
    print(
        "[PASS] Package metadata intact: "
        f"orjson=={orjson_meta_ver}, meteorjson=={meteorjson_meta_ver}, "
        f"meteorjson-orjson=={compat_meta_ver}"
    )

    # 3. Runtime security & correctness checks for Trail of Bits meteorjson 3.13.0
    # 3a. Colliding XXH3 object key hashes must not overwrite/substitute keys
    key_a = bytes.fromhex(
        "e8beac3920044b3e2d41412cf481ad9c6162636465666768696a6b6c6d6e6f70"
    ).decode()
    key_b = bytes.fromhex(
        "e9beac3920044b3e2c41412cf481ad9c6162636465666768696a6b6c6d6e6f70"
    ).decode()
    expected = {key_a: 1, key_b: 2}
    loaded_colliding = orjson.loads(json.dumps(expected).encode("utf-8"))
    assert loaded_colliding == expected and len(loaded_colliding) == 2, (
        f"Colliding key test failed: {loaded_colliding!r}"
    )
    print("[PASS] Colliding-key hash protection verified (distinct keys preserved)")

    # 3b. Microsecond zero-padding regression check (meteorjson 3.13.0 fix)
    formatted_time = orjson.dumps(time(12, 34, 56, 10_000))
    assert formatted_time == b'"12:34:56.010000"', (
        f"Expected b'\"12:34:56.010000\"', got {formatted_time!r}"
    )

    # 3c. Iterative deep nesting check (parses depth 1024 without stack overflow)
    deep_payload = b"[" * 1024 + b"0" + b"]" * 1024
    deep_parsed = orjson.loads(deep_payload)
    cur = deep_parsed
    for _ in range(1024):
        cur = cur[0]
    assert cur == 0, f"Deep nesting check failed: {cur!r}"
    print("[PASS] Iterative deep-JSON parsing & datetime serialization verified")

    # 4. Verify Home Assistant JSON helpers use meteorjson cleanly
    import homeassistant.helpers.json as ha_helpers_json
    import homeassistant.util.json as ha_util_json

    assert ha_util_json.orjson is meteorjson, (
        "homeassistant.util.json not using meteorjson"
    )
    assert ha_helpers_json.orjson is meteorjson, (
        "homeassistant.helpers.json not using meteorjson"
    )
    sample = {"entity_id": "sensor.test", "state": "ok", "values": [1, 2.5, True, None]}
    dumped = ha_helpers_json.json_dumps(sample)
    reloaded = ha_util_json.json_loads_object(dumped)
    assert reloaded == sample, f"HA JSON round-trip mismatch: {reloaded!r}"
    print("[PASS] Home Assistant homeassistant.util.json & helpers.json round-trip OK")

    # 5. Verify pip check reports zero broken requirements
    pip_res = subprocess.run(
        [sys.executable, "-m", "pip", "check"],
        capture_output=True,
        text=True,
        check=False,
    )
    if pip_res.returncode != 0:
        print(f"[FAIL] pip check failed:\n{pip_res.stdout}\n{pip_res.stderr}")
        return 1
    print(f"[PASS] pip check: {pip_res.stdout.strip()}")

    print("== ALL CHECKS PASSED ==")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
