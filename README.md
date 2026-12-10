# Market C VTD through D360

The [executed notebook](analysis.ipynb) recommends **48 of the 136 values** across eight segments and leaves 88 blank. **FTD** means first-time depositor. **VTD** is the cumulative value since first deposit, shown here as an average per FTD. For each day, the notebook shows the eligible user count, observed average, recommendation, and reason.

**[View the HTML presentation](output/presentation.html)** for a short walkthrough of the findings, the two D360 calculations, and why other estimates were left blank. If GitHub shows the HTML source, open `output/presentation.html` in a browser from a local copy of the repo so its chart and CSV links work.

| Segment | Last C horizon with ≥500 FTDs | Recommendation | D360 |
|---|---:|---|---:|
| Aurora | D180 | Keep C through D180. Start from the observed D180 average (30.71) and add A's growth. A's own values after D240 are estimates. | 49.76 |
| Borealis | D150 | Keep C through D50. Withhold D60 onward: a concentrated loss drives the downturn, and A does not validate a replacement. | — |
| Cobalt | D150 | Keep C through D90. Leave D120 onward blank: the C average still falls after removing the most influential user as a test, and A has no supported history after D60. | — |
| Dune | D210 | C history through D210, then A's observed growth. A matches the later C trend better than B in the short-horizon checks. | 44.38 |
| Ember | — | Leave blank. The estimate based on A and B rises on days when the same group of C users loses value. | — |
| Fjord | — | Withhold. B has a full observed curve, but C is too sparse and unstable to justify transferring B's growth. | — |
| Grove | — | Withhold. C is sparse and neither reference has supported observations for this segment. | — |
| Harbor | — | Withhold. Five users reach D360, one dominates the mean, and neither reference provides a credible replacement. | — |

## Main risks and assumptions

- **Who has reached the day matters.** A user counts only if `days_observed >= horizon`. Later averages can describe different users. Dune's raw average rises by 32.46 from D330 to D360; among users eligible for both, the rise is just 0.36.
- **One user can change the average.** The main analysis keeps all eligible users, including negative values. Leaving out one user as a test changes Borealis D150 from −3.73 to 22.35 and Cobalt D150 from −37.85 to 7.29. The same test moves Dune's D360 estimate from 44.38 to 33.52.
- **Later estimates are uncertain.** Market C may not grow like Market A, and the short checks do not prove the D360 estimates. A standard error for an observed average does not measure that forecast risk.

## Reproduce

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run these commands from the repo root with both supplied Parquet files in `data/`. `uv` can install Python 3.12 if it is not already available. Dependencies are locked in `uv.lock`.

### Run in your browser

```sh
uv sync --locked
uv run --locked jupyter lab --ip=127.0.0.1 analysis.ipynb
```

JupyterLab opens `analysis.ipynb` in your default browser. If it doesn't open automatically, follow the local URL printed in the terminal. In JupyterLab, choose **Kernel → Restart Kernel and Run All Cells** to reproduce the results from a fresh kernel.

### Run without a browser (optional)

This command executes the notebook and saves its outputs in place without opening a browser:

```sh
uv run --locked jupyter nbconvert --to notebook --execute --inplace analysis.ipynb
```

The notebook shows all 136 Market C observations and the matching A/B data before the decisions. It imports its calculations and plotting functions from [`ltv_analysis.py`](ltv_analysis.py). Running it regenerates the [decision CSV](output/decision_table.csv) and [Market C curve plot](output/market_c_curves.png). Blank recommendations mean unavailable; the `method` and `reason` columns explain each choice.

See [AI_PROMPTS.md](AI_PROMPTS.md) for the AI prompt record.
