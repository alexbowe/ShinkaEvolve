# Groq Model Support Integration Plan

## Overview
Add support for Groq models (specifically gpt-oss-120b) to ShinkaEvolve using the official Groq Python SDK.

## Implementation Steps

### 1. Add Groq Package Dependency
**File:** `pyproject.toml`
- Add `groq` to the dependencies list (around line 24-48)

### 2. Add Groq Pricing Configuration
**File:** `shinka/llm/models/pricing.py`
**Location:** After line ~145 (after GEMINI_MODELS)
- Add `GROQ_MODELS` dictionary with pricing for gpt-oss-120b
- Pricing reference: https://wow.groq.com/pricing/

```python
GROQ_MODELS = {
    "gpt-oss-120b": {
        "input_price": TBD / M,  # Check Groq pricing
        "output_price": TBD / M,
    },
}
```

### 3. Create Groq Query Handler
**File:** `shinka/llm/models/groq.py` (NEW FILE)
- Follow pattern from `deepseek.py` as reference
- Implement `query_groq()` function with:
  - Groq client initialization
  - Backoff/retry logic using `@backoff.on_exception`
  - Message history handling
  - Token usage tracking
  - Cost calculation
  - Return `QueryResult` object
- Handle structured output if needed (check Groq SDK capabilities)

### 4. Update Models Module Exports
**File:** `shinka/llm/models/__init__.py`
**Location:** Lines 1-13
- Import `query_groq` from `.groq`
- Add `"query_groq"` to `__all__` list

### 5. Add Groq Client Initialization
**File:** `shinka/llm/client.py`
**Location:** Around line 75 (before the final else clause)
- Add condition: `elif model_name in GROQ_MODELS.keys():`
- Initialize Groq client from `groq` package
- Use `os.environ["GROQ_API_KEY"]` for authentication
- Handle structured output mode if supported
- Import `GROQ_MODELS` from pricing module

```python
elif model_name in GROQ_MODELS.keys():
    import groq
    client = groq.Groq(api_key=os.environ["GROQ_API_KEY"])
    # Handle structured_output if needed
```

### 6. Update Query Routing
**File:** `shinka/llm/query.py`
**Location:** Around line 210 (in the `query()` function)
- Import `GROQ_MODELS` from pricing (line ~8)
- Import `query_groq` from models (line ~18)
- Add condition before the `else` clause:
  ```python
  elif model_name in GROQ_MODELS.keys():
      query_fn = query_groq
  ```

### 7. Environment Configuration
**File:** `.env`
- ✅ Already created with GROQ_API_KEY

## Testing Checklist
- [ ] Test basic query with gpt-oss-120b
- [ ] Verify cost tracking works correctly
- [ ] Test with batch queries
- [ ] Verify retry/backoff logic works
- [ ] Test integration with EvolutionRunner
- [ ] Verify structured output (if supported)

## Implementation Notes
- Use official `groq` package rather than OpenAI-compatible endpoint
- Follow existing pattern: Anthropic/OpenAI/DeepSeek/Gemini structure
- Ensure consistent `QueryResult` format for compatibility
- Add appropriate logging for debugging
- Handle Groq-specific errors/exceptions

## Reference Files
- Pattern reference: `shinka/llm/models/deepseek.py`
- Client pattern: `shinka/llm/client.py:64-70`
- Query routing: `shinka/llm/query.py:204-213`
- Pricing format: `shinka/llm/models/pricing.py:120-129`

## Usage After Implementation
```python
from shinka.llm import LLMClient

client = LLMClient(model_names=["gpt-oss-120b"])
result = client.query(
    msg="Your prompt here",
    system_msg="System message"
)
```
