# validate

`validate_extension.py` recomputes every pair from the raw cohort files, written from PROTOCOL.md and the upstream definitions without importing src/. It also plants 6 corruptions and checks that each is rejected. Usage: `environment/.venv/bin/python validate/validate_extension.py <output.json>`. The recorded passing run is results/amendment-1-validation.json; the first, failed record is results/extension-validation.json (see AMENDMENT-1.md).
