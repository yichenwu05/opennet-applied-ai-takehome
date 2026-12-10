# AI prompt record

OpenCode was used to read the brief, plan and implement the analysis, and check the submission. The assignment brief and data dictionary were supplied as context through the repository. The private recruiting email is omitted below.

## Planning

> Can you analyze this repo? it's the take home exam:
>
> [Recruiting email omitted.]
>
> Please tell me what I should do and be aware of. After that I'll use build mode and please help add sub agents or skills if needed, also the intruction to finish this take home exam.

The response identified the maturity filter, reference provenance, outlier sensitivity, and a segment-by-horizon recommendation grid as priorities. These were checked against the supplied brief and dictionary before implementation.

## Build

> go

This approved the plan in the preceding response: profile the supplied Parquet files, compare Market C history and mature-market references, quantify sensitivity, produce a reproducible notebook and summary, and independently review the work before publication.

## Independent review

> Read ASSIGNMENT_BRIEF.md, DATA_DICTIONARY.md, and analysis.ipynb in this repo. Independently audit the executed notebook against the assignment: maturity masking and denominator, 500-FTD checks, A/B provenance and transfer, whether segment recommendations follow from the evidence, whether extreme-user sensitivity is honest, and reproducibility. If useful, run read-only aggregate checks with .venv/bin/python; do not edit files, publish anything, or show user IDs. Report concrete findings with cell IDs or section references, severity, and suggested fixes. Prioritize substantive errors over polish.

> User follow-up (condensed): Create a repo-local GPT-6 Sol subagent to validate the assignment.

The validator independently recomputed all 136 Market C segment-by-horizon counts, means, and flags. The review raised an important modeling issue: Ember's reference blend failed later checks, so the final analysis keeps it as a scenario and leaves the recommendation blank. The notebook also refits Aurora and Dune comparisons under the single-user omission scenario and checks whether the Borealis and Cobalt declines persist within fixed cohorts. These changes were verified by rerunning the notebook.

## Reproduction setup

> Please use uv for this homework and a Dockerfile is better. So pls update readme to use uv to reproduce

The environment was locked with uv. Docker was part of this earlier request; the current setup is documented under **Prompt record and Docker removal** below.

## Notebook rewrite

> User request (condensed): Create a notebook-writer subagent that follows the assignment brief and data dictionary. Simplify the notebook, explain the checks and recommendation rationale, map the results to “Your task” and “Existing methodology,” and update the validator accordingly.

> ok. please rerwite analysis.ipynb by using the rewriter agent

The writer mapped the notebook to all six assignment tasks and five production steps, reran it with locked uv, and confirmed that all 136 decisions matched the original. The validator then passed the rewrite.

## Eligibility and blank estimates

> User follow-up (condensed): How does eligibility handle populated values for users who have not reached the horizon? What do FTD, VTD, and the 500-FTD rule mean, and why are six D360 recommendations blank?

The notebook was confirmed to gate each horizon on `days_observed >= day`, even when the value column is populated. An observed point needs at least 500 eligible first-time depositors (FTDs) to count as supported; VTD is value to date. Six segments lack enough evidence to recommend a D360 value. The plot and table both use `recommended_vtd` and leave those gaps unfilled.

## Segment summary and decision export

> Ok then. Could you
>
> 1. make a summary of the estimate curve for each segment for C if don't have in notebook. Make clear reason of the apply method.
> 2. save the result (decision table) under ./output/ folder. You can choose json or csv. it's up to you
> 3. according to 1 and 2. You might need to execute both writer and validator subagent.

> Delegation (condensed): Keep one summary covering all eight segments, distinguish the recommended method from its rationale, and export the checked, unrounded decisions with missing values left blank. Validate the summary and compare the CSV against the saved notebook table and a locked-uv rerun.

The notebook summarizes all eight segments and exports `output/decision_table.csv`. The validator reran the notebook with locked uv, and the regenerated CSV matched byte for byte.

## Plot export and presentation workflow

> Cool can you update the writer and validator agent according ly? I have more requests.
>
> 1. writer agent need to save outputs under ./output/ folder. Include the C curve plot. These are done in cell
> 2. validator need to check output in ./output folder if it's  non-decreasing.
> 3. For validating agent. Please create a skill if needed.
> 4. Create a new sub agent. After validate pass. The agent create html based slide for introduce. Be simple, show what we found from the data and why (reason) and how we estimate
> 5. Add AGENTS.md under root. It should know the analysis flow: writer -> validator -> slide for presentation. If validator failed. Need to execute writer again. So it's like a loop.

