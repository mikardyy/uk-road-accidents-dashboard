import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from bokeh.plotting import figure
from bokeh.models import ColumnDataSource, HoverTool
from streamlit_bokeh import streamlit_bokeh

# -----------------------------------------------------------------------------
# 1. Konfigurasi Halaman & Custom CSS
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="UK Road Accidents Analytics",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    /* Merapikan padding atas agar tidak ketimpa header Streamlit */
    .block-container {
        padding-top: 3.8rem;
        padding-bottom: 2.5rem;
    }
    /* Hero Banner */
    .hero-box {
        padding: 1.5rem 1.8rem;
        border-radius: 14px;
        background: linear-gradient(135deg, rgba(15, 118, 110, 0.14), rgba(30, 64, 175, 0.10));
        border: 1px solid rgba(148, 163, 184, 0.25);
        margin-bottom: 1.25rem;
    }
    .hero-title {
        font-size: 1.9rem;
        font-weight: 700;
        margin: 0 0 0.35rem 0;
        letter-spacing: -0.02em;
    }
    .hero-subtitle {
        font-size: 0.96rem;
        opacity: 0.85;
        margin: 0;
    }
    /* KPI Card */
    .kpi-card {
        padding: 1.05rem 1.2rem;
        border-radius: 12px;
        border: 1px solid rgba(148, 163, 184, 0.22);
        background: rgba(148, 163, 184, 0.06);
    }
    .kpi-label {
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        opacity: 0.72;
        margin-bottom: 0.25rem;
    }
    .kpi-value {
        font-size: 1.55rem;
        font-weight: 700;
        margin: 0;
    }
    .kpi-sub {
        font-size: 0.78rem;
        opacity: 0.65;
        margin-top: 0.15rem;
    }
    /* Merapikan tab */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 0.55rem 1rem;
        border-radius: 8px 8px 0 0;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

sns.set_theme(style="whitegrid")


# -----------------------------------------------------------------------------
# 2. Load Data (Cached)
# -----------------------------------------------------------------------------
@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    data = pd.read_feather(path).copy()
    if "Date" in data.columns:
        data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
        data["Year"] = data["Date"].dt.year
    return data


df = load_data("road_accidents.feather")

# -----------------------------------------------------------------------------
# 3. Sidebar Filter Global
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### ⚙️ Filter Data")
    st.caption("Semua metrik & grafik diperbarui otomatis mengikuti filter ini.")

    # Filter rentang kendaraan
    min_veh = int(df["Number_of_Vehicles"].min())
    max_veh = int(df["Number_of_Vehicles"].max())
    veh_range = st.slider(
        "Jumlah kendaraan terlibat",
        min_value=min_veh,
        max_value=max_veh,
        value=(min_veh, max_veh),
    )

    # Filter tahun jika kolom Year valid
    valid_years = sorted(df["Year"].dropna().astype(int).unique().tolist()) if "Year" in df.columns else []
    if len(valid_years) > 1:
        year_range = st.slider(
            "Rentang tahun",
            min_value=valid_years[0],
            max_value=valid_years[-1],
            value=(valid_years[0], valid_years[-1]),
        )
    else:
        year_range = None

    # Filter tingkat keparahan
    severity_options = sorted(df["Accident_Severity"].dropna().unique().tolist()) if "Accident_Severity" in df.columns else []
    selected_severity = st.multiselect(
        "Tingkat keparahan",
        options=severity_options,
        default=severity_options,
    )

    st.divider()
    st.markdown("#### Sumber Data")
    st.caption(
        "[Kaggle – UK Road Accident Dataset](https://www.kaggle.com/datasets/devansodariya/road-accident-united-kingdom-uk-dataset)\n\n"
        "Periode penuh dataset sumber: **2000–2018** (~1.8 juta rekaman). "
        "Dashboard ini menampilkan sampel yang dimuat pada `road_accidents.feather`."
    )

# Terapkan filter
df_filtered = df[
    (df["Number_of_Vehicles"] >= veh_range[0])
    & (df["Number_of_Vehicles"] <= veh_range[1])
]

if year_range is not None:
    df_filtered = df_filtered[
        df_filtered["Year"].between(year_range[0], year_range[1], inclusive="both")
    ]

if severity_options and selected_severity:
    df_filtered = df_filtered[df_filtered["Accident_Severity"].isin(selected_severity)]
elif severity_options and not selected_severity:
    df_filtered = df_filtered.iloc[0:0]


