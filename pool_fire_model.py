"""
pool_fire_model.py
==================
Model first principle / semi-empiris kebakaran kolam (pool fire) minyak trafo
di gardu induk (GI) untuk analisis konsekuensi Process Safety.

Rangkaian model ("solid flame model", CCPS 1999; Mudan 1984):
1. Laju pembakaran massa per luas (Babrauskas):   m'' = m''_inf (1 - exp(-k*beta*D))
2. Tinggi api (Thomas 1963, dengan/tanpa angin) dan kemiringan api (AGA)
3. Daya emisi permukaan api / SEP (Mudan & Croce 1988)
4. Faktor pandang (view factor) silinder api -> target:
      - analitik untuk silinder tegak (Mudan 1984)
      - numerik (integrasi luas permukaan silinder miring) untuk kasus berangin
5. Transmisivitas atmosfer akibat uap air (Bagster & Pitblado / CCPS)
6. Fluks radiasi termal q = SEP * F * tau, jarak bahaya, dan model probit luka bakar

Satuan SI (kW/m2 untuk fluks radiasi) kecuali dinyatakan lain.

Referensi utama:
- Iqbal, N. & Salley, M.H. (2004). NUREG-1805 Fire Dynamics Tools, Bab 3. US NRC.
- Babrauskas, V. (1983). Estimating large pool fire burning rates. Fire Technology 19, 251-261.
- Mudan, K.S. (1984). Thermal radiation hazards from hydrocarbon pool fires.
  Prog. Energy Combust. Sci. 10, 59-80.
- Mudan, K.S. & Croce, P.A. (1988). Fire hazard calculations for large open
  hydrocarbon fires. SFPE Handbook of Fire Protection Engineering.
- Thomas, P.H. (1963). The size of flames from natural fires. 9th Symp. (Int.) Combustion.
- CCPS (1999). Guidelines for Consequence Analysis of Chemical Releases. AIChE.
- Crowl, D.A. & Louvar, J.F. (2011). Chemical Process Safety, 3rd ed. (probit, Bab 2).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from math import erf, sqrt

import numpy as np

G = 9.80665          # m/s2
R_GAS = 8.314462618  # J/(mol K)
P_ATM = 101325.0     # Pa

# ---------------------------------------------------------------------------
# 1. Data bahan bakar: minyak trafo mineral
#    - m''_inf, dHc, k*beta : Babrauskas, ditabelkan di NUREG-1805 (Iqbal & Salley 2004).
#    - dHc_eff 40 MJ/kg      : panas pembakaran efektif minyak trafo KI25X (Zhao dkk. 2020;
#                              Zhang dkk. 2023), dipakai sebagai pembanding.
#    - rho_liq 875 kg/m3     : Nynas Nytro Libra pada 20 C (data produk distributor),
#                              jenis minyak pada nameplate trafo studi kasus. Pembanding:
#                              883-885 kg/m3 untuk KI25X (Zhao dkk. 2020; Ji dkk. 2022).
#    - M_vap, T_boil         : asumsi (fraksi minyak berat) hanya untuk densitas uap pada
#                              korelasi kemiringan api; pengaruhnya kecil.
# ---------------------------------------------------------------------------
FUELS = {
    "minyak_trafo": dict(nama="Minyak trafo mineral (Nynas Nytro Libra)", m_inf=0.039, dHc=46.4e6,
                         dHc_eff=40.0e6, kbeta=0.7, rho_liq=875.0, M_vap=0.25, T_boil=600.0),
}

# Korelasi laju pembakaran m'' = m_inf (1 - exp(-k*beta*D)) untuk minyak trafo [kg/(m2 s), 1/m]
BURN_CORRELATIONS = {
    "babrauskas": dict(m_inf=0.039, kbeta=0.70,
                       sumber="Babrauskas (1983), NUREG-1805; data uji D = 1,2 dan 1,7 m"),
    "zhao2020": dict(m_inf=0.02865, kbeta=1.78,
                     sumber="Zhao dkk. (2020) Energy & Fuels 34(4); uji D = 0,2-1 m, suhu ruang"),
    "zhang2023_85C": dict(m_inf=0.03131, kbeta=1.04,
                          sumber="Zhang dkk. (2023) Therm. Sci. Eng. Prog. 45; uji D = 0,2-1 m, minyak 85 C"),
}

SIGMA = 5.670374419e-8   # konstanta Stefan-Boltzmann [W/(m2 K4)]

# Ambang fluks radiasi termal [kW/m2] dan efeknya (World Bank 1985; API 521; Lees 2012)
THRESHOLDS = {
    37.5: "Kerusakan peralatan proses; 100% fatal dalam 1 menit",
    15.0: "Ambang eskalasi/efek domino peralatan atmosferik (Cozzani dkk. 2005)",
    12.5: "Ignisi kayu dengan pilot flame; 1% fatal dalam 1 menit",
    5.0:  "Luka bakar derajat 2 dalam ~60 s (zona oranye ALOHA)",
    1.6:  "Tidak menimbulkan rasa sakit untuk paparan lama",
}


def equivalent_diameter(area: float) -> float:
    """Diameter ekuivalen kolam dari luas (bund/pit persegi panjang)."""
    return float(np.sqrt(4.0 * area / np.pi))


# ---------------------------------------------------------------------------
# 2. Laju pembakaran, tinggi api, kemiringan
# ---------------------------------------------------------------------------
def burning_rate(D: float, fuel: dict, correlation: str | None = None) -> float:
    """Laju pembakaran massa per luas [kg/(m2 s)], bentuk Babrauskas (1983):
    m'' = m''_inf (1 - exp(-k*beta*D)). correlation: None (pakai data fuel) atau
    kunci BURN_CORRELATIONS ('babrauskas', 'zhao2020', 'zhang2023_85C')."""
    c = fuel if correlation is None else BURN_CORRELATIONS[correlation]
    return c["m_inf"] * (1.0 - np.exp(-c["kbeta"] * D))


def air_density(T_amb: float) -> float:
    return P_ATM * 0.02896 / (R_GAS * T_amb)


def vapor_density(fuel: dict) -> float:
    return P_ATM * fuel["M_vap"] / (R_GAS * fuel["T_boil"])


def dimensionless_wind(u_w: float, m: float, D: float, fuel: dict) -> float:
    """u* = u_w / (g m'' D / rho_v)^(1/3)  (AGA / CCPS 1999)."""
    uc = (G * m * D / vapor_density(fuel)) ** (1.0 / 3.0)
    return u_w / uc


def flame_height(D: float, m: float, u_w: float, fuel: dict, T_amb: float = 303.15) -> float:
    """Tinggi (panjang) api visible [m] menurut Thomas (1963).
    Tanpa angin (u* <= 1): L/D = 42 (m''/(rho_a sqrt(gD)))^0.61
    Berangin         : L/D = 55 (m''/(rho_a sqrt(gD)))^0.67 (u*)^-0.21"""
    rho_a = air_density(T_amb)
    mstar = m / (rho_a * np.sqrt(G * D))
    us = dimensionless_wind(u_w, m, D, fuel)
    if us <= 1.0:
        return float(42.0 * D * mstar ** 0.61)
    return float(55.0 * D * mstar ** 0.67 * us ** -0.21)


def flame_tilt(D: float, m: float, u_w: float, fuel: dict) -> float:
    """Sudut kemiringan api dari vertikal [rad], korelasi AGA:
    cos(theta) = 1 (u* < 1),  cos(theta) = 1/sqrt(u*) (u* >= 1)."""
    us = dimensionless_wind(u_w, m, D, fuel)
    return 0.0 if us < 1.0 else float(np.arccos(1.0 / np.sqrt(us)))


def sep_flame_temperature(T_flame: float = 1030.0, emissivity: float = 1.0) -> float:
    """SEP [kW/m2] dari temperatur api, E = eps * sigma * T^4 (Model 1 pada Zhao dkk. 2020;
    temperatur api rata-rata terukur ~1030 K untuk minyak trafo)."""
    return emissivity * SIGMA * T_flame ** 4 / 1e3


def radiative_fraction_zhao(D: float) -> float:
    """Fraksi radiasi chi_r = 0.364 exp(-0.228 D) (Zhao dkk. 2020, D = 0,2-1 m)."""
    return 0.364 * np.exp(-0.228 * D)


def heskestad_height(Q_kW: float, D: float) -> float:
    """Tinggi api rata-rata Heskestad (tanpa angin), untuk pembanding: L = 0.235 Q^(2/5) - 1.02 D."""
    return 0.235 * Q_kW ** 0.4 - 1.02 * D


# ---------------------------------------------------------------------------
# 3. Daya emisi permukaan (Surface Emissive Power)
# ---------------------------------------------------------------------------
def sep_mudan_croce(D: float, E_max: float = 140.0, E_soot: float = 20.0, s: float = 0.12) -> float:
    """SEP [kW/m2] rata-rata, Mudan & Croce (1988): E = Emax e^(-sD) + Es (1 - e^(-sD)).
    Asap hitam api hidrokarbon besar menutupi zona luminous sehingga E turun dengan D."""
    return float(E_max * np.exp(-s * D) + E_soot * (1.0 - np.exp(-s * D)))


def sep_shokri_beyler(D: float) -> float:
    """SEP [kW/m2] menurut Shokri & Beyler (1989), dipakai di NUREG-1805: E = 58 * 10^(-0.00823 D)."""
    return float(58.0 * 10 ** (-0.00823 * D))


# ---------------------------------------------------------------------------
# 4. Faktor pandang
# ---------------------------------------------------------------------------
def view_factor_vertical_cylinder(X: float, R: float, H: float) -> tuple:
    """Faktor pandang analitik silinder tegak (jari-jari R, tinggi H) ke elemen
    target di permukaan tanah berjarak X dari sumbu (Mudan 1984; CCPS 1999).
    Mengembalikan (F_vertikal, F_horizontal, F_maks)."""
    S = X / R
    h = H / R
    if S <= 1.0:
        return 1.0, 1.0, 1.0
    A = (h ** 2 + S ** 2 + 1.0) / (2.0 * S)
    B = (1.0 + S ** 2) / (2.0 * S)
    Fv = (1.0 / (np.pi * S)) * np.arctan(h / np.sqrt(S ** 2 - 1.0)) \
        - (h / (np.pi * S)) * np.arctan(np.sqrt((S - 1.0) / (S + 1.0))) \
        + (A * h / (np.pi * S * np.sqrt(A ** 2 - 1.0))) * np.arctan(np.sqrt((A + 1.0) * (S - 1.0) / ((A - 1.0) * (S + 1.0))))
    Fh = ((B - 1.0 / S) / (np.pi * np.sqrt(B ** 2 - 1.0))) * np.arctan(np.sqrt((B + 1.0) * (S - 1.0) / ((B - 1.0) * (S + 1.0)))) \
        - ((A - 1.0 / S) / (np.pi * np.sqrt(A ** 2 - 1.0))) * np.arctan(np.sqrt((A + 1.0) * (S - 1.0) / ((A - 1.0) * (S + 1.0))))
    return float(Fv), float(Fh), float(np.hypot(Fv, Fh))


def view_factor_numeric(X, R: float, L: float, tilt: float = 0.0, z_t: float = 0.0,
                        y_t: float = 0.0, n_phi: int = 120, n_s: int = 80):
    """Faktor pandang numerik dari silinder api miring (oblique cylinder; penampang
    horizontal tetap lingkaran berjari-jari R, sumbu miring 'tilt' rad ke arah +x,
    panjang sumbu L) ke elemen target di (X, y_t, z_t).

        dF = cos(b1) cos(b2) / (pi S^2) dA

    Elemen permukaan api terlihat bila n_api . (T - P) > 0 (silinder cembung, tanpa
    self-shadowing). X boleh skalar atau array (divektorisasi).
    Mengembalikan (F_vertikal [target menghadap api, normal -x],
    F_horizontal [target menghadap atas], F_maks [orientasi optimum = |vektor F|])."""
    scalar = np.ndim(X) == 0
    Xa = np.atleast_1d(np.asarray(X, float))[:, None, None]
    phi = (np.arange(n_phi) + 0.5) * 2 * np.pi / n_phi
    s = (np.arange(n_s) + 0.5) * L / n_s
    PHI, SS = np.meshgrid(phi, s, indexing="ij")
    st, ct = np.sin(tilt), np.cos(tilt)
    Px = R * np.cos(PHI) + SS * st
    Py = R * np.sin(PHI)
    Pz = SS * ct
    # normal luar = dP/dphi x dP/ds ; |normal| dphi ds = dA
    nx = R * np.cos(PHI) * ct
    ny = R * np.sin(PHI) * ct
    nz = -R * np.cos(PHI) * st
    nn = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    dA = nn * (2 * np.pi / n_phi) * (L / n_s)
    nx, ny, nz = nx / nn, ny / nn, nz / nn
    vx, vy, vz = Xa - Px, y_t - Py, z_t - Pz          # dari permukaan api ke target
    S = np.sqrt(vx ** 2 + vy ** 2 + vz ** 2)
    cos1 = (nx * vx + ny * vy + nz * vz) / S
    w = np.where(cos1 > 0, cos1 * dA / (np.pi * S ** 2), 0.0)
    ux, uy, uz = -vx / S, -vy / S, -vz / S             # dari target ke elemen api
    Fv = np.sum(w * np.clip(-ux, 0, None), axis=(1, 2))
    Fh = np.sum(w * np.clip(uz, 0, None), axis=(1, 2))
    Fm = np.sqrt(np.sum(w * ux, axis=(1, 2)) ** 2 + np.sum(w * uy, axis=(1, 2)) ** 2
                 + np.sum(w * uz, axis=(1, 2)) ** 2)
    Fv, Fh, Fm = np.minimum(Fv, 1.0), np.minimum(Fh, 1.0), np.minimum(Fm, 1.0)
    if scalar:
        return float(Fv[0]), float(Fh[0]), float(Fm[0])
    return Fv, Fh, Fm


# ---------------------------------------------------------------------------
# 5. Transmisivitas atmosfer
# ---------------------------------------------------------------------------
def p_sat_water(T: float) -> float:
    """Tekanan uap jenuh air [Pa], rumus Magnus (Alduchov & Eskridge 1996)."""
    Tc = T - 273.15
    return 610.94 * np.exp(17.625 * Tc / (Tc + 243.04))


def transmissivity(path: float, RH: float, T_amb: float) -> float:
    """tau = 2.02 (Pw * X)^-0.09 (Pw dalam Pa, X dalam m; CCPS 1999 pers. 2.2.43).
    Dibatasi maksimum 1."""
    Pw = RH * p_sat_water(T_amb)
    return float(min(1.0, 2.02 * (Pw * max(path, 0.1)) ** -0.09))


# ---------------------------------------------------------------------------
# 6. Skenario, fluks radiasi, jarak bahaya, probit
# ---------------------------------------------------------------------------
@dataclass
class PoolFire:
    """Satu skenario pool fire. D = diameter (ekuivalen) kolam [m], u_w = angin [m/s]
    pada ketinggian ~ 1.6 m, RH = kelembapan relatif (0-1), T_amb [K]."""
    D: float = 9.0
    u_w: float = 2.0
    RH: float = 0.80
    T_amb: float = 303.15
    fuel_key: str = "minyak_trafo"
    V_oil: float | None = None     # volume minyak terbakar [m3] (opsional, untuk durasi)
    sep_model: str = "mudan"       # 'mudan', 'shokri', atau 'zhao2020' (sigma*T^4, T = 1030 K)
    burn_corr: str = "babrauskas"  # kunci BURN_CORRELATIONS
    E_max: float = 140.0
    m_scale: float = 1.0           # faktor pengali laju bakar (untuk ketidakpastian)
    _cache: dict = field(default_factory=dict, repr=False)

    @property
    def fuel(self) -> dict:
        return FUELS[self.fuel_key]

    @property
    def R(self) -> float:
        return self.D / 2.0

    @property
    def m(self) -> float:
        return self.m_scale * burning_rate(self.D, self.fuel, self.burn_corr)

    @property
    def L(self) -> float:
        return flame_height(self.D, self.m, self.u_w, self.fuel, self.T_amb)

    @property
    def tilt(self) -> float:
        return flame_tilt(self.D, self.m, self.u_w, self.fuel)

    @property
    def SEP(self) -> float:
        if self.sep_model == "shokri":
            return sep_shokri_beyler(self.D)
        if self.sep_model == "zhao2020":
            return sep_flame_temperature(1030.0)
        return sep_mudan_croce(self.D, E_max=self.E_max)

    @property
    def HRR_MW(self) -> float:
        """Laju pelepasan kalor total [MW]."""
        return self.m * self.fuel["dHc"] * np.pi * self.D ** 2 / 4.0 / 1e6

    @property
    def duration_min(self) -> float:
        if self.V_oil is None:
            return float("nan")
        burn_rate_vol = self.m * np.pi * self.D ** 2 / 4.0 / self.fuel["rho_liq"]   # m3/s
        return float(self.V_oil / burn_rate_vol / 60.0)

    def flux(self, X, downwind: bool = True, z_t: float = 0.0) -> np.ndarray:
        """Fluks radiasi [kW/m2] pada target berjarak X [m] dari pusat kolam
        (orientasi target optimum). downwind=True: target searah angin (kasus terburuk)."""
        X = np.atleast_1d(np.asarray(X, float))
        tilt = self.tilt if downwind else -self.tilt
        q = np.full_like(X, self.SEP)                  # di dalam/di tepi kolam: terselimuti api
        out = X > self.R + 0.05
        if out.any():
            Xo = X[out]
            if tilt == 0.0 and z_t == 0.0:
                F = np.array([view_factor_vertical_cylinder(x, self.R, self.L)[2] for x in Xo])
            else:
                F = view_factor_numeric(Xo, self.R, self.L, tilt=tilt, z_t=z_t)[2]
            tau = np.array([transmissivity(x - self.R, self.RH, self.T_amb) for x in Xo])
            q[out] = self.SEP * F * tau
        return q

    def flux_xy(self, x, y: float, n_phi: int = 90, n_s: int = 60) -> np.ndarray:
        """Fluks radiasi [kW/m2] pada titik-titik (x, y) di tanah, dengan pusat kolam di
        titik asal dan angin bertiup ke arah +x (api miring ke +x). x array, y skalar."""
        x = np.atleast_1d(np.asarray(x, float))
        r = np.hypot(x, y)
        q = np.full_like(x, self.SEP)
        out = r > self.R + 0.05
        if out.any():
            F = view_factor_numeric(x[out], self.R, self.L, tilt=self.tilt, y_t=y, n_phi=n_phi, n_s=n_s)[2]
            tau = np.array([transmissivity(ri - self.R, self.RH, self.T_amb) for ri in r[out]])
            q[out] = self.SEP * F * tau
        return q

    def point_source_flux(self, X, chi_r: float = 0.30) -> np.ndarray:
        """Model sumber titik (pembanding): q = tau chi_r Q / (4 pi X^2)."""
        X = np.atleast_1d(np.asarray(X, float))
        Q = self.HRR_MW * 1e3
        tau = np.array([transmissivity(x - self.R, self.RH, self.T_amb) for x in X])
        return tau * chi_r * Q / (4.0 * np.pi * X ** 2)

    def hazard_distance(self, q_thr: float, downwind: bool = True, x_max: float = 500.0,
                        n_scan: int = 40) -> float:
        """Jarak terjauh dari pusat kolam [m] di mana fluks >= q_thr.
        Pemindaian kasar (log-spaced) untuk mencari titik potong terakhir, lalu bisection.
        Mengembalikan R bila fluks sudah di bawah ambang tepat di tepi kolam
        (tetapi SEP >= ambang), 0 bila SEP < ambang, dan x_max bila melebihi domain."""
        if self.SEP < q_thr:
            return 0.0
        xs = self.R + np.logspace(-1, np.log10(x_max - self.R), n_scan)
        q = self.flux(xs, downwind)
        above = np.where(q >= q_thr)[0]
        if above.size == 0:
            return float(self.R)
        i = above[-1]
        if i == len(xs) - 1:
            return float(x_max)
        lo, hi = xs[i], xs[i + 1]
        while hi - lo > 0.01:
            mid = 0.5 * (lo + hi)
            if self.flux(mid, downwind)[0] >= q_thr:
                lo = mid
            else:
                hi = mid
        return float(0.5 * (lo + hi))


def probit_burn_fatality(q_kW, t_s):
    """Probit kematian akibat luka bakar (Eisenberg dkk. 1975; Crowl & Louvar Tabel 2-5):
    Y = -14.9 + 2.56 ln(t I^(4/3) / 10^4), I dalam W/m2.  Mengembalikan probabilitas (0-1)."""
    I = np.asarray(q_kW, float) * 1e3
    with np.errstate(divide="ignore"):
        Y = -14.9 + 2.56 * np.log(np.maximum(t_s * I ** (4.0 / 3.0) / 1e4, 1e-300))
    return probit_to_prob(Y)


def probit_to_prob(Y):
    Y = np.asarray(Y, float)
    return 0.5 * (1.0 + np.vectorize(erf)((Y - 5.0) / sqrt(2.0)))
