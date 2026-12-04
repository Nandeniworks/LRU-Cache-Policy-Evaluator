from src.evaluator import evaluate_policies

trace = ["A", "B", "A", "C", "A", "B"]
capacity = 2

results = evaluate_policies(trace, capacity)

for policy, metrics in results.items():
    print(f"\n{policy}")
    print("Hits:", metrics["hits"])
    print("Misses:", metrics["misses"])
    print("Hit Ratio:", metrics["hit_ratio"])
    print("Miss Ratio:", metrics["miss_ratio"])
    print("Execution Time:", metrics["execution_time"])