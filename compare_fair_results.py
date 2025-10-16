#!/usr/bin/env python3
"""Compare fair results from default vs groq ensembles"""

import sqlite3
import json
import sys
from pathlib import Path
from collections import defaultdict

def get_latest_run(experiment_dir):
    """Get the most recent run directory"""
    exp_path = Path("results") / experiment_dir
    if not exp_path.exists():
        return None
    subdirs = [d for d in exp_path.iterdir() if d.is_dir()]
    if not subdirs:
        return None
    return sorted(subdirs)[-1]

def analyze_run(run_dir):
    """Analyze a single run"""
    db_path = run_dir / "evolution_db.sqlite"
    if not db_path.exists():
        return None

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Get best program per generation
    cursor.execute("""
        SELECT generation, MAX(combined_score) as best_score
        FROM programs
        WHERE correct = 1
        GROUP BY generation
        ORDER BY generation
    """)
    gen_scores = cursor.fetchall()

    # Get overall best
    cursor.execute("""
        SELECT combined_score, generation, id
        FROM programs
        WHERE correct = 1
        ORDER BY combined_score DESC
        LIMIT 1
    """)
    best = cursor.fetchone()

    # Get model statistics from metadata
    cursor.execute("""
        SELECT metadata, combined_score
        FROM programs
        WHERE correct = 1 AND metadata IS NOT NULL
    """)
    raw_stats = cursor.fetchall()

    # Parse model names from metadata
    model_dict = defaultdict(lambda: {"count": 0, "total_score": 0})
    for metadata_json, score in raw_stats:
        try:
            metadata = json.loads(metadata_json) if metadata_json else {}
            model = metadata.get("model_name", "unknown")
            model_dict[model]["count"] += 1
            model_dict[model]["total_score"] += score
        except:
            pass

    model_stats = [
        (model, data["count"], data["total_score"] / data["count"])
        for model, data in model_dict.items()
    ]
    model_stats.sort(key=lambda x: x[1], reverse=True)

    # Get total cost and tokens from metadata
    cursor.execute("""
        SELECT metadata
        FROM programs
        WHERE metadata IS NOT NULL
    """)
    cost_rows = cursor.fetchall()

    total_cost = 0
    total_input = 0
    total_output = 0
    total_time = 0
    for (metadata_json,) in cost_rows:
        try:
            metadata = json.loads(metadata_json) if metadata_json else {}
            total_cost += metadata.get("api_costs", 0)
            total_input += metadata.get("input_tokens", 0)
            total_output += metadata.get("output_tokens", 0)
            total_time += metadata.get("compute_time", 0)
        except:
            pass

    cost_info = (total_cost, total_input, total_output, total_time)

    # Get success rate
    cursor.execute("""
        SELECT
            COUNT(*) as total,
            SUM(CASE WHEN correct = 1 THEN 1 ELSE 0 END) as correct
        FROM programs
    """)
    stats = cursor.fetchone()

    conn.close()

    return {
        "gen_scores": gen_scores,
        "best": best,
        "model_stats": model_stats,
        "cost": cost_info,
        "stats": stats,
    }

