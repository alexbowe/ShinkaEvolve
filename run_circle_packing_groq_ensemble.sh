#!/bin/bash
# Run circle packing example with full Groq model ensemble

echo "=========================================="
echo "Running Circle Packing with GROQ ENSEMBLE"
echo "=========================================="
echo ""
echo "Models:"
echo "  Reasoning (4):"
echo "    - groq/openai/gpt-oss-120b"
echo "    - groq/openai/gpt-oss-20b"
echo "    - groq/groq/compound"
echo "    - groq/groq/compound-mini"
echo "  Standard (7):"
echo "    - groq/moonshotai/kimi-k2-instruct-0905"
echo "    - groq/llama-3.3-70b-versatile"
echo "    - groq/qwen/qwen3-32b"
echo "    - groq/llama-3.1-8b-instant"
echo "    - groq/deepseek-r1-distill-llama-70b"
echo "    - groq/meta-llama/llama-4-scout-17b-16e-instruct"
echo "    - groq/meta-llama/llama-4-maverick-17b-128e-instruct"
echo ""
echo "Using UCB dynamic selection to learn best models"
echo ""

shinka_launch variant=circle_packing_example \
    exp_name="circle_packing_groq_ensemble" \
    evo_config.num_generations=5 \
    evo_config.max_parallel_jobs=2 \
    evo_config.llm_models='["groq/openai/gpt-oss-120b","groq/openai/gpt-oss-20b","groq/groq/compound","groq/groq/compound-mini","groq/moonshotai/kimi-k2-instruct-0905","groq/llama-3.3-70b-versatile","groq/qwen/qwen3-32b","groq/llama-3.1-8b-instant","groq/deepseek-r1-distill-llama-70b","groq/meta-llama/llama-4-scout-17b-16e-instruct","groq/meta-llama/llama-4-maverick-17b-128e-instruct"]' \
    evo_config.llm_dynamic_selection=ucb

echo ""
echo "✅ Groq ensemble run complete!"
echo "Results saved to outputs/"
echo ""
echo "The UCB bandit will have learned which Groq models work best for circle packing!"
