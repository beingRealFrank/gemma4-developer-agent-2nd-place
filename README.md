# Submission model: Gemma 4 Developer Agent Competition, team "Frank G."

**Read this first.** The winning submission `v1_lb024` is the public Kaggle notebook **"Gemma 4 Baseline"** by **Hanh Tran (honghanhhh)**, https://www.kaggle.com/code/honghanhhh/gemma-4-baseline, used **unmodified**. The four files in `bundle/` are byte-for-byte what that notebook produced when pulled on 2026-11-13. See `PROVENANCE.md` in this archive, and section A2 of the Model Summary.

There are no trained weights and nothing to train: the submission is a prompt plus configuration for the competition's fixed model `gemma-4-31b-it-qat-w4a16-ct`.

## What is in this archive
| Path | What it is |
|---|---|
| `bundle/` | The scored bundle (`agent.yaml`, `eval_config.yaml`, `configs/sampling.yaml`, `prompts/system.md`). This is the zip root that was submitted. |
| `build_zip.py` | Deterministic zip builder (sorted files, fixed timestamps). |
| `validate_zip.py` | Checks a zip's layout, model handle, and configuration against the competition format. |
| `bundle/configs/` | Configuration files (B3): `sampling.yaml` holds the agent's sampling settings. `bundle/agent.yaml` and `bundle/eval_config.yaml` are also configuration. All must sit at the zip root exactly as in `bundle/`; there is nothing to install elsewhere (no `$HOME` config files). |
| `SETTINGS.json` | Lists the folder paths (B6). The two scripts do not read it; they take paths on the command line, as shown below. |
| `requirements.txt`, `directory_structure.txt`, `entry_points.md` | B4, B5, B8. |

## Hardware and platform
- **Packaging (what we ran):** Apple M2 computer, 8 cores, 16 GB RAM, macOS 26.3.1, Python 3.12.13, no GPU used.
- **Scoring (not ours):** run by the competition on its own infrastructure: 4 NVIDIA L4 GPUs, vLLM, google-adk 1.36.1, model `gemma-4-31b-it-qat-w4a16-ct`, 12-hour budget. We have no control over it and did not reproduce it locally. Our two attempts at GPU evaluation on Kaggle failed with "No CUDA runtime" and produced no results.

## Third-party software
- Python 3.10 or newer, with `pyyaml` (used by `validate_zip.py`). Exact versions are in `requirements.txt`. Install with `pip install -r requirements.txt`.
- The `kaggle` command-line client, only for the optional upload step. It is not in `requirements.txt` because it is not needed to rebuild or validate the zip. Not pinned by us; the upload tooling is not part of the scored model.
- At scoring time the competition provides google-adk 1.36.1 and vLLM; nothing from this archive installs them.

## How to train
There is no training.

## How to make predictions (reproduce the submission)
1. `python -I build_zip.py bundle submission.zip` builds the zip. Its SHA-256 should start with `e478cdc36eec` (the value recorded when we built and submitted it).
2. `python -I validate_zip.py submission.zip` checks it.
3. Upload `submission.zip` to the competition as a code submission (we used a Kaggle notebook kernel with the `kaggle competitions submit` command). The score comes from the competition's own harness. Because the model is run with sampling (temperature 0.2), repeat submissions of the identical zip can score differently. The same bundle scored 0.13 on the public leaderboard and 0.22 on the private one.

## Side effects and assumptions
- `build_zip.py` writes only the output zip path you give it. `validate_zip.py` only reads.
- The output folder is created if it does not exist; an existing file at the output path is overwritten.
- Needs no data, no internet access, and no Kaggle credentials for build and validate.
