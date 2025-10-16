#!/bin/bash
# Run circle packing example with default models (gpt-4.1, gpt-4.1-mini, etc.)

echo "=========================================="
echo "Running Circle Packing with DEFAULT models"
echo "=========================================="
echo ""
echo "Models: gpt-4.1, gpt-4.1-mini, gpt-4.1-nano, claude-4-sonnet, o4-mini"
echo ""

shinka_launch variant=circle_packing_example \
    exp_name="circle_packing_default" \
    evo_config.num_generations=5 \
    evo_config.max_parallel_jobs=2 \
    evo_config.llm_models='["gpt-4.1","gpt-4.1-mini","gpt-4.1-nano","claude-4-sonnet-20250514","o4-mini"]'

echo ""
echo "✅ Default model run complete!"
echo "Results saved to outputs/"
