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
| Stateless Single Prompt | 7.67/8 | 0.33 | 2.67 | 0.00 | 100.0% | 10,200 | 7,792 | 17,992 | 18.3 |
| Simple RAG (Embeddings) | 7.33/8 | 0.67 | 1.67 | 0.00 | 100.0% | 9,759 | 5,830 | 15,589 | 44.9 |
| Clause2Code (2-Stage + Blackboard + Verifier) | 7.33/8 | 0.67 | 1.00 | 0.00 | 100.0% | 15,552 | 10,334 | 25,886 | 48.4 |

## Per-Run Breakdown

| Method | Run | Caught | Missed | FP | Look-Alike FP | Verified | Total Tokens | Time (s) | Missed IDs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| stateless_prompt | 1 | 8/8 | 0 | 6 | 0 | 14/14 | 19,270 | 22.2 | none |
| stateless_prompt | 2 | 7/8 | 1 | 0 | 0 | 7/7 | 17,010 | 15.7 | V3 |
| stateless_prompt | 3 | 8/8 | 0 | 2 | 0 | 10/10 | 17,697 | 17.1 | none |
| simple_rag | 1 | 7/8 | 1 | 2 | 0 | 9/9 | 15,386 | 92.7 | V3 |
| simple_rag | 2 | 8/8 | 0 | 0 | 0 | 8/8 | 15,419 | 21.1 | none |
| simple_rag | 3 | 7/8 | 1 | 3 | 0 | 10/10 | 15,963 | 20.9 | V3 |
| clause2code | 1 | 7/8 | 1 | 0 | 0 | 7/7 | 25,672 | 37.3 | V3 |
| clause2code | 2 | 7/8 | 1 | 0 | 0 | 7/7 | 24,361 | 66.5 | V3 |
| clause2code | 3 | 8/8 | 0 | 3 | 0 | 11/11 | 27,626 | 41.4 | none |
