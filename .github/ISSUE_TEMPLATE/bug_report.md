---
name: Bug report
about: Report an issue with 99-patch-orjson, wheel builds, or verification
title: "[Bug]: "
labels: bug
assignees: ""
---

## Environment

- **Hardware / Architecture (`uname -m`):** <!-- e.g. armv7l on Raspberry Pi 2 -->
- **Host OS & Docker version:** <!-- e.g. Raspberry Pi OS 12, Docker 27.x -->
- **Home Assistant image & tag:** <!-- e.g. ghcr.io/home-assistant/home-assistant:2025.11 -->
- **Patch script / release version:** <!-- e.g. v1.0.0 -->

## `[orjson-patch]` Container Logs

```text
Paste output of: docker logs homeassistant 2>&1 | grep -E 'cont-init|orjson-patch'
```

## `verify_patch.py` Output

```text
Paste output of running scripts/verify_patch.py inside the container
```

## Description

A clear description of what happened and what you expected.
