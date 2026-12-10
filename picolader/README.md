Kode til styring af batterioplader.

Tre komponenter er opdelt i tre scripts.

1. main.py - hovedstyring af programmet, som kobler de følgende tre scripts sammen
2. oplader.py - kode til måling og styring af opladeren.
3. display.py - kode til opdatering af displayet.
4. data.py - kode til lagring af data under opladning.

## Data analysis

`analyse.ipynb` is the simplified Danish walkthrough: combined cleaned data,
editable Gemini/Claude curve estimates, a 0.33C energy model, and a two-output
Sankey (estimated Pololu use and residual). It requires NumPy, pandas,
Matplotlib, seaborn and IPython and writes no external reports.

Run `data_cleaning.ipynb` to audit and standardise `raw_data` into `clean_data`.
All preprocessing code stays in that notebook.

Firmware logs and cleaned CSVs share the columns `Time,C_temp,V_bat,V_charge,I_bat,Wh_bat,d_temp,status,stop_reason,W`.
`W = V_charge * I_bat` while charging with nonzero current; otherwise `W = 0`
and `V_charge` is NaN. Wh integrates the reported power over elapsed seconds.
The logger includes one final `FULDT OPLADET` row with its stop reason.
The cleaning notebook preserves recorded diagnostics in new files and infers
them for legacy recordings.

Open `analysis.ipynb` and run all cells from the repository directory with a
Python kernel containing NumPy, pandas, Matplotlib, IPython and OpenCV. It reads
`clean_data` and original pre-charge voltage endpoints from `raw_data`.

Figures and tables are saved in `data_reports/analysis`: cleaned recordings
including charging power (W), the six-panel energy-estimation method, and a
standalone Sankey. See the notebook for its editable assumptions.

Discharge curves are digitised from the original datasheet PNGs with OpenCV,
not entered as voltage samples. Install the tested OpenCV version with
`pip install opencv-python==4.12.0.88`. The extraction code is in
`digitize_discharge_curves.py`; axis calibration, image hashes and branch
selection are in `curve_digitization.json`. These settings are manual and
reviewable, while the curve tracing is automatic and deterministic.

The datasheet PDF and the two source plot images are kept in `data_sources`.
Generated reports in `data_reports` are ignored by Git and can be deleted safely.

Run `python digitize_discharge_curves.py` to regenerate the dense CSVs and
source-image overlays in `data_reports/digitization`, or run `analysis.ipynb`
to regenerate extraction and the energy analysis together. Run
`python -m unittest test_digitize_discharge_curves.py` for the extraction checks.
Digitisation reproducibility does not remove uncertainty from applying a loaded
discharge curve to no-load voltage readings.
