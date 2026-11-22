# Florida Stroke Mortality Disparities (2022–2024)

**Research question:** How do stroke mortality rates vary across Florida's 67 counties, and what sex and racial/ethnic disparities are visible in Pinellas County and statewide?

## Data and methods
Source: CDC, *Stroke Mortality Data Among US Adults (35+) by State/Territory and County – 2022–2024* (NVSS). The file is a three-year average labeled `Year=2023`; it is **not** three independent annual observations. County estimates are age-adjusted and spatially smoothed; the Florida state estimate is age-adjusted but not spatially smoothed, so comparisons require caution.

The repository includes the Florida subset of the supplied public CDC CSV, including 67 counties and Florida statewide records. All values represent deaths per 100,000 adults age 35+. The program converts suppressed/non-numeric rates to missing values; it does not replace or impute them.

## Run
1. Extract the ZIP and open the project directory in PyCharm or a terminal.
2. Install packages: `python -m pip install -r requirements.txt`.
3. Run: `python analyze_florida_stroke.py`.
4. Review `data/florida_county_summary.csv` and PNG charts in `figures/`.

**Script:** `analyze_florida_stroke.py` loads/cleans data, merges subgroup rows, ranks counties, calculates rate differences and ratios, creates charts and maps. There are no credentials or patient records.

## Choropleth dependency
For true county polygons, the script uses the `UScounties.shp` geometry distributed with the optional `basemap-data` Python package, plus `pyshp`. If unavailable, the script explicitly creates a **county centroid map** instead, never mislabeled as a choropleth. The submitted figures include a pre-rendered true county choropleth.

## Findings (from supplied data)
- Counties represented: **67**.
- Florida overall: **88.0** per 100,000; Pinellas: **66.4**, rank **60** of 67 (1 = highest).
- Pinellas male/female ratio: **1.09**; Black/White ratio: **1.70**.
- Rate ratio = group A rate / group B rate. Difference = group A rate − group B rate (deaths per 100,000).

## Interpretation and limitations
Rates are ecological, smoothed population estimates, not individual risk or causal evidence. Differences are descriptive, **not statistical significance tests**. Suppressed subgroups have missing ratios and are excluded from relevant comparisons. Subgroup rates are age-adjusted and may not aggregate to overall rates. Small populations, differing subgroup precision, geography, and social determinants may affect apparent disparities. Florida reference rate and county rates use different smoothing methods.

## Troubleshooting
- `ModuleNotFoundError`: install requirements using the active PyCharm interpreter.
- `FileNotFoundError`: run the script without moving the `data/` folder.
- Missing choropleth: install `basemap-data` and `pyshp`, then rerun; a centroid fallback will be saved otherwise.
- Missing bars/ratios: CDC suppressed or missing values are intentionally not imputed.

## Submission
Upload the extracted repository contents to GitHub under **florida-stroke-mortality-disparities**, then submit the repository URL to Canvas. Submit the companion PDF poster separately. The author and contact details are included in the project files.

## License
MIT (see `LICENSE`). Data are publicly released by CDC; original data source and applicable government usage terms remain separate from this software license.
