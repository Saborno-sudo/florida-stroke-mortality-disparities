"""
Florida Stroke Mortality Disparities Analysis
CDC NVSS, 2022-2024

Author: Sabrina Akter
Date: November 26, 2026
Contact: sabrina127@usf.edu
Script: analyze_florida_stroke.py

Purpose:
    Analyze stroke mortality across all 67 Florida counties.
    Examine racial and sex disparities in mortality rates.
    Compare Pinellas County with statewide mortality rates.
    Generate reproducible statistical figures and a choropleth.

Data sources:
    CDC National Vital Statistics System (NVSS)
    United States Census Bureau county boundaries
"""

from pathlib import Path
from urllib.request import urlretrieve

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import geopandas as gpd


# ==========================================================
# SECTION 1: PROJECT CONFIGURATION
# ==========================================================

# Identify the main project directory.
BASE = Path(__file__).resolve().parent

# Locate the original CDC dataset.
DATA = BASE / "data" / "cdc_florida_stroke_2022_2024.csv"

# Support datasets located directly in the project folder.
if not DATA.exists():
    DATA = BASE / "cdc_florida_stroke_2022_2024.csv"

# Create a directory for generated figures.
OUT = BASE / "figures"
OUT.mkdir(exist_ok=True)

# Define the geographic identifier for Pinellas County.
PINELLAS_FIPS = "12103"

# Define consistent colors for the visualizations.
PINELLAS_COLOR = "#e76f51"
COUNTY_COLOR = "#497fa5"
STATE_COLOR = "#b3261e"
MAP_HIGHLIGHT = "#0057b8"


# ==========================================================
# SECTION 2: DATA LOADING AND CLEANING
# ==========================================================

def load_data() -> pd.DataFrame:
    """Load and clean the original CDC stroke mortality dataset."""

    # Verify that the dataset exists.
    if not DATA.exists():
        raise FileNotFoundError(
            f"CDC dataset not found: {DATA}"
        )

    # Read the CSV while preserving geographic identifiers.
    df = pd.read_csv(
        DATA,
        dtype={"LocationID": str},
        low_memory=False
    )

    # Convert mortality values to numeric data.
    # Suppressed or invalid values remain missing.
    df["rate"] = pd.to_numeric(
        df["Data_Value"],
        errors="coerce"
    )

    # Standardize geographic FIPS codes.
    df["fips"] = df["LocationID"].str.zfill(5)

    return df


def select_rates(
    df: pd.DataFrame,
    sex: str = "Overall",
    race: str = "Overall",
    level: str = "County"
) -> pd.DataFrame:
    """Select mortality rates for a demographic or geographic group."""

    # Create a Boolean filter for the requested population.
    mask = (
        (df["GeographicLevel"] == level)
        & (df["Stratification1"] == sex)
        & (df["Stratification2"] == race)
    )

    return df.loc[mask].copy()


# ==========================================================
# SECTION 3: COUNTY RANKINGS AND DISPARITY ANALYSIS
# ==========================================================

