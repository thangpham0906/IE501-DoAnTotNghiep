#!/bin/sh
set -eu

cd "$(dirname "$0")/.."

if [ -z "${VIRTUAL_ENV:-}" ]; then
    for venv in .venv-asr .venv; do
        if [ -x "$venv/bin/python3" ]; then
            export PATH="$PWD/$venv/bin:$PATH"
            break
        fi
    done
fi

export TRANSLATION_ENGINE_TYPE="${TRANSLATION_ENGINE_TYPE:-pipeline}"
export MODEL_BUNDLE_PATH="${MODEL_BUNDLE_PATH:-models/vitay-e0}"
export OMP_NUM_THREADS="${OMP_NUM_THREADS:-2}"
export MKL_NUM_THREADS="${MKL_NUM_THREADS:-2}"

exec python3 -m uvicorn src.web_app.main:app "$@"
