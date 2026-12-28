# Gemma 4 Developer Agent Competition: 2nd place (team "Frank G.")

## Summary
The entry is a single tool-using software-engineering agent on `gemma-4-31b-it` (QAT W4A16), run by the competition's evaluation harness. No model was trained or fine-tuned.

## What was submitted
- **The winning agent is a public notebook, used unmodified.** Bundle `v1_lb024` is the Kaggle notebook "Gemma 4 Baseline" (originally titled "Gemma 4 Baseline | LB 0.24") by Hanh Tran (Kaggle: honghanhhh), https://www.kaggle.com/code/honghanhhh/gemma-4-baseline, submitted exactly as published, byte for byte. Its prompt builds on earlier public prompts, including the notebook by Igor Zharov credited below, and its settings match those of other public notebooks. Credit for the agent itself goes to those authors. See PROVENANCE.md for every third-party file, its source and licence.
- **Who did the work around it.** An agent orchestration app built by the team member did the hands-on work: it wrote a deterministic zip builder and a validator that checks a submission against the competition's format before upload, assembled candidate bundles from public notebooks, and submitted two of them. The team member set the goal and the limits (no spend), approved the agent's requests, and did the steps that need a person, such as identity verification. The Model Summary (A2) has the full account.
- **Candidates.** Five bundles were built: v0 Budget-Fit single agent, v1 LB 0.24 baseline, v2 budget-aware agent, and two small variations of v1 (temperature 0.7; thinking budget 2048). Only v1 (2026-11-16) and v2 (2026-11-17) were submitted. v3 and v4 were never run.

## What did not happen
- **No local evaluation produced results.** Two scripted evaluation runs on Kaggle (2026-11-13) failed within minutes with "No CUDA runtime" and were not rerun. There are no local measurements of any bundle.
- **No selection among candidates by evaluation.** v1 was submitted first because the Budget-Fit baseline already had a public record from other participants and v1's notebook was titled as scoring 0.24. That choice rested on public information. Only two submissions were made, so both were the final submissions.

## Results
| Submission | Public | Private |
|---|---|---|
| v1_lb024 (2026-11-16) | 0.13 | 0.22 |
| v2_bav2 (2026-11-17) | 0.15 | 0.15 |

The same bundle scoring 0.13 public and 0.22 private shows how noisy the scores are. No bundle was run more than once, so noise can't be separated from any real difference between bundles.

## Licence
Apache-2.0 (see LICENSE). Third-party files keep their original licences as listed in PROVENANCE.md.
