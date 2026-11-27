# Florida Stroke Mortality Disparities (2022–2024)

**Author:** Sabrina Akter  
**Institution:** University of South Florida (USF)  
**Contact:** sabrina127@usf.edu  
**Last Updated:** November 26, 2026

## Project Overview

This project examines stroke mortality across all 67 Florida counties, with a particular focus on Pinellas County. Python is used to process public health data, calculate mortality rankings, identify demographic disparities, and generate statistical and geographic visualizations.

## Research Question

How do stroke mortality rates vary across Florida's 67 counties, and what sex and racial/ethnic disparities are visible in Pinellas County?

## Research Objectives

- Analyze stroke mortality across all 67 Florida counties.
- Rank counties according to overall mortality rates.
- Compare Pinellas County with Florida's overall mortality rate.
- Examine sex and racial disparities using mortality rate ratios.
- Generate a geographic choropleth of county mortality rates.
- Highlight Pinellas County in every visualization.

## Data Source

CDC National Vital Statistics System (NVSS):

*Stroke Mortality Data Among US Adults (35+) by State/Territory and County – 2022–2024.*

The dataset represents a three-year average labeled `Year=2023`, rather than three independent annual observations.

County estimates are age-adjusted and spatially smoothed. The Florida statewide estimate is age-adjusted but not spatially smoothed. Comparisons should therefore be interpreted cautiously.

Geographic county boundaries are obtained from the United States Census Bureau's 2024 Cartographic Boundary Files.

## Methodology

The Python analysis includes the following steps:

1. Load and clean the original CDC dataset.
2. Convert mortality rates to numeric values.
3. Standardize county FIPS identifiers.
4. Extract overall and demographic mortality rates.
5. Merge subgroup records by county.
6. Rank Florida counties by overall mortality.
7. Calculate demographic mortality rate ratios.
8. Calculate absolute mortality rate differences.
9. Generate statistical visualizations.
10. Create a geographic choropleth using GeoPandas.
11. Export the processed county summary as a CSV file.

Suppressed and non-numeric mortality rates are treated as missing values. No missing mortality rates are imputed.

## Technologies Used

- Python
- Pandas
- NumPy
- Matplotlib
- GeoPandas
- PyCharm
- GitHub

## Installation and Execution

Open the project directory in PyCharm or a terminal.

Install the required Python packages:

```bash
python -m pip install -r requirements.txt
```

Run the analysis:

```bash
python analyze_florida_stroke.py
```

The first execution downloads county boundary data from the US Census Bureau if the boundary file is not already available.

An internet connection is required for the initial download.

All generated figures are automatically saved in the `figures/` directory.

## Key Findings

| Measure | Result |
|---|---:|
| CDC records analyzed | 1,632 |
| Florida counties analyzed | 67 |
| Florida overall mortality rate | 88.0 |
| Pinellas overall mortality rate | 66.4 |
| Pinellas county rank (1 = highest) | 60 of 67 |
| Pinellas difference from Florida | 24.5% lower |
| Pinellas male/female rate ratio | 1.09 |
| Pinellas Black/White rate ratio | 1.70 |

All mortality rates are expressed as deaths per 100,000 adults aged 35 and older.

## Data Visualizations

### Figure 1: Florida County Mortality Rankings

This figure ranks Florida counties according to overall stroke mortality. Pinellas County is highlighted in orange, and the dashed red reference line represents Florida's overall mortality rate.

![Florida County Mortality Rankings](figures/county_rankings.png)

### Figure 2: Pinellas County vs Florida

This figure compares demographic mortality rates within Pinellas County against Florida's overall mortality rate of 88.0 per 100,000.

![Pinellas County vs Florida](figures/pinellas_vs_florida.png)

### Figure 3: Sex Disparities

This figure displays counties with the highest male-to-female mortality rate ratios, with Pinellas County included for comparison.

Pinellas County has a male-to-female mortality rate ratio of 1.09, indicating approximately 9% higher mortality among males.

