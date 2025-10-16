#!/bin/bash
# Run circle packing example with Groq GPT-OSS-120B

echo "=========================================="
echo "Running Circle Packing with GROQ model"
echo "=========================================="
echo ""
echo "Model: groq/openai/gpt-oss-120b"
echo ""

shinka_launch variant=circle_packing_example \
    exp_name="circle_packing_groq" \
    evo_config.num_generations=5 \
    evo_config.max_parallel_jobs=2 \
    evo_config.llm_models='["groq/openai/gpt-oss-120b"]' \
    evo_config.llm_dynamic_selection=null

echo ""
echo "✅ Groq model run complete!"
echo "Results saved to outputs/"
