"""Run the frozen experiment matrix sequentially, resuming interrupted runs.

This queue is intended for a long, unattended local run. It never changes the
frozen config and never evaluates an external set during training. A time limit
is checked between model/seed pairs, so a run is not deliberately cut mid-epoch.
Failures are logged and the queue proceeds to the next pair.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "configs/aptos_baselines.json"
RUN_ROOT = ROOT / "experiments/aptos_baseline_runs"


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_config() -> dict:
    return json.loads(CONFIG_PATH.read_text())


def write_progress(path: Path, state: dict) -> None:
    state["updated_at_utc"] = now()
    path.write_text(json.dumps(state, indent=2) + "\n")


def matching_runs(model_key: str, seed: int) -> list[Path]:
    matches = []
    if not RUN_ROOT.exists():
        return matches
    for run_dir in RUN_ROOT.iterdir():
        config_path = run_dir / "config.json"
        if not run_dir.is_dir() or not config_path.is_file():
            continue
        try:
            frozen = json.loads(config_path.read_text())
        except (OSError, json.JSONDecodeError):
            continue
        if frozen.get("selected_model") == model_key and int(frozen.get("seed", -1)) == seed:
            matches.append(run_dir)
    return sorted(matches, key=lambda path: path.stat().st_mtime, reverse=True)


def command(command_args: list[str], log, label: str) -> int:
    print(f"[{now()}] START {label}: {' '.join(command_args)}", flush=True)
    log.write(f"\n[{now()}] START {label}: {' '.join(command_args)}\n")
    log.flush()
    process = subprocess.Popen(
        command_args,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    assert process.stdout is not None
    for line in process.stdout:
        print(line, end="", flush=True)
        log.write(line)
        log.flush()
    code = process.wait()
    print(f"[{now()}] END {label}: exit={code}", flush=True)
    log.write(f"[{now()}] END {label}: exit={code}\n")
    log.flush()
    return code


def evaluate_run(run_dir: Path, log) -> tuple[bool, str]:
    result_path = run_dir / "evaluation/evaluation_results.json"
    if result_path.is_file():
        return True, "evaluation already complete"
    if not (run_dir / "run_metadata.json").is_file():
        return False, "training metadata is missing after training command"
    evaluation_dir = run_dir / "evaluation"
    if evaluation_dir.exists():
        return False, "partial evaluation directory exists; refusing overwrite"
    code = command(
        [sys.executable, "scripts/evaluate_aptos_run.py", "--run-dir", str(run_dir.relative_to(ROOT))],
        log,
        f"evaluation {run_dir.name}",
    )
    return code == 0 and result_path.is_file(), "evaluation complete" if code == 0 else f"evaluation exit={code}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-hours", type=float, default=10.0)
    parser.add_argument("--log-dir", type=Path, default=ROOT / "results/experiment_queue_logs")
    args = parser.parse_args()
    if args.max_hours <= 0:
        parser.error("--max-hours must be positive")

    log_dir = args.log_dir if args.log_dir.is_absolute() else ROOT / args.log_dir
    log_dir.mkdir(parents=True, exist_ok=True)
    progress_path = log_dir / "queue_progress.json"
    log_path = log_dir / "queue.log"
    lock_path = log_dir / "queue.lock"
    try:
        lock_fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        print(f"Queue lock exists: {lock_path}. Another queue may already be running.", file=sys.stderr)
        return 2
    os.write(lock_fd, f"pid={os.getpid()} started={now()}\n".encode())
    os.close(lock_fd)

    started = time.monotonic()
    config = load_config()
    queue = [
        (model_key, seed)
        for model_key, model_config in config["models"].items()
        for seed in model_config.get("seeds", config["training"]["seeds"])
    ]
    state = {
        "started_at_utc": now(),
        "max_hours": args.max_hours,
        "queue_total": len(queue),
        "items": [],
        "log_path": str(log_path.relative_to(ROOT)) if log_path.is_relative_to(ROOT) else str(log_path),
    }

    try:
        with log_path.open("a", buffering=1) as log:
            print(f"Queue started: {len(queue)} model/seed pairs; time limit={args.max_hours:g} h", flush=True)
            for index, (model_key, seed) in enumerate(queue, start=1):
                elapsed = time.monotonic() - started
                if elapsed >= args.max_hours * 3600:
                    state["stop_reason"] = "time limit reached between runs"
                    break

                dirs = matching_runs(model_key, seed)
                completed = [
                    d for d in dirs
                    if (d / "run_metadata.json").is_file()
                    and (d / "evaluation/evaluation_results.json").is_file()
                ]
                if len(completed) > 1:
                    item = {"model": model_key, "seed": seed, "status": "failed", "detail": "multiple completed runs for pair"}
                    state["items"].append(item)
                    write_progress(progress_path, state)
                    continue
                if completed:
                    item = {"model": model_key, "seed": seed, "status": "skipped", "detail": "already trained and evaluated"}
                    state["items"].append(item)
                    write_progress(progress_path, state)
                    continue

                # Prefer a completed training run that only needs frozen evaluation.
                metadata_runs = [d for d in dirs if (d / "run_metadata.json").is_file()]
                run_dir = metadata_runs[0] if metadata_runs else (dirs[0] if dirs else None)
                if metadata_runs:
                    ok, detail = evaluate_run(run_dir, log)
                    status = "evaluated" if ok else "failed"
                    state["items"].append({"model": model_key, "seed": seed, "run_dir": str(run_dir.relative_to(ROOT)), "status": status, "detail": detail})
                    write_progress(progress_path, state)
                    continue

                if run_dir is not None and (run_dir / "evaluation").exists():
                    item = {"model": model_key, "seed": seed, "run_dir": str(run_dir.relative_to(ROOT)), "status": "failed", "detail": "partial evaluation exists before final training metadata"}
                    state["items"].append(item)
                    write_progress(progress_path, state)
                    continue

                if run_dir is not None and (run_dir / "latest_checkpoint.pth").is_file():
                    train_cmd = [
                        sys.executable, "scripts/train_aptos_baseline.py",
                        "--model", model_key, "--seed", str(seed),
                        "--resume-run-dir", str(run_dir.relative_to(ROOT)),
                    ]
                elif run_dir is not None and (run_dir / "best_checkpoint.pth").is_file():
                    train_cmd = [
                        sys.executable, "scripts/train_aptos_baseline.py",
                        "--model", model_key, "--seed", str(seed),
                        "--resume-run-dir", str(run_dir.relative_to(ROOT)),
                    ]
                else:
                    train_cmd = [sys.executable, "scripts/train_aptos_baseline.py", "--model", model_key, "--seed", str(seed)]

                code = command(train_cmd, log, f"training {model_key} seed {seed}")
                if code != 0:
                    state["items"].append({"model": model_key, "seed": seed, "run_dir": str(run_dir.relative_to(ROOT)) if run_dir else None, "status": "failed", "detail": f"training exit={code}"})
                    write_progress(progress_path, state)
                    continue
                refreshed = matching_runs(model_key, seed)
                run_dir = next((d for d in refreshed if (d / "run_metadata.json").is_file()), None)
                if run_dir is None:
                    state["items"].append({"model": model_key, "seed": seed, "status": "failed", "detail": "training exited successfully but final run metadata was not found"})
                    write_progress(progress_path, state)
                    continue
                ok, detail = evaluate_run(run_dir, log)
                state["items"].append({"model": model_key, "seed": seed, "run_dir": str(run_dir.relative_to(ROOT)), "status": "complete" if ok else "failed", "detail": detail})
                state["last_queue_index"] = index
                write_progress(progress_path, state)

            # Always write a clearly interim aggregate if at least one completed evaluation exists.
            completed_any = any(
                (run_dir / "run_metadata.json").is_file()
                and (run_dir / "evaluation/evaluation_results.json").is_file()
                for run_dir in RUN_ROOT.iterdir() if run_dir.is_dir()
            ) if RUN_ROOT.exists() else False
            if completed_any:
                command(
                    [sys.executable, "scripts/aggregate_experiment_results.py", "--allow-incomplete", "--output-dir", str(log_dir.relative_to(ROOT)) if log_dir.is_relative_to(ROOT) else str(log_dir)],
                    log,
                    "interim aggregate",
                )
            state.setdefault("stop_reason", "queue exhausted")
            state["finished_at_utc"] = now()
            write_progress(progress_path, state)
            print(f"Queue stopped: {state['stop_reason']}; progress={progress_path}", flush=True)
    finally:
        try:
            lock_path.unlink()
        except FileNotFoundError:
            pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
