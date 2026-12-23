"""Measure frozen-run parameters, supported-op FLOPs, and synchronized latency."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path

import torch

from evaluate_aptos_run import build_model, choose_device


ROOT = Path(__file__).resolve().parents[1]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def synchronize(device: torch.device) -> None:
    if device.type == "cuda":
        torch.cuda.synchronize(device)
    elif device.type == "mps":
        torch.mps.synchronize()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", required=True, type=Path)
    parser.add_argument("--warmup", type=int, default=50)
    parser.add_argument("--blocks", type=int, default=5)
    parser.add_argument("--repeats-per-block", type=int, default=100)
    args = parser.parse_args()
    if min(args.warmup, args.blocks, args.repeats_per_block) < 1:
        raise ValueError("warmup, blocks, and repeats-per-block must all be positive")

    run_dir = args.run_dir if args.run_dir.is_absolute() else ROOT / args.run_dir
    run_dir = run_dir.resolve()
    benchmark_dir = run_dir / "benchmark"
    output_path = benchmark_dir / "model_cost.json"
    if output_path.exists():
        raise FileExistsError(f"Benchmark artifact already exists: {output_path}")
    metadata_path = run_dir / "run_metadata.json"
    config_path = run_dir / "config.json"
    if not metadata_path.is_file() or not config_path.is_file():
        raise FileNotFoundError("Run directory must contain run_metadata.json and config.json")
    metadata = json.loads(metadata_path.read_text())
    snapshot = json.loads(config_path.read_text())
    checkpoint_path = ROOT / metadata["checkpoint_path"]
    checkpoint_hash = sha256_file(checkpoint_path)
    if checkpoint_hash != metadata["checkpoint_sha256"]:
        raise ValueError("Checkpoint fingerprint mismatch")

    model_key = metadata["model_key"]
    model_config = snapshot["config"]["models"][model_key]
    model = build_model(model_config)
    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=True)
    model.load_state_dict(checkpoint["model_state_dict"], strict=True)
    device = choose_device()
    model.to(device).eval()
    side = model_config.get("input_size", snapshot["config"]["training"]["image_size"])
    inputs = torch.zeros((1, 3, side, side), dtype=torch.float32, device=device)

    with torch.inference_mode():
        for _ in range(args.warmup):
            model(inputs)
        synchronize(device)

        activities = [torch.profiler.ProfilerActivity.CPU]
        with torch.profiler.profile(activities=activities, with_flops=True) as profiler:
            model(inputs)
        profiler_flops = sum(int(event.flops or 0) for event in profiler.key_averages())

        latencies_ms = []
        for _ in range(args.blocks):
            synchronize(device)
            block_values = []
            for _ in range(args.repeats_per_block):
                start = time.perf_counter()
                model(inputs)
                synchronize(device)
                block_values.append((time.perf_counter() - start) * 1000.0)
            latencies_ms.extend(block_values)

    benchmark_dir.mkdir(exist_ok=True)
    result = {
        "run_id": metadata["run_id"],
        "model_key": model_key,
        "checkpoint_sha256": checkpoint_hash,
        "device": str(device),
        "device_name": torch.cuda.get_device_name(device) if device.type == "cuda" else (platform.processor() or device.type),
        "platform": {"system": platform.platform(), "machine": platform.machine()},
        "input_shape": list(inputs.shape),
        "parameter_count": sum(parameter.numel() for parameter in model.parameters()),
        "trainable_parameter_count": sum(parameter.numel() for parameter in model.parameters() if parameter.requires_grad),
        "torch_profiler_supported_operator_flops_per_image": profiler_flops,
        "flops_scope_note": "PyTorch profiler estimates FLOPs for 2D convolution and matrix multiplication operators only; unsupported operators are omitted, so this value is not a complete model FLOP count.",
        "latency": {
            "batch_size": 1,
            "warmup_iterations": args.warmup,
            "measured_blocks": args.blocks,
            "repeats_per_block": args.repeats_per_block,
            "synchronization": "synchronize CUDA/MPS after every timed forward; CPU uses perf_counter wall time",
            "p50_ms": statistics.median(latencies_ms),
            "p95_ms": float(torch.quantile(torch.tensor(latencies_ms, dtype=torch.float64), 0.95)),
            "mean_ms": statistics.fmean(latencies_ms),
            "standard_deviation_ms": statistics.stdev(latencies_ms) if len(latencies_ms) > 1 else 0.0,
        },
        "software": {"torch": str(torch.__version__)},
        "measured_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    output_path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
    print(f"Saved benchmark record to {output_path}")


if __name__ == "__main__":
    main()
