#!/usr/bin/env sh
set -eu

# Build meteorjson armv7l musllinux_1_2 wheel and fetch verified meteorjson-orjson wheel into ./dist/.

SCRIPT_DIR=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
REPO_ROOT=$(CDPATH='' cd -- "${SCRIPT_DIR}/.." && pwd)
DIST_DIR="${REPO_ROOT}/dist"

METEORJSON_VERSION="${METEORJSON_VERSION:-3.13.0}"
METEORJSON_SDIST_URL="${METEORJSON_SDIST_URL:-https://files.pythonhosted.org/packages/6b/5f/a1672c32245cba237bbd77c2fafbb07ca50fd5330c1268c694259ddbc947/meteorjson-3.13.0.tar.gz}"
METEORJSON_SDIST_SHA256="${METEORJSON_SDIST_SHA256:-0e88f4df859e88580cda521e9c84a22260f35cddd94fe9be91b2938e6ba35cdd}"

METEORJSON_ORJSON_WHEEL="meteorjson_orjson-0.1.0-py3-none-any.whl"
METEORJSON_ORJSON_URL="${METEORJSON_ORJSON_URL:-https://files.pythonhosted.org/packages/7e/27/8a3aabac89abee7eac62dec376244d9433224db29dbe7dfe4b9ca708f4c8/${METEORJSON_ORJSON_WHEEL}}"
METEORJSON_ORJSON_SHA256="${METEORJSON_ORJSON_SHA256:-a6fb3a285d6a8388b5aaf9de3ff721acedcb3b195a98c9767f4ede9998e6db40}"

sha256_verify() {
  expected="$1"
  file="$2"
  if command -v sha256sum >/dev/null 2>&1; then
    printf '%s  %s\n' "${expected}" "${file}" | sha256sum -c -
  elif command -v shasum >/dev/null 2>&1; then
    printf '%s  %s\n' "${expected}" "${file}" | shasum -a 256 -c -
  else
    echo "ERROR: neither sha256sum nor shasum found" >&2
    exit 1
  fi
}

sha256_write_sums() {
  if command -v sha256sum >/dev/null 2>&1; then
    sha256sum -- *.whl > SHA256SUMS
  else
    shasum -a 256 -- *.whl > SHA256SUMS
  fi
}

mkdir -p "${DIST_DIR}"
rm -f "${DIST_DIR}"/*.whl "${DIST_DIR}/SHA256SUMS"

echo "==> Building meteorjson ${METEORJSON_VERSION} (linux/arm/v7, cp313-musllinux_1_2_armv7l)..."
docker buildx build \
  --platform linux/arm/v7 \
  --target export \
  --build-arg "METEORJSON_VERSION=${METEORJSON_VERSION}" \
  --build-arg "METEORJSON_SDIST_URL=${METEORJSON_SDIST_URL}" \
  --build-arg "METEORJSON_SDIST_SHA256=${METEORJSON_SDIST_SHA256}" \
  --output "type=local,dest=${DIST_DIR}" \
  "${REPO_ROOT}/wheel-builder"

echo "==> Fetching ${METEORJSON_ORJSON_WHEEL} from PyPI..."
curl -fsSL "${METEORJSON_ORJSON_URL}" -o "${DIST_DIR}/${METEORJSON_ORJSON_WHEEL}"
sha256_verify "${METEORJSON_ORJSON_SHA256}" "${DIST_DIR}/${METEORJSON_ORJSON_WHEEL}"

echo "==> Generating ${DIST_DIR}/SHA256SUMS..."
(
  cd "${DIST_DIR}"
  sha256_write_sums
  cat SHA256SUMS
)

echo "==> Build complete:"
ls -lh "${DIST_DIR}"