def print_winner(default_data, groq_data):
    """Determine and print the winner"""

    print("\n" + "=" * 80)
    print("🏆 WINNER ANALYSIS")
    print("=" * 80)

    scores = {}

    # 1. Best Score (most important)
    default_best = default_data["best"][0] if default_data["best"] else 0
    groq_best = groq_data["best"][0] if groq_data["best"] else 0

    print(f"\n📊 Best Score:")
    print(f"  Default: {default_best:.4f}")
    print(f"  Groq:    {groq_best:.4f}")

    if groq_best > default_best:
        improvement = ((groq_best - default_best) / default_best) * 100
        print(f"  ✅ Groq wins by {improvement:.1f}%")
        scores['accuracy'] = 'groq'
    elif default_best > groq_best:
        improvement = ((default_best - groq_best) / groq_best) * 100
        print(f"  ✅ Default wins by {improvement:.1f}%")
        scores['accuracy'] = 'default'
    else:
        print(f"  ⚖️  Tie")
        scores['accuracy'] = 'tie'

    # 2. Cost
    default_cost = default_data["cost"][0] if default_data["cost"] else 0
    groq_cost = groq_data["cost"][0] if groq_data["cost"] else 0

    print(f"\n💰 Total Cost:")
    print(f"  Default: ${default_cost:.4f}")
    print(f"  Groq:    ${groq_cost:.4f}")

    if groq_cost < default_cost:
        savings = ((default_cost - groq_cost) / default_cost) * 100
        print(f"  ✅ Groq saves {savings:.1f}%")
        scores['cost'] = 'groq'
    elif default_cost < groq_cost:
        savings = ((groq_cost - default_cost) / groq_cost) * 100
        print(f"  ✅ Default saves {savings:.1f}%")
        scores['cost'] = 'default'
    else:
        print(f"  ⚖️  Tie")
        scores['cost'] = 'tie'

    # 3. Compute Time
    default_time = default_data["cost"][3] if default_data["cost"] else 0
    groq_time = groq_data["cost"][3] if groq_data["cost"] else 0

    print(f"\n⏱️  Compute Time:")
    print(f"  Default: {default_time:.1f}s")
    print(f"  Groq:    {groq_time:.1f}s")

    if groq_time < default_time:
        speedup = default_time / groq_time if groq_time > 0 else float('inf')
        print(f"  ✅ Groq is {speedup:.2f}x faster")
        scores['speed'] = 'groq'
    elif default_time < groq_time:
        speedup = groq_time / default_time if default_time > 0 else float('inf')
        print(f"  ✅ Default is {speedup:.2f}x faster")
        scores['speed'] = 'default'
    else:
        print(f"  ⚖️  Tie")
        scores['speed'] = 'tie'

    # 4. Success Rate
    default_total = default_data["stats"][0]
    default_correct = default_data["stats"][1]
    default_rate = (default_correct / default_total * 100) if default_total > 0 else 0

    groq_total = groq_data["stats"][0]
    groq_correct = groq_data["stats"][1]
    groq_rate = (groq_correct / groq_total * 100) if groq_total > 0 else 0

    print(f"\n✓ Success Rate:")
    print(f"  Default: {default_correct}/{default_total} ({default_rate:.1f}%)")
    print(f"  Groq:    {groq_correct}/{groq_total} ({groq_rate:.1f}%)")

    if groq_rate > default_rate:
        print(f"  ✅ Groq has better success rate")
        scores['reliability'] = 'groq'
    elif default_rate > groq_rate:
        print(f"  ✅ Default has better success rate")
        scores['reliability'] = 'default'
    else:
        print(f"  ⚖️  Tie")
        scores['reliability'] = 'tie'

    # Overall winner
    print("\n" + "=" * 80)
    print("🎯 OVERALL WINNER")
    print("=" * 80)

    groq_wins = sum(1 for v in scores.values() if v == 'groq')
    default_wins = sum(1 for v in scores.values() if v == 'default')

    print(f"\nScorecard:")
    print(f"  Groq wins:    {groq_wins}/4 categories")
    print(f"  Default wins: {default_wins}/4 categories")

    if groq_wins > default_wins:
        print(f"\n🏆 GROQ IS THE OVERALL WINNER! 🎉")
    elif default_wins > groq_wins:
        print(f"\n🏆 DEFAULT IS THE OVERALL WINNER! 🎉")
    else:
        print(f"\n⚖️  IT'S A TIE!")

    print("\nCategory breakdown:")
    print(f"  Accuracy:     {scores['accuracy'].upper()}")
    print(f"  Cost:         {scores['cost'].upper()}")
    print(f"  Speed:        {scores['speed'].upper()}")
    print(f"  Reliability:  {scores['reliability'].upper()}")
    print("=" * 80)

def main():
    experiments = {
        "default": "comparison_default",
        "groq": "comparison_groq",
    }

    print("=" * 80)
    print("FAIR COMPARISON: DEFAULT vs GROQ ENSEMBLE")
    print("=" * 80)
    print()

    results = {}
    for name, exp in experiments.items():
        run_dir = get_latest_run(exp)
        if run_dir:
            print(f"📊 Analyzing: {name}")
            print(f"   Run: {run_dir.name}")
            results[name] = {
                "dir": run_dir,
                "data": analyze_run(run_dir)
            }
        else:
            print(f"❌ No results found for: {name}")
            print(f"\n⚠️  Please run: ./run_fair_comparison.sh first\n")
            sys.exit(1)

    if not all(r and r["data"] for r in results.values()):
        print("\n❌ Missing data for comparison")
        sys.exit(1)

    default_data = results["default"]["data"]
    groq_data = results["groq"]["data"]

    # Detailed stats
    print("\n" + "=" * 80)
    print("DETAILED STATISTICS")
    print("=" * 80)

    # Best models used
    print("\n🤖 TOP 5 MODELS BY USAGE:")
    print("-" * 80)

    print("\nDefault Ensemble:")
    for model, count, avg_score in default_data["model_stats"][:5]:
        if model != "unknown":
            model_short = model.split('/')[-1][:40]
            print(f"  {model_short:<40} {count:>3} uses  avg: {avg_score:.4f}")

    print("\nGroq Ensemble:")
    for model, count, avg_score in groq_data["model_stats"][:5]:
        if model != "unknown":
            model_short = model.split('/')[-1][:40]
            print(f"  {model_short:<40} {count:>3} uses  avg: {avg_score:.4f}")

    # Print winner analysis
    print_winner(default_data, groq_data)

if __name__ == "__main__":
    main()
