# Entry points

There is no data preparation and no training. Install first: `pip install -r requirements.txt`. The scripts take paths on the command line; the values below match BUNDLE_DIR and SUBMISSION_ZIP in `SETTINGS.json`.

1. Build the submission zip (deterministic):
   `python -I build_zip.py bundle out/submission.zip`
2. Validate it:
   `python -I validate_zip.py out/submission.zip`
3. Predict: upload `out/submission.zip` to the competition. The competition's harness runs the agent on its hidden tasks and scores it. We have no local predict command.
