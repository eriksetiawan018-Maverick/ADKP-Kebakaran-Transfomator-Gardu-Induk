# Pemodelan Radiasi Termal Kebakaran Minyak Trafo di Gardu Induk — Process Safety

| | |
|---|---|
| **Nama** | Erik Setiawan |
| **NPM** | 2506564102 |
| **Program** | Magister Teknik Kimia, Peminatan Manajemen Keselamatan Proses, Universitas Indonesia |
| **Mata kuliah** | Analisis Data dalam Keselamatan Proses 2026 |
| **Dosen** | Ir. Riezqa Andika, Ph.D. |
| **Tugas** | UAS: Pembuatan Model First Principles - GitHub |
| **Versi** | v1 (4 Desember 2026) |

## Mulai di sini

| Link | Keterangan |
|:---:|---|
| [![Buka simulasi interaktif](https://img.shields.io/badge/Buka-simulasi%20interaktif-1f6feb)](https://eriksetiawan018-maverick.github.io/ADKP-Kebakaran-Transfomator-Gardu-Induk/) | Mencoba model langsung di browser dengan slider, tanpa kode |
| [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/eriksetiawan018-Maverick/ADKP-Kebakaran-Transfomator-Gardu-Induk/blob/main/Kebakaran_Trafo_Gardu_Induk_Pool_Fire.ipynb) | Menjalankan model Python lengkap (model utama tugas ini) |

Simulasi interaktif: https://eriksetiawan018-maverick.github.io/ADKP-Kebakaran-Transfomator-Gardu-Induk/

Proyek ini adalah model komputasi berbasis **first principle** (*solid flame model*) untuk menghitung **fluks radiasi panas dan jarak aman** di sekitar kebakaran minyak trafo di gardu induk (GI). Hasilnya dibandingkan dengan jarak bebas trafo menurut **IEC 61936-1**. Studi kasus utama memakai **data nameplate trafo daya 36/60 MVA 150/22 kV di GI PLN** (22.000 kg minyak Nynas Libra). Parameter minyak dibandingkan dengan eksperimen minyak trafo terbaru (Zhao dkk., 2020; Zhang dkk., 2023). Model dilengkapi verifikasi numerik, analisis sensitivitas, Monte Carlo untuk peluang efek domino, model probit fatalitas, dan **surrogate *machine learning***.

![Kontur fluks radiasi](peta_radiasi_S1.png)

---

## Daftar Isi
1. [Latar belakang](#1-latar-belakang)
2. [Pendekatan dan persamaan model](#2-pendekatan-dan-persamaan-model)
3. [Struktur repositori](#3-struktur-repositori)
4. [Cara menjalankan](#4-cara-menjalankan)
5. [Data input](#5-data-input)
6. [Hasil utama](#6-hasil-utama)
7. [Verifikasi](#7-verifikasi)
8. [Asumsi dan keterbatasan](#8-asumsi-dan-keterbatasan)
9. [Referensi](#9-referensi)

---

## 1. Latar Belakang
Trafo daya berisi puluhan ribu liter minyak isolasi mineral. Gangguan internal seperti *arcing*, kegagalan bushing, atau OLTC dapat memecahkan tangki, lalu minyak yang tumpah terbakar sebagai **kebakaran kolam (*pool fire*)** di *oil pit*. Kebakaran ini bisa berlangsung berjam-jam dan radiasi panasnya membahayakan petugas, bisa merambat ke trafo di sebelahnya (efek domino), dan berujung pada pemadaman besar. Analisis konsekuensi dibutuhkan untuk menentukan jarak aman, kebutuhan *fire wall*/*deluge*, jalur evakuasi, dan prioritas pemeliharaan *oil pit*.

## 2. Pendekatan dan Persamaan Model

| Tahap | Model | Referensi |
|---|---|---|
| Laju pembakaran | $\dot m'' = \dot m''_\infty(1-e^{-k\beta D})$ | Babrauskas (1983); NUREG-1805; dibandingkan dengan Zhao dkk. (2020) dan Zhang dkk. (2023) |
| Tinggi api | Thomas, tanpa angin dan berangin; pembanding Heskestad | Thomas (1963) |
| Kemiringan api | Korelasi AGA, $\cos\theta = 1/\sqrt{u^*}$ | CCPS (1999) |
| Daya emisi api (SEP) | Mudan & Croce; pembanding Shokri & Beyler dan $\sigma T^4$ (T terukur 1030 K) | Mudan & Croce (1988); Zhao dkk. (2020) |
| Faktor pandang | Analitik (silinder tegak) dan **integrasi numerik** (silinder miring) | Mudan (1984) |
| Transmisivitas | $\tau = 2{,}02(P_wX)^{-0{,}09}$ | CCPS (1999) |
| Dampak manusia | Probit fatalitas luka bakar Eisenberg | Crowl & Louvar (2011) |
| Efek domino | Ambang eskalasi 15 kW/m² | Cozzani dkk. (2006) |
| Surrogate ML | Regresi linear, Random Forest, Gradient Boosting | scikit-learn |

Persamaan inti fluks radiasi:

$$q'' = E\cdot F\cdot\tau,\qquad F=\iint_{A_{api}}\frac{\cos\beta_1\cos\beta_2}{\pi S^2}\,dA$$

Penjelasan lengkap tiap persamaan ada di Bagian 2 notebook.

## 3. Struktur Repositori

Semua berkas ada di folder utama (tanpa subfolder):

```
.
├── Kebakaran_Trafo_Gardu_Induk_Pool_Fire.ipynb   # Notebook utama (jalankan di Colab)
├── pool_fire_model.py        # Modul model: laju bakar, geometri api, SEP, view factor, radiasi, probit
├── data_skenario.csv         # Input 4 skenario (S1/S2 dari nameplate trafo 60 MVA), dengan kolom sumber
├── data_minyak_trafo.csv     # Sifat minyak trafo beserta sumber tiap parameter
├── index.html                # Simulasi interaktif di browser (GitHub Pages), model yang sama dalam JavaScript
├── peta_radiasi_S1.png       # Contoh hasil: kontur fluks radiasi S1
├── grafik_fluks_S1.png       # Contoh hasil: fluks vs jarak S1
├── README.md
├── requirements.txt
└── LICENSE
```

Notebook bersifat mandiri. Saat dijalankan, notebook menulis ulang `pool_fire_model.py`, membuat folder `data/` (data input, korelasi, ambang, tabel IEC, dataset ML 2.000 simulasi), `figures/` (semua grafik), dan `outputs/` (tabel hasil) di sesi Colab. Jadi semua hasil di README dapat direproduksi hanya dari notebook.

## 4. Cara Menjalankan

### Google Colab (disarankan)
1. Klik badge **Open in Colab** di atas, atau buka https://colab.research.google.com → tab *GitHub* → tempel URL repositori ini.
2. Pilih **Runtime → Run all**.
3. Eksekusi selesai dalam sekitar 3 sampai 5 menit. Notebook tidak memakai path lokal karena modul `pool_fire_model.py`, data input, dan dataset ML ditulis sendiri ke sesi Colab.

Semua pustaka sudah tersedia di Colab. *Random seed* = 42 sehingga hasil dapat direproduksi.

### Simulasi web interaktif (GitHub Pages)
`index.html` berisi model yang sama, ditulis ulang dalam JavaScript. Halaman ini memakai slider untuk luas pit, volume minyak, angin, kelembapan, suhu, jarak trafo tetangga, korelasi laju bakar, dan model SEP. Keluarannya berupa grafik fluks vs jarak, peta kontur radiasi, tabel jarak bahaya, status efek domino, dan probit fatalitas. Halaman tidak memerlukan library eksternal atau server, dan hasilnya sama dengan model Python hingga selisih 0,1 m (S1–S4).

Cara mengaktifkannya:
1. Di repositori GitHub, buka **Settings → Pages**.
2. Pada *Build and deployment*, pilih **Source: Deploy from a branch**, lalu **Branch: main** dan folder **/ (root)**. Klik **Save**.
3. Setelah 1–2 menit, halaman tersedia di `https://eriksetiawan018-maverick.github.io/ADKP-Kebakaran-Transfomator-Gardu-Induk/`.

Halaman juga bisa dibuka langsung dengan mengklik dua kali berkas `index.html` di komputer.

### Lokal (opsional)
```bash
pip install -r requirements.txt
jupyter notebook Kebakaran_Trafo_Gardu_Induk_Pool_Fire.ipynb
```

## 5. Data Input

**Trafo studi kasus (dari nameplate):** B&D Transformer 2020, IEC 60076, 36/60 MVA ONAN/ONAF, 150/22 kV (tersier 10 kV), minyak *uninhibited* Nynas Libra, **massa minyak 22.000 kg**, massa total 98.000 kg, temperatur acuan 30 °C. Trafo ini dilengkapi *N2 blow valve for fire protection* (sistem injeksi nitrogen).

**Sifat minyak trafo** (`data_minyak_trafo.csv`, lengkap dengan kolom sumber):

| Parameter | Nilai | Sumber |
|---|---|---|
| Laju bakar asimtotik $\dot m''_\infty$ | 0,039 kg/(m²·s) | Babrauskas (1983); NUREG-1805 Tabel 3-2 |
| $k\beta$ | 0,7 m⁻¹ | Babrauskas (1983); NUREG-1805 Tabel 3-2 |
| Kalor pembakaran | 46,4 MJ/kg (efektif 40 MJ/kg) | NUREG-1805; Zhao dkk. (2020) |
| Densitas Nynas Nytro Libra, 20 °C | 875 kg/m³ | Data produk (pembanding 883–885 kg/m³: Zhao dkk. 2020; Ji dkk. 2022) |
| Korelasi laju bakar alternatif | 28,65 g/(m²s), kβ = 1,78 m⁻¹; 31,31 g/(m²s), kβ = 1,04 m⁻¹ (85 °C) | Zhao dkk. (2020); Zhang dkk. (2023) |

Volume minyak S1 = 22.000 kg / 875 kg/m³ = 25,1 m³, sehingga jarak G1 IEC 61936-1 adalah 10 m.

**Skenario** (`data_skenario.csv`):

| ID | Skenario | Minyak | Luas kolam | Angin | Sumber data |
|---|---|---|---|---|---|
| S1 | Trafo 36/60 MVA 150/22 kV, api di oil pit | 25,1 m³ | 48 m² | 2 m/s | volume: nameplate; pit: asumsi |
| S2 | Trafo yang sama, oil pit gagal (minyak meluap) | 25,1 m³ | 150 m² | 2 m/s | volume: nameplate; genangan: asumsi |
| S3 | IBT 500 MVA 500/150 kV, api di oil pit | 60 m³ | 120 m² | 3 m/s | nilai tipikal |
| S4 | Trafo distribusi 630 kVA di permukiman | 0,6 m³ | 4 m² | 1 m/s | nilai tipikal |

Kondisi udara: 30 °C (sesuai acuan nameplate), RH 80%.

## 6. Hasil Utama

Jarak bahaya diukur dari pusat kolam api, searah angin (kasus terburuk):

| ID | D [m] | Q [MW] | Durasi | 37,5 kW/m² | 12,5 kW/m² | 5 kW/m² | 1,6 kW/m² | q di jarak G1 IEC |
|---|---|---|---|---|---|---|---|---|
| S1 | 7,8 | 86 | 197 menit | 7,2 m | 13,4 m | 18,3 m | 27,2 m | 11,3 kW/m² (G1 = 10 m) |
| S2 | 13,8 | 271 | 63 menit | 6,9 m | 17,5 m | 25,2 m | 37,6 m | 13,4 kW/m² (G1 = 10 m) |
| S3 | 12,4 | 217 | 187 menit | 7,9 m | 17,4 m | 23,0 m | 32,9 m | 6,6 kW/m² (G1 = 15 m) |
| S4 | 2,3 | 6 | 71 menit | 3,3 m | 5,5 m | 7,7 m | 11,9 m | di bawah lingkup tabel IEC |

Temuan penting:
- **Model konsisten dengan IEC 61936-1.** Pada jarak G1, trafo tetangga menerima fluks 6,6 sampai 13,4 kW/m², masih di bawah ambang eskalasi 15 kW/m², tetapi dengan margin tipis. Trafo yang lebih dekat dari G1 memerlukan *fire wall* atau *deluge*.
- **Oil pit adalah pengaman utama.** Jika pit gagal (S2), zona 5 kW/m² melebar dari 18 m menjadi 25 m. Luas kolam adalah parameter paling sensitif.
- **Kasus terburuk terjadi pada angin lemah hingga sedang (1–2 m/s),** bukan angin kencang, karena api sudah miring tetapi belum memendek.
- **Waktu paparan menentukan keselamatan.** Peluang fatal ≥ 1% sampai 8,6 m untuk paparan 10 s, dan sampai 15,6 m untuk paparan 60 s.
- **Perbandingan dengan jurnal terbaru:** dengan korelasi laju bakar Zhao dkk. (2020) dan Zhang dkk. (2023), jarak 5 kW/m² S1 menjadi 16,0–16,8 m, dibanding 18,3 m dengan Babrauskas. Hasil model tidak sensitif terhadap pilihan korelasi, dan Babrauskas paling konservatif. SEP dari temperatur api terukur (σT⁴ = 63,8 kW/m²) hampir sama dengan Mudan & Croce (67 kW/m²), sehingga menjadi validasi silang.
- **Monte Carlo (1.500 sampel):** jarak 5 kW/m² P50 = 16,7 m dan P90 = 18,7 m. Peluang fluks di trafo tetangga melampaui 15 kW/m² sekitar 1%.
- **Surrogate ML:** Gradient Boosting mencapai R² = 0,998 dengan median galat 1,6%, lebih dari 1.000 kali lebih cepat dari model fisika (sekitar 1.600 kali pada uji kami; angka pasti bergantung pada mesin). Sebagai pembanding, regresi linear hanya mencapai R² = 0,84.

![Fluks radiasi vs jarak, S1](grafik_fluks_S1.png)

Grafik lain (pengaruh angin, korelasi laju bakar dari jurnal, tornado, Monte Carlo, surrogate ML) ada di notebook.

## 7. Verifikasi
Notebook menjalankan 29 uji otomatis (Bagian 4), dan semuanya lulus. Yang diuji:
- faktor pandang numerik (silinder diskretisasi) vs solusi analitik Mudan pada 12 kombinasi geometri, dengan galat maksimum 0,014%;
- limit medan jauh $F \to DL/(\pi X^2)$;
- limit laju pembakaran $\dot m''(D\to\infty)=\dot m''_\infty$;
- probit: $P(Y=5)=0{,}5$, dan 37,5 kW/m² selama 60 s hampir pasti fatal;
- transmisivitas berada dalam (0, 1] dan menurun terhadap jarak;
- konsistensi fisik: fluks menurun terhadap jarak, sisi hilir lebih berbahaya, kolam lebih besar lebih berbahaya.

Validasi silang dengan literatur: SEP σT⁴ dari temperatur api terukur (Zhao dkk., 2020) sesuai dengan SEP Mudan & Croce, dan jarak bebas minimum hasil model untuk mencapai q < 15 kW/m² (8,6–10,1 m dari tepi pit) lebih kecil daripada jarak G1 IEC 61936-1.

## 8. Asumsi dan Keterbatasan
- Hanya kebakaran kolam tunak yang dimodelkan. Ledakan tangki, *spray fire* awal, dan *boil-over* tidak dimodelkan.
- SEP diasumsikan seragam di permukaan api, dan api berbentuk silinder dengan diameter ekuivalen pit.
- Tidak ada efek penghalang (*fire wall*, bangunan) maupun pendinginan *deluge*.
- Volume minyak S1/S2 berasal dari nameplate, tetapi dimensi oil pit dan skenario S3/S4 masih berupa asumsi.
- Korelasi laju bakar terbaru diturunkan dari kolam berdiameter maksimal 1 m, sehingga penerapannya pada pit berdiameter sekitar 8 m merupakan ekstrapolasi.
- Model belum divalidasi langsung terhadap uji kebakaran trafo. Korelasi yang dipakai divalidasi penyusunnya terhadap uji kebakaran kolam hidrokarbon.
- Proyek ini untuk keperluan pembelajaran. Analisis resmi sebaiknya memakai perangkat tervalidasi (PHAST, ALOHA, FDS) dan data lapangan.

## 9. Referensi
1. Iqbal, N., & Salley, M. H. (2004). *Fire Dynamics Tools (FDTs)*, NUREG-1805, Bab 3. US Nuclear Regulatory Commission.
2. Babrauskas, V. (1983). Estimating large pool fire burning rates. *Fire Technology*, 19(4), 251–261.
3. Mudan, K. S. (1984). Thermal radiation hazards from hydrocarbon pool fires. *Progress in Energy and Combustion Science*, 10(1), 59–80.
4. Mudan, K. S., & Croce, P. A. (1988). Fire hazard calculations for large open hydrocarbon fires. *SFPE Handbook of Fire Protection Engineering*. NFPA.
5. Shokri, M., & Beyler, C. L. (1989). Radiation from large pool fires. *Journal of Fire Protection Engineering*, 1(4), 141–150.
6. Thomas, P. H. (1963). The size of flames from natural fires. *9th Symposium (International) on Combustion*, 844–859.
7. Center for Chemical Process Safety (1999). *Guidelines for Consequence Analysis of Chemical Releases*. AIChE.
8. Crowl, D. A., & Louvar, J. F. (2011). *Chemical Process Safety: Fundamentals with Applications* (3rd ed.). Prentice Hall.
9. Zhao, J., Wang, S., Zhang, J., Zhou, R., & Yang, R. (2020). Experimental study on the burning characteristics of transformer oil pool fires. *Energy & Fuels*, 34(4), 4967–4976. https://doi.org/10.1021/acs.energyfuels.0c00175
10. Zhang, S., Zhao, J., Zhang, Q., Zhang, J., & Jiang, H. (2023). Experimental study and numerical analysis of thermal hazard for fire accident in converter transformers. *Thermal Science and Engineering Progress*, 45, 102108.
11. Ji, J., Chen, X., Li, L., Zhu, H., Nie, J., & Han, Y. (2022). Fire risk assessment and experimental study of transformer insulating oil. *Advances in Civil Engineering*, 2022, 7185045.
12. El-Harbawi, M. (2022). Fire and explosion risks and consequences in electrical substations: A transformer case study. *ASME Open Journal of Engineering*, 1, 014501. https://doi.org/10.1115/1.4054143
13. Eisenberg, N. A., Lynch, C. J., & Breeding, R. J. (1975). *Vulnerability Model*. US Coast Guard, CG-D-136-75.
14. Cozzani, V., Gubinelli, G., & Salzano, E. (2006). Escalation thresholds in the assessment of domino accidental events. *Journal of Hazardous Materials*, 129(1–3), 1–21.
15. IEC 61936-1. *Power installations exceeding 1 kV AC and 1.5 kV DC – Part 1: AC*.
16. IEEE Std 979-2012. *IEEE Guide for Substation Fire Protection*.
17. NFPA 850. *Recommended Practice for Fire Protection for Electric Generating Plants and HVDC Converter Stations*.
18. Lees, F. P. (2012). *Lees' Loss Prevention in the Process Industries* (4th ed.). Butterworth-Heinemann.
19. Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. *JMLR*, 12, 2825–2830.
20. Repositori rujukan: [nesono/fire](https://github.com/nesono/fire).

## Lisensi
MIT, lihat [LICENSE](LICENSE).
