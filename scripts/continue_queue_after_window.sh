#!/bin/sh
set -eu

PROJECT_ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$PROJECT_ROOT"

FIRST_QUEUE_LOCK="results/overnight_20261225/queue.lock"
FINAL_DIR="results/final_matrix_20261225"
CONTINUATION_DIR="results/continue_until_matrix_complete_20261225"

echo "Waiting for the current queue window to finish: $FIRST_QUEUE_LOCK"
while [ -e "$FIRST_QUEUE_LOCK" ]; do
    sleep 60
done

while ! python3 scripts/aggregate_experiment_results.py --output-dir "$FINAL_DIR"; do
    echo "The frozen experiment matrix is still incomplete; starting another queue window."
    python3 scripts/run_experiment_queue.py \
        --max-hours 10 \
        --log-dir "$CONTINUATION_DIR"
    echo "Queue window ended; checking completion again in five minutes."
    sleep 300
done

echo "All configured model/seed evaluations are complete. Final aggregate: $FINAL_DIR"
