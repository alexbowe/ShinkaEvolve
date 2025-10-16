#!/usr/bin/env python3
"""Compare results from different circle packing runs"""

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

    # Get all timestamped subdirectories
    subdirs = [d for d in exp_path.iterdir() if d.is_dir()]
    if not subdirs:
        return None

    # Return the most recent (last alphabetically)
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
        SELECT combined_score, generation, metadata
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

    # Get total cost from metadata
    cursor.execute("""
        SELECT metadata
        FROM programs
        WHERE metadata IS NOT NULL
    """)
    cost_rows = cursor.fetchall()

    total_cost = 0
    total_input = 0
    total_output = 0
    for (metadata_json,) in cost_rows:
        try:
            metadata = json.loads(metadata_json) if metadata_json else {}
            total_cost += metadata.get("api_costs", 0)
            total_input += metadata.get("input_tokens", 0)
            total_output += metadata.get("output_tokens", 0)
        except:
            pass

    cost_info = (total_cost, total_input, total_output)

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

def main():
    experiments = [
        "circle_packing_default",
        "circle_packing_groq",
        "circle_packing_groq_ensemble",
    ]

    print("=" * 80)
    print("CIRCLE PACKING RESULTS COMPARISON")
    print("=" * 80)
    print()

    results = {}
    for exp in experiments:
        run_dir = get_latest_run(exp)
        if run_dir:
            print(f"📊 Analyzing: {exp}")
            print(f"   Run: {run_dir.name}")
            results[exp] = {
                "dir": run_dir,
                "data": analyze_run(run_dir)
            }
        else:
            print(f"❌ No results found for: {exp}")
            results[exp] = None

    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)

    # Compare best scores
    print("\n🏆 BEST SCORES:")
    print("-" * 80)
    print(f"{'Experiment':<35} {'Best Score':<15} {'Generation':<12} {'Cost'}")
    print("-" * 80)

    for exp, result in results.items():
        if result and result["data"]:
            data = result["data"]
            best_score = data["best"][0] if data["best"] else 0
            best_gen = data["best"][1] if data["best"] else 0
            total_cost = data["cost"][0] if data["cost"] and data["cost"][0] else 0
            print(f"{exp:<35} {best_score:<15.4f} {best_gen:<12} ${total_cost:.4f}")
        else:
            print(f"{exp:<35} {'N/A':<15} {'N/A':<12} {'N/A'}")

    # Compare progression
    print("\n📈 SCORE PROGRESSION BY GENERATION:")
    print("-" * 80)

    max_gens = max(
        len(r["data"]["gen_scores"]) if r and r["data"] else 0
        for r in results.values()
    )

    for gen in range(max_gens):
        line = f"Gen {gen}: "
        for exp, result in results.items():
            if result and result["data"] and gen < len(result["data"]["gen_scores"]):
                score = result["data"]["gen_scores"][gen][1]
                line += f"  {exp.split('_')[-1][:8]}: {score:.4f}"
        print(line)

    # Compare model usage
    print("\n🤖 MODEL STATISTICS:")
    print("-" * 80)

    for exp, result in results.items():
        if result and result["data"] and result["data"]["model_stats"]:
            print(f"\n{exp}:")
            data = result["data"]
            total = data["stats"][0]
            correct = data["stats"][1]
            success_rate = (correct / total * 100) if total > 0 else 0
            print(f"  Success Rate: {correct}/{total} ({success_rate:.1f}%)")
            print(f"  Model Usage (correct programs only):")
            for model, count, avg_score in data["model_stats"][:10]:
                model_short = model.split('/')[-1] if model else "unknown"
                print(f"    {model_short[:40]:<40} {count:>3} uses  avg: {avg_score:.4f}")

    # Cost comparison
    print("\n💰 COST COMPARISON:")
    print("-" * 80)
    print(f"{'Experiment':<35} {'Total Cost':<15} {'Input Tokens':<15} {'Output Tokens'}")
    print("-" * 80)

    for exp, result in results.items():
        if result and result["data"] and result["data"]["cost"]:
            cost_data = result["data"]["cost"]
            total_cost = cost_data[0] or 0
            input_tokens = cost_data[1] or 0
            output_tokens = cost_data[2] or 0
            print(f"{exp:<35} ${total_cost:<14.4f} {input_tokens:<15,} {output_tokens:,}")
        else:
            print(f"{exp:<35} {'N/A':<15} {'N/A':<15} {'N/A'}")

    print("\n" + "=" * 80)
    print("Results directories:")
    for exp, result in results.items():
        if result:
            print(f"  {exp}: {result['dir']}")
    print("=" * 80)

if __name__ == "__main__":
    main()
