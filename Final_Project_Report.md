# Final Project Report
## Telangana PDS Analytics: Multi-Dimensional Shop Performance Clustering and Anomaly Profiling

### 1. Executive summary

This project integrates the supplied Telangana PDS transaction, card-status and FPS-location records to study shop-level distribution performance. It uses engineered shop-level features, PCA for lower-dimensional representation, K-Means for segmentation, DBSCAN for density-based outlier identification, and a Streamlit dashboard for exploration.

The submitted analytical outputs include 17,491 shop keys in both K-Means and DBSCAN result files. The saved K-Means model has four clusters. DBSCAN identifies eight non-noise clusters and 1,535 noise shops. The dashboard-ready location dataset contains 16,989 shops across 33 districts.

### 2. Data sources and coverage

| Source | Supplied coverage | Files |
|---|---|---:|
| Shop-wise transactions | Jan 2023–May 2025 | 29 |
| Card status | Jan 2023–Jun 2025 | 30 |
| FPS locations | June 2025 snapshot | 1 |

The June 2025 transaction file is absent. Card-status coverage through June 2025 does not imply transaction coverage for that month. July–December 2025 files are also absent. Missing transaction observations were not to be interpreted as zero. The project therefore reports the actual supplied coverage rather than the 7.5-year period stated in the broad project brief.

### 3. Data consolidation and validation

The project contains processed transaction, card-status, location and unified master datasets. The prior audit records:
- `transactions_master.csv`: 499,648 rows × 20 columns.
- `card_status_master.csv`: 517,516 rows × 29 columns.
- `shop_locations_master.csv`: 17,434 rows × 12 columns.
- `unified_pds_master.csv`: 517,670 rows × 54 columns.

The consolidated dataset audit previously recorded zero duplicate monthly keys, zero missing shop keys, zero invalid month values and zero missing month/year rows. There are source-coverage differences between transaction and card-status records; those are not to be silently imputed.

### 4. Feature engineering and methods

The analytical workflow includes shop-level transaction totals, entitlement totals, other-shop transaction measures, commodity totals, utilization ratio, portability/other-shop transaction ratio, transaction volatility and rice/wheat intensity measures.

PCA is used to project the feature space into two dimensions for visualization. K-Means is used to segment shops into four clusters. DBSCAN is used to identify density-based outliers.

Distance-based clustering requires scaled features. The project notebook includes a StandardScaler-based workflow. The selected feature set and scaling steps should be described from the actual notebook implementation during evaluation.

### 5. K-Means results

| Cluster | Shops | Share |
|---:|---:|---:|
| 0 | 3,749 | 21.43% |
| 1 | 9,540 | 54.54% |
| 2 | 2,803 | 16.03% |
| 3 | 1,399 | 8.00% |
| **Total** | **17,491** | **100%** |

Saved mean profiles:

| Cluster | Utilization | Other-shop ratio | Avg. transactions | Avg. wheat | Avg. volatility | Avg. rice |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0.97 | 0.53 | 17,485.76 | 1.63 | 49.92 | 355,842.97 |
| 1 | 0.83 | 0.10 | 10,283.98 | 2.34 | 12.87 | 207,005.90 |
| 2 | 0.63 | 0.33 | 8,193.74 | 223.84 | 46.69 | 164,106.78 |
| 3 | 0.98 | 0.76 | 25,553.44 | 69,251.99 | 103.03 | 561,500.20 |

These are descriptive averages from the saved profile file. The clusters should be named only after considering all features and validating units and distributions; avoid labelling them as definitively urban, rural or fraudulent.

#### Choosing K=4

The stored silhouette scores are:

| K | Silhouette |
|---:|---:|
| 2 | **0.474892** |
| 3 | 0.348232 |
| 4 | 0.331775 |
| 5 | 0.279332 |
| 6 | 0.277821 |
| 7 | 0.265340 |
| 8 | 0.245611 |
| 9 | 0.231933 |
| 10 | 0.232674 |

