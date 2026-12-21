from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
import folium

# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Telangana PDS Analytics",
    page_icon="📊",
    layout="wide"
)

# --------------------------------------------------
# 2. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "processed"
MAP_PATH = BASE_DIR / "outputs" / "maps" / "telangana_pds_cluster_map.html"

TRANSACTIONS_PATH = DATA_DIR / "transactions_master.csv"
SHOPS_PATH = DATA_DIR / "dashboard_ready_shops.csv"
DBSCAN_PATH = DATA_DIR / "shop_dbscan_results.csv"
KMEANS_RESULTS_PATH = DATA_DIR / "shop_pca_cluster_results.csv"
PROFILE_PATH = DATA_DIR / "kmeans_cluster_profile.csv"
SUMMARY_PATH = DATA_DIR / "kmeans_cluster_summary.csv"


# --------------------------------------------------
# 3. LOAD DATASETS
# --------------------------------------------------

@st.cache_data
def load_data():

    transactions = pd.read_csv(TRANSACTIONS_PATH)
    shops = pd.read_csv(SHOPS_PATH)
    dbscan = pd.read_csv(DBSCAN_PATH)
    kmeans_results = pd.read_csv(KMEANS_RESULTS_PATH)
    profile = pd.read_csv(PROFILE_PATH)
    summary = pd.read_csv(SUMMARY_PATH)

    return transactions, shops, dbscan, profile, summary, kmeans_results


st.title("Telangana PDS Analytics Dashboard")

st.markdown(
    "### Multi-Dimensional Shop Performance "
    "Clustering and Anomaly Profiling"
)

# Check required files
required_files = [
    TRANSACTIONS_PATH,
    SHOPS_PATH,
    DBSCAN_PATH,
    KMEANS_RESULTS_PATH,
    PROFILE_PATH,
    SUMMARY_PATH
]

missing_files = [str(f) for f in required_files if not f.exists()]

if missing_files:
    st.error("Required project files are missing:")

    for file in missing_files:
        st.write(file)

    st.stop()

# Load datasets
try:
    transactions, shops, dbscan, profile, summary, Kmeans_results = load_data()
    st.write("DBSCAN columns:", dbscan.columns.tolist())

except Exception as e:
    st.error(f"Dataset loading error: {e}")
    st.stop()


# --------------------------------------------------
# 4. VALIDATE IMPORTANT COLUMNS
# --------------------------------------------------

required_columns = {
    "transactions": [
        "distName", "shopNo", "year",
        "noOfTrans", "otherShopTransCnt"
    ],
    "shops": [
        "distName", "shopNo",
        "latitude", "longitude"
    ],
    "dbscan": [
        "shopNo", "DBSCAN_Cluster"
    ],
    "kmeans_results": [
        "shopNo", "Cluster"
    ]
}

datasets = {
    "transactions": transactions,
    "shops": shops,
    "dbscan": dbscan,
    "kmeans_results": Kmeans_results
}

for name, columns in required_columns.items():

    missing = set(columns) - set(datasets[name].columns)

    if missing:
        st.error(f"{name} is missing columns: {missing}")
        st.stop()


# --------------------------------------------------
# 5. SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("Dashboard Filters")

years = sorted(
    transactions["year"].dropna().astype(int).unique()
)

def sync_year_selection():
    if st.session_state["select_all_years"]:
        st.session_state["year_filter"] = years.copy()
    else:
        st.session_state["year_filter"] = []

select_all_years = st.sidebar.checkbox(
    "Select All Years",
    key="select_all_years",
    on_change=sync_year_selection
)

selected_years = st.sidebar.multiselect(
    "Select Year",
    options=years,
    key="year_filter",
    placeholder="Choose one or more years"
)

districts = sorted(
    transactions["distName"].dropna().unique()
)

def sync_district_selection():
    if st.session_state["select_all_districts"]:
        st.session_state["district_filter"] = districts.copy()
    else:
        st.session_state["district_filter"] = []


select_all_districts = st.sidebar.checkbox(
    "Select All Districts",
    key="select_all_districts",
    on_change=sync_district_selection
)

selected_districts = st.sidebar.multiselect(
    "Select District",
    options=districts,
    key="district_filter",
    placeholder="Choose one or more districts"
)

filtered_data = transactions[
    transactions["year"].isin(selected_years)
    & transactions["distName"].isin(selected_districts)
].copy()


# --------------------------------------------------
# 6. DASHBOARD SUMMARY
# --------------------------------------------------

st.header("PDS Performance Overview")

total_transactions = filtered_data["noOfTrans"].sum()

total_other_transactions = (
    filtered_data["otherShopTransCnt"].sum()
)

total_shops = filtered_data["shopNo"].nunique()

total_districts = filtered_data["distName"].nunique()

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Transactions",
    f"{total_transactions:,.0f}"
)

col2.metric(
    "Other Shop Transactions",
    f"{total_other_transactions:,.0f}"
)

col3.metric(
    "Unique Shops",
    f"{total_shops:,}"
)

col4.metric(
    "Districts",
    f"{total_districts}"
)

st.divider()

st.subheader("Dataset Information")

info1, info2, info3 = st.columns(3)

info1.metric("Transaction Records", f"{len(transactions):,}")
info2.metric("Location Records", f"{len(shops):,}")
info3.metric("DBSCAN Records", f"{len(dbscan):,}")