def county_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate county mortality rankings and demographic rate ratios."""

    # Begin with overall mortality rates for each county.
    summary = select_rates(df)[
        ["LocationDesc", "fips", "rate"]
    ].rename(
        columns={"rate": "overall_rate"}
    )

    # Define the demographic populations being analyzed.
    demographic_groups = [
        ("Male", "Overall", "male"),
        ("Female", "Overall", "female"),
        ("Overall", "Black", "black"),
        ("Overall", "White", "white"),
        ("Overall", "Hispanic", "hispanic")
    ]

    # Merge demographic mortality rates by county FIPS code.
    for sex, race, name in demographic_groups:

        subgroup = select_rates(
            df,
            sex=sex,
            race=race
        )[["fips", "rate"]]

        subgroup = subgroup.rename(
            columns={"rate": f"{name}_rate"}
        )

        summary = summary.merge(
            subgroup,
            on="fips",
            how="left",
            validate="one_to_one"
        )

    # Rank counties from highest to lowest mortality.
    summary["rank_highest"] = (
        summary["overall_rate"]
        .rank(
            ascending=False,
            method="min"
        )
        .astype("Int64")
    )

    # Define the demographic disparity comparisons.
    comparisons = [
        ("male", "female", "male_female"),
        ("black", "white", "black_white")
    ]

    for numerator, denominator, name in comparisons:

        # Replace zero denominators to prevent division errors.
        denominator_rate = summary[
            f"{denominator}_rate"
        ].replace(0, np.nan)

        # Calculate relative mortality disparities.
        summary[f"{name}_ratio"] = (
            summary[f"{numerator}_rate"]
            / denominator_rate
        )

        # Calculate absolute mortality rate differences.
        summary[f"{name}_difference"] = (
            summary[f"{numerator}_rate"]
            - summary[f"{denominator}_rate"]
        )

    # Return counties ordered by mortality ranking.
    return summary.sort_values("rank_highest")


# ==========================================================
# SECTION 4: FLORIDA COUNTY CHOROPLETH MAP
# ==========================================================

def draw_county_map(summary: pd.DataFrame) -> bool:
    """Generate a Florida county choropleth using GeoPandas.

    Geographic boundaries are obtained from the US Census
    Bureau. Pinellas County is outlined and labeled.
    """

    # Define the local geographic boundary file.
    boundary_file = BASE / "us_county_boundaries.zip"

    # Define the Census Bureau geographic data source.
    boundary_url = (
        "https://www2.census.gov/geo/tiger/GENZ2024/shp/"
        "cb_2024_us_county_500k.zip"
    )

    # Download geographic boundaries if not already available.
    if not boundary_file.exists():

        print("Downloading Census county boundaries...")

        temporary_file = BASE / "county_boundaries_download.zip"

        urlretrieve(
            boundary_url,
            temporary_file
        )

        temporary_file.replace(boundary_file)

        print("County boundaries downloaded successfully.")

    # Read geographic boundaries using GeoPandas.
    counties = gpd.read_file(boundary_file)

    # Select Florida using its state FIPS code.
    florida = counties.loc[
        counties["STATEFP"] == "12"
    ].copy()

    # Standardize geographic identifiers for merging.
    florida["fips"] = (
        florida["GEOID"]
        .astype(str)
        .str.zfill(5)
    )

    # Confirm that all 67 Florida counties are represented.
    if len(florida) != 67:

        raise ValueError(
            f"Expected 67 Florida counties, found {len(florida)}."
        )

    # Merge geographic boundaries with mortality data.
    florida = florida.merge(
        summary[["fips", "overall_rate"]],
        on="fips",
        how="left",
        validate="one_to_one"
    )

    # Use geographic coordinates for map annotations.
    florida = florida.to_crs(epsg=4326)

    # Create the choropleth figure.
    fig, ax = plt.subplots(figsize=(10, 10))

    # Color counties according to stroke mortality rates.
    florida.plot(
        column="overall_rate",
        cmap="YlOrRd",
        linewidth=0.5,
        edgecolor="#555555",
        legend=True,
        legend_kwds={
            "label": "Stroke deaths per 100,000",
            "shrink": 0.65
        },
        missing_kwds={
            "color": "lightgray",
            "label": "Missing data"
        },
        ax=ax
    )

    # Locate Pinellas County within the geographic dataset.
    pinellas = florida.loc[
        florida["fips"] == PINELLAS_FIPS
    ]

    if pinellas.empty:

        raise ValueError(
            "Pinellas County boundary was not found."
        )

    # Highlight Pinellas with a blue geographic outline.
    pinellas.boundary.plot(
        ax=ax,
        color=MAP_HIGHLIGHT,
        linewidth=3
    )

    # Identify a geographic point inside Pinellas County.
    point = (
        pinellas.geometry
        .representative_point()
        .iloc[0]
    )

    pinellas_rate = pinellas["overall_rate"].iloc[0]

    # Add a visible annotation with the mortality rate.
    ax.annotate(
        f"Pinellas County\nRate: {pinellas_rate:.1f}",
        xy=(point.x, point.y),
        xytext=(-85.5, 26.5),
        fontsize=11,
        fontweight="bold",
        color=MAP_HIGHLIGHT,
        arrowprops={
            "arrowstyle": "->",
            "color": MAP_HIGHLIGHT,
            "linewidth": 2
        }
    )

    # Add a descriptive figure title.
    ax.set_title(
        "Florida Stroke Mortality by County\n"
        "2022-2024 | Pinellas County Highlighted",
        fontsize=15,
        fontweight="bold"
    )

    # Remove unnecessary geographic axis labels.
    ax.set_axis_off()

    # Identify the data sources.
    fig.text(
        0.5,
        0.04,
        "Sources: CDC NVSS and US Census Bureau",
        ha="center",
        fontsize=9
    )

    # Save the completed choropleth.
    fig.savefig(
        OUT / "florida_county_choropleth.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    print("Florida county choropleth created successfully.")

    return True


# ==========================================================
# SECTION 5: STATISTICAL VISUALIZATIONS
# ==========================================================

def make_figures(
    summary: pd.DataFrame,
    df: pd.DataFrame
) -> None:
    """Generate mortality and disparity figures featuring Pinellas."""

    # Retrieve Florida's overall mortality rate.
    state_rate = float(
        select_rates(
            df,
            level="State"
        )["rate"].iloc[0]
    )

    # Retrieve Pinellas County's mortality statistics.
    pinellas = summary.loc[
        summary["fips"] == PINELLAS_FIPS
    ].iloc[0]

    # ------------------------------------------------------
    # FIGURE 1: FLORIDA COUNTY MORTALITY RANKINGS
    # ------------------------------------------------------

    # Remove missing overall rates and sort for plotting.
    ranked = summary.dropna(
        subset=["overall_rate"]
    ).sort_values("overall_rate")

    # Use orange for Pinellas and blue for other counties.
    colors = [
        PINELLAS_COLOR
        if fips == PINELLAS_FIPS
        else COUNTY_COLOR
        for fips in ranked["fips"]
    ]

    fig, ax = plt.subplots(figsize=(11, 15))

    # Plot county mortality rates.
    ax.barh(
        ranked["LocationDesc"],
        ranked["overall_rate"],
        color=colors
    )

    # Add the Florida mortality rate as a reference line.
    ax.axvline(
        state_rate,
        color=STATE_COLOR,
        linestyle="--",
        linewidth=2,
        label=f"Florida rate: {state_rate:.1f}"
    )

    # Emphasize the Pinellas County axis label.
    for label in ax.get_yticklabels():

        if label.get_text() == pinellas["LocationDesc"]:

            label.set_color(PINELLAS_COLOR)
            label.set_fontweight("bold")

    ax.set_xlabel(
        "Stroke deaths per 100,000"
    )

    ax.set_title(
        "Florida County Stroke Mortality Rankings\n"
        "2022-2024 | Pinellas County Highlighted",
        fontweight="bold"
    )

    ax.tick_params(
        axis="y",
        labelsize=7
    )

    ax.legend()

    fig.tight_layout()

    fig.savefig(
        OUT / "county_rankings.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    print("Figure 1 created: County rankings")

    # ------------------------------------------------------
    # FIGURE 2: PINELLAS COUNTY VS FLORIDA
    # ------------------------------------------------------

    # Define demographic groups and corresponding rates.
    groups = [
        "Overall",
        "Male",
        "Female",
        "White",
        "Black",
        "Hispanic"
    ]

    values = [
        pinellas["overall_rate"],
        pinellas["male_rate"],
        pinellas["female_rate"],
        pinellas["white_rate"],
        pinellas["black_rate"],
        pinellas["hispanic_rate"]
    ]

    fig, ax = plt.subplots(figsize=(10, 6))

    # Create the demographic comparison chart.
    bars = ax.bar(
        groups,
        values,
        color=[
            PINELLAS_COLOR,
            "#4b799a",
            "#4b799a",
            "#78a98c",
            "#b35c60",
            "#78a98c"
        ]
    )

    # Compare Pinellas subgroup rates with Florida overall.
    ax.axhline(
        state_rate,
        color=STATE_COLOR,
        linestyle="--",
        linewidth=2,
        label=f"Florida overall: {state_rate:.1f}"
    )

    # Display the numerical mortality rate above each bar.
    for bar, value in zip(bars, values):

        if pd.notna(value):

            ax.text(
                bar.get_x() + bar.get_width() / 2,
                value + 2,
                f"{value:.1f}",
                ha="center",
                fontsize=10
            )

        else:

            # Clearly identify unavailable mortality rates.
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                2,
                "N/A",
                ha="center"
            )

    # Set the axis range using available mortality values.
    valid_values = [
        value
        for value in values
        if pd.notna(value)
    ]

    ax.set_ylim(
        0,
        max(valid_values + [state_rate]) * 1.25
    )

    ax.set_ylabel(
        "Stroke deaths per 100,000"
    )

    ax.set_title(
        "Pinellas County Stroke Mortality by Subgroup\n"
        "Compared with Florida's Overall Mortality Rate",
        fontweight="bold"
    )

    ax.legend()

    fig.tight_layout()

    fig.savefig(
        OUT / "pinellas_vs_florida.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    print("Figure 2 created: Pinellas vs Florida")

    # ------------------------------------------------------
    # FIGURES 3 AND 4: SEX AND RACIAL DISPARITY RATIOS
    # ------------------------------------------------------

    # Define the disparity measures and output filenames.
    comparisons = [
        (
            "male_female_ratio",
            "Male / Female Mortality Rate Ratio",
            "sex_disparity_ratios.png"
        ),
        (
            "black_white_ratio",
            "Black / White Mortality Rate Ratio",
            "racial_disparity_ratios.png"
        )
    ]

    for column, title, filename in comparisons:

        # Select the 12 counties with the highest ratios.
        top_counties = summary.dropna(
            subset=[column]
        ).nlargest(
            12,
            column
        ).copy()

        # Always include Pinellas County for comparison.
        if PINELLAS_FIPS not in top_counties["fips"].values:

            pinellas_row = summary.loc[
                summary["fips"] == PINELLAS_FIPS
            ]

            top_counties = pd.concat(
                [top_counties, pinellas_row],
                ignore_index=True
            )

        # Sort ratios to improve chart readability.
        top_counties = top_counties.sort_values(column)

        # Highlight Pinellas using a distinct color.
        colors = [
            PINELLAS_COLOR
            if fips == PINELLAS_FIPS
            else COUNTY_COLOR
            for fips in top_counties["fips"]
        ]

        fig, ax = plt.subplots(figsize=(10, 7))

        # Use zero-width bars only as placeholders for missing
        # ratios. Missing values are explicitly labeled N/A.
        plot_values = top_counties[column].fillna(0)

        bars = ax.barh(
            top_counties["LocationDesc"],
            plot_values,
            color=colors
        )

        # A ratio of one indicates equal mortality rates.
        ax.axvline(
            1,
            color="#333333",
            linestyle="--",
            linewidth=1.5,
            label="Equal mortality rates"
        )

        # Display the numerical disparity ratio.
        for bar, value in zip(
            bars,
            top_counties[column]
        ):

            if pd.notna(value):

                label = f"{value:.2f}"
                position = value + 0.03

            else:

                label = "N/A"
                position = 0.03

            ax.text(
                position,
                bar.get_y() + bar.get_height() / 2,
                label,
                va="center",
                fontsize=9
            )

        # Emphasize the Pinellas County label.
        for label in ax.get_yticklabels():

            if label.get_text() == pinellas["LocationDesc"]:

                label.set_color(PINELLAS_COLOR)
                label.set_fontweight("bold")

        # Leave enough space for the numerical labels.
        ax.set_xlim(
            0,
            max(1, plot_values.max()) * 1.25
        )

        ax.set_xlabel(
            "Rate ratio (1 = equal mortality rates)"
        )

        ax.set_title(
            f"{title}\n"
            "Top 12 Counties with Pinellas County Included",
            fontweight="bold"
        )

        ax.legend()

        fig.tight_layout()

        fig.savefig(
            OUT / filename,
            dpi=300,
            bbox_inches="tight"
        )

        plt.close(fig)

        print(f"Disparity figure created: {filename}")


# ==========================================================
# SECTION 6: MAIN PROGRAM
# ==========================================================

def main() -> None:
    """Execute the complete Florida stroke mortality analysis."""

    print("=" * 60)
    print("FLORIDA STROKE MORTALITY DISPARITIES")
    print("CDC NVSS DATA: 2022-2024")
    print("PRIMARY FOCUS: PINELLAS COUNTY")
    print("=" * 60)

    # ------------------------------------------------------
    # STEP 1: LOAD AND CLEAN DATA
    # ------------------------------------------------------

    print("\nSTEP 1: Loading CDC dataset...")

    df = load_data()

    print(f"Records loaded: {len(df):,}")

    # ------------------------------------------------------
    # STEP 2: ANALYZE COUNTY MORTALITY
    # ------------------------------------------------------

    print("\nSTEP 2: Analyzing Florida counties...")

    summary = county_summary(df)

    print(f"Counties analyzed: {len(summary)}")

    # Verify that the analysis contains all Florida counties.
    if len(summary) != 67:

        raise ValueError(
            f"Expected 67 counties, found {len(summary)}."
        )

    # ------------------------------------------------------
    # STEP 3: EXPORT THE COUNTY SUMMARY
    # ------------------------------------------------------

    print("\nSTEP 3: Saving county summary...")

    summary_path = (
        DATA.parent / "florida_county_summary.csv"
    )

    summary.to_csv(
        summary_path,
        index=False
    )

    # ------------------------------------------------------
    # STEP 4: GENERATE STATISTICAL FIGURES
    # ------------------------------------------------------

    print("\nSTEP 4: Creating statistical figures...")

    make_figures(
        summary,
        df
    )

    # ------------------------------------------------------
    # STEP 5: GENERATE THE CHOROPLETH MAP
    # ------------------------------------------------------

    print("\nSTEP 5: Creating Florida county map...")

    choropleth_created = draw_county_map(summary)

    # ------------------------------------------------------
    # STEP 6: CALCULATE AND DISPLAY MAIN FINDINGS
    # ------------------------------------------------------

    pinellas = summary.loc[
        summary["fips"] == PINELLAS_FIPS
    ].iloc[0]

    state_rate = float(
        select_rates(
            df,
            level="State"
        )["rate"].iloc[0]
    )

    # Calculate the percentage difference from Florida.
    percentage_difference = (
        (pinellas["overall_rate"] - state_rate)
        / state_rate
    ) * 100

    print("\n" + "=" * 60)
    print("FINAL ANALYSIS RESULTS")
    print("=" * 60)

    print(
        f"Florida counties: {len(summary)}"
    )

    print(
        f"Florida mortality rate: {state_rate:.1f}"
    )

    print(
        f"Pinellas mortality rate: "
        f"{pinellas['overall_rate']:.1f}"
    )

    print(
        f"Pinellas county rank: "
        f"{pinellas['rank_highest']}"
    )

    print(
        f"Pinellas male/female ratio: "
        f"{pinellas['male_female_ratio']:.2f}"
    )

    print(
        f"Pinellas Black/White ratio: "
        f"{pinellas['black_white_ratio']:.2f}"
    )

    print(
        f"Pinellas percentage difference from Florida: "
        f"{percentage_difference:.1f}%"
    )

    print(
        f"Choropleth created: {choropleth_created}"
    )

    # Report missing subgroup ratios transparently.
    print("\nMissing subgroup ratios:")

    print(
        summary[
            [
                "male_female_ratio",
                "black_white_ratio"
            ]
        ].isna().sum()
    )

    # Verify that all five expected figures were generated.
    expected_figures = [
        "county_rankings.png",
        "pinellas_vs_florida.png",
        "sex_disparity_ratios.png",
        "racial_disparity_ratios.png",
        "florida_county_choropleth.png"
    ]

    print("\nGenerated figures:")

    for filename in expected_figures:

        figure_path = OUT / filename

        if not figure_path.exists():

            raise FileNotFoundError(
                f"Expected figure missing: {filename}"
            )

        print(f"  Created: {filename}")

    print(f"\nSummary saved to: {summary_path}")
    print(f"Figures saved to: {OUT}")

    print("\nANALYSIS COMPLETED SUCCESSFULLY")
    print("=" * 60)


# Execute the main function when the script is run directly.
if __name__ == "__main__":
    main()
