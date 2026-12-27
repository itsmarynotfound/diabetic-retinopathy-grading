#!/bin/sh
set -u

PROJECT_ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$PROJECT_ROOT"

# One representative seed per architecture/objective condition. Runs are
# sequential so CPU/GPU contention does not distort the latency measurements.
RUN_DIRS="experiments/aptos_baseline_runs/efficientnet_b0_seed42_20261223T131146Z
experiments/aptos_baseline_runs/deit_small_seed42_20261224T235604Z
experiments/aptos_baseline_runs/coatnet_0_seed42_20261225T194545Z
experiments/aptos_baseline_runs/hybrid_coral_seed42_20261225T014255Z
experiments/aptos_baseline_runs/hybrid_late_coral_seed42_20261225T103800Z
experiments/aptos_baseline_runs/hybrid_cross_attention_ce_seed42_20261226T065530Z
experiments/aptos_baseline_runs/dinov2_linear_probe_seed42_20261226T174336Z"

failures=0
for run_dir in $RUN_DIRS; do
    echo "Benchmarking $run_dir"
    if python3 scripts/benchmark_model_cost.py --run-dir "$run_dir" --warmup 50 --blocks 5 --repeats-per-block 100; then
        echo "BENCHMARK_OK $run_dir"
    else
        echo "BENCHMARK_FAILED $run_dir"
        failures=$((failures + 1))
    fi
done

echo "Benchmark matrix finished; failures=$failures"
test "$failures" -eq 0
