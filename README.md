# Global Earthquake Monitoring Dashboard

## Deskripsi
Proyek ini merupakan platform pemantauan gempa
bumi global menggunakan data dari USGS API.

## Teknologi
- Python
- Google Colab
- PySpark
- Supabase PostgreSQL
- Streamlit
- Plotly

## Alur Sistem
1. Mengambil data dari USGS API.
2. Membersihkan data menggunakan PySpark.
3. Menyimpan data ke Supabase.
4. Menampilkan data melalui Streamlit.

## Struktur Proyek
- notebooks: proses data ingestion dan ETL
- dashboard: aplikasi Streamlit
- sql: struktur database

## Cara Menjalankan
pip install -r requirements.txt

streamlit run dashboard/app.py