"""Study Planner: maximize expected marks with a limited number of hours.
Each topic can be studied once, in full, or skipped.
"""

import argparse
from statistics import median
from timeit import repeat

# Topic name, required hours, expected marks
TOPICS = [
    ("Insertion Sort", 1, 5),
    ("Merge Sort", 2, 9),
    ("Heaps", 2, 8),
    ("Graph Traversal", 3, 16),
    ("Greedy Algorithms", 2, 12),
    ("Informed Search", 3, 14),
    ("Dynamic Programming", 4, 22),
    ("Recursion", 1, 4),
    ("Shortest Paths", 3, 15),
    ("Complexity Analysis", 2, 10),
]


# Naive Recursive Solution - O(2^n)
def naive_knapsack(topics, hours):

    def solve(i, remaining):
        if i == 0 or remaining == 0:
            return 0

        _, cost, marks = topics[i - 1]

        skip = solve(i - 1, remaining)

        if cost > remaining:
            return skip

        take = marks + solve(i - 1, remaining - cost)

        return max(skip, take)

    return solve(len(topics), hours)


# Dynamic Programming Solution - O(n * hours)
def build_table(topics, hours):
    dp = [[0] * (hours + 1) for _ in range(len(topics) + 1)]

    for i, (_, cost, marks) in enumerate(topics, start=1):
        for h in range(1, hours + 1):

            skip = dp[i - 1][h]
            dp[i][h] = skip

            if cost <= h:
                take = marks + dp[i - 1][h - cost]
                dp[i][h] = max(skip, take)

    return dp


# Backtracking to find the selected topics
def selected_topics(topics, hours, dp):
    chosen = []

    for i in range(len(topics), 0, -1):
        if dp[i][hours] > dp[i - 1][hours]:
            topic = topics[i - 1]
            chosen.append(topic)
            hours -= topic[1]

    return chosen[::-1]


# Measure execution time in milliseconds
def median_ms(function):
    return median(repeat(function, number=100, repeat=5)) * 1000 / 100


def run_planner(hours):

    dp = build_table(TOPICS, hours)
    best = dp[-1][hours]

    naive = naive_knapsack(TOPICS, hours)

    chosen = selected_topics(TOPICS, hours, dp)

    used = sum(topic[1] for topic in chosen)

    # Verify correctness
    assert naive == best == sum(topic[2] for topic in chosen)
    assert used <= hours

    print(f"Study plan for {hours} available hours")
    print("=" * 60)

    print(f"{'Topic':<24} {'Hours':>6} {'Marks':>6}  Selected")

    for topic in TOPICS:
        name, cost, marks = topic

        print(f"{name:<24} {cost:>6} {marks:>6}  "
              f"{'Yes' if topic in chosen else '-'}")

    print("=" * 60)

    print(f"Hours used: {used}/{hours}")
    print(f"Maximum expected marks: {best}")

    # Performance comparison
    print("\nPerformance Comparison")
    print("=" * 60)

    print("Method                  Marks    Median ms/run")

    for name, method in [
        ("Naive recursion", lambda: naive_knapsack(TOPICS, hours)),
        ("Dynamic programming", lambda: build_table(TOPICS, hours)[-1][hours]),
    ]:
        print(f"{name:<23} {method():>5} {median_ms(method):>16.5f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Choose topics using 0/1 knapsack."
    )

    parser.add_argument(
        "hours",
        type=int,
        nargs="?",
        default=8,
        help="Available study hours (default 8)"
    )

    args = parser.parse_args()

    if args.hours < 0:
        parser.error("Hours must be nonnegative.")

    run_planner(args.hours)
