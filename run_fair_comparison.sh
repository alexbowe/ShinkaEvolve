#!/bin/bash
# Fair comparison: Both ensembles with 11 models, same generations, with timing

# Parse arguments
GENERATIONS=${1:-5}
PARALLEL_JOBS=10

# Show usage if --help or -h
if [[ "$1" == "--help" ]] || [[ "$1" == "-h" ]]; then
    echo "Usage: $0 [NUM_GENERATIONS]"
    echo ""
    echo "Run a fair comparison between Default and Groq ensembles."
    echo ""
    echo "Arguments:"
    echo "  NUM_GENERATIONS    Number of generations to run (default: 5)"
    echo ""
    echo "Examples:"
    echo "  $0           # Quick test with 5 generations"
    echo "  $0 100       # Medium-budget run with 100 generations"
    echo "  $0 400       # Full benchmark (as used in circle_packing example)"
    echo ""
    echo "Recommended generations based on budget:"
    echo "  - Quick test: 5-10 generations"
    echo "  - Medium budget: 100 generations (configs/evolution/medium_budget.yaml)"
    echo "  - Full benchmark: 400 generations (examples/circle_packing/run_evo.py)"
    echo ""
    echo "Configuration:"
    echo "  - Parallel Jobs: 10"
    echo "  - Ensemble Size: 11 models each"
    echo "  - Dynamic Selection: UCB (Upper Confidence Bound)"
    exit 0
fi

echo "=============================================================================="
echo "FAIR COMPARISON: Default vs Groq Ensemble"
echo "=============================================================================="
echo ""
echo "Configuration:"
echo "  - Generations: $GENERATIONS"
echo "  - Parallel Jobs: $PARALLEL_JOBS"
echo "  - Ensemble Size: 11 models each"
echo ""
echo "=============================================================================="

# Run Default Ensemble
echo ""
echo "🏃 Running DEFAULT ensemble..."
echo "Models: gpt-5, gpt-5-mini, gpt-5-nano, gpt-4.1, gpt-4.1-mini,"
echo "        gpt-4.1-nano, claude-4-sonnet, o4-mini, o3, gpt-4.5, gpt-4o"
echo ""

START_DEFAULT=$(date +%s)

shinka_launch variant=circle_packing_example \
    exp_name="comparison_default" \
    evo_config.num_generations=$GENERATIONS \
    evo_config.max_parallel_jobs=$PARALLEL_JOBS \
    evo_config.llm_models='["gpt-5","gpt-5-mini","gpt-5-nano","gpt-4.1","gpt-4.1-mini","gpt-4.1-nano","claude-4-sonnet-20250514","o4-mini","o3-2025-04-16","gpt-4.5-preview-2025-02-27","gpt-4o-2024-08-06"]'

END_DEFAULT=$(date +%s)
DURATION_DEFAULT=$((END_DEFAULT - START_DEFAULT))

echo ""
echo "✅ Default ensemble complete in ${DURATION_DEFAULT}s"
echo ""

# Run Groq Ensemble
echo "=============================================================================="
echo ""
echo "🏃 Running GROQ ensemble..."
echo "Models: 11 Groq models (reasoning + standard)"
echo ""

START_GROQ=$(date +%s)

shinka_launch variant=circle_packing_example \
    exp_name="comparison_groq" \
    evo_config.num_generations=$GENERATIONS \
    evo_config.max_parallel_jobs=$PARALLEL_JOBS \
    evo_config.llm_models='["groq/openai/gpt-oss-120b","groq/openai/gpt-oss-20b","groq/groq/compound","groq/groq/compound-mini","groq/moonshotai/kimi-k2-instruct-0905","groq/llama-3.3-70b-versatile","groq/qwen/qwen3-32b","groq/llama-3.1-8b-instant","groq/deepseek-r1-distill-llama-70b","groq/meta-llama/llama-4-scout-17b-16e-instruct","groq/meta-llama/llama-4-maverick-17b-128e-instruct"]'

END_GROQ=$(date +%s)
DURATION_GROQ=$((END_GROQ - START_GROQ))

echo ""
echo "✅ Groq ensemble complete in ${DURATION_GROQ}s"
echo ""

# Summary
echo "=============================================================================="
echo "TIMING SUMMARY"
echo "=============================================================================="
echo ""
printf "%-25s %10s\n" "Ensemble" "Time (s)"
echo "------------------------------------------------------------------------------"
printf "%-25s %10d\n" "Default (OpenAI/Claude)" "$DURATION_DEFAULT"
printf "%-25s %10d\n" "Groq" "$DURATION_GROQ"
echo "------------------------------------------------------------------------------"

if [ $DURATION_GROQ -lt $DURATION_DEFAULT ]; then
    SPEEDUP=$(awk "BEGIN {printf \"%.2f\", $DURATION_DEFAULT/$DURATION_GROQ}")
    echo "🏆 Groq is ${SPEEDUP}x FASTER"
elif [ $DURATION_DEFAULT -lt $DURATION_GROQ ]; then
    SPEEDUP=$(awk "BEGIN {printf \"%.2f\", $DURATION_GROQ/$DURATION_DEFAULT}")
    echo "🏆 Default is ${SPEEDUP}x FASTER"
else
    echo "⚖️  Both took the same time"
fi

echo ""
echo "=============================================================================="
echo "Running comparison analysis..."
echo "=============================================================================="
echo ""

python3 compare_fair_results.py
