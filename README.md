# Future Fields

Which crops fit a particular field, and how does that change as the climate warms? Future Fields compares crops grown in Arizona, Colorado, New Mexico, and Utah with the crops that score highest for the same fields under historical and mid-century conditions.

**[Read the illustrated report](https://jqwhite.github.io/future_fields/)** · [Explore the interactive map](https://jqwhite.github.io/future_fields/map/) · [Watch the video walkthrough](https://jqwhite.github.io/future_fields/video/)

[![Map of Four Corners fields colored by the crop recorded in 2023](docs/previews/field-locations.webp)](https://jqwhite.github.io/future_fields/#figure-1)

**December 2026 correction:** The future temperature score now uses the historical growing-season length plus the projected change. Historical scores and the other five inputs were unchanged. See the [correction and impact](https://jqwhite.github.io/future_fields/#score-correction). The video shows the original analysis.

## What the analysis shows

The published analysis scores **1,200 geographically balanced fields × 2,568 crops × 3 climate scenarios**. Each field–crop pair receives six component scores covering temperature, rainfall, photoperiod, soil pH, climate zone, and USDA plant hardiness zone. The study compares their combined score with the crops recorded for each field from 2016 through 2023.

The two mid-century scenarios produced more similar sets of top-scoring crops than either produced when compared with the historical scenario. For most sampled fields, none of the crops recorded in 2016–2023 appeared among the top-scoring candidates. Removing rainfall from the sum increased overlap, but it remained below 9% in every scenario. The rainfall score does not account for irrigation. The score measures environmental suitability. Yield, water rights, and farm economics fall outside the analysis. [Scenario comparison](https://jqwhite.github.io/future_fields/#figure-4) · [Recorded crops and suitable crops](https://jqwhite.github.io/future_fields/#figure-5) · [Score distributions](https://jqwhite.github.io/future_fields/#figure-7)

## Explore the work

| Start here | What you can inspect |
| --- | --- |
| [Analysis and mapping notebook](notebooks/Scores_overall_analysis_and_maps.ipynb) | Score matrices, comparisons between scenarios, plots, and construction of the interactive map |
| [Field sampling notebook](notebooks/CSB_geobalanced_sample.ipynb) | How the geographically balanced sample was drawn |
| [Crop data preparation](notebooks/EcoCrop_DataCleaningCombined.ipynb) | How the EcoCrop sources were combined and cleaned |
| [Data and notebook guide](METHODS.md) | Source datasets, environment notes, notebook index, scoring rules, and references |
| [Data files](data/) | Crop traits, field samples, and the component and overall score matrices |

## Authorship

Jamie White conceived and implemented Future Fields as a University of Michigan Master of Applied Data Science capstone. He curated the data, designed the scoring methods, analyzed the results, and wrote the report. ChatGPT and GitHub Copilot generated Python code that he edited for the project. December 2026 correction and verification performed with Ada (ChatGPT). [Full statement of work](https://jqwhite.github.io/future_fields/#statement-of-work) · [Acknowledgments](https://jqwhite.github.io/future_fields/#acknowledgments)

The project code is available under the [MIT License](LICENSE). Source datasets retain their respective terms. [Data sources](METHODS.md#data-sources)