K=2 has the highest silhouette score. The saved WCSS values decline from 56,721.44 at K=2 to 35,969.54 at K=4, 30,590.16 at K=5 and 20,530.83 at K=10. K=4 is retained as a more granular four-persona segmentation, not because it has the highest silhouette score. The trade-off should be stated transparently; if strict metric optimisation is the goal, K=2 should also be considered.

### 6. DBSCAN results

The saved DBSCAN result file contains 17,491 shop keys:

| Label | Shops |
|---|---:|
| Noise (-1) | 1,535 |
| Cluster 0 | 15,081 |
| Cluster 1 | 24 |
| Cluster 2 | 7 |
| Cluster 3 | 805 |
| Cluster 4 | 19 |
| Cluster 5 | 7 |
| Cluster 6 | 5 |
| Cluster 7 | 8 |

The noise share is 1,535 / 17,491 = 8.78%. Noise means unusual density-based feature profiles under the chosen parameters. It is not proof of fraud or stock diversion.

#### Why the dashboard shows 1,329 noise shops

The dashboard-ready location dataset has 16,989 shops. Its DBSCAN label counts include 1,329 noise shops and one unassigned record. The location eligibility audit identifies 206 of the original 1,535 noise shops outside the dashboard-ready subset. Thus:
- 1,535 = full DBSCAN model population.
- 1,329 = noise shops retained in the dashboard-ready location population.

The district profile/reconciliation covers the 1,329 dashboard-ready noise shops. The original DBSCAN district summary covers the full 1,535. These outputs are for different populations and should be labelled accordingly. The saved Step 342J reconciliation reports 33 matched districts and zero count mismatches between the dashboard-ready profile and percentage report.

### 7. Geographical dashboard

The location audit reports 16,994 shops with usable non-zero coordinates and 16,989 map-ready shops, giving 99.97% map coverage for that screened location population. Five shops are held out for manual coordinate review. Shared coordinates may reflect office-level or shared records and are not automatically proof of incorrect GPS.

The Streamlit app includes district and year filters, a Folium cluster map, shop-number search, shop details, DBSCAN information and comparison with the K-Means cluster average. The map uses the dashboard-ready location population; it does not represent all 17,491 modelled shop keys.

### 8. Evaluation metric limitation: Urban/Rural cluster purity

The project brief requests cluster purity against known Urban/Rural district types. The supplied location, transaction, card-status and unified datasets do not contain a verified Urban/Rural classification field. The `fpsType` field contains shop types such as Normal Shop and kerosene Shop; it is not an Urban/Rural label. Therefore, Urban/Rural cluster purity cannot be validly calculated from the supplied data. A trusted external Urban/Rural classification is required to complete this metric. No proxy label should be invented.

### 9. Dashboard and project deliverables

The ZIP contains:
- `app.py` and `app_backup.py`.
- `notebooks/26_eda_overview.ipynb`.
- `data/raw/` and `data/processed/`.
- 25 Python source scripts under `src/`.
- saved outputs and map assets.
- `PROJECT_AUDIT_AND_CORRECTION_LOG.md`.

This report and `README.md`/`requirements.txt` have been added as documentation deliverables. The notebook has 482 cells (404 code, 78 Markdown) and no stored error outputs. This is not the same as a verified fresh-kernel, top-to-bottom execution; that remains a separate reproducibility check.

### 10. Recommendations and limitations

1. Preserve the actual month coverage and do not impute missing June 2025 transactions as zero.
2. Clearly distinguish model-population and dashboard-ready-population counts.
3. Interpret DBSCAN noise as a screening signal for further investigation, not a fraud finding.
4. Explain the K=4 versus K=2 silhouette trade-off.
5. Obtain a trusted Urban/Rural label source before reporting cluster purity.
6. Run the notebook in a fresh kernel only after dependency and path review; verify outputs before claiming full reproducibility.
7. Keep the app and notebook unchanged unless a specific defect is demonstrated.

### 11. Conclusion

The project delivers a shop-level analytical workflow and interactive dashboard using the supplied data. Its main strengths are multi-source integration, feature-based shop segmentation, density-based outlier screening and geographical exploration. Its conclusions must remain bounded by the partial 2025 source coverage, the difference between model and dashboard populations, and the absence of verified Urban/Rural labels.
