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
| Stateless Single Prompt | 7.00/8 | 1.00 | 2.67 | 0.00 | 100.0% | 10,819 | 7,011 | 17,830 | 16.0 |
| Simple RAG (Embeddings) | 7.33/8 | 0.67 | 2.00 | 0.00 | 100.0% | 10,378 | 6,622 | 17,000 | 18.6 |
| Clause2Code (2-Stage + Blackboard + Verifier) | 6.67/8 | 1.33 | 0.67 | 0.00 | 100.0% | 15,643 | 9,357 | 25,000 | 28.3 |

## Per-Run Breakdown

| Method | Run | Caught | Missed | FP | Look-Alike FP | Verified | Total Tokens | Time (s) | Missed IDs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| stateless_prompt | 1 | 7/8 | 1 | 5 | 0 | 12/12 | 19,498 | 20.8 | V3 |
| stateless_prompt | 2 | 6/8 | 2 | 0 | 0 | 6/6 | 15,753 | 11.7 | V3, V4 |
| stateless_prompt | 3 | 8/8 | 0 | 3 | 0 | 11/11 | 18,239 | 15.6 | none |
| simple_rag | 1 | 7/8 | 1 | 0 | 0 | 7/7 | 15,827 | 16.9 | V3 |
| simple_rag | 2 | 8/8 | 0 | 3 | 0 | 11/11 | 18,339 | 20.5 | none |
| simple_rag | 3 | 7/8 | 1 | 3 | 0 | 10/10 | 16,835 | 18.3 | V3 |
| clause2code | 1 | 7/8 | 1 | 0 | 0 | 7/7 | 23,676 | 30.5 | V4 |
| clause2code | 2 | 7/8 | 1 | 1 | 0 | 8/8 | 25,074 | 27.0 | V4 |
| clause2code | 3 | 6/8 | 2 | 1 | 0 | 7/7 | 26,250 | 27.4 | V3, V6 |
