# validate

- validate_extension.py: recomputes the primary endpoint from the raw arm files and receipts without importing src/ or scripts/, and runs planted corruptions. Takes an output path and refuses to overwrite it.
- compare_rerun.py: compares the clean rerun of seed 1 against the first run, value by value at 1e-9.
