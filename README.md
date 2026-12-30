# Global Earthquake Monitoring Dashboard

## Deskripsi

Global Earthquake Monitoring Dashboard merupakan proyek sistem pemantauan gempa bumi global yang memanfaatkan data dari USGS API. Proyek ini bertujuan untuk mengambil, mengolah, menyimpan, dan menampilkan informasi gempa bumi melalui dashboard interaktif.

## Teknologi

- Python
- Google Colab
- PySpark
- Supabase PostgreSQL
- Streamlit
- Plotly

## Alur Sistem

1. Mengambil data gempa bumi dari USGS API.
2. Membersihkan dan mengolah data menggunakan PySpark.
3. Menyimpan data hasil pengolahan ke Supabase PostgreSQL.
4. Menampilkan informasi gempa bumi melalui dashboard interaktif menggunakan Streamlit.

## Struktur Proyek

- `notebooks`: berisi notebook untuk proses pengambilan dan pengolahan data.
- `dashboard`: berisi aplikasi dashboard menggunakan Streamlit.
- `sql`: berisi file SQL untuk pembuatan tabel database.
- `requirements.txt`: berisi daftar library Python yang dibutuhkan.
- `.gitignore`: mengatur file yang tidak disertakan dalam repository.

## Cara Menjalankan

Instal seluruh library yang dibutuhkan:

```bash
pip install -r requirements.txt
```

Jalankan aplikasi Streamlit:

```bash
streamlit run dashboard/app.py
```

Pastikan konfigurasi koneksi database Supabase sudah disiapkan sebelum menjalankan aplikasi.
