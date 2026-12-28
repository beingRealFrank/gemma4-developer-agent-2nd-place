# Provenance

**The winning submission, `v1_lb024`, is entirely third-party work: the public Kaggle notebook "Gemma 4 Baseline" (formerly "Gemma 4 Baseline | LB 0.24") by Hanh Tran (honghanhhh), https://www.kaggle.com/code/honghanhhh/gemma-4-baseline, used unmodified.** It is the folder `bundle/` in this archive. Its prompt builds on earlier public prompts (including the second submission's, below).

Paths below refer to the full working code repository (`harness/`, `evals/`, `tests/`). That repository is not part of this archive; the scored bundle is `bundle/`, and the two scripts included here are `build_zip.py` and `validate_zip.py`.

## Third-party files

| Path in working repository | Source | Commit | Licence | Changes |
|---|---|---|---|---|
| `harness/bundles/v1_lb024/` (4 files, byte for byte) | Kaggle notebook honghanhhh/gemma-4-baseline (Hanh Tran), pulled with `kaggle kernels pull` on 2026-11-13 | notebook version as pulled | Apache-2.0 (Kaggle default; no licence stated) | None. **This is the winning submission.** |
| `harness/bundles/v2_bav2/` (4 files, byte for byte) | Kaggle notebook flexonafft/gemma-4-budget-aware-coding-agent-v2 (Igor Zharov), via github.com/lmassaron/gemma-4-developer-agent `state_of_the_art/bundle_flexonafft_v2/` | shallow clone 2026-11-13 | MIT (lmassaron LICENSE); public Kaggle notebook | None. Second submission. |
| `harness/bundles/v0_budgetfit/` (4 files, byte for byte) | Kaggle notebook "Gemma 4 Agent: Budget-Fit Single Agent" by Wilmer E. Henao (verracodeguacas), via github.com/SebAustin/gemma4-developer-agent `submissions/v5_budgetfit/` | SebAustin 89d36fd (2026-11-11) | Apache-2.0 | None. Never submitted. |
| `harness/kaggle/run_eval.py`, `harness/kaggle/make_submission.py` (byte for byte) | github.com/SebAustin/gemma4-developer-agent `kaggle/eval_kernel/` | 89d36fd | Apache-2.0 | None |
| `harness/kaggle_ops.py` | Adapted from SebAustin `src/g4agent/kaggle_ops.py` | 89d36fd | Apache-2.0 | Uses our `build_zip.py`; reads the username from kaggle.json; `kg4-` slugs; oracle kernel dropped |
| `evals/proxyA.json`, `proxyB.json`, `holdout.json` (task ids only) | Derived from the `sound71` list in SebAustin `experiments/splits.json` | 89d36fd | Apache-2.0 | Re-split by `harness/make_splits.py`; used only for the evaluation that failed |

## Derived bundles (never submitted)
| Path | Based on | Change |
|---|---|---|
| `harness/bundles/v3_lb024_t07/` | v1_lb024 | temperature 0.2 to 0.7 |
| `harness/bundles/v4_lb024_think2048/` | v1_lb024 | thinking budget 4096 to 2048 |

## Our own code
`harness/validate_zip.py`, `harness/build_zip.py`, `harness/make_splits.py` and `tests/` are original, written on 2026-11-13 by the team member's agent orchestration app.
