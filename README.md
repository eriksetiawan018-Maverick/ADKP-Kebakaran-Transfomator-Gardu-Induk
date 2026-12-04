# Pemodelan Radiasi Termal Kebakaran Minyak Trafo di Gardu Induk — Process Safety

| | |
|---|---|
| **Nama** | Erik Setiawan |
| **NPM** | 2506564102 |
| **Program** | Magister Teknik Kimia, Manajemen Keselamatan Proses, Universitas Indonesia |
| **Mata kuliah** | Analisis Data dalam Keselamatan Proses 2026 |
| **Dosen** | Ir. Riezqa Andika, Ph.D. |
| **Tugas** | UAS: Pembuatan Model First Principles - GitHub |
| **Development** | (1 Desember 2026) |

## Mulai di sini

| Link | Keterangan |
|:---:|---|
| [![Buka simulasi interaktif](https://img.shields.io/badge/Buka-simulasi%20interaktif-1f6feb)](https://eriksetiawan018-maverick.github.io/ADKP-Kebakaran-Transfomator-Gardu-Induk/) | Mencoba model langsung di browser dengan slider, tanpa kode |
| [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/eriksetiawan018-Maverick/ADKP-Kebakaran-Transfomator-Gardu-Induk/blob/main/Kebakaran_Trafo_Gardu_Induk_Pool_Fire.ipynb) | Menjalankan model Python lengkap (model utama tugas ini) |

Simulasi interaktif: https://eriksetiawan018-maverick.github.io/ADKP-Kebakaran-Transfomator-Gardu-Induk/

## Tentang
Model **first principle** (*solid flame model*) untuk menghitung **radiasi panas dan jarak aman** saat minyak trafo terbakar di *oil pit* gardu induk. Studi kasus memakai **nameplate trafo 36/60 MVA 150/22 kV di GI PLN** (22.000 kg minyak Nynas Libra = 25,1 m³). Hasilnya dibandingkan dengan jarak bebas trafo **IEC 61936-1** dan data eksperimen minyak trafo terbaru (Zhao dkk., 2020; Zhang dkk., 2023), lalu dilengkapi Monte Carlo dan *surrogate machine learning*.

![Kontur fluks radiasi](peta_radiasi_S1.png)

## Model
$$q'' = E\cdot F\cdot\tau$$

| Tahap | Model |
|---|---|
| Laju bakar | $\dot m'' = \dot m''_\infty(1-e^{-k\beta D})$ (Babrauskas) |
| Tinggi dan kemiringan api | Thomas; AGA |
| Daya emisi api $E$ | Mudan & Croce |
| Faktor pandang $F$ | integrasi numerik silinder miring (Mudan) |
| Transmisivitas $\tau$ | $2{,}02(P_wX)^{-0{,}09}$ (CCPS) |
| Dampak | ambang fluks, probit fatalitas Eisenberg, ambang efek domino 15 kW/m² |

## Hasil Utama (S1: trafo 60 MVA, pit 6 × 8 m, angin 2 m/s)

| Fluks | Jarak dari pusat api | Arti |
|---|---|---|
| 37,5 kW/m² | 7,2 m | kerusakan peralatan |
| 12,5 kW/m² | 13,4 m | 1% fatal dalam 1 menit |
| 5 kW/m² | 18,3 m | luka bakar dalam ~60 s |
| 1,6 kW/m² | 27,2 m | aman untuk paparan lama |

- Trafo tetangga pada jarak G1 IEC (10 m) menerima **11,3 kW/m²**, di bawah ambang efek domino 15 kW/m². Model konsisten dengan IEC 61936-1, tetapi marginnya tipis.
- Jika *oil pit* gagal dan minyak meluap, zona 5 kW/m² melebar dari 18 m menjadi **25 m**. Luas genangan adalah faktor paling berpengaruh.
- Kasus terburuk terjadi pada angin lemah (1–2 m/s), bukan angin kencang.
- Monte Carlo 1.500 sampel: peluang efek domino ke trafo tetangga sekitar **1%**. Surrogate Gradient Boosting mencapai R² = 0,998.

## Isi Repositori
| Berkas | Isi |
|---|---|
| `Kebakaran_Trafo_Gardu_Induk_Pool_Fire.ipynb` | Notebook utama (model, verifikasi, skenario, sensitivitas, Monte Carlo, ML) |
| `pool_fire_model.py` | Modul model Python |
| `data_skenario.csv`, `data_minyak_trafo.csv` | Data input beserta sumbernya |
| `index.html` | Simulasi interaktif (GitHub Pages) |
| `requirements.txt` | Pustaka yang dipakai (semua sudah ada di Colab) |

**Cara menjalankan:** klik **Open in Colab** lalu **Runtime → Run all** (±3 menit, *seed* = 42). Notebook bersifat mandiri dan membuat ulang semua data, grafik, dan tabel hasil.

## Keterbatasan
- Hanya kebakaran kolam tunak. Ledakan tangki dan *boil-over* tidak dimodelkan.
- Ukuran *oil pit* dan skenario S3/S4 masih asumsi. Model belum divalidasi langsung dengan uji kebakaran trafo skala penuh.
- Untuk pembelajaran. Analisis resmi sebaiknya memakai perangkat tervalidasi (PHAST, ALOHA, FDS).

## Referensi
Format APA 7. Tautan DOI dapat diklik untuk membuka artikel.

**a. Literatur (jurnal dan buku)**

1. Babrauskas, V. (1983). Estimating large pool fire burning rates. *Fire Technology*, 19(4), 251–261. https://doi.org/10.1007/BF02380810
2. Mudan, K. S. (1984). Thermal radiation hazards from hydrocarbon pool fires. *Progress in Energy and Combustion Science*, 10(1), 59–80.
3. Mudan, K. S., & Croce, P. A. (1988). Fire hazard calculations for large open hydrocarbon fires. Dalam *SFPE Handbook of Fire Protection Engineering*. NFPA.
4. Shokri, M., & Beyler, C. L. (1989). Radiation from large pool fires. *Journal of Fire Protection Engineering*, 1(4), 141–150.
5. Thomas, P. H. (1963). The size of flames from natural fires. *9th Symposium (International) on Combustion*, 844–859. https://doi.org/10.1016/B978-1-4832-2759-7.50093-5
6. Zhao, J., Wang, S., Zhang, J., Zhou, R., & Yang, R. (2020). Experimental study on the burning characteristics of transformer oil pool fires. *Energy & Fuels*, 34(4), 4967–4976. https://doi.org/10.1021/acs.energyfuels.0c00175
7. Zhang, S., Zhao, J., Zhang, Q., Zhang, J., & Jiang, H. (2023). Experimental study and numerical analysis of thermal hazard for fire accident in converter transformers. *Thermal Science and Engineering Progress*, 45, 102108. https://doi.org/10.1016/j.tsep.2023.102108
8. Ji, J., Chen, X., Li, L., Zhu, H., Nie, J., & Han, Y. (2022). Fire risk assessment and experimental study of transformer insulating oil. *Advances in Civil Engineering*, 2022, 7185045. https://doi.org/10.1155/2022/7185045
9. El-Harbawi, M. (2022). Fire and explosion risks and consequences in electrical substations: A transformer case study. *ASME Open Journal of Engineering*, 1, 014501. https://doi.org/10.1115/1.4054143
10. Cozzani, V., Gubinelli, G., & Salzano, E. (2006). Escalation thresholds in the assessment of domino accidental events. *Journal of Hazardous Materials*, 129(1–3), 1–21. https://doi.org/10.1016/j.jhazmat.2005.08.012
11. Eisenberg, N. A., Lynch, C. J., & Breeding, R. J. (1975). *Vulnerability Model: A Simulation System for Assessing Damage Resulting from Marine Spills* (CG-D-136-75). US Coast Guard.
12. Crowl, D. A., & Louvar, J. F. (2011). *Chemical Process Safety: Fundamentals with Applications* (3rd ed.). Prentice Hall.
13. Lees, F. P. (2012). *Lees' Loss Prevention in the Process Industries* (4th ed.). Butterworth-Heinemann.

**b. Standar dan pedoman keselamatan proses**

14. Center for Chemical Process Safety. (1999). *Guidelines for Consequence Analysis of Chemical Releases*. AIChE.
15. Iqbal, N., & Salley, M. H. (2004). *Fire Dynamics Tools (FDTs): Quantitative Fire Hazard Analysis Methods for the U.S. Nuclear Regulatory Commission Fire Protection Inspection Program* (NUREG-1805), Bab 3. US NRC.
16. IEC 61936-1:2021. *Power installations exceeding 1 kV AC and 1.5 kV DC – Part 1: AC*.
17. IEEE Std 979-2012. *IEEE Guide for Substation Fire Protection*.
18. NFPA 850. *Recommended Practice for Fire Protection for Electric Generating Plants and High Voltage Direct Current Converter Stations*.

**c. Dokumentasi pustaka Python**

19. Harris, C. R., et al. (2020). Array programming with NumPy. *Nature*, 585, 357–362. https://doi.org/10.1038/s41586-020-2649-2 (dokumentasi: https://numpy.org/doc/)
20. McKinney, W. (2010). Data structures for statistical computing in Python. *Proceedings of the 9th Python in Science Conference*, 56–61. https://doi.org/10.25080/Majora-92bf1922-00a (dokumentasi: https://pandas.pydata.org/docs/)
21. Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering*, 9(3), 90–95. https://doi.org/10.1109/MCSE.2007.55 (dokumentasi: https://matplotlib.org/stable/)
22. Pedregosa, F., et al. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830. https://jmlr.org/papers/v12/pedregosa11a.html (dokumentasi: https://scikit-learn.org/stable/)

**d. Repositori rujukan**

23. nesono. *fire*: implementasi model kebakaran kolam dalam Python. https://github.com/nesono/fire

## Lisensi
MIT, lihat [LICENSE](LICENSE).
