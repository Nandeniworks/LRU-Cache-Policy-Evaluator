# LRU Cache Policy Evaluator

**Case Study No. 68** — *Hash Maps & Doubly Linked Lists*  
**Course:** Data Structures and Algorithm II (Semester III: Sprint II)  
**Program:** B.Tech CSE (2025–29), ITM Skills University  
**Author:** Nandeni Tiwari ([@Nandeniworks](https://github.com/Nandeniworks))
**Cohort:** Jeff Bezos  

---

## Overview

An algorithmic investigation comparing **LRU (Least Recently Used)**, **FIFO (First In, First Out)**, and a **No-Cache** baseline on identical request traces.

- **LRU (`LRUCache`)**: Combines a Python dictionary (`dict`) with a custom `DoublyLinkedList` for $O(1)$ average lookup, recency updates, and eviction.
- **FIFO (`FIFOCache`)**: Combines a Python dictionary (`dict`) with `collections.deque` for $O(1)$ average lookup and insertion-order eviction.
- **No-Cache (`NoCache`)**: Baseline that processes every request without storing items, counting every access as a miss.

## Project Structure

```text
LRU-Cache-Policy-Evaluator/
├── src/
│   ├── doubly_linked_list.py   # Node and DoublyLinkedList for O(1) recency tracking
│   ├── lru_cache.py            # LRUCache (hash map + doubly linked list)
│   ├── fifo_cache.py           # FIFOCache (hash map + deque)
│   ├── no_cache.py             # NoCache baseline
│   └── evaluator.py            # Runs identical traces across all three policies
├── tests/
│   ├── test_lru.py             # Unit tests for LRUCache
│   ├── test_fifo.py            # Unit tests for FIFOCache
│   ├── test_baseline.py        # Unit tests for NoCache
│   └── test_edge_cases.py      # Linked-list, evaluator, and workload tests
├── benchmarks/
│   ├── generate_traces.py      # Deterministic workload trace generators
│   ├── run_benchmarks.py       # Benchmark runner, CSV export, and graph plotting
│   └── results/
├── reports/
│   ├── graphs/                 # Generated comparison charts (.png)
│   └── results.csv             # Measured benchmark results
├── main.py                     # Quick sample run of evaluate_policies
└── README.md
```

## Complexity Summary

| Policy   | `get(key)` | `put(key, value)` | Eviction | Auxiliary Space      |
| -------- | ---------- | ----------------- | -------- | -------------------- |
| LRU      | $O(1)$ avg | $O(1)$ avg        | $O(1)$   | $O(\text{capacity})$ |
| FIFO     | $O(1)$ avg | $O(1)$ avg        | $O(1)$   | $O(\text{capacity})$ |
| No-Cache | $O(1)$     | $O(1)$            | N/A      | $O(1)$               |

## Usage

Run the sample evaluation in `main.py`:

```bash
python3 main.py
```

Sample output (`trace = ["A", "B", "A", "C", "A", "B"]`, `capacity = 2`):

```text
LRU
Hits: 2
Misses: 4
Hit Ratio: 0.3333333333333333
Miss Ratio: 0.6666666666666666
Execution Time: 1.2208e-05

FIFO
Hits: 1
Misses: 5
Hit Ratio: 0.16666666666666666
Miss Ratio: 0.8333333333333334
Execution Time: 5.583e-06

No-Cache
Hits: 0
Misses: 6
Hit Ratio: 0.0
Miss Ratio: 1.0
Execution Time: 2.125e-06
```

Run the full unit test suite (28 tests):

```bash
python3 -m unittest discover -s tests -v
```

Run the benchmarks and regenerate `reports/results.csv` and `reports/graphs/`:

```bash
python3 -m benchmarks.run_benchmarks
```

> **Note:** `benchmarks/run_benchmarks.py` requires `matplotlib` to generate the PNG charts.

## Workload Patterns

- **Strong Locality**: 85% of requests hit a small hot working set (`capacity // 2` keys); 15% access cold keys.
- **Shifting Working Set**: 4 phases where 90% of requests target a phase-specific hot working set that shifts over time.
- **Repeated Requests**: Cycles through a tiny set of `min(3, capacity)` keys.
- **Mostly Unique**: 90% distinct keys with minimal reuse.
- **Cyclic**: Cycles sequentially through more unique keys (`capacity + max(2, capacity // 2)`) than the cache can hold.

## Benchmark Results

Benchmarks were executed with `capacity = 16` across trace sizes `1,000` to `50,000` (averaged over `5` repetitions per configuration; full data in [`reports/results.csv`](reports/results.csv)):

| Workload (50,000 requests, cap = 16) | LRU Hit Ratio | FIFO Hit Ratio | No-Cache Hit Ratio |
| ------------------------------------ | ------------- | -------------- | ------------------ |
| Strong Locality                      | 86.73%        | 78.17%         | 0.00%              |
| Shifting Working Set                 | 91.82%        | 85.67%         | 0.00%              |
| Repeated Requests                    | 99.99%        | 99.99%         | 0.00%              |
| Mostly Unique                        | 1.72%         | 1.63%          | 0.00%              |
| Cyclic (cycle length 24 > cap 16)    | 0.00%         | 0.00%          | 0.00%              |

### Key Takeaways

- **LRU excels on locality and shifting working sets:** Moving accessed items to the most-recently-used position retains hot keys longer than FIFO.
- **Cyclic workloads larger than capacity cause thrashing:** When the cyclic working set exceeds `capacity`, both LRU and FIFO drop to a `0%` hit ratio.
- **Constant-time scaling with pointer overhead:** Execution time scales linearly with trace size for all policies, with LRU carrying higher per-operation constant overhead than FIFO due to doubly-linked-list pointer updates on every hit.

### Graphs

![Hit Ratio by Workload](reports/graphs/hit_ratio_by_workload.png)

![Hit Ratio vs Trace Size](reports/graphs/hit_ratio_vs_trace_size.png)

![Runtime Scaling](reports/graphs/runtime_scaling.png)

## Assumptions & Limitations

- **Hashable keys:** Keys must be hashable to be stored in Python dictionaries.
- **`None` sentinel for misses:** `get(key)` returns `None` on a cache miss, so storing `None` as a cached value is indistinguishable from a miss.
- **In-memory timing:** `execution_time` measures pure cache policy overhead (dictionary and list operations) without simulated backend retrieval latency, so `No-Cache` has the lowest raw CPU time despite a `100%` miss ratio.
