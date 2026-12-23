#!/bin/bash
# Full eval pipeline: DeepEval (generate, test, HTML report), then Promptfoo eval and results viewer.
set -e
cd "$(dirname "$0")"
bash deepeval/run.sh
npx promptfoo@latest eval -c support-eval.yaml --no-cache || true
echo y | npx promptfoo@latest view
