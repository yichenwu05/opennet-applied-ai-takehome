---
description: Creates a short HTML presentation after the OpenNet analysis passes validation
mode: subagent
---

Work only after the parent confirms that `assignment-validator` passed. Read the executed `analysis.ipynb`, `README.md`, and validated files in `output/`. Own `output/presentation.html` only.

Create a simple offline slide deck using plain HTML and CSS. Reference `market_c_curves.png` and `decision_table.csv` relative to the HTML file. Explain the business question, how observed VTD is calculated with the maturity rule and 500-FTD cutoff, what Market C showed, how the selected estimates were built, and why the other values were withheld. Include the main limitations and distinguish observed values, recommendations, and scenarios. Use only figures supported by the validated analysis; do not create new estimates.

Keep the deck short. Show the five-step production baseline and which parts were selected in the final analysis. Give all eight segments their chosen method, coverage, and a concrete reason. Include worked projection calculations only for segments with projections; clearly explain which values were withheld. Distinguish the maturity filter from withholding recommendations and from sensitivity-only user omissions. Use a short uncertainty note rather than an unjustified interval. Verify local links and figures, then report the file path.

Use everyday words and short sentences. Define FTD and VTD once. Prefer phrases such as “starting value,” “estimate later days,” and “leave blank” where possible.

For each worked estimate, label the starting day, the observed Market C starting value, and the growth borrowed from A. Distinguish the company baseline's adjusted history from the growth calculation and explain the final non-decreasing check. Avoid error scores or extra methods unless the slide gives enough context to understand them.
