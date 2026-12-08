# Analisis Rasio Jenis Kelamin Penduduk Pulau Jawa 2020–2026

Final Project **Pemrograman Lanjut dengan Python** – Topik Kependudukan
Program Studi Matematika, FMIPA Universitas Sebelas Maret (2026)

**Kelompok 9**
- Adinda Fatimah (M0125002)
- Elok Cahya Dewi (M0125012)
- Aneira Razita Firzanah (M0125030)

## Permasalahan
Pada tahun berapa jumlah penduduk perempuan di Pulau Jawa akan melampaui jumlah penduduk laki-laki, dan bagaimana pola rasio jenis kelamin di 6 provinsi dan 119 kabupaten/kota?

## Dataset
`Penduduk_Laki_Perempuan_Pulau_Jawa_2020_2026.xlsx` (sheet **Data Gabungan**): jumlah penduduk laki-laki dan perempuan per kabupaten/kota di 6 provinsi Pulau Jawa, tahun 2020–2026.

Sumber: Badan Pusat Statistik (BPS)
- [Jumlah Penduduk Perempuan menurut Kabupaten/Kota](https://www.bps.go.id/id/statistics-table/2/Mjc5MiMy/jumlah-penduduk-perempuan-menurut-kabupaten-kota-dan-kelompok-umur.html)
- [Jumlah Penduduk Laki-Laki menurut Kabupaten/Kota](https://www.bps.go.id/id/statistics-table/2/Mjc5MSMy/jumlah-penduduk-laki-laki-menurut-kabupaten-kota-dan-kelompok-umur--.html)

## Isi Repository
| File / Folder | Keterangan |
|---|---|
| `Hasil_Analisis.ipynb` | Kode analisis lengkap (Jupyter Notebook) |
| `DPJ.py` | Dashboard interaktif Streamlit (peta sebaran, proyeksi, kelompok wilayah & simulasi prediksi) |
| `Penduduk_Laki_Perempuan_Pulau_Jawa_2020_2026.xlsx` | Dataset |
| `output_jawa/` | Grafik (PNG) dan tabel hasil (CSV) yang dihasilkan notebook |
| `laporan/` | Laporan final project (PDF) |
| `requirements.txt` | Daftar library Python |

## Metode
1. Pembersihan & validasi data (pandas, numpy)
2. Regresi linear, interpolasi (`scipy.interpolate.interp1d`), dan regresi kuadratik untuk proyeksi rasio = 100
3. Uji hipotesis (t-test, Wilcoxon, uji tanda)
4. K-Means clustering (scikit-learn & SciPy) dengan Elbow dan Silhouette
5. Klasifikasi Gaussian/Categorical Naive Bayes dan k-NN

## Hasil Utama
- Rasio jenis kelamin Pulau Jawa turun dari **101,57 (2020)** menjadi **100,96 (2026)**.
- Penduduk perempuan diperkirakan melampaui laki-laki pada rentang **2033–2036** (regresi linear: 2036).
- **46 dari 119** kabupaten/kota (38,7%) sudah memiliki perempuan lebih banyak pada 2026.
- K-Means membentuk **3 tipologi wilayah** (Silhouette = 0,287).
- Gaussian Naive Bayes mencapai akurasi uji **96,7%**, setara dengan aturan sederhana "rasio 2020 < 100" (inersia demografis).

## Cara Menjalankan
```bash
pip install -r requirements.txt

# Notebook analisis
jupyter notebook Hasil_Analisis.ipynb

# Dashboard Streamlit
streamlit run DPJ.py
```
Pastikan file dataset berada di folder yang sama dengan notebook dan `DPJ.py`.
