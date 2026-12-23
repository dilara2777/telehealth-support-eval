#!/bin/bash
# Full DeepEval pipeline: regenerate answers, run tests, open HTML report.
set -e
cd "$(dirname "$0")"
source .venv/bin/activate
python generate_answers.py
deepeval test run test_support_eval.py || true
python report.py
