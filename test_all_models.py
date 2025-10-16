#!/usr/bin/env python3
"""Test all Groq models and verify non-Groq models still work"""

from shinka.llm.query import query

# Test all 11 Groq models
groq_models = [
    "groq/openai/gpt-oss-120b",
    "groq/openai/gpt-oss-20b",
    "groq/groq/compound",
    "groq/groq/compound-mini",
    "groq/moonshotai/kimi-k2-instruct-0905",
    "groq/llama-3.3-70b-versatile",
    "groq/qwen/qwen3-32b",
    "groq/llama-3.1-8b-instant",
    "groq/deepseek-r1-distill-llama-70b",
    "groq/meta-llama/llama-4-scout-17b-16e-instruct",
    "groq/meta-llama/llama-4-maverick-17b-128e-instruct",
]

# Test a non-Groq model to verify we didn't break anything
non_groq_models = [
    "gpt-4o-mini",  # OpenAI
]

test_msg = "What is 2+2? Answer with just the number."
system_msg = "You are a helpful assistant."

print("=" * 80)
print("TESTING GROQ MODELS")
print("=" * 80)

groq_results = []
for model in groq_models:
    try:
        result = query(
            model_name=model,
            msg=test_msg,
            system_msg=system_msg,
            temperature=1.0,
            max_tokens=100,
        )
        groq_results.append((model, "✅", result.model_name, result.cost))
        print(f"✅ {model:<50} cost: ${result.cost:.6f}")
    except Exception as e:
        groq_results.append((model, "❌", str(e), 0))
        print(f"❌ {model:<50} error: {e}")

print("\n" + "=" * 80)
print("TESTING NON-GROQ MODELS (verify we didn't break existing providers)")
print("=" * 80)

non_groq_results = []
for model in non_groq_models:
    try:
        result = query(
            model_name=model,
            msg=test_msg,
            system_msg=system_msg,
            temperature=1.0,
            max_tokens=100,
        )
        non_groq_results.append((model, "✅", result.model_name, result.cost))
        print(f"✅ {model:<50} cost: ${result.cost:.6f}")
    except Exception as e:
        non_groq_results.append((model, "❌", str(e), 0))
        print(f"❌ {model:<50} error: {e}")

print("\n" + "=" * 80)
print("SUMMARY")
print("=" * 80)

groq_passed = sum(1 for _, status, _, _ in groq_results if status == "✅")
groq_total = len(groq_results)
print(f"\nGroq Models: {groq_passed}/{groq_total} passed")

non_groq_passed = sum(1 for _, status, _, _ in non_groq_results if status == "✅")
non_groq_total = len(non_groq_results)
print(f"Non-Groq Models: {non_groq_passed}/{non_groq_total} passed")

if groq_passed == groq_total and non_groq_passed == non_groq_total:
    print("\n🎉 ALL TESTS PASSED!")
else:
    print("\n⚠️  SOME TESTS FAILED")
    print("\nFailed models:")
    for model, status, info, _ in groq_results + non_groq_results:
        if status == "❌":
            print(f"  {model}: {info}")