> Delegation (condensed): Export the Market C plot from the notebook. Independently verify that nonblank CSV recommendations do not decrease within each segment when ordered by horizon and that they match the plotted series. Rerun both exports with locked uv. Only after validation passes, create a short offline HTML presentation and check its relative links.

The writer exported `output/market_c_curves.png`. The validator passed: recommendations were independently confirmed to be non-decreasing within each segment, and the rerun reproduced both the CSV and PNG byte for byte. The presentation writer then created six offline slides in `output/presentation.html` and verified the relative links. `AGENTS.md` records the writer → validator → presentation sequence and the retry loop if validation fails.

## Prompt record and Docker removal

> Hi this. time 2 more requests
>
> 1. Create a subagent that summaraize write AI_PROMPTS.md according to the origin md content and session history. Follow the same md structure
>
> 2. No need Dockerfile now. Please remove it and update README.md

The prompt-record subagent updated this file using the existing record and session history. `Dockerfile` and `.dockerignore` were removed, and the README now documents reproduction with locked uv only.

## Reference chart markers

> please check the chart. why grove A is all dashed?

> Not only grove and A. Please apply to all segment and Market

> Delegation (condensed): Across all eight panels, use filled markers for observed points with at least 500 eligible FTDs and hollow markers for observed points below 500. Apply the rule to A, B, and C. Leave extrapolated references unmarked and missing values undrawn. Verify the chart change leaves the decision CSV unchanged.

The validator checked all eight panels against the source data and confirmed that recommendations still match the CSV and are non-decreasing where available. A locked uv rerun reproduced both exports byte for byte.

## Focus the analysis on the six brief tasks

> User request (condensed): Keep the analysis to the six tasks, show whether the five production steps are implemented, explain each segment’s approach and whether any data was dropped, and consider whether SE-based intervals are appropriate. Move reusable functions into a Python script and update the notebook, agent instructions, and slides.

> Writer delegation (condensed): Expose the production baseline and final choices separately; make numbers traceable to computed outputs; use clear, decision-relevant sensitivity checks without unexplained diagnostic days; and retain eligible users in the primary calculations. Execute the notebook with locked uv.

> and one thing. please use simple vocabulary

The writer moved reusable calculations into `ltv_analysis.py` and used plain English in the notebook. The validator independently checked all 136 observations and tested the production steps, including the four-point minimum and zero floor. A locked uv run reproduced the CSV and plot byte for byte.

## Make every estimate easy to explain

> User request (condensed): Use a reasonable approach for each segment, explain every step and choice, write for readers who do not speak English as a first language, and keep functions simple and commented. Update the writer, rewrite the notebook, validate it, then update the HTML slides.

> Writer delegation (condensed): Remove hidden metadata and unexplained checks. Show why each forecast candidate was considered, where the starting value came from, and what changes if Aurora uses the observed instead of the adjusted value. Keep the six tasks, five-step baseline, and reproducible exports.

> and for function, please make variable name more understanding

The writer simplified the functions and used clearer names. The validator checked all 136 decisions, the five production steps, and the examples explaining how Aurora and Dune were estimated. A locked uv rerun reproduced the CSV and plot byte for byte.

## Show the evidence beside the forecast choice

> when you write these. I can't see the data in notebook. it's hard for me to check. you display nothinh

> Writer delegation (condensed): Put a small computed table beside the starting-day explanation. Show the observed and adjusted C values and the A/B counts and values used to check the starting days. Execute the notebook and verify the existing decisions are unchanged.

The validator independently checked the six displayed rows against the supplied data. A fresh locked uv run reproduced the saved table, and the decision CSV and plot were byte-for-byte unchanged.

## Show every day and use the observed starting value

> No I mean, can't you display C each segment D7 ~ D360 and other info in cell? Everytime you explain in notbook i don't see dataframe. you only display partly data such as C's Aurora and Dune.

> and why pick 120 ~ 180 for Aurora and 180 ~ 240 for Dune? did you explain?

> Writer delegation (condensed): Display all C and matching A/B days, explain why the close-up rows are shown, and apply the previously approved choice to start the growth forecast from C's observed average. Keep the separate company baseline and the non-decreasing rule for the final curve.

The validator checked both full evidence tables against the supplied data and confirmed that Aurora and Dune start from their observed C averages. A fresh locked uv run reproduced the decision CSV and plot byte for byte. Aurora's D360 recommendation is now 49.76; Dune's remains 44.38.
