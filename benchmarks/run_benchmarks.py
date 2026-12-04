import csv
import os
import sys

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from benchmarks.generate_traces import generate_all_traces
from src.evaluator import evaluate_policies

CAPACITY = 16
TRACE_SIZES = [1000, 5000, 10000, 25000, 50000]
REPETITIONS = 5
POLICIES = ["LRU", "FIFO", "No-Cache"]


def run_all_benchmarks():
    rows = []
    for size in TRACE_SIZES:
        traces = generate_all_traces(size, CAPACITY, seed=42)
        for workload, trace in traces.items():
            totals = {p: 0.0 for p in POLICIES}
            last_result = None
            for _ in range(REPETITIONS):
                result = evaluate_policies(trace, CAPACITY)
                last_result = result
                for p in POLICIES:
                    totals[p] += result[p]["execution_time"]

            for p in POLICIES:
                metrics = last_result[p]
                avg_time = totals[p] / REPETITIONS
                rows.append({
                    "workload": workload,
                    "trace_size": size,
                    "capacity": CAPACITY,
                    "policy": p,
                    "total_requests": metrics["total_requests"],
                    "hits": metrics["hits"],
                    "misses": metrics["misses"],
                    "hit_ratio": round(metrics["hit_ratio"], 6),
                    "miss_ratio": round(metrics["miss_ratio"], 6),
                    "avg_execution_time_sec": round(avg_time, 8),
                })
    return rows


def save_csv(rows, csv_path):
    fieldnames = [
        "workload",
        "trace_size",
        "capacity",
        "policy",
        "total_requests",
        "hits",
        "misses",
        "hit_ratio",
        "miss_ratio",
        "avg_execution_time_sec",
    ]
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def generate_graphs(rows, graphs_dir):
    max_size = max(TRACE_SIZES)
    workloads = list(dict.fromkeys(r["workload"] for r in rows))

    # 1. Hit Ratio by Workload at largest trace size
    fig, ax = plt.subplots(figsize=(10, 5.5))
    x = list(range(len(workloads)))
    width = 0.25
    for idx, policy in enumerate(POLICIES):
        values = [
            next(
                r["hit_ratio"] * 100
                for r in rows
                if r["workload"] == w and r["trace_size"] == max_size and r["policy"] == policy
            )
            for w in workloads
        ]
        positions = [pos + (idx - 1) * width for pos in x]
        ax.bar(positions, values, width=width, label=policy)

    ax.set_title(f"Cache Hit Ratio by Workload (Trace Size = {max_size}, Capacity = {CAPACITY})")
    ax.set_xlabel("Workload Pattern")
    ax.set_ylabel("Hit Ratio (%)")
    ax.set_xticks(x)
    ax.set_xticklabels(workloads, rotation=15, ha="right")
    ax.set_ylim(0, 105)
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(os.path.join(graphs_dir, "hit_ratio_by_workload.png"), dpi=150)
    plt.close(fig)

    # 2. Execution Time Scaling (Strong Locality workload)
    fig, ax = plt.subplots(figsize=(9, 5))
    for policy in POLICIES:
        times_ms = [
            next(
                r["avg_execution_time_sec"] * 1000
                for r in rows
                if r["workload"] == "Strong Locality"
                and r["trace_size"] == s
                and r["policy"] == policy
            )
            for s in TRACE_SIZES
        ]
        ax.plot(TRACE_SIZES, times_ms, marker="o", label=policy)

    ax.set_title(f"Average Execution Time vs Trace Size (Strong Locality, Capacity = {CAPACITY})")
    ax.set_xlabel("Trace Size (Number of Requests)")
    ax.set_ylabel("Average Execution Time (ms)")
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(os.path.join(graphs_dir, "runtime_scaling.png"), dpi=150)
    plt.close(fig)

    # 3. LRU vs FIFO Hit Ratio across Trace Sizes (Strong Locality & Shifting Working Set)
    fig, ax = plt.subplots(figsize=(9, 5))
    for workload in ["Strong Locality", "Shifting Working Set", "Cyclic"]:
        for policy in ["LRU", "FIFO"]:
            ratios = [
                next(
                    r["hit_ratio"] * 100
                    for r in rows
                    if r["workload"] == workload
                    and r["trace_size"] == s
                    and r["policy"] == policy
                )
                for s in TRACE_SIZES
            ]
            ax.plot(TRACE_SIZES, ratios, marker="o", label=f"{policy} ({workload})")

    ax.set_title(f"Hit Ratio vs Trace Size Across Workloads (Capacity = {CAPACITY})")
    ax.set_xlabel("Trace Size (Number of Requests)")
    ax.set_ylabel("Hit Ratio (%)")
    ax.set_ylim(-5, 105)
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(os.path.join(graphs_dir, "hit_ratio_vs_trace_size.png"), dpi=150)
    plt.close(fig)


def main():
    csv_path = os.path.join(PROJECT_ROOT, "reports", "results.csv")
    graphs_dir = os.path.join(PROJECT_ROOT, "reports", "graphs")
    rows = run_all_benchmarks()
    save_csv(rows, csv_path)
    generate_graphs(rows, graphs_dir)
    print(f"Saved {len(rows)} benchmark rows to {csv_path}")


if __name__ == "__main__":
    main()
