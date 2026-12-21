# Telangana PDS Analytics – Correction Log

This is a separate corrected copy. The uploaded source ZIP and its files were not overwritten.

## Notebook corrections applied

1. Consolidated the Cluster 3 district-wise wheat analysis into one self-contained cell. It uses the correct `Total_Wheat` column and joins on both `distCode` and `shopNo`.
2. Retired the obsolete Step 149/150/150A diagnostics that contained a wrong column name or duplicated the corrected analysis.
3. Retired the failed/redundant Step 169 shop-number check; the normalized-key workflow in Steps 170/171 remains.
4. Corrected Step 180's scope: `invalid_coordinate_shop_audit.csv` is an unmatched-shop subset, not the full location master.
5. Removed the Step 181 cell that referenced an undefined `location_master`; the original location master is already inspected elsewhere in the notebook.
6. Replaced hard-coded coordinate totals in Steps 189, 190 and 192 with calculations from `shop_locations_master.csv`.
7. Removed stale saved error outputs from the corrected copy.

## Important data findings verified from the supplied CSV files

- `shop_locations_master.csv`: 17,434 records; 66 rows have missing coordinates; 374 rows have a zero latitude/longitude pair; 16,994 rows have usable non-zero coordinates.
- `invalid_coordinate_shop_audit.csv`: 250 records; this is a subset from the unmatched location-shop investigation and must not be described as the complete location-master audit.
- `valid_shop_coordinates.csv`: 16,994 records.
- `map_ready_shop_coordinates.csv`: 16,989 records. Five shops sharing coordinates are held out for manual GPS review; shared coordinates are potential office-level coordinates, not proof of incorrect GPS.
- K-Means and DBSCAN result files each contain 17,491 shop rows and have no duplicate `(distCode, shopNo)` keys.

## Checks still required

- Run the corrected notebook from a fresh kernel in VS Code, top to bottom, and verify outputs. The corrected cells were individually executed against the supplied CSV files; the full notebook has not yet been run top-to-bottom in VS Code.
- Review repeated EDA sections for content/dependency overlap before deleting any more cells.
- Validate the K-Means choice (K=4) against the highest silhouette score at K=2 and document the business rationale for four personas.
- The supplied datasets do not provide a verified Urban/Rural label; Urban/Rural cluster purity cannot be calculated from the supplied fields alone.
- In the 2026-12-20 archive, `app.py` is present. This documentation package adds `requirements.txt`, a root `README.md`, and `reports/Final_Project_Report.md`.
- The available monthly data is partial through 2025; do not claim 7.5 years of complete coverage.

## Additional audit corrections applied in the audited copy

1. Corrected the opening district ranking and monthly/yearly transaction charts to aggregate `noOfTrans` rather than count monthly shop rows. The calculations use `sum(min_count=1)` so months without transaction-source data remain missing rather than being represented as zero.
2. Corrected Step 257 so `Unique_Coordinate_Pairs` counts distinct longitude/latitude pairs, not the number of shops sharing those pairs. The saved district summary now reports one pair in each of the two affected districts.
3. Replaced the hard-coded review-group count in Step 269 with a count derived from the saved classification.
4. Clarified the five geographical exclusions as shops outside the Telangana screening ranges, not necessarily globally invalid latitude/longitude values. Steps 227, 232 and 234 now derive the labels and counts from the saved audit data rather than hard-coded totals.
5. Cleared saved outputs for modified notebook cells so old results are not presented as results of the corrected code.

The corrected cells have not been executed in a fresh VS Code kernel. Run only after confirming the project folder and notebook working directory; do not use Run All until the dependency review is complete.
