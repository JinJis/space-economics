"""LLM model engineering parameters and 2026 retail price anchors."""

# `price_per_1m_tokens` is a blended retail rate (output-weighted) for
# commercial inference APIs.  Prices fall over time -- this is 2026 spot.
LLM_MODELS = {
    "Llama-3-70B_FP8": {
        "params_b": 70, "bytes_per_param": 1.0, "kv_margin": 1.5,
        "flops_per_token": 1.4e11,   "price_per_1m_tokens": 0.70,
    },
    "Mistral-Large_INT8": {
        "params_b": 123, "bytes_per_param": 1.0, "kv_margin": 1.4,
        "flops_per_token": 2.46e11,  "price_per_1m_tokens": 4.00,
    },
    "GPT-4-Class_INT4": {
        "params_b": 1800, "bytes_per_param": 0.5, "kv_margin": 1.2,
        "flops_per_token": 3.6e12,   "price_per_1m_tokens": 30.00,
    },
}
