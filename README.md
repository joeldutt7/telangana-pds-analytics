# Telangana PDS Analytics
## Multi-Dimensional Shop Performance Clustering and Anomaly Profiling

This project consolidates Telangana Public Distribution System (PDS) shop transaction, card-status and FPS-location data; explores shop-level distribution patterns; applies PCA, K-Means and DBSCAN; and provides a Streamlit dashboard with district/year filters, a geographical cluster map and shop-level comparison.

## Data coverage and limitations

The supplied files in this project cover:
- **Shop-wise transactions:** January 2023 to May 2025 (29 monthly files).
- **Card status:** January 2023 to June 2025 (30 monthly files).
- **FPS locations:** the supplied June 2025 location snapshot.

**Important:** A June 2025 shop-wise transactions file was not supplied. June 2025 card-status data must not be treated as June transactions, and the missing transaction month must not be imputed as zero. July–December 2025 transaction/card-status files are also not present. Do not describe this dataset as 7.5 years of complete observations.

The project contains 17,491 shop keys in the K-Means and DBSCAN result files. The dashboard-ready location dataset contains 16,989 shops. The difference is due to location/dashboard eligibility and matching; model-population and dashboard-population statistics must be labelled separately.

## Repository structure

```text
Telangana_PDS_Analytics/
├── app.py
├── app_backup.py
├── notebooks/
│   └── 26_eda_overview.ipynb
├── data/
│   ├── raw/
│   └── processed/
├── src/
├── outputs/
│   └── maps/
├── reports/
├── PROJECT_AUDIT_AND_CORRECTION_LOG.md
├── README.md
└── requirements.txt
```

## Run the dashboard

1. Open a terminal in the project root (the folder containing `app.py`).
2. Create and activate a virtual environment if desired.
3. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

4. Start the application:

```bash
streamlit run app.py
```

Streamlit prints a local URL (normally `http://localhost:8501`). Keep the terminal process running while using the dashboard.

## Notebook

Open `notebooks/26_eda_overview.ipynb` in VS Code with the Python/Jupyter extensions and select the intended Python environment. The notebook uses relative paths such as `../data/processed/...`; run it with the notebook's working directory set to the `notebooks` folder, or adapt the working directory before execution.

Do **not** use “Run All” until the notebook has been reviewed and tested from a fresh kernel. Existing outputs may depend on earlier cells and saved CSV files. The uploaded notebook has 482 cells (404 code and 78 Markdown) and contains no stored error outputs, but that is not proof that a fresh top-to-bottom run succeeds.

## Main model outputs

- `data/processed/shop_pca_cluster_results.csv`: PCA coordinates and K-Means labels for 17,491 shop keys.
- `data/processed/shop_dbscan_results.csv`: DBSCAN labels and shop-level features for 17,491 shop keys.
- `data/processed/kmeans_cluster_summary.csv` and `kmeans_cluster_profile.csv`: K-Means cluster sizes and feature profiles.
- `data/processed/dbscan_noise_district_summary.csv`: original DBSCAN noise counts by district (1,535 noise shops across the model population).
- `data/processed/dbscan_noise_district_profile.csv` and `dbscan_noise_reconciliation.csv`: dashboard-ready/location-matched noise population (1,329 shops).

## Interpreting DBSCAN noise

DBSCAN label `-1` means a shop was classified as a density-based outlier relative to the selected features and parameters. It is an analytical flag for further review, **not evidence of fraud, diversion or wrongdoing**.

The full DBSCAN model contains 1,535 noise shops (8.78% of 17,491). The dashboard-ready location subset contains 1,329 noise shops. A location eligibility audit identifies 206 noise shops outside the dashboard-ready subset. These counts describe different populations and must not be conflated.

## K-Means selection

The stored silhouette comparison has its highest score at K=2 (0.474892), while the final saved segmentation uses K=4 (0.331775). K=4 creates four more granular shop personas, but it is not the silhouette-optimal solution. The elbow/WCSS values show diminishing improvements as K increases; the choice of K=4 should be described as a practical segmentation choice, not as a uniquely proven mathematical optimum.

## Urban/Rural purity limitation

The supplied master datasets do not contain a verified Urban/Rural label. The location field `fpsType` contains shop types (for example, Normal Shop and kerosene Shop), not Urban/Rural categories. Therefore, Urban/Rural cluster purity cannot validly be calculated from the supplied columns. Do not substitute `fpsType` as an Urban/Rural label. Obtain a trusted external classification if this metric is required.

## Reproducibility and interpretation

- The notebook and processed CSVs are the analytical record; this README does not claim a fresh end-to-end notebook execution.
- The Streamlit app uses `st.cache_data` and reads the processed CSVs from `data/processed`.
- The dashboard map displays only shops with usable coordinates in its prepared dataset.
- Shop addresses in map popups depend on the address field being present in the location data; blank source addresses cannot be reconstructed from coordinates alone.
- Review all data-coverage, missingness and location-eligibility caveats before presenting aggregate totals.

## Geographical analysis outputs

The following maps are available in the `reports/figures/` directory:

- [District-wise map-ready shops](reports/figures/district_wise_map_ready_shops.png)
- [Telangana PDS geographical distribution](reports/figures/telangana_pds_geographical_distribution.png)
-
