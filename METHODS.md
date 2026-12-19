# Data and notebook guide

Future Fields scores crop suitability in the Four Corners states under a historical baseline and two mid-century climate scenarios. The source products use different reference periods. Their individual date ranges are listed under [Climate scenarios](#climate-scenarios).

[Project overview](README.md) · [Illustrated report](https://jqwhite.github.io/future_fields/) · [Scoring rules](#score-calculations) · [Data sources](#data-sources)

## Jupyter notebooks

The notebooks below are grouped by task, from preparing the field and crop data through scoring and mapping. Exploratory work is in [extras/](extras/).

| Notebook | Purpose |
| --- | --- |
| [CSB_state_extraction_all_states](notebooks/CSB_state_extraction_all_states.ipynb) | Extract USDA field boundaries by state or territory. |
| [CSB_state_extraction_four_corners](notebooks/CSB_state_extraction_four_corners.ipynb) | Extract Arizona, Colorado, New Mexico, and Utah fields for regional analysis. |
| [CSB_geobalanced_sample](notebooks/CSB_geobalanced_sample.ipynb) | Draw the geographically balanced field sample. |
| [EcoCrop_feature_names](notebooks/EcoCrop_feature_names.ipynb) | Look up crop-trait variables and their definitions. |
| [EcoCrop_USDA_plant_hardiness_scrape](notebooks/EcoCrop_USDA_plant_hardiness_scrape.ipynb) | Add USDA hardiness information to the EcoCrop records. |
| [EcoCrop_DataCleaningCombined](notebooks/EcoCrop_DataCleaningCombined.ipynb) | Combine the EcoCrop sources, clean the traits, and write the crop dataset. |
| [CDL_to_ecocrop_crop_code_translator](notebooks/CDL_to_ecocrop_crop_code_translator.ipynb) | Map USDA Cropland Data Layer codes to plausible EcoCrop species. |
| [LOCA_variables](notebooks/LOCA_variables.ipynb) | Inspect and clean the names of LOCA climate variables. |
| [Scores_soil_pH](notebooks/Scores_soil_pH.ipynb) | Compare mean field pH with crop tolerance ranges. |
| [Scores_climate_zone](notebooks/Scores_climate_zone.ipynb) | Compare field and crop climate zones. |
| [Scores_usda_hardiness_zone](notebooks/Scores_usda_hardiness_zone.ipynb) | Score winter hardiness by field and scenario. |
| [Scores_photoperiod](notebooks/Scores_photoperiod.ipynb) | Compare crop sunlight requirements with the growing season. |
| [Scores_temperature](notebooks/Scores_temperature.ipynb) | Compare field temperatures with crop tolerances. |
| [Scores_precipitation](notebooks/Scores_precipitation.ipynb) | Compare rainfall with crop water requirements. |
| [Scores_overall_analysis_and_maps](notebooks/Scores_overall_analysis_and_maps.ipynb) | Combine the six scores, compare crop sets and scenarios, plot distributions, and generate the maps. |

## System requirements

The analysis uses Python and Jupyter with xarray, rioxarray, Dask, dask-geopandas, netCDF4, pandas, GeoPandas, Altair, Matplotlib, Shapely, rasterio, and Folium. [requirements.txt](requirements.txt) records package versions, builds, and channels from the author’s Conda environment. It is a `conda list` snapshot for reference.

Open the notebooks in [notebooks/](notebooks/) so their relative paths resolve from that directory. The repository includes [sample field data](data/fields/), [crop data](data/crops/), and [saved score matrices](data/scores/). Some cells reference larger source downloads or intermediate files, including paths under `../datasets/` from the original working environment. See the [data sources](#data-sources) before rerunning those steps. To read the report offline, open [docs/index.html](docs/index.html) in a browser from a checkout of the repository.

The [interactive map](https://jqwhite.github.io/future_fields/map/) uses the Folium HTML export from the analysis notebook. To unpack an original Folium export before applying the score correction, run `python3 scripts/prepare_web_map.py path/to/FutureFields_Crop_Suitability_Assessment.html` from the repository root. The map fetches field locations, boundaries, and scores as needed. To preview the map and video locally, run `python3 -m http.server --directory docs` and open `http://localhost:8000/`.

## Data sources

* **Agricultural field data (Crop Sequence Boundaries):** The [Crop Sequence Boundary](https://www.nass.usda.gov/Research_and_Science/Crop-Sequence-Boundaries/) file for the 2016-2023 growing seasons from the [National Agricultural Statistics Service](https://www.nass.usda.gov/) [5.6 GB ZIP file](https://www.nass.usda.gov/Research_and_Science/Crop-Sequence-Boundaries/datasets/NationalCSB_2016-2023_rev23.zip).  This dataset contains field location, shape, and attributes for agricultural fields in the Continental United States [1].

* **Crop characteristics data (EcoCrop):** The [EcoCrop Crop Database](https://gaez.fao.org/pages/ecocrop) [2–4].  The version for this study was combined from two sources: [EcoCrop-ScrapeR](https://github.com/supersistence/EcoCrop-ScrapeR) and [OpenClim](https://github.com/OpenCLIM/ecocrop) [2,3]. USDA plant hardiness zone data was scraped from the [Plants for a Future](https://pfaf.org/user/plantsearch.aspx) database [5]. The combined, cleaned, imputed dataset used for [Future Fields](https://github.com/jqwhite/future_fields/) is available as [EcoCrop_Complete.csv](data/crops/EcoCrop_Complete.csv).

* **Climate Zone Data:** [High-resolution (1 km) Köppen-Geiger maps for 1901–2099](https://figshare.com/articles/dataset/High-resolution_1_km_K_ppen-Geiger_maps_for_1901_2099_based_on_constrained_CMIP6_projections/21789074/1) based on constrained CMIP6 projections [90 MB ZIP file](https://figshare.com/ndownloader/articles/21789074/versions/1) [6].

* **USDA Plant Hardiness Zone Data:**  Hardiness zone data for fields is from Climate Toolbox [Climate Mapper](https://climatetoolbox.org/tool/Climate-Mapper) datasets for recent and mid-century climate scenarios [7].  Hardiness zone data for crops were scraped from the [Plants for a Future](https://pfaf.org/user/plantsearch.aspx) database [5].

* **Climate data for temperature and growing season:** [The  Localized Constructed Analogs (LOCA) Derived Variables](https://atlas.globalchange.gov/pages/nca4archive) from the [4th National Climate Assessment](https://atlas.globalchange.gov/pages/nca4archive) [2.8 GB ZIP file](https://downloads.globalchange.gov/scenarios/LOCA_data_all.tar.gz) [8,9].

* **Climate data for spring and summer temperature and precipitation:** The Climate Toolbox [Climate Mapper](https://climatetoolbox.org/tool/Climate-Mapper) datasets for mean and minimum summer temperatures, minimum annual temperatures, and March–May and June–August precipitation totals for historical and mid-century climate scenarios [7].

* **Crop translator:** A translation file of Cropland Data Layer / Crop Sequence Boundary crop codes to likely EcoCrop species: [cdl_to_ecocrop_code_translator.csv](data/crops/cdl_to_ecocrop_code_translator.csv)

* **Climate zone translator:** A translation file from Köppen-Geiger Climate Zones (Climate Model) to Trewartha Climate Zones (EcoCrop): [trewartha_to_koppen_geiger.txt](data/zones/koppen_geiger/trewartha_to_koppen_geiger.txt).

* **Elevation:** Digital Elevation Model from the [PRISM Climate Group](https://prism.oregonstate.edu/downloads/) [835 KB ZIP file](https://prism.oregonstate.edu/downloads/data/PRISM_us_dem_4km_bil.zip) [10].

* **Soils:** [The Gridded National Soil Survey Geographic Database (gNATSGO)](https://www.nrcs.usda.gov/resources/data-and-reports/gridded-national-soil-survey-geographic-database-gnatsgo) [8 GB ZIP file](https://nrcs.app.box.com/v/soils/folder/233393842838) [11].

## Methods

The project evaluated fields in the Four Corners states of the Southwest USA: Arizona, New Mexico, Colorado, and Utah. These states were selected because they have arid climates at high altitude, so it is anticipated they will be strongly affected by climate change [12].

The published analysis evaluated each sampled field against each crop in the score matrix.  For each scenario (recent, mid-century medium-carbon, and mid-century high-carbon) and field, crop combination, a score was calculated based on field characteristics and crop requirements. The scores were combined into a final score matrix, and the best-scoring crops are categorized as suitable crops for that field for that climate scenario.

### Climate scenarios

Scenarios from the Fourth National Climate Assessment [8]:

* “Historical Climate” product — Averages from 32 model simulations of the 1976–2005 climate, 1976-2005.
* “Lower Emissions” product — Averages from 32 model simulations under the Representative Concentration Pathway (RCP) 4.5 scenario, 2036-2065.
* “Higher Emissions” product — Averages from 32 model simulations under the RCP8.5 scenario, 2036-2065.

Scenarios from the Climate Toolbox Climate Mapper [7]:

>“The scenarios come from the Fifth Coupled Model Inter-Comparison Project (CMIP5). The future emission scenarios are in terms of Representative Concentration Pathways (RCPs), which describe future scenarios of socioeconomic development that consider economic, demographic, technological and policy futures for the 21st century and beyond.”

The emission scenarios utilized here are:

* Historical simulations: modeled greenhouse gases and aerosols - mean of models for 1971-2000
* Lower Emissions (RCP 4.5) : a future scenario of moderate climate policy (e.g., mitigation) - means for 2040-2069
* Higher Emissions (RCP 8.5): a high emissions scenario without strict climate policy- means for 2040-2069

Scenarios from Köppen-Geiger climate zone forecasts[6]:

>“The historical maps (encompassing[…]1991–2020) are based on high-resolution, observation-based climatologies. The future maps (encompassing 2041–2070 and 2071–2099) are based on downscaled and bias-corrected climate projections from the Coupled Model Intercomparison Project phase 6 (CMIP6) and cover seven Shared Socio-economic Pathways (SSPs). We evaluated 67 climate models and selected 42 with the most plausible CO2-induced warming rates to derive the future maps.[[Citation error]](http://127.0.0.1:8080/c/error)”

The emission scenarios utilized here are:

* Historical observations 1991-2020
* 2041-2070 SSP245 Projections
* 2041-2070 SSP585 Projections

### Score calculations

Details are in the `Scores_*.ipynb` notebooks for each score. In general, for each field, crop, scenario combination, the score was

* -1 if the field conditions were obviously detrimental to the plant,
* 0 if neutral or no data, and
* +1 if the field conditions matched the plant’s requirement

A summary of each score calculation is provided below.

#### Soil pH

There is no available soil forecast for mid-century, and it is unclear how soil pH will change with climate, so the current pH values were used for all 3 scenarios: current/recent past and mid-century projections. The pH values for all soil data within a field boundary (shape) were averaged.  The average pH over the field was compared to the pH requirements for the crop (representative value measured in water, `ph1to1h2o_r`) and scored as follows:

* +1 if the field mean representative pH is within the optimal range.
* 0 if the field mean representative pH is within the absolute range but not in the optimal range.
* -1 if the field mean representative pH is outside the absolute range.

##### Soil pH score distribution for sample fields

![pH score distribution](images/pH_score_distribution.png "pH score distribution")

#### Climate Zone

Köppen-Geiger climate zone data are from reference [6]. The Köppen-Geiger for each field and scenario was compared to the Trewartha climate zone of each crop using the mapping:

```
# Trewartha to Köppen–Geiger mapping
trewartha_to_koppen = {
    'Aw': ['Aw'],                  # Tropical wet & dry
    'Ar': ['Af', 'Am'],            # Tropical wet
    'Bs': ['BSh', 'BSk'],          # Steppe or semiarid
    'Cf': ['Cfa', 'Cfb', 'Cfc'],   # Subtropical humid
    'Cs': ['Csa', 'Csb', 'Csc'],   # Subtropical dry summer
    'Cw': ['Cwa', 'Cwb', 'Cwc'],   # Subtropical dry winter
    'Bw': ['BWh', 'BWk'],          # Desert or arid
    'Do': ['Cfb', 'Cfc'],          # Temperate oceanic
    'Dc': ['Dfa', 'Dfb', 'Dfc', 'Dfd'],  # Temperate continental
    'Df': ['Dfa', 'Dfb', 'Dfc', 'Dfd'],  # Temperate with humid winters
    'Dw': ['Dwa', 'Dwb', 'Dwc', 'Dwd'],  # Temperate with dry winters
    'E' : ['ET'],                  # Boreal
    'F' : ['EF']                   # Polar
}
```

Scoring: Does the field zone match the crop?

* +1 if yes
* 0 if no (lack of a match is not necessarily detrimental)

##### Climate zone score distribution for sample fields

![Climate Zone Score Distribution Plot](images/climate_zone_score_distributions.png "Climate_Zone_Score_Distributions")

#### USDA Plant Hardiness zone

Plant hardiness zone projections for fields are from the Climate Toolbox Climate Mapper [7].  Hardiness zone data for crops are from the [Plants for a Future](https://pfaf.org/user/plantsearch.aspx) database [5].  Hardiness zones are more strict, so if the zone of the field does not match it is most likely detrimental to the crop. Does field match the crops USDA Plant Hardiness zone?

* 1 if yes
* 0 if  hardiness zone information is absent
* -1 if zone does not match

##### Hardiness zone score distribution for sample fields

![USDA Plant Hardiness Score Distributions](images/hardiness_score_distributions.png "USDA Plant Hardiness Score Distributions")

#### Photoperiod

Photoperiod data for fields are derived from LOCA variables from the Fourth National Climate Assessment [8]. The photoperiod score takes several characteristics into account: field latitude (daylight hours) during the growing season (season centered on the last spring freeze and first fall freeze).

The photoperiod score was calculated in several steps.

1. **Find growing season length**: Look up 41F growing season by field location (latitude, longitude).
2. **Find the first and last days of the growing season:** Center the 41F growing season between last spring frost and first fall frost to find the start date and end date of the growing season. This step also takes into account the elevation
3. **Check crop cycle fit:** Determine if the crop cycle fits within the growing season at that location of the field. That is, answer the question, is the growing season long enough for the crop to grow to harvest (the crop cycle)?
4. **Check available sunlight:** If the growing season is long enough for the crop, calculate the average daily sunlight for the field from the latitude of the field and the start and end days of the growing season.
5. **Check photoperiod requirements:** Compare the photoperiod estimate for the field latitude to the plant’s photoperiod requirements.

##### Photoperiod score distribution for sample fields

![Photoperiod Score Distributions](images/photoperiod_score_distributions.png "Photoperiod Score Distributions")

#### Temperature

The 41°F growing-season length is derived from LOCA. The 2036–2065 layers store changes relative to 1976–2005, so the historical field length is added before applying the crop-cycle rule. Mean and minimum summer temperature and minimum annual temperature are from Climate Toolbox. The winter gate applies unless the EcoCrop life-span label is exactly annual; this rule reproduces the original saved matrix before the growing-season correction.

1. Annual Crops:
* Check if the growing season is long enough for the crop cycle. If not, score = -1.
* Check if the minimum summer temperature is greater than the killing temperature for growth. If not, score = -1.
* If the average temperature during the growing season is outside of the absolute temperature range tolerated by the crop for growth, score = -1.
* If the average temperature during the growing season is  within the absolute temperature range for the crop,  but outside the optimal range, score = +0.5.
* If the average temperature during the growing season is within the optimal temperature range, score = +1.
1. Biennial and Perennial Crops:
* Check if the minimum annual temperature is greater than the killing temperature for rest.  If not, score = -1. (Cold will kill the crop over the winter).
* Otherwise, score as per annual crops.

##### Temperature score distribution for sample fields

See [current score distributions](https://jqwhite.github.io/future_fields/#figure-7). The original temperature plot remains in version history and should not be used for future comparisons.

#### Rainfall

Precipitation data for fields are from the Climate Toolbox Climate Mapper [7].  The score attempts to match the average rainfall during the spring and summer growing seasons to the crop requirement.

1. **Find rainfall during the growing season:** Find the total rainfall for each field for spring (March, April, May), and summer (June, July, August).
2. **Calculate an average daily rainfall** for spring and summer (1 March through 31 August; 184 days).
3. **Calculate the average crop cycle:** The average crop cycle is the mean of the minimum and maximum crop cycle  (`Crop_Cycle_Min + Crop_Cycle_Max)/2 = Crop_Cycle_Avg`).
4. **Calculate the total rainfall:** Total rainfall is given by (daily average x number of days), where the number of days is the **average crop cycle.**
5. **Check if rainfall is within crop range:** Is the total rainfall during this period is within the optimal rainfall range for the crop (between the `Rain_Opt_Min_In` and `Rain_Opt_Max_In`).
    * If yes, score = +1
    * If no, check to see if the total rainfall during this period is within the absolute rainfall range (between `Rain_Abs_Min_In` and `Rain_Abs_Max_In`).
    * If yes, score = 0.5
    * If no, score = 0

##### Rainfall score distribution for sample fields

![Rainfall Score Distributions](images/rainfall_score_distributions.png "Rainfall Score Distributions")

## References

1. Abernethy J, Beeson P, Boryan C, Hunt K, Sartore L. *Preseason crop type prediction using crop sequence boundaries*. **Comput Electron Agric.** 2023;208: 107768. doi:[10.1016/j.compag.2023.107768](http://dx.doi.org/10.1016/j.compag.2023.107768)

2. Brown M. *ecocrop: Crop suitability model using the FAO EcoCrop crop characteristic database*. **GitHub**; Available: [https://github.com/OpenCLIM/ecocrop](https://github.com/OpenCLIM/ecocrop)

3. Heaivilin H. *EcoCrop-ScrapeR: Using R to scrape the FAO EcoCrop database*. **GitHub**; Available: [https://github.com/supersistence/EcoCrop-ScrapeR](https://github.com/supersistence/EcoCrop-ScrapeR)

4. Food and Agricultural Organization of the United Nations. *Crop ecological requirements database (ECOCROP)*. In: **Food and Agricultural Organization of the United Nations | Land & Water | Land Resources Planning Toolbox** [Internet]. 2015 [cited 10 Jun 2024]. Available: [https://www.fao.org/land-water/land/land-governance/land-resources-planning-toolbox/category/details/en/c/1027491/](https://www.fao.org/land-water/land/land-governance/land-resources-planning-toolbox/category/details/en/c/1027491/)

5. Chris Marsh, Paul Harding, Ed Sears, and George Sobol. *Plants for a Future Plant Database*. In: **Plants For A Future** [Internet]. [cited 23 Aug 2024]. Available: [https://pfaf.org/](https://pfaf.org/)

6. Beck HE, McVicar TR, Vergopolan N, Berg A, Lutsko NJ, Dufour A, et al. *High-resolution (1 km) Köppen-Geiger maps for 1901-2099 based on constrained CMIP6 projections*. **Sci Data.** 2023;10: 724. doi:[10.1038/s41597-023-02549-6](http://dx.doi.org/10.1038/s41597-023-02549-6)

7. Hegewisch KC, Abatzoglou JT. *“Climate Mapper” web tool*. In: **Climate Toolbox** [Internet]. [cited 7 Aug 2024]. Available: [https://climatetoolbox.org/](https://climatetoolbox.org/)

8. U.S. Global Change Research Program (2009- ). *Fourth National Climate Assessment: Impacts, Risks, and Adaptation in the United States*. **U.S. Global Change Research Program**; 2017. Available: [https://play.google.com/store/books/details?id=RlVFxwEACAAJ](https://play.google.com/store/books/details?id=RlVFxwEACAAJ)

9. U.S. Global Change Research Program (2009- ). *Fourth National Climate Assessment: Impacts, risks, and adaptation in the United States*. **U.S. Global Change Research Program**; 2018. Available: [https://play.google.com/store/books/details?id=l0cBvwEACAAJ](https://play.google.com/store/books/details?id=l0cBvwEACAAJ)

10. PRISM Climate Group, Oregon State University. *PRISM Spatial Climate Datasets for the Conterminous United States*. **PRISM Climate Group, Oregon State University**; 2014. Available: [https://prism.oregonstate.edu/](https://prism.oregonstate.edu/)

11. Soil Survey Staff. *Gridded National Soil Survey Geographic (gNATSGO) Database for the Conterminous United States*. In: **United States Department of Agriculture, Natural Resources Conservation Service** [Internet]. 19 Dec 2023 [cited 23 Aug 2024]. Available: [https://www.nrcs.usda.gov/resources/data-and-reports/gridded-national-soil-survey-geographic-database-gnatsgo](https://www.nrcs.usda.gov/resources/data-and-reports/gridded-national-soil-survey-geographic-database-gnatsgo)

12. Gonzalez P, Garfin GM, Breshears DD, Brooks KM, Brown HE, Elias EH, et al. 2018: *Southwest*. In: Reidmiller DR, Avery CW, Easterling DR, Kunkel KE, Lewis KLM, Maycock TK, Stewart BC, editors. *Impacts, risks, and adaptation in the United States: Fourth national climate assessment, volume II*. Washington DC: **U.S. Global Change Research Program**; 2018. pp. 1101–1184. Available: [https://nca2018.globalchange.gov/chapter/southwest](https://nca2018.globalchange.gov/chapter/southwest)

## Reproducing the December 2026 correction

Start from the [original published data at c35f219](https://github.com/jqwhite/future_fields/tree/c35f21965b4aaa9884fbd7be34cb5309ff5ed3da). Run `python scripts/recompute_future_scores.py /path/to/original-checkout` using this version of the script. It first reproduces all original temperature and overall values and verifies coordinate alignment before saving corrected future values and dependent field exports. The script checks that the original annual-only rule is preserved, including for mixed life-span labels. The intermediate field comparison export now uses a gzip-compressed pickle (`csb_sample_with_jaccard_comparisons6.pkl.gz`); it was already a pickle despite the old `.parquet` extension. The original recording is retained as an archive. Run `python scripts/plot_corrected_report.py /path/to/updated-checkout` to regenerate the corrected report figures.
