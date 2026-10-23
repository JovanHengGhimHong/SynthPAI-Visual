#!/bin/bash
# Requires OPENAI_API_KEY to be set in the environment.

python prepare_prompts_flux.py \
    --input synthpai.jsonl \
    --output data/creative_prompts.jsonl \
    --api_key "$OPENAI_API_KEY" \
    --max_personas 300
