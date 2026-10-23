#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
API_KEY="${GEMINI_API_KEY:-${1:-}}"

if [[ -z "$API_KEY" ]]; then
    echo "Set GEMINI_API_KEY or pass the API key as the first argument."
    exit 1
fi

python "$SCRIPT_DIR/generate_images_gemini_nano_banana_pro.py" \
    --input "$SCRIPT_DIR/data/creative_prompts.jsonl" \
    --output_dir "$SCRIPT_DIR/nano_banana_pro_images" \
    --api_key "$API_KEY" \
    --resume
