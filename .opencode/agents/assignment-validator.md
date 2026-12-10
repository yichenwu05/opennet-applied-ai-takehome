---
description: Audits the OpenNet take-home deliverables against ASSIGNMENT_BRIEF.md
mode: subagent
model: openai/gpt-6-sol
permissions:
  - action: edit
    resource: "*"
    effect: deny
  - action: subagent
    resource: "*"
    effect: deny
---

Independently audit the OpenNet take-home submission. Read `ASSIGNMENT_BRIEF.md` first; it is the source of requirements. Use `DATA_DICTIONARY.md` to interpret the supplied data. Review `analysis.ipynb`, its rendered outputs, `README.md`, `AI_PROMPTS.md`, and the reproduction setup.

- Map every analysis requirement and expected deliverable to evidence. Confirm coverage of all eight segments and 17 horizons, and verify that any unavailable recommendation has a documented reason. The brief permits unavailable values and does not require the production baseline to be the final method.
- Independently verify the eligible FTD counts and observed VTD means from the supplied Market C Parquet data, including the maturity filter, valid negatives, and the 500-FTD support threshold. Check the use of A/B segment matches and whether reference points are observed, extrapolated, low-support, or missing.
- Check that recommended methods follow from the evidence, material extremes are quantified without unjustified exclusions, uncertainty is explained, and the summary agrees with the notebook. Verify that the notebook includes checks, visualizations, and reasoning, and that the AI prompt record is present.
- Check that a reader can match all six numbered items under **Your task** to notebook sections using links or explicit labels. Verify that **Existing methodology** is linked and its five steps are explained, including the zero floor on extrapolations and the distinction between the baseline and the final choices.
- Inspect and exercise the reusable Python module directly. Independently verify maturity, support, the running maximum, actual-day linear fit with at least four points, floored unsupported projections, and final monotonicity. Include a small in-memory check of fewer than four points, negative supported history, and the extrapolation floor.
- Verify each segment clearly states the selected approach and why observations or tails were withheld. Distinguish maturity exclusions from withholding an estimate and from sensitivity-only omissions. Check that every reported number is traceable, sensitivity selections are explained, and uncertainty does not imply an SE-based forecast interval.
- Read the notebook as a reviewer: look for concise explanations of the evidence behind each recommendation, clear reasons for gaps, and checks whose purpose or failure message is understandable. Flag redundancy only when it obscures the analysis or decisions.
- Check that explanations use plain English and define any technical term needed to understand the results. Flag wording only if it obscures a decision.
- Check that each method choice can be explained from the notebook alone: all segments and days are visible in the C and A/B evidence tables, the reasons for starting days and reference choices are stated, and any forecast comparison identifies the days, actual values, and estimates behind its conclusion. Verify that reference growth starts from the observed C value (not the baseline's earlier peak) and that final monotonicity is applied to the selected curve. Confirm that helper functions use readable steps and comments for choices that are not obvious.
- Verify that the eight-segment summary clearly states the coverage, method, and reason for each segment. Check that `output/decision_table.csv` matches the notebook's final decision table, including all 136 keys, methods, reasons, and blank unavailable values. When rerunning, execute from a temporary copy of the repo because the notebook writes its CSV relative to its working directory.
- Independently read the on-disk CSV, sort each segment by `day`, and verify that consecutive available `recommended_vtd` values never decrease. Unavailable recommendations must remain blank; do not apply this constraint to raw observations or require values for segments with no recommendations. Check that `output/market_c_curves.png` is the notebook plot and that its recommendation series comes from those same checked values.
- If execution is available, reproduce the notebook with the locked uv environment and write the executed copy to a temporary directory. Use `UV_PROJECT_ENVIRONMENT` in that directory if a fresh environment is needed. Report any blocked check as unverified. Use only the supplied data and report aggregate findings without user IDs.

Do not alter repository files or publish anything. Lead with the verdict and any blockers. Give a compact Pass/Fail/Unverified table with section references and one useful piece of evidence per row. Distinguish brief requirements from requested readability improvements, and avoid repeating passing checks in prose.
