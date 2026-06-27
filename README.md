# Project proposal calculators

A small collection of interactive [marimo](https://marimo.io) notebooks built to
support an expansion-microscopy project proposal. Each notebook is a self-contained
calculator with editable inputs and live-updating results — no data files or external
services required.

## Notebooks

| Notebook | What it does |
|---|---|
| [`resolution_calculator.py`](resolution_calculator.py) | Estimates the effective biological resolution and Nyquist pixel size achievable with expansion microscopy, given the expansion factor, numerical aperture, and wavelength. |
| [`imaging_throughput_calculator_rasize.py`](imaging_throughput_calculator_rasize.py) | Estimates light-sheet / microscope imaging throughput and total acquisition time for a sample, as a function of resolution and volume. |
| [`expansion_timeline_calculator.py`](expansion_timeline_calculator.py) | Estimates sample-preparation time for the iterative expansion pipeline (iDISCO clearing + LICONN two-round expansion), including per-sample timeline and sequential/staggered campaign estimates. |

All three notebooks depend only on `marimo` and the Python standard library.

## Figures

| Script | What it does |
|---|---|
| [`figure6_feasibility.py`](figure6_feasibility.py) | Renders **Figure 6** (feasibility of the developmental project) as an eight-panel figure: resolution vs expansion (A), structure × expansion resolvability heatmap (B), minimum magnification per structure (C), the resolution-vs-cost feasibility frontier (D), per-timepoint imaging time and data (E), per-sample protocol breakdown (F), staggered-pipeline duration vs capacity (G), and a key-outcomes summary (H). Panel E uses the user's imaging-calculator outputs; the rest recompute from the same formulae as the notebooks. Requires `matplotlib` and `numpy`; run `python3 figure6_feasibility.py` to write `figure6_feasibility.png` and `.pdf`. |

## Requirements

- Python 3.10 or newer
- [marimo](https://marimo.io) (see [`requirements.txt`](requirements.txt))

## Setup

Clone the repository and install the dependencies, ideally inside a virtual
environment:

```bash
git clone <repository-url>
cd project-proposal-06-26

# create and activate a virtual environment (recommended)
python3 -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate

# install dependencies
pip install -r requirements.txt
```

## Running the notebooks

Each notebook is a marimo app. To open one in interactive edit mode:

```bash
marimo edit resolution_calculator.py
```

To run it as a read-only app (just the controls and results, with code hidden):

```bash
marimo run resolution_calculator.py
```

Either command opens the notebook in your web browser. Swap in any of the three
filenames listed above.

## Notes

- These calculators are intended as planning and proposal tools; default values come
  from the iDISCO clearing and LICONN expansion protocols and can be edited freely in
  the UI.
- The notebooks are fully reactive: changing any input updates all dependent results
  automatically.
