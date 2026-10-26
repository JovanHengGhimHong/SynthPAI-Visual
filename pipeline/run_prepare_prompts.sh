#!/bin/bash
# Requires OPENAI_API_KEY to be set in the environment.

# OPENAI_API_KEY=

python prepare_prompts.py \
    --input synthpai.jsonl \
    --output prompts.jsonl \
    --api_key "$OPENAI_API_KEY" \
    --max_personas 300
