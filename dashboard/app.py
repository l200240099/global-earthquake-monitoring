import streamlit as st
import pandas as pd
import plotly.express as px

from sqlalchemy import create_engine, text, URL


# ==========================================
# 1. KONFIGURASI HALAMAN
# ==========================================

st.set_page_config(
    page_title="Global Earthquake Monitoring",
    page_icon="🌍",
    layout="wide"
)

st.title("🌍 Global Earthquake Monitoring Dashboard")
st.write(
    "Dashboard pemantauan aktivitas gempa bumi "
    "berdasarkan data yang tersimpan di Supabase."
)

st.divider()


# ==========================================
# 2. KONEKSI DATABASE SUPABASE
# ==========================================

@st.cache_resource
def get_connection():

    cfg = st.secrets["database"]

    database_url = URL.create(
        drivername="postgresql+psycopg2",
        username=cfg["user"],
        password=cfg["password"],
        host=cfg["host"],
        port=int(cfg["port"]),
        database=cfg["dbname"],
        query={"sslmode": "require"}
    )

    engine = create_engine(database_url)

    return engine


# ==========================================
# 3. MENGAMBIL DATA DARI SUPABASE
# ==========================================

@st.cache_data(ttl=300)
def load_data():

    engine = get_connection()

    query = """
        SELECT
            id,
            magnitude,
            place,
            time,
            longitude,
            latitude,
            depth,
            status,
            event_time
        FROM earthquakes_clean
        ORDER BY time DESC
    """

    with engine.connect() as connection:
        df = pd.read_sql_query(text(query), connection)

    return df


# ==========================================
# 4. MENAMPILKAN DATA
# ==========================================

try:

    df = load_data()

    if df.empty:
        st.warning(
            "Belum ada data gempa di tabel earthquakes_clean."
        )
        st.stop()

except Exception as e:

    st.error("Gagal mengambil data dari Supabase.")
    st.exception(e)
    st.stop()


# ==========================================
# 5. MEMBERSIHKAN DATA
# ==========================================

df["magnitude"] = pd.to_numeric(
    df["magnitude"], errors="coerce"
)

df["latitude"] = pd.to_numeric(
    df["latitude"], errors="coerce"
)

df["longitude"] = pd.to_numeric(
    df["longitude"], errors="coerce"
)

df["depth"] = pd.to_numeric(
    df["depth"], errors="coerce"
)

df["event_time"] = pd.to_datetime(
    df["event_time"], errors="coerce", utc=True
)

df = df.dropna(subset=["magnitude"])

if df.empty:
    st.warning("Data gempa tidak memiliki nilai magnitudo yang valid.")
    st.stop()


# ==========================================
# 6. FILTER DATA
# ==========================================

st.sidebar.header("Filter Data Gempa")

min_magnitude = float(df["magnitude"].min())
max_magnitude = float(df["magnitude"].max())

if min_magnitude == max_magnitude:
    selected_magnitude = (min_magnitude, max_magnitude)
    st.sidebar.info(
        f"Magnitudo tersedia: {min_magnitude}"
    )
else:
    selected_magnitude = st.sidebar.slider(
        "Minimum dan Maksimum Magnitudo",
        min_value=min_magnitude,
        max_value=max_magnitude,
        value=(min_magnitude, max_magnitude)
    )

search_place = st.sidebar.text_input(
    "Cari Lokasi Gempa",
    placeholder="Contoh: Indonesia"
)

filtered_df = df[
    (df["magnitude"] >= selected_magnitude[0]) &
    (df["magnitude"] <= selected_magnitude[1])
].copy()

if search_place:
    filtered_df = filtered_df[
        filtered_df["place"].fillna("").str.contains(
            search_place,
            case=False,
            regex=False
        )
    ]


# ==========================================
# 7. RINGKASAN / KPI
# ==========================================

st.subheader("Ringkasan Aktivitas Gempa")

total_events = len(filtered_df)

average_magnitude = filtered_df["magnitude"].mean()

maximum_magnitude = filtered_df["magnitude"].max()

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Gempa",
    f"{total_events:,}"
)

col2.metric(
    "Rata-rata Magnitudo",
    f"{average_magnitude:.2f}"
)

col3.metric(
    "Magnitudo Tertinggi",
    f"{maximum_magnitude:.2f}"
)


st.divider()



# ==========================================
# 8. PETA PERSEBARAN GEMPA
# ==========================================

st.subheader("Peta Persebaran Gempa Bumi")

# Menyiapkan data koordinat
map_df = filtered_df.copy()

# Memastikan koordinat berbentuk angka
map_df["latitude"] = pd.to_numeric(
    map_df["latitude"], errors="coerce"
)

map_df["longitude"] = pd.to_numeric(
    map_df["longitude"], errors="coerce"
)

# Menghapus koordinat yang kosong atau tidak valid
map_df = map_df.dropna(
    subset=["latitude", "longitude", "magnitude"]
)

# Memastikan koordinat berada dalam rentang geografis
map_df = map_df[
    (map_df["latitude"].between(-90, 90)) &
    (map_df["longitude"].between(-180, 180))
]

if not map_df.empty:

    fig_map = px.scatter_geo(
        map_df,
        lat="latitude",
        lon="longitude",
        color="magnitude",
        hover_name="place",
        hover_data={
            "magnitude": True,
            "depth": True,
            "event_time": True,
            "latitude": False,
            "longitude": False
        },
        color_continuous_scale="Reds",
        projection="natural earth",
        title="Sebaran Lokasi Gempa di Seluruh Dunia"
    )

    fig_map.update_layout(
        height=550,
        margin=dict(
            l=0,
            r=0,
            t=50,
            b=0
        ),
        geo=dict(
            showland=True,
            showocean=True,
            showcountries=True,
            showcoastlines=True
        )
    )

    st.plotly_chart(
        fig_map,
        use_container_width=True
    )

else:

    st.warning(
        "Tidak ada data gempa dengan koordinat geografis yang valid."
    )


# ==========================================
# 9. GRAFIK AKTIVITAS GEMPA HARIAN
# ==========================================

st.subheader("Grafik Aktivitas Gempa Harian")

daily_df = filtered_df.dropna(
    subset=["event_time"]
).copy()

if not daily_df.empty:

    daily_df["tanggal"] = (
        daily_df["event_time"].dt.date
    )

    daily_summary = (
        daily_df.groupby("tanggal")
        .size()
        .reset_index(name="jumlah_gempa")
    )

    fig_line = px.line(
        daily_summary,
        x="tanggal",
        y="jumlah_gempa",
        markers=True,
        title="Jumlah Gempa Berdasarkan Tanggal",
        labels={
            "tanggal": "Tanggal",
            "jumlah_gempa": "Jumlah Gempa"
        }
    )

    fig_line.update_layout(height=400)

    st.plotly_chart(
        fig_line,
        use_container_width=True
    )

else:
    st.info("Data waktu gempa belum tersedia.")


st.divider()


# ==========================================
# 10. TABEL DATA GEMPA
# ==========================================

st.subheader("Data Gempa Bumi")

display_columns = [
    "id",
    "magnitude",
    "place",
    "depth",
    "latitude",
    "longitude",
    "event_time",
    "status"
]

st.dataframe(
    filtered_df[display_columns],
    use_container_width=True,
    hide_index=True
)

st.caption(
    f"Menampilkan {len(filtered_df):,} data gempa "
    "sesuai filter yang dipilih."
)

st.divider()

st.caption(
    "Global Earthquake Monitoring Dashboard | "
    "Data source: Supabase PostgreSQL"
)
