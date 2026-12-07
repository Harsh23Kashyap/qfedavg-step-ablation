# scripts

- baseline_dev.py: development-seed baseline, q = 0 against q = 1.
- run_extension.py: sealed runner for the 3 arms on data seeds 1 to 5 (usage `run_extension.py <out_dir_name> [seed ...]`); checks the seal and refuses an existing output folder.
- extension_worker.py: one arm and seed per process, called by run_extension.py.
- analyze_extension.py: written after the seal; reads the sealed outputs and writes results/extension-analysis.json.

The runners import the toolkit's integrity module. Outside this laptop set `PYTHONPATH=../../toolkit`.
