# Reliable step-by-step reproduction

## Jupyter import troubleshooting (ModuleNotFoundError)

The notebook imports `src/analyze_twitch.py`. Do not download/run the `.ipynb` file by itself: **extract the complete project ZIP**, including `src/`, `notebooks/`, `results/`, and `figures/`, and place your separately downloaded SNAP dataset in `data/twitch.zip`.

Start Jupyter from the extracted project root:

```bash
cd /path/to/Twitch_Network_Science_Project
python -m jupyter lab
```

Open `notebooks/Twitch_Project_Demo.ipynb`. The first cell searches current-folder ancestors and a `Twitch_Network_Science_Project` child folder. If Jupyter uses a different working directory, set the first cell's `PROJECT_ROOT` variable to the full path of the extracted project folder. To verify, execute:

```python
from pathlib import Path
print(Path.cwd())
print((ROOT / "src" / "analyze_twitch.py").exists())
print((ROOT / "data" / "twitch.zip").exists())
```


Run each of the following commands **from the repository root**. Each stage is intentionally independent, so a large temporary NetworkX graph is discarded on process exit. This is the verified workflow; `src/run_project.py` is an optional orchestrator and may demand a larger continuous compute budget.

Download the unmodified archive as `data/twitch.zip` from https://snap.stanford.edu/data/twitch-social-networks.html and install dependencies first:

```bash
python -m pip install -r requirements.txt
```

Then run the eight main stages, one command at a time:

```bash
python src/run_core.py --zip data/twitch.zip --lang ENGB --output .
python src/run_attacks.py --zip data/twitch.zip --lang ENGB --output . --trials 24
python src/run_models.py --zip data/twitch.zip --lang ENGB --output . --reps 3
python src/run_null.py --zip data/twitch.zip --lang ENGB --output . --reps 3

python src/run_core.py --zip data/twitch.zip --lang DE --output .
python src/run_attacks.py --zip data/twitch.zip --lang DE --output . --trials 24
python src/run_models.py --zip data/twitch.zip --lang DE --output . --reps 3
python src/run_null.py --zip data/twitch.zip --lang DE --output . --reps 3

python src/aggregate.py --zip data/twitch.zip --output . --trials 24 --model-reps 3 --null-reps 3
python src/run_sensitivity.py --zip data/twitch.zip --output . --reps 8
python -m unittest discover -s tests -v
```

The `results/*.csv`, `results/manifest.json` and `figures/*.png` files are generated. Open `notebooks/Twitch_Project_Demo.ipynb` from a Jupyter session at the project root. The notebook has already been executed and saved with demonstration outputs, but will need the original dataset if re-executed. Note that Monte Carlo results may show small sampling differences if algorithm/library versions change.

The PDF report was created from its Markdown source and `report/report.css` (HTML conversion with Pandoc and WeasyPrint). Edit the source Markdown for team member names and final revisions, then regenerate the PDF, or export it with your preferred PDF workflow.
