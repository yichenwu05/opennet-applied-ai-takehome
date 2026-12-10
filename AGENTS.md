# OpenNet analysis workflow

Use `ASSIGNMENT_BRIEF.md` as the source of requirements and `DATA_DICTIONARY.md` to interpret the supplied data.

For changes to the analysis or its generated deliverables, run these project subagents in order:

1. **`notebook-writer`** implements reusable calculations in a Python module and updates and executes `analysis.ipynb` with locked uv. Keep the notebook focused on the six brief tasks and make the five-step baseline and each segment decision traceable. The notebook generates `output/decision_table.csv` and `output/market_c_curves.png`.
2. **`assignment-validator`** audits the notebook and both artifacts. It checks that the available recommended values are non-decreasing within each segment when ordered by horizon, that gaps stay blank, and that the plotted recommendations match the exported decisions.
3. **If validation fails**, send the concrete findings back to `notebook-writer`, then run `assignment-validator` again. Repeat until validation passes or a blocker requires user input. An unverified required output does not count as a pass.
4. **After validation passes**, run **`presentation-writer`** to create or refresh `output/presentation.html` from the validated artifacts.

Keep the repo's analysis, summary, exports, and presentation consistent. Report the final validation verdict and link to the generated artifacts.