st.success("Dashboard data loaded successfully!")

st.caption(
    "Transaction year filters use the actual transaction dataset. "
    "Location records represent the supplied shop-location snapshot."
)

# --------------------------------------------------
# TEMPORARY DATASET DIAGNOSTICS
# --------------------------------------------------

with st.expander("Dataset Diagnostics - Verification"):

    for name, df in datasets.items():

        st.subheader(name.upper())

        st.write("Shape:", df.shape)

        st.write("Columns:")
        st.write(df.columns.tolist())

        st.write("Sample records:")
        st.dataframe(df.head(3))

    st.subheader("K-Means Cluster Profile")
    st.write(profile.shape)
    st.write(profile.columns.tolist())
    st.dataframe(profile.head(5))

    st.subheader("K-Means Cluster Summary")
    st.write(summary.shape)
    st.write(summary.columns.tolist())
    st.dataframe(summary.head(5))


    # ==========================================
# SHOP SEARCH AND CLUSTER COMPARISON
# ==========================================

# Geographical Shop Cluster Map
st.divider()
st.header("Geographical Shop Cluster Map")

# Combine shop locations with both clustering results
map_df = shops.merge(
    Kmeans_results[["distName", "shopNo", "Cluster"]].rename(
        columns={"Cluster": "KMeans_Cluster"}
    ),
    on=["distName", "shopNo"],
    how="inner"
)

map_df = map_df.merge(
    dbscan[["distName", "shopNo", "DBSCAN_Cluster"]],
    on=["distName", "shopNo"],
    how="left"

)
st.write("Final map columns:", map_df.columns.tolist())

# Apply selected district filter
map_df = map_df[
    map_df["distName"].isin(selected_districts)
].copy()

# Keep only valid coordinates
map_df["latitude"] = pd.to_numeric(
    map_df["latitude"], errors="coerce"
)
map_df["longitude"] = pd.to_numeric(
    map_df["longitude"], errors="coerce"
)

map_df = map_df.dropna(
    subset=["latitude", "longitude"]
)

if not map_df.empty:

    cluster_colors = {
        0: "blue",
        1: "green",
        2: "orange",
        3: "red"
    }

    telangana_map = folium.Map(
        location=[
            map_df["latitude"].mean(),
            map_df["longitude"].mean()
        ],
        zoom_start=7
    )

    for _, row in map_df.iterrows():

        folium.CircleMarker(
            location=[
                row["latitude"],
                row["longitude"]
            ],
            radius=3,
            color=cluster_colors.get(
                row["KMeans_Cluster"], "gray"
            ),
            fill=True,
            fill_opacity=0.7,
            popup=(
                f"District: {row['distName']}<br>"
                f"Shop: {row['shopNo']}<br>"
                f"K-Means Cluster: {row['KMeans_Cluster']}<br>"
                f"DBSCAN Cluster: {row['DBSCAN_Cluster_y']}"
            )
        ).add_to(telangana_map)

    components.html(
        telangana_map._repr_html_(),
        height=700,
        scrolling=True
    )

    st.success(
        f"Displaying {len(map_df):,} shops "
        f"across {map_df['distName'].nunique()} districts."
    )

else:
    st.warning("No shops found for the selected districts.")

st.divider()
st.header("Shop Performance Search")

shop_search = st.text_input("Enter Shop Number")

if shop_search:

    shop_result = shops[
        shops["shopNo"].astype(str).str.strip()
        == shop_search.strip()
    ]

    if not shop_result.empty:

        st.subheader("Shop Details")
        st.dataframe(shop_result, use_container_width=True)

        shop_cluster = dbscan[
            dbscan["shopNo"].astype(str).str.strip()
            == shop_search.strip()
        ]

        if not shop_cluster.empty:
            st.subheader("DBSCAN Cluster Information")
            st.dataframe(shop_cluster, use_container_width=True)
            # Shop performance vs K-Means cluster average
        st.subheader("Shop Performance vs K-Means Cluster Average")

        comparison_df = dbscan.merge(
            Kmeans_results[["distName", "shopNo", "Cluster"]],
            on=["distName", "shopNo"],
            how="left"
        )

        selected_shop = comparison_df[
            comparison_df["shopNo"].astype(str).str.strip()
            == shop_search.strip()
        ]

        if not selected_shop.empty:
            cluster_id = selected_shop.iloc[0]["Cluster"]

            cluster_average = comparison_df[
                comparison_df["Cluster"] == cluster_id
            ]

            feature_columns = [
                "Total_Transactions",
                "Total_Entitlement",
                "Total_Other_Shop_Transactions",
                "Total_Rice_AFSC",
                "Total_Rice_FSC",
                "Total_Wheat",
                "Transaction_Volatility",
                "Utilization_Ratio",
                "Other_Shop_Transaction_Ratio"
            ]

            available_features = [
                col for col in feature_columns
                if col in comparison_df.columns
            ]

            performance_comparison = pd.DataFrame({
                "Metric": available_features,
                "Selected Shop": [
                    selected_shop.iloc[0][col]
                    for col in available_features
                ],
                "K-Means Cluster Average": [
                    cluster_average[col].mean()
                    for col in available_features
                ]
            })

            st.write(f"K-Means Cluster: {cluster_id}")
            st.dataframe(
                performance_comparison,
                use_container_width=True
            )

    else:
        st.warning("Shop number not found in location dataset.")