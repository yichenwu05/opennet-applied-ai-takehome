"""Calculations and plot for the Market C VTD notebook."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D


DAYS = (7, 14, 20, 30, 40, 50, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330, 360)
MIN_FTD = 500


def load_inputs(folder):
    folder = Path(folder)
    users = pd.read_parquet(folder / "market_c_user_level.parquet").set_index("user_id")
    references = pd.read_parquet(folder / "markets_ab_reference_curves.parquet")
    references = references.rename(columns={"horizon_days": "day"})
    assert users.index.is_unique and users.index.notna().all(), "Invalid or repeated C user ID"
    assert users["segment"].notna().all() and users["segment"].nunique() == 8, "Expected 8 C segments"
    maturity = users["days_observed"]
    assert np.isfinite(maturity).all() and maturity.ge(0).all(), "Invalid days_observed"
    assert set(references["market"]) == {"A", "B"}, "Expected markets A and B"
    assert not references.duplicated(["segment", "market", "day"]).any(), "Repeated A/B day"
    reference_days = references.groupby(["segment", "market"])["day"].agg(set)
    assert reference_days.map(lambda days: days == set(DAYS)).all(), "Incomplete A/B horizon grid"
    value_types = references["value_type"]
    values = references["vtd"]
    assert values.isna().equals(value_types.isna()), "A/B value and value type disagree"
    assert np.isfinite(values.dropna()).all(), "Non-finite A/B value"
    assert set(value_types.dropna()) <= {"observed", "extrapolated"}, "Unknown A/B value type"
    counts = references.loc[value_types.eq("observed"), "ftd_count"]
    assert counts.ge(0).all(), "Missing or negative count for an A/B observation"

    references["supported"] = value_types.eq("observed") & references["ftd_count"].ge(MIN_FTD)
    # Missing aliases have no key. A present alias can have no supported points.
    reference_curves = {}
    for key, curve in references.groupby(["segment", "market"]):
        reference_curves[key] = curve.set_index("day").sort_index()
    return users, reference_curves


def observed_curves(users):
    """Step 1: count and average users only after they reach the day."""
    day_results = {}
    for day in DAYS:
        # Younger users may have values in this column, but did not reach this day.
        eligible_users = users.loc[users["days_observed"].ge(day)]
        value_column = f"vtd_d{day}"
        assert np.isfinite(eligible_users[value_column]).all(), f"D{day}: invalid eligible C VTD"
        values_by_segment = eligible_users.groupby("segment")[value_column]
        day_results[day] = values_by_segment.agg(ftd_count="size", observed_vtd="mean")

    segments = sorted(users["segment"].unique())
    grid = pd.MultiIndex.from_product([segments, DAYS], names=["segment", "day"])
    observed_means = pd.concat(day_results, names=["day", "segment"]).swaplevel().reindex(grid)
    observed_means["ftd_count"] = observed_means["ftd_count"].fillna(0).astype(int)
    observed_means["supported"] = observed_means["ftd_count"].ge(MIN_FTD)
    counts = observed_means["ftd_count"].unstack("day")
    assert counts.diff(axis=1).iloc[:, 1:].le(0).all().all(), "C counts rose with required maturity"
    assert observed_means["observed_vtd"].isna().equals(observed_means["ftd_count"].eq(0)), \
        "C mean/count mismatch"
    return observed_means


def adjusted_history(history):
    """Step 2: keep the highest supported mean so far, leaving raw means alone."""
    supported_means = history["observed_vtd"].where(history["supported"])
    return supported_means.cummax()


def production_baseline(history):
    """Steps 2–5: reproduce the production-style comparison for one segment."""
    adjusted_values = adjusted_history(history).reindex(DAYS)
    supported_points = adjusted_values.dropna()
    line_tail = pd.Series(np.nan, index=adjusted_values.index)
    # Step 3: day spacing matters. Fit against day numbers, not row positions.
    if len(supported_points) >= 4:
        slope, intercept = np.polyfit(supported_points.index, supported_points, deg=1)
        # Step 4: predict only after the last supported day. Floor predictions at zero.
        later_days = line_tail.index[line_tail.index > supported_points.index[-1]]
        line_tail.loc[later_days] = np.maximum(0, slope * later_days + intercept)
    # Step 5: keep the curve from falling, without filling any gaps.
    baseline = adjusted_values.combine_first(line_tail).cummax()
    return pd.DataFrame({"adjusted_history": adjusted_values, "line_tail": line_tail, "baseline": baseline})


def add_reference_growth(observed_starting_value, reference_curve, starting_day):
    reference_starting_value = reference_curve.at[starting_day, "vtd"]
    reference_growth = reference_curve["vtd"] - reference_starting_value
    return observed_starting_value + reference_growth


def same_user_growth(users, starting_day, target_day):
    """Use the same group on both days so a change in the group cannot drive growth."""
    eligible_users = users.loc[users["days_observed"].ge(target_day)]
    growth = eligible_users[f"vtd_d{target_day}"] - eligible_users[f"vtd_d{starting_day}"]
    return growth.mean()


def sensitivity_test(users, observed_means, test_days):
    omitted_users = {}
    for segment, day in test_days.items():
        eligible = users["segment"].eq(segment) & users["days_observed"].ge(day)
        eligible_values = users.loc[eligible, f"vtd_d{day}"].sort_index()
        assert len(eligible_values) > 1, f"{segment} D{day}: need two users for the omission test"
        # The greatest distance from the mean gives the largest one-user change.
        distances = (eligible_values - eligible_values.mean()).abs()
        omitted_users[segment] = distances.idxmax()
    without_one = observed_curves(users.drop(index=list(omitted_users.values())))
    test_rows = list(test_days.items())
    comparison = observed_means.loc[test_rows, ["ftd_count", "observed_vtd"]].copy()
    comparison["without_one"] = without_one.loc[test_rows, "observed_vtd"]
    comparison["change"] = comparison["without_one"] - comparison["observed_vtd"]
    return without_one, omitted_users, comparison


def build_decisions(observed_means, reference_curves, plans):
    """Apply the explicitly chosen history end and optional reference for each segment."""
    decisions = observed_means.copy()
    decisions["recommended_vtd"] = np.nan
    decisions["method"] = "Unavailable"
    decisions["reason"] = ""
    for segment, (last_history_day, market, note) in plans.items():
        history = observed_means.loc[segment]
        for day, point in history.iterrows():
            if point["supported"]:
                status = "500+ C FTDs; C point not chosen"
            elif point["ftd_count"]:
                status = "C below 500 FTDs"
            else:
                status = "No C user reached this day"
            decisions.at[(segment, day), "reason"] = f"{status}. {note}".strip()
        if last_history_day is None:
            continue

        kept_history = history.loc[:last_history_day]
        kept_history = kept_history.loc[kept_history["supported"], "observed_vtd"]
        for day, observed_value in kept_history.items():
            decisions.at[(segment, day), "recommended_vtd"] = observed_value
            decisions.at[(segment, day), "method"] = "C history"
            decisions.at[(segment, day), "reason"] = "500+ C FTDs."
        if market is None:
            continue

        reference_curve = reference_curves[segment, market]
        assert reference_curve.at[last_history_day, "supported"], f"{segment}: unsupported reference start"
        observed_starting_value = kept_history.at[last_history_day]
        forecast = add_reference_growth(observed_starting_value, reference_curve, last_history_day)
        for day, value in forecast.loc[forecast.index > last_history_day].dropna().items():
            if reference_curve.at[day, "supported"]:
                source = "observed"
            elif reference_curve.at[day, "value_type"] == "extrapolated":
                source = "extrapolated"
            else:
                continue
            key = (segment, day)
            decisions.at[key, "recommended_vtd"] = value
            decisions.at[key, "method"] = f"C + {market} {source} growth"
            decisions.at[key, "reason"] += f" Add {market} growth from D{last_history_day} ({source} at D{day})."
    # Check the selected history and forecasts together, without filling blanks.
    selected_values = decisions["recommended_vtd"]
    published_values = selected_values.groupby(level="segment").cummax()
    decisions.loc[published_values.gt(selected_values), "reason"] += " Kept the earlier high."
    decisions["recommended_vtd"] = published_values
    return decisions


def check_decisions(decisions, reference_curves):
    segments = sorted(decisions.index.unique("segment"))
    grid = pd.MultiIndex.from_product([segments, DAYS], names=["segment", "day"])
    assert len(decisions) == 136 and decisions.index.equals(grid), "Expected the ordered 8 × 17 grid"
    assert decisions["reason"].str.len().gt(0).all(), "Missing decision reason"
    gaps = decisions["method"].eq("Unavailable")
    history_rows = decisions["method"].eq("C history")
    assert decisions.loc[history_rows, "supported"].all(), "C history with fewer than 500 FTDs"
    growth_rows = decisions.loc[~(gaps | history_rows), "method"]
    for (segment, day), method in growth_rows.items():
        _, _, market, source, _ = method.split()
        reference_curve = reference_curves[segment, market]
        matches_source = (source == "observed" and reference_curve.at[day, "supported"]) or (
            source == "extrapolated" and reference_curve.at[day, "value_type"] == "extrapolated"
        )
        assert matches_source, f"{segment} D{day}: reference source does not match {method}"
    for column in ("recommended_vtd", "sensitivity_without_one"):
        values = decisions[column].dropna()
        assert decisions[column].isna().equals(gaps), f"{column}: values and blank days disagree"
        assert np.isfinite(values).all(), f"{column}: non-finite value"
        assert values.groupby(level="segment").diff().dropna().ge(0).all(), f"{column}: curve falls"


def plot_curves(decisions, reference_curves):
    """Plot the exact export values, keeping missing values as gaps."""
    colors = {"C": "0.35", "A": "tab:orange", "B": "tab:green"}
    figure, axes = plt.subplots(2, 4, figsize=(16, 7), sharex=True)
    for (segment, curve), axis in zip(decisions.groupby(level="segment"), axes.flat, strict=True):
        curve = curve.droplevel("segment")
        observations = {"C": (curve["observed_vtd"], curve["supported"])}
        for market in ("A", "B"):
            reference = reference_curves.get((segment, market))
            if reference is not None:
                axis.plot(reference.index, reference["vtd"], "--", lw=1.15, color=colors[market])
                observed_values = reference["vtd"].where(reference["value_type"].eq("observed"))
                observations[market] = (observed_values, reference["supported"])
        for market, (values, supported) in observations.items():
            for has_support in (True, False):
                points = values.loc[supported.eq(has_support)].dropna()
                color = colors[market]
                axis.scatter(points.index, points, s=18, edgecolors=color,
                             facecolors=color if has_support else "none", linewidths=1, zorder=3)
        axis.plot(curve.index, curve["recommended_vtd"], lw=2.2, color="tab:blue", label="Recommended C")
        axis.axhline(0, color="0.8", lw=0.8)
        axis.set_title(segment.removeprefix("segment_").title())
        axis.set_xticks([7, 90, 180, 270, 360])

    legend = [
        Line2D([], [], lw=2.2, color="tab:blue", label="Recommended C"),
        Line2D([], [], lw=1.15, linestyle="--", color="0.5", label="Supplied A/B curve"),
    ]
    for market, color in colors.items():
        for support, face in [("500+ FTDs", color), ("under 500", "none")]:
            legend.append(Line2D([], [], marker="o", linestyle="none", markersize=5,
                                 markeredgecolor=color, markerfacecolor=face,
                                 label=f"{market} observed: {support}"))
    figure.legend(handles=legend, loc="lower center", ncols=4, frameon=False)
    figure.supxlabel("Days since FTD", y=0.095)
    figure.supylabel("Cumulative VTD per FTD")
    figure.tight_layout(rect=(0, 0.13, 1, 1))
    return figure
