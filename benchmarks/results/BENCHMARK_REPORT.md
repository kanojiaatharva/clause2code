# Clause2Code 3×3 Benchmark Results

- **Model:** `gemini-3.5-flash-lite`
- **RAG Embedding Model:** `gemini-embedding-001` (top-3 policy chunks per 35-line code window)
- **Runs per method:** 3 (9 live runs total)
- **Inputs:** `policies/` (DPDP Act 2023 + DPDP Rules 2025 + Fictional Enterprise DPA) & `sample_fintech/` (8 planted violations + 3 compliant look-alikes)
- **Answer key:** `eval/ground_truth.json` (never exposed to any method)
- **Note on embedding tokens:** `gemini-embedding-001` calls are included in `avg_time_seconds`; `avg_total_tokens` reflects API-reported generation `usage` tokens from `interactions.create`.

## Mean Across 3 Runs

| Method | Avg Caught | Avg Missed | Avg False Pos | Look-Alike FP | Quote/Line Pass | Avg Input Tok | Avg Output Tok | Avg Total Tok | Avg Time (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Stateless Single Prompt | 6.67/8 | 1.33 | 0.67 | 0.00 | 100.0% | 10,149 | 4,324 | 14,473 | 14.2 |
| Simple RAG (Embeddings) | 7.00/8 | 1.00 | 1.00 | 0.00 | 100.0% | 9,708 | 4,475 | 14,183 | 24.5 |
| Clause2Code (2-Stage + Blackboard + Verifier) | 6.00/8 | 2.00 | 0.00 | 0.00 | 94.4% | 14,902 | 8,305 | 23,207 | 33.9 |

## Per-Run Breakdown

| Method | Run | Caught | Missed | FP | Look-Alike FP | Verified | Total Tokens | Time (s) | Missed IDs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| stateless_prompt | 1 | 6/8 | 2 | 1 | 0 | 7/7 | 14,299 | 15.1 | V3, V4 |
| stateless_prompt | 2 | 7/8 | 1 | 0 | 0 | 7/7 | 14,253 | 13.7 | V2 |
| stateless_prompt | 3 | 7/8 | 1 | 1 | 0 | 8/8 | 14,866 | 13.9 | V3 |
| simple_rag | 1 | 7/8 | 1 | 0 | 0 | 7/7 | 13,678 | 44.3 | V4 |
| simple_rag | 2 | 7/8 | 1 | 2 | 0 | 9/9 | 14,815 | 15.3 | V3 |
| simple_rag | 3 | 7/8 | 1 | 1 | 0 | 8/8 | 14,056 | 14.1 | V3 |
| clause2code | 1 | 6/8 | 2 | 0 | 0 | 6/6 | 23,273 | 38.7 | V3, V4 |
| clause2code | 2 | 6/8 | 2 | 0 | 0 | 5/6 | 22,332 | 31.3 | V3, V4 |
| clause2code | 3 | 6/8 | 2 | 0 | 0 | 6/6 | 24,015 | 31.7 | V3, V4 |