# -----------------------------------------------------------------------------
# 4. Hero Header & KPI Cards
# -----------------------------------------------------------------------------
st.markdown("""
<div class="hero-box">
    <p class="hero-title">🚦 UK Road Accidents — Interactive Dashboard</p>
    <p class="hero-subtitle">
        Eksplorasi pola kecelakaan lalu lintas di Inggris berdasarkan kategori kondisi, jumlah kendaraan,
        tren bulanan, dan sebaran geografis.
    </p>
</div>
""", unsafe_allow_html=True)

total_records = len(df_filtered)
total_casualties = int(df_filtered["Number_of_Casualties"].sum()) if total_records > 0 else 0
avg_vehicles = df_filtered["Number_of_Vehicles"].mean() if total_records > 0 else 0.0
total_cols = df.shape[1]

k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Total Insiden (Terfilter)</div>
        <p class="kpi-value">{total_records:,}</p>
        <div class="kpi-sub">dari {len(df):,} baris sampel</div>
    </div>
    """, unsafe_allow_html=True)
with k2:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Total Korban</div>
        <p class="kpi-value">{total_casualties:,}</p>
        <div class="kpi-sub">Number of Casualties</div>
    </div>
    """, unsafe_allow_html=True)
with k3:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Rata-rata Kendaraan</div>
        <p class="kpi-value">{avg_vehicles:.2f}</p>
        <div class="kpi-sub">per kejadian kecelakaan</div>
    </div>
    """, unsafe_allow_html=True)
with k4:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Variabel Dataset</div>
        <p class="kpi-value">{total_cols}</p>
        <div class="kpi-sub">kolom fitur tersedia</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")

if df_filtered.empty:
    st.warning("Tidak ada data yang cocok dengan filter saat ini. Coba longgarkan filter di sidebar.")
    st.stop()


# -----------------------------------------------------------------------------
# 5. Tabs Konten Utama
# -----------------------------------------------------------------------------
tab_overview, tab_dist, tab_trend, tab_map = st.tabs([
    "📄 Ringkasan & Data",
    "📊 Analisis Kategori & Kendaraan",
    "📈 Tren Bulanan",
    "🗺️ Peta Sebaran",
])

# --- Tab 1: Overview & Data ---
with tab_overview:
    col_left, col_right = st.columns([1.15, 1])
    with col_left:
        st.subheader("Tujuan Analisis")
        st.markdown("""
        Dashboard ini dirancang untuk membantu menjawab pertanyaan utama seputar keselamatan jalan:
        - **Hotspots lokasi:** Di mana titik koordinat dengan konsentrasi kecelakaan tinggi?
        - **Pola waktu:** Bagaimana fluktuasi jumlah kecelakaan dari bulan ke bulan?
        - **Faktor kondisi:** Bagaimana distribusi kecelakaan berdasarkan tingkat keparahan, cuaca, dan kondisi permukaan jalan?
        """)
    with col_right:
        st.subheader("Catatan Metodologi")
        st.info(
            "Dataset asli mencakup variabel lokasi, waktu, kondisi jalan, jenis kendaraan, "
            "hingga tingkat keparahan kecelakaan. Gunakan filter di sebelah kiri untuk melakukan "
            "eksplorasi *slice-and-dice* secara langsung."
        )

    st.subheader("Pratinjau Data")
    st.dataframe(df_filtered, use_container_width=True, height=380)

    csv_bytes = df_filtered.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Unduh Data Terfilter (CSV)",
        data=csv_bytes,
        file_name="uk_road_accidents_filtered.csv",
        mime="text/csv",
    )

# --- Tab 2: Kategori & Distribusi Kendaraan ---
with tab_dist:
    c1, c2 = st.columns(2, gap="large")

    with c1:
        st.subheader("Distribusi Kategori")
        selected_feature = st.selectbox(
            "Pilih variabel kategori:",
            ["Accident_Severity", "Weather_Conditions", "Road_Surface_Conditions"],
        )

        counts = df_filtered[selected_feature].value_counts()
        fig1, ax1 = plt.subplots(figsize=(6.5, 4.4))
        sns.barplot(
            x=counts.index.astype(str),
            y=counts.values,
            hue=counts.index.astype(str),
            palette="mako",
            legend=False,
            ax=ax1,
        )
        ax1.set_title(selected_feature.replace("_", " "), fontsize=12, fontweight="bold", pad=12)
        ax1.set_xlabel("")
        ax1.set_ylabel("Jumlah Insiden")
        plt.xticks(rotation=28, ha="right", fontsize=9)
        sns.despine(ax=ax1)

        for container in ax1.containers:
            ax1.bar_label(container, fmt="%d", fontsize=8, padding=3)

        plt.tight_layout()
        st.pyplot(fig1)
        plt.close(fig1)

    with c2:
        st.subheader("Distribusi Jumlah Kendaraan")
        st.caption(f"Menampilkan insiden dengan **{veh_range[0]}–{veh_range[1]}** kendaraan terlibat ({len(df_filtered):,} baris).")

        fig2, ax2 = plt.subplots(figsize=(6.5, 4.4))
        sns.histplot(
            data=df_filtered,
            x="Number_of_Vehicles",
            bins=min(12, max(1, df_filtered["Number_of_Vehicles"].nunique())),
            color="#0f766e",
            edgecolor="white",
            alpha=0.88,
            ax=ax2,
        )
        ax2.set_title("Sebaran Jumlah Kendaraan Terlibat", fontsize=12, fontweight="bold", pad=12)
        ax2.set_xlabel("Jumlah Kendaraan")
        ax2.set_ylabel("Frekuensi")
        sns.despine(ax=ax2)

        plt.tight_layout()
        st.pyplot(fig2)
        plt.close(fig2)

# --- Tab 3: Bokeh Tren Bulanan ---
with tab_trend:
    st.subheader("Tren Jumlah Kecelakaan per Bulan")
    st.caption("Arahkan kursor ke titik pada grafik untuk melihat detail bulan dan jumlah kejadian.")

    df_time = df_filtered.dropna(subset=["Date"]).copy()
    if df_time.empty:
        st.info("Tidak ada tanggal valid pada data terfilter.")
    else:
        df_time["Month"] = df_time["Date"].dt.to_period("M")
        monthly_counts = df_time["Month"].value_counts().sort_index()
        month_labels = [m.strftime("%b %Y") for m in monthly_counts.index]

        source_line = ColumnDataSource(data={
            "month": month_labels,
            "count": monthly_counts.values,
        })

        p1 = figure(
            title="Jumlah Kecelakaan per Bulan (Kronologis)",
            x_range=month_labels,
            x_axis_label="Bulan",
            y_axis_label="Jumlah Kecelakaan",
            height=430,
            sizing_mode="stretch_width",
            tools="pan,wheel_zoom,box_zoom,reset",
            toolbar_location="above",
        )
        p1.line(x="month", y="count", source=source_line, line_width=2.5, color="#0f766e")
        p1.scatter(x="month", y="count", source=source_line, size=6, color="#0f766e", fill_color="white", line_width=2)

        hover_line = HoverTool(tooltips=[("Bulan", "@month"), ("Jumlah", "@count{,}")])
        p1.add_tools(hover_line)
        p1.xaxis.major_label_orientation = 1.15
        p1.grid.grid_line_alpha = 0.3
        p1.outline_line_color = None

        streamlit_bokeh(p1, key="bokeh_monthly")

# --- Tab 4: Bokeh Peta Sebaran ---
with tab_map:
    st.subheader("Peta Sebaran Koordinat Kecelakaan (UK)")

    max_points = st.slider("Maksimal titik ditampilkan", min_value=200, max_value=3000, value=1000, step=100)
    data_map = df_filtered[["Latitude", "Longitude", "Date", "Number_of_Casualties"]].dropna().head(max_points).copy()

    if data_map.empty:
        st.info("Tidak ada koordinat valid pada data terfilter.")
    else:
        st.caption(f"Menampilkan **{len(data_map):,}** titik lokasi. Gunakan scroll untuk zoom dan arahkan kursor untuk detail.")
        source_map = ColumnDataSource(data_map)

        p2 = figure(
            title="Lokasi Kecelakaan di Wilayah Inggris",
            x_axis_label="Longitude",
            y_axis_label="Latitude",
            tools="pan,wheel_zoom,box_zoom,reset,hover",
            tooltips=[
                ("Tanggal", "@Date{%F}"),
                ("Jumlah Korban", "@Number_of_Casualties"),
                ("Koordinat", "(@Latitude{0.000}, @Longitude{0.000})"),
            ],
            height=520,
            sizing_mode="stretch_width",
            toolbar_location="above",
        )
        p2.hover.formatters = {"@Date": "datetime"}
        p2.scatter(
            x="Longitude",
            y="Latitude",
            source=source_map,
            size=6,
            color="#e11d48",
            alpha=0.5,
            line_color=None,
        )
        p2.grid.grid_line_alpha = 0.25
        p2.outline_line_color = None

        streamlit_bokeh(p2, key="bokeh_map")