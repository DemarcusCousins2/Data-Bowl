#!/usr/bin/env bash
# Download NFL Big Data Bowl 2027 data from Kaggle.
#
# Usage:
#   ./scripts/download_data.sh [DATA_DIR]
#
# DATA_DIR defaults to <repo-root>/data/.  Override with:
#   DATA_DIR=/mnt/external/data ./scripts/download_data.sh
#
# Requirements:
#   - kaggle CLI installed (pip install kaggle)
#   - ~/.kaggle/kaggle.json with valid API credentials
#   - Competition accepted at https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/data
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
DATA_DIR="${DATA_DIR:-${REPO_ROOT}/data}"
COMPETITION="nfl-big-data-bowl-2027"

# ── Preflight checks ──────────────────────────────────────────────────────────

# 1. kaggle CLI
if ! command -v kaggle &> /dev/null; then
    echo "ERROR: kaggle is not installed or not on PATH." >&2
    echo "  Fix: pip install kaggle" >&2
    exit 1
fi

# 2. Credentials -- look for the config file without reading its content.
#    kaggle itself will error cleanly if the file is malformed.
if [[ ! -f "${HOME}/.kaggle/kaggle.json" ]]; then
    echo "ERROR: ~/.kaggle/kaggle.json not found." >&2
    echo "  Fix: download your API token from https://www.kaggle.com/settings" >&2
    echo "  then run: chmod 600 ~/.kaggle/kaggle.json" >&2
    exit 1
fi

# 3. Probe access -- a 403 almost always means the competition rules are not accepted.
#    Use mktemp so the probe file is not predictable or world-readable.
_PROBE=$(mktemp)
trap 'rm -f "${_PROBE}"' EXIT

echo "Checking access to '${COMPETITION}'..."
if ! kaggle competitions files "${COMPETITION}" &> "${_PROBE}"; then
    if grep -q "403" "${_PROBE}" 2>/dev/null; then
        echo "ERROR: 403 Forbidden -- you have not accepted the competition rules." >&2
        echo "  Fix: visit https://www.kaggle.com/competitions/${COMPETITION}/data" >&2
        echo "  and click the 'Join Competition' / 'I Understand and Accept' button." >&2
    else
        # Print only the first 10 lines; avoids leaking long credential traces.
        head -10 "${_PROBE}" >&2
    fi
    exit 1
fi

# ── Disk space check ──────────────────────────────────────────────────────────
# The compressed download is ~2.3 GB; allow 10 GB to be safe after extraction.
# DATA_DIR may not exist yet; use its nearest existing ancestor for df.
REQUIRED_KB=$((10 * 1024 * 1024))  # 10 GB in KB
_df_target="${DATA_DIR}"
while [[ ! -d "${_df_target}" ]]; do
    _df_target="$(dirname "${_df_target}")"
done
AVAILABLE_KB=$(df --output=avail -k "${_df_target}" 2>/dev/null | tail -1 || echo 0)
if [[ "${AVAILABLE_KB}" -lt "${REQUIRED_KB}" ]]; then
    echo "ERROR: Not enough disk space in ${DATA_DIR}." >&2
    echo "  Available : $(( AVAILABLE_KB / 1024 / 1024 )) GB" >&2
    echo "  Required  : $(( REQUIRED_KB  / 1024 / 1024 )) GB" >&2
    exit 1
fi

# ── Download ──────────────────────────────────────────────────────────────────
mkdir -p "${DATA_DIR}"
echo "Downloading '${COMPETITION}' into ${DATA_DIR} ..."
kaggle competitions download "${COMPETITION}" --path "${DATA_DIR}"

# ── Unzip ─────────────────────────────────────────────────────────────────────
ZIP="${DATA_DIR}/${COMPETITION}.zip"
if [[ -f "${ZIP}" ]]; then
    echo "Unzipping ${ZIP} ..."
    unzip -o "${ZIP}" -d "${DATA_DIR}"
    rm "${ZIP}"
    echo "Removed ${ZIP}"
else
    # Kaggle sometimes unpacks directly (--unzip flag behaviour varies by version).
    echo "No zip found -- files may have been unpacked automatically."
fi

echo ""
echo "Done. Files in ${DATA_DIR}:"
ls -lh "${DATA_DIR}"/