![Sex Disparity Ratios](figures/sex_disparity_ratios.png)

### Figure 4: Racial Disparities

This figure displays counties with the highest Black-to-White mortality rate ratios, with Pinellas County included for comparison.

Pinellas County has a Black-to-White mortality rate ratio of 1.70, indicating approximately 70% higher mortality among the Black population compared with the White population.

![Racial Disparity Ratios](figures/racial_disparity_ratios.png)

### Figure 5: Florida County Choropleth

This geographic visualization uses actual county boundaries to display stroke mortality rates across Florida.

Pinellas County is outlined in blue and labeled with its mortality rate of 66.4 per 100,000.

![Florida County Choropleth](figures/florida_county_choropleth.png)

## Rate Ratio Interpretation

Rate ratio = Group A mortality rate / Group B mortality rate.

- A ratio of 1.00 indicates equal mortality rates.
- A ratio greater than 1.00 indicates higher mortality in Group A.
- A ratio less than 1.00 indicates lower mortality in Group A.

Absolute rate difference = Group A mortality rate minus Group B mortality rate.

## Discussion

Pinellas County demonstrates a lower overall stroke mortality rate than Florida's statewide rate. However, demographic disparities remain visible within the county.

The Black-to-White mortality rate ratio indicates a larger relative disparity than the male-to-female mortality rate ratio in Pinellas County.

These findings demonstrate why overall county mortality rates alone may not adequately describe differences among demographic populations.

The results support the importance of examining both geographic and demographic patterns in public health surveillance.

## Limitations

- The analysis uses ecological population-level data rather than individual patient records.
- The results are descriptive and do not establish causation.
- Statistical significance testing was not performed.
- County estimates are spatially smoothed, while the statewide estimate is not.
- Suppressed or missing values are not imputed.
- One county has a missing Black-to-White mortality rate ratio.
- Subgroup estimates may have different levels of statistical precision.
- Social determinants of health and other potential confounding variables were not directly analyzed.
- Florida's overall reference rate is not a separate statewide benchmark for each demographic subgroup.

## Project Structure

```text
florida-stroke-mortality-disparities/
│
├── analyze_florida_stroke.py
├── cdc_florida_stroke_2022_2024.csv
├── florida_county_summary.csv
├── requirements.txt
├── README.md
├── LICENSE
│
└── figures/
    ├── county_rankings.png
    ├── pinellas_vs_florida.png
    ├── sex_disparity_ratios.png
    ├── racial_disparity_ratios.png
    └── florida_county_choropleth.png
```

The Census county boundary ZIP file is downloaded automatically when needed.

## Troubleshooting

- ModuleNotFoundError: Install the required packages using the active Python interpreter.
- FileNotFoundError: Confirm that the original CDC CSV is located in the project directory or its data subdirectory.
- County boundary download error: Check the internet connection and Census Bureau download availability.
- Missing demographic ratios: Missing or suppressed CDC values are intentionally excluded from relevant comparisons.
- Outdated figures: Rerun the Python script and reopen the images from the figures directory.

## Conclusion

Stroke mortality varies across Florida's 67 counties. Although Pinellas County has an overall mortality rate below Florida's statewide rate, sex and racial disparities remain evident.

The combination of Python-based data processing, demographic comparisons, county rankings, and geographic visualization provides a reproducible approach to examining population-level stroke mortality disparities.

## References

- Centers for Disease Control and Prevention (CDC). National Vital Statistics System (NVSS). Stroke Mortality Data Among US Adults (35+) by State/Territory and County, 2022–2024.
- United States Census Bureau. 2024 Cartographic Boundary Files.
- Pandas documentation: https://pandas.pydata.org/docs/
- Matplotlib documentation: https://matplotlib.org/
- GeoPandas documentation: https://geopandas.org/

## Data Privacy

This project uses publicly available, aggregated population-level data. No individual patient records, private credentials, or personally identifiable patient information are included.

## License

MIT License. See the LICENSE file for details.

The original public datasets remain subject to their respective source and government usage terms.
