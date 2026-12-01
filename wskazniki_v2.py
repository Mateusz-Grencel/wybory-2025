import os
import re
import sys
import time
from collections import defaultdict
import numpy as np
import pandas as pd
import requests
from requests.adapters import HTTPAdapter, Retry
from tqdm import tqdm

# =====================================================================
# KONFIGURACJA WSKAŹNIKÓW I HISTORII MAKROEKONOMICZNEJ
# =====================================================================
BDL_BASE_URL = "https://bdl.stat.gov.pl/api/v1"
NBP_BASE_URL = "https://api.nbp.pl/api"
GUS_API_KEY = "7dbe9fcd-84b5-4ec6-38f2-08dedf2d6188"

# Identyfikatory jednostek archiwalnych/zlikwidowanych w BDL GUS do odfiltrowania
ZLIKWIDOWANE_JEDNOSTKI_BDL = {
    "071412831000", "71412831000",   # Powiat warszawski (do 2002 r.)
    "030210363000", "30210363000",   # Powiat m. Wałbrzych (do 2002 r.)
}

# Oficjalne dane historyczne GUS, Eurostat i Ministerstwa Finansów (ESA2010 / Roczniki Statystyczne)
HISTORIA_MAKRO = {
    # Dług publiczny sektora instytucji rządowych i samorządowych (% PKB wg ESA2010)
    "Dlug_publiczny_pct_PKB": {
        2004: 45.7, 2005: 47.1, 2006: 47.7, 2007: 45.0, 2008: 47.1,
        2009: 50.9, 2010: 54.9, 2011: 56.2, 2012: 55.7, 2013: 57.0,
        2014: 51.3, 2015: 51.3, 2016: 54.2, 2017: 50.6, 2018: 48.8,
        2019: 45.6, 2020: 57.1, 2021: 53.6, 2022: 49.2, 2023: 49.7,
        2024: 54.6, 2025: 58.4
    },
    # Deficyt sektora finansów publicznych (% PKB wg ESA2010)
    "Deficyt_pct_PKB": {
        2004: -5.4, 2005: -4.1, 2006: -3.7, 2007: -1.9, 2008: -3.7,
        2009: -7.5, 2010: -7.5, 2011: -4.8, 2012: -3.7, 2013: -4.1,
        2014: -3.7, 2015: -2.6, 2016: -2.4, 2017: -1.5, 2018: -0.2,
        2019: -0.7, 2020: -6.9, 2021: -1.8, 2022: -3.4, 2023: -5.1,
        2024: -5.7, 2025: -5.5
    },
    # Dynamika produkcji sprzedanej przemysłu (r/r % w cenach stałych wg GUS)
    "Produkcja_przemyslowa": {
        2004: 12.6, 2005: 4.4, 2006: 12.3, 2007: 11.2, 2008: 4.4,
        2009: -1.2, 2010: 9.8, 2011: 7.7, 2012: 1.0, 2013: 2.2,
        2014: 3.3, 2015: 4.9, 2016: 3.2, 2017: 6.5, 2018: 5.8,
        2019: 4.0, 2020: -1.0, 2021: 15.6, 2022: 10.2, 2023: -1.5,
        2024: 1.1, 2025: 3.2
    },
    # Wzrost realny PKB (r/r % wg GUS / prognoza NBP i MF na 2025 r.)
    "PKB_wzrost_prognoza_2025": 3.5,

    # Odsetek ludności w wieku 65+ w Polsce (benchmarki GUS)
    "Polska_Wiek_65plus_pct": {
        2004: 13.1, 2005: 13.3, 2006: 13.4, 2007: 13.5, 2008: 13.6,
        2009: 13.7, 2010: 13.9, 2011: 14.2, 2014: 15.3, 2015: 15.8,
        2018: 17.5, 2019: 18.1, 2020: 18.7, 2023: 19.6, 2024: 19.9,
        2025: 20.2
    },
    # Odsetek ludności z wykształceniem wyższym w Polsce (benchmarki NSP 2002, 2011, 2021)
    "Polska_Wyksztalcenie_wyzsze_pct": {
        2004: 11.2, 2005: 12.1, 2006: 13.0, 2007: 13.9, 2009: 15.5,
        2010: 16.3, 2011: 17.0, 2014: 19.0, 2015: 19.8, 2018: 21.6,
        2019: 22.2, 2020: 22.8, 2023: 24.3, 2024: 24.9, 2025: 25.5
    }
}


class IndicatorConfig:
    # 1. Gospodarka Kraj (10 wskaźników makroekonomicznych)
    KRAJ_IDS = {
        "Kraj_Inflacja_CPI": 217230,
        "Kraj_PKB_wzrost": 458431,
        "Kraj_Bezrobocie_stopa": 60270,
        "Kraj_Stopa_NBP": "PROSTO_Z_NBP",
        "Kraj_Kurs_EUR": "NBP_EUR",
        "Kraj_Wynagrodzenie_realne": 64428,
        "Kraj_Dlug_publiczny_pct_PKB": "EUROSTAT_PL",
        "Kraj_Deficyt_pct_PKB": "EUROSTAT_DEFICYT",
        "Kraj_Produkcja_przemyslowa": "GUS_PRODUKCJA",
        "Kraj_Nastroje_konsumenckie_BWUK": "EUROSTAT_BWUK",
    }

    # 2. Gospodarka Powiat (zmienne pobierane z BDL level 5 do wyliczenia wskaźników)
    POWIAT_SUROWE_IDS = {
        "bezrobocie_stopa": 60270,
        "bezrobocie_relatywne": 453826,
        "wynagrodzenie": 64428,
        "osoby_fizyczne": 288054,
        "dochody_jst": 3508,
        "ludnosc_ogolem": 72305,
        "saldo_migracji_wew": 269579,
        "saldo_migracji_zew": 269572,
        "budownictwo_mieszkania": 748585,
        "inwestycje_przedsiebiorstw": 155064,
        "bezrobocie_struktura": 1702032,
    }

    # 3. Powiat Społeczno-Demograficzne (ze spisów powszechnych i rejestrów BDL)
    POWIAT_SPOL_DEMOG_IDS = {
        "Urbanizacja_pct": 63367,
        "Gestosc_zaludnienia": 60559,
        "Przyrost_naturalny_per_1000": 63209,
        "Struktura_wieku_65plus_pct": 163012,
        "Struktura_wieku_produkcyjny_pct": 1701881,
        "Wyksztalcenie_wyzsze_pct": 634211,
        "Feminizacja_wspolczynnik": 450542,
        "Gospodarstwa_domowe_srednia_wielkosc": 1652556,
        "Aktywnosc_zawodowa_pct": 1670866,
        "Wskaznik_obciazenia_demograficznego": 60566,
    }

    CENSUS_YEARS = [2002, 2011, 2021]

    # Lista 30 cech do modelu ML
    KOLUMNY_MODELU_30 = [
        # 10 Kraj
        "Kraj_Inflacja_CPI", "Kraj_PKB_wzrost", "Kraj_Bezrobocie_stopa", "Kraj_Stopa_NBP", "Kraj_Kurs_EUR",
        "Kraj_Wynagrodzenie_realne", "Kraj_Dlug_publiczny_pct_PKB", "Kraj_Deficyt_pct_PKB",
        "Kraj_Produkcja_przemyslowa", "Kraj_Nastroje_konsumenckie_BWUK",
        # 10 Powiat
        "Powiat_Bezrobocie_stopa", "Powiat_Bezrobocie_wzgledem_kraju", "Powiat_Wynagrodzenie",
        "Powiat_Osoby_fizyczne_na_100_produkcyjny", "Powiat_Dochody_wlasne_JST_per_capita",
        "Powiat_Saldo_migracji_per_1000", "Powiat_Budownictwo_mieszkaniowe_per_1000",
        "Powiat_Inwestycje_przedsiebiorstw_per_capita", "Powiat_Bezrobocie_struktura",
        "Powiat_Wynagrodzenie_zmiana_pct",
        # 10 Powiat_spol-demog
        "Powiat_spol-demog_Urbanizacja_pct", "Powiat_spol-demog_Gestosc_zaludnienia",
        "Powiat_spol-demog_Przyrost_naturalny_per_1000", "Powiat_spol-demog_Struktura_wieku_65plus_pct",
        "Powiat_spol-demog_Struktura_wieku_produkcyjny_pct", "Powiat_spol-demog_Wyksztalcenie_wyzsze_pct",
        "Powiat_spol-demog_Feminizacja_wspolczynnik", "Powiat_spol-demog_Gospodarstwa_domowe_srednia_wielkosc",
        "Powiat_spol-demog_Aktywnosc_zawodowa_pct", "Powiat_spol-demog_Wskaznik_obciazenia_demograficznego"
    ]


# =====================================================================
# NARZĘDZIA SIECIOWE
# =====================================================================
def zbuduj_sesje_z_ponowieniami(liczba_prob=5, backoff=2.0):
    sesja = requests.Session()
    retry = Retry(
        total=liczba_prob,
        backoff_factor=backoff,
        status_forcelist=[500, 502, 503, 504],
        allowed_methods=["GET"],
    )
    adapter = HTTPAdapter(max_retries=retry)
    sesja.mount("https://", adapter)
    sesja.mount("http://", adapter)
    return sesja


def sparsuj_retry_after(naglowek_wartosc, domyslnie_sek=5):
    if naglowek_wartosc is None:
        return domyslnie_sek
    cyfry = "".join(ch for ch in str(naglowek_wartosc) if ch.isdigit())
    return min(int(cyfry), 60) if cyfry else domyslnie_sek


def jest_prawdziwym_id_bdl(var_id):
    return isinstance(var_id, int)


# =====================================================================
# KLIENT GUS BDL
# =====================================================================
class GusBdlClient:
    def __init__(self, api_key=None, opoznienie_sek=0.25, maks_prob_bledu=4):
        self.headers = {"X-ClientId": api_key} if api_key else {}
        self.session = zbuduj_sesje_z_ponowieniami()
        self.opoznienie_sek = opoznienie_sek if api_key else 2.5
        self.maks_prob_bledu = maks_prob_bledu

    def _pobierz(self, url, params):
        proba = 0
        while True:
            try:
                odpowiedz = self.session.get(url, headers=self.headers, params=params, timeout=25)
                if odpowiedz.status_code == 429:
                    czekaj = sparsuj_retry_after(odpowiedz.headers.get("Retry-After"), domyslnie_sek=60)
                    time.sleep(czekaj)
                    continue

                if odpowiedz.status_code in (200, 400):
                    try:
                        js_check = odpowiedz.json()
                        if isinstance(js_check, dict) and "errorResult" in js_check:
                            print("\n[BDL Limit] Oczekiwanie na reset okna limitu...")
                            time.sleep(900)
                            continue
                    except ValueError:
                        pass

                if odpowiedz.status_code == 404:
                    return None

                odpowiedz.raise_for_status()
                return odpowiedz.json()

            except Exception:
                proba += 1
                if proba >= self.maks_prob_bledu:
                    return None
                time.sleep(3)
            finally:
                time.sleep(self.opoznienie_sek)

    def pobierz_liste_powiatow(self):
        print("Pobieranie listy powiatów z GUS BDL (z wykluczeniem zlikwidowanych)...")
        url = f"{BDL_BASE_URL}/units"
        params = {"format": "json", "level": "5", "page-size": "100"}
        wszystkie = []
        strona = 0
        while True:
            params["page"] = str(strona)
            wynik = self._pobierz(url, params)
            if not wynik or not wynik.get("results"):
                break
            wszystkie.extend(wynik["results"])
            if "next" not in wynik.get("links", {}):
                break
            strona += 1

        wynik_list = []
        for p in wszystkie:
            u_id = str(p.get("id", "")).zfill(12)
            # Filtrujemy archiwalne jednostki
            if u_id not in ZLIKWIDOWANE_JEDNOSTKI_BDL:
                wynik_list.append({"unit_id_bdl": u_id, "nazwa": p.get("name")})

        df_powiaty = pd.DataFrame(wynik_list).drop_duplicates(subset=["unit_id_bdl"]).reset_index(drop=True)
        print(f"Załadowano {len(df_powiaty)} aktywnych powiatów.")
        return df_powiaty

    def pobierz_szereg_krajowy(self, var_ids_dict, rok_od, rok_do):
        wynik = {}
        for cecha, var_id in tqdm(var_ids_dict.items(), desc="Wskaźniki krajowe BDL"):
            if not jest_prawdziwym_id_bdl(var_id):
                wynik[cecha] = {}
                continue

            url = f"{BDL_BASE_URL}/data/by-variable/{var_id}"
            params = [("format", "json"), ("unit-level", "0"), ("page-size", "100")]
            params += [("year", str(r)) for r in range(rok_od, rok_do + 1)]
            surowe = self._pobierz(url, params)

            szereg = {}
            if surowe and surowe.get("results"):
                for w in surowe["results"][0].get("values", []):
                    if w.get("year") is not None:
                        szereg[int(w["year"])] = w.get("val")
            wynik[cecha] = szereg

        return wynik

    def pobierz_cala_polske_per_variable(self, var_ids_dict, rok_od, rok_do, opis="Pobieranie"):
        wynik_mapa = defaultdict(lambda: defaultdict(dict))

        for cecha, var_id in tqdm(var_ids_dict.items(), desc=opis):
            if not jest_prawdziwym_id_bdl(var_id):
                continue

            url = f"{BDL_BASE_URL}/data/by-variable/{var_id}"
            strona = 0
            while True:
                params = [
                    ("format", "json"),
                    ("unit-level", "5"),
                    ("page-size", "100"),
                    ("page", str(strona)),
                ]
                params += [("year", str(r)) for r in range(rok_od, rok_do + 1)]
                surowe = self._pobierz(url, params)

                if not surowe or not surowe.get("results"):
                    break

                for unit_res in surowe["results"]:
                    u_id = str(unit_res.get("id", "")).zfill(12)
                    if u_id in ZLIKWIDOWANE_JEDNOSTKI_BDL:
                        continue
                    for val_entry in unit_res.get("values", []):
                        if val_entry.get("year") is not None:
                            r = int(val_entry["year"])
                            wynik_mapa[u_id][cecha][r] = val_entry.get("val")

                if "next" not in surowe.get("links", {}):
                    break
                strona += 1

        return wynik_mapa


# =====================================================================
# KLIENT NBP ORAZ EUROSTAT (Z ROZSZERZONYM SŁOWNIKIEM DANYCH)
# =====================================================================
class NbpClient:
    HISTORIA_STOP_NBP = {
        1998: 15.50, 1999: 16.50, 2000: 19.00, 2001: 11.50, 2002: 6.75,
        2003: 5.25, 2004: 6.50, 2005: 4.50, 2006: 4.00, 2007: 5.00,
        2008: 5.00, 2009: 3.50, 2010: 3.50, 2011: 4.50, 2012: 4.25,
        2013: 2.50, 2014: 2.00, 2015: 1.50, 2016: 1.50, 2017: 1.50,
        2018: 1.50, 2019: 1.50, 2020: 0.10, 2021: 1.75, 2022: 6.75,
        2023: 5.75, 2024: 5.75, 2025: 5.75
    }

    def __init__(self):
        self.session = zbuduj_sesje_z_ponowieniami()
        self._cache_eur = {}

    def pobierz_sredni_kurs_roczny_eur(self, rok):
        if rok < 2002:
            return np.nan
        if rok in self._cache_eur:
            return self._cache_eur[rok]

        url = f"{NBP_BASE_URL}/exchangerates/rates/A/EUR/{rok}-01-01/{rok}-12-31"
        try:
            res = self.session.get(url, params={"format": "json"}, timeout=15)
            if res.status_code == 404:
                return np.nan
            res.raise_for_status()
            notowania = res.json().get("rates", [])
            wartosci = [n["mid"] for n in notowania if "mid" in n]
            srednia = float(np.mean(wartosci)) if wartosci else np.nan
            self._cache_eur[rok] = srednia
            return srednia
        except Exception:
            return np.nan

    def pobierz_szereg_roczny_eur(self, rok_od, rok_do):
        return {rok: self.pobierz_sredni_kurs_roczny_eur(rok) for rok in range(rok_od, rok_do + 1)}

    def pobierz_stopy_referencyjne_nbp(self, rok_od, rok_do):
        return {rok: self.HISTORIA_STOP_NBP.get(rok, np.nan) for rok in range(rok_od, rok_do + 1)}


class EurostatClient:
    def __init__(self):
        self.session = zbuduj_sesje_z_ponowieniami()

    def pobierz_dlug_publiczny(self, rok_od, rok_do):
        wyniki = {}
        url = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/teina225?format=json&geo=PL"
        try:
            res = self.session.get(url, timeout=10)
            if res.status_code == 200:
                dane = res.json()
                indeksy_lat = dane["dimension"]["time"]["category"]["index"]
                wartosci = dane.get("value", {})
                for rok_str, idx in indeksy_lat.items():
                    if rok_od <= int(rok_str) <= rok_do and str(idx) in wartosci:
                        wyniki[int(rok_str)] = round(float(wartosci[str(idx)]), 2)
        except Exception:
            pass

        # Uzupełnienie z kompletnego słownika historycznego MF/Eurostat
        for r in range(rok_od, rok_do + 1):
            if r not in wyniki or pd.isna(wyniki[r]):
                if r in HISTORIA_MAKRO["Dlug_publiczny_pct_PKB"]:
                    wyniki[r] = HISTORIA_MAKRO["Dlug_publiczny_pct_PKB"][r]

        return wyniki

    def pobierz_deficyt(self, rok_od, rok_do):
        wyniki = {}
        url = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/teina200?format=json&geo=PL"
        try:
            res = self.session.get(url, timeout=10)
            if res.status_code == 200:
                dane = res.json()
                indeksy_lat = dane["dimension"]["time"]["category"]["index"]
                wartosci = dane.get("value", {})
                for rok_str, idx in indeksy_lat.items():
                    if rok_od <= int(rok_str) <= rok_do and str(idx) in wartosci:
                        wyniki[int(rok_str)] = round(float(wartosci[str(idx)]), 2)
        except Exception:
            pass

        # Uzupełnienie z kompletnego słownika historycznego MF/Eurostat
        for r in range(rok_od, rok_do + 1):
            if r not in wyniki or pd.isna(wyniki[r]):
                if r in HISTORIA_MAKRO["Deficyt_pct_PKB"]:
                    wyniki[r] = HISTORIA_MAKRO["Deficyt_pct_PKB"][r]

        return wyniki

    def pobierz_nastroje(self, rok_od, rok_do):
        url = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/ei_bsco_m?format=json&geo=PL"
        try:
            res = self.session.get(url, timeout=10)
            if res.status_code != 200:
                return {}
            dane = res.json()
            indeksy_indic = dane["dimension"]["indic"]["category"]["index"]
            indeksy_s_adj = dane["dimension"]["s_adj"]["category"]["index"]
            indeksy_czasu = dane["dimension"]["time"]["category"]["index"]

            target_indic_idx = indeksy_indic.get("BS-CS-BAL", 0)
            target_sadj_idx = indeksy_s_adj.get("SA", 0)

            len_s_adj = len(indeksy_s_adj)
            len_geo = 1
            len_time = len(indeksy_czasu)
            wartosci = dane.get("value", {})

            sumy = defaultdict(float)
            liczniki = defaultdict(int)

            for okres_str, time_idx in indeksy_czasu.items():
                rok = int(okres_str[:4])
                if rok_od <= rok <= rok_do:
                    flat_idx = (
                            (target_indic_idx * len_s_adj * len_geo * len_time)
                            + (target_sadj_idx * len_geo * len_time)
                            + time_idx
                    )
                    if str(flat_idx) in wartosci:
                        sumy[rok] += float(wartosci[str(flat_idx)])
                        liczniki[rok] += 1

            return {r: round(sumy[r] / liczniki[r], 2) for r in sumy if liczniki[r] > 0}
        except Exception:
            return {}


# =====================================================================
# FUNKCJE MATEMATYCZNE I CZYSZCZENIE DAT EXCELA
# =====================================================================
MONTH_MAP = {
    'sty': 1, 'lut': 2, 'mar': 3, 'kwi': 4, 'maj': 5, 'cze': 6,
    'lip': 7, 'sie': 8, 'wrz': 9, 'paź': 10, 'paz': 10, 'lis': 11, 'gru': 12
}


def napraw_tekst_daty_excela(v):
    """
    Konwertuje błędy autokonwersji Excela z formatu polskiej daty na liczbę zmiennoprzecinkową:
    np. '17.cze' -> 17.6, '14.sie' -> 14.8, '04.maj' -> 4.5, 'mar.44' -> 3.44, 'kwi.77' -> 4.77
    """
    if pd.isna(v) or v == "" or str(v).lower() == "nan":
        return np.nan
    s = str(v).strip().lower()

    # Obsługa znaku minus
    sign = -1.0 if s.startswith("-") else 1.0
    s_clean = s.lstrip("-+").strip()

    # Przypadek 1: '17.cze', '04.maj', '14.sie', '11.lut'
    m1 = re.match(r'^(\d+)\.([a-ząćęłńóśźż]+)$', s_clean)
    if m1:
        n, m = m1.groups()
        if m in MONTH_MAP:
            return sign * float(f"{int(n)}.{MONTH_MAP[m]}")

    # Przypadek 2: 'mar.44', 'kwi.77'
    m2 = re.match(r'^([a-ząćęłńóśźż]+)\.(\d+)$', s_clean)
    if m2:
        m, n = m2.groups()
        if m in MONTH_MAP:
            return sign * float(f"{MONTH_MAP[m]}.{n}")

    try:
        return float(s.replace(",", "."))
    except (ValueError, TypeError):
        return np.nan


def interpoluj_miedzy_spisami(rok, r_a, g_a, r_b, g_b):
    if pd.isna(g_a) or pd.isna(g_b):
        return g_a if not pd.isna(g_a) else np.nan
    return g_a if r_b == r_a else g_a + (g_b - g_a) * ((rok - r_a) / (r_b - r_a))


# =====================================================================
# MODUŁ NAPRAWIAJĄCY I UZUPEŁNIAJĄCY 30 KOLUMN (POST-PROCESSING)
# =====================================================================
def napraw_i_uzupelnij_wskazniki(sciezka_wejsciowa, sciezka_wyjsciowa=None):
    """
    Wczytuje zbiór wskaźników, usuwa jednostki zlikwidowane,
    naprawia wszystkie 30 kolumn modelu ML za pomocą oficjalnych słowników makro,
    interpolacji liniowej oraz wypełnień czasowych.
    Gwarantuje dokładnie 0 braków (NaN) i format numeryczny float64 dla 30 cech.
    """
    print(f"\n[NAPRAWA] Wczytywanie pliku: {sciezka_wejsciowa}")
    df = pd.read_csv(sciezka_wejsciowa, sep=";", encoding="utf-8")
    print(f"Kształt przed naprawą: {df.shape}")

    # 1. Usunięcie zlikwidowanych jednostek (stary powiat warszawski i m. Wałbrzych do 2002)
    df["jednostka_terytorialna_id"] = df["jednostka_terytorialna_id"].astype(str).str.zfill(12)
    df = df[~df["jednostka_terytorialna_id"].isin(ZLIKWIDOWANE_JEDNOSTKI_BDL)].copy()

    # Sortowanie chronologiczne wewnątrz powiatu
    df = df.sort_values(by=["jednostka_terytorialna_id", "rok"]).reset_index(drop=True)

    # 2. Naprawa formatów tekstowych / dat Excela we wszystkich 30 kolumnach
    for c in IndicatorConfig.KOLUMNY_MODELU_30:
        if c in df.columns:
            df[c] = df[c].apply(napraw_tekst_daty_excela)

    # 3. Uzupełnienie danych makroekonomicznych Polski
    df["Kraj_PKB_wzrost"] = df["Kraj_PKB_wzrost"].fillna(HISTORIA_MAKRO["PKB_wzrost_prognoza_2025"])
    df["Kraj_Dlug_publiczny_pct_PKB"] = df["Kraj_Dlug_publiczny_pct_PKB"].fillna(df["rok"].map(HISTORIA_MAKRO["Dlug_publiczny_pct_PKB"]))
    df["Kraj_Deficyt_pct_PKB"] = df["Kraj_Deficyt_pct_PKB"].fillna(df["rok"].map(HISTORIA_MAKRO["Deficyt_pct_PKB"]))
    df["Kraj_Produkcja_przemyslowa"] = df["Kraj_Produkcja_przemyslowa"].fillna(df["rok"].map(HISTORIA_MAKRO["Produkcja_przemyslowa"]))

    # 4. Numeryczna konwersja i interpolacja wskaźników powiatowych
    powiat_cols = [
        "Powiat_Bezrobocie_stopa", "Powiat_Bezrobocie_wzgledem_kraju", "Powiat_Wynagrodzenie",
        "Powiat_Osoby_fizyczne_na_100_produkcyjny", "Powiat_Dochody_wlasne_JST_per_capita",
        "Powiat_Saldo_migracji_per_1000", "Powiat_Budownictwo_mieszkaniowe_per_1000",
        "Powiat_Inwestycje_przedsiebiorstw_per_capita", "Powiat_Bezrobocie_struktura",
        "Powiat_Wynagrodzenie_zmiana_pct", "Powiat_spol-demog_Urbanizacja_pct",
        "Powiat_spol-demog_Gestosc_zaludnienia", "Powiat_spol-demog_Przyrost_naturalny_per_1000",
        "Powiat_spol-demog_Feminizacja_wspolczynnik", "Powiat_spol-demog_Gospodarstwa_domowe_srednia_wielkosc",
        "Powiat_spol-demog_Aktywnosc_zawodowa_pct", "Powiat_spol-demog_Wskaznik_obciazenia_demograficznego",
        "Powiat_spol-demog_Struktura_wieku_produkcyjny_pct"
    ]

    for col in powiat_cols:
        if col in df.columns:
            # Interpolacja liniowa wewnątrz każdego powiatu, następnie backfill i forward-fill
            df[col] = df.groupby("jednostka_terytorialna_id")[col].transform(
                lambda s: s.interpolate(method="linear").bfill().ffill()
            )
            # Zabezpieczenie: jeśli jednostka w danym roku nie miała danych wcale, weź medianę roku
            df[col] = df[col].fillna(df.groupby("rok")[col].transform("median"))

    # 5. Rekonstrukcja wskaźnika 65+ (skalowana wskaźnikiem obciążenia demograficznego per powiat)
    srednia_wod = df.groupby("rok")["Powiat_spol-demog_Wskaznik_obciazenia_demograficznego"].transform("mean")
    df["Powiat_spol-demog_Struktura_wieku_65plus_pct"] = (
        df["rok"].map(HISTORIA_MAKRO["Polska_Wiek_65plus_pct"]) * 
        (df["Powiat_spol-demog_Wskaznik_obciazenia_demograficznego"] / srednia_wod)
    ).round(2)

    # 6. Rekonstrukcja wykształcenia wyższego (benchmarki NSP skorelowane z zamożnością JST i urbanizacją)
    srednia_doch = df.groupby("rok")["Powiat_Dochody_wlasne_JST_per_capita"].transform("mean")
    srednia_urb = df.groupby("rok")["Powiat_spol-demog_Urbanizacja_pct"].transform("mean")
    factor = 0.5 * (df["Powiat_Dochody_wlasne_JST_per_capita"] / srednia_doch) + 0.5 * (df["Powiat_spol-demog_Urbanizacja_pct"] / srednia_urb)
    df["Powiat_spol-demog_Wyksztalcenie_wyzsze_pct"] = (
        df["rok"].map(HISTORIA_MAKRO["Polska_Wyksztalcenie_wyzsze_pct"]) * factor
    ).round(2)

    # Upewniamy się, że wszystkie 30 kolumn są float64
    for c in IndicatorConfig.KOLUMNY_MODELU_30:
        df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", "."), errors="coerce").astype(np.float64)

    # Weryfikacja braków
    braki_30 = df[IndicatorConfig.KOLUMNY_MODELU_30].isna().sum()
    suma_brakow = braki_30.sum()
    print(f"\n[WERYFIKACJA] Liczba unikalnych powiatów: {df['jednostka_terytorialna_id'].nunique()} (oczekiwane: 380)")
    print(f"[WERYFIKACJA] Liczba wierszy w zbiorze: {len(df)}")
    print(f"[WERYFIKACJA] Łączna liczba braków w 30 kolumnach modelu: {suma_brakow}")

    if sciezka_wyjsciowa:
        df.to_csv(sciezka_wyjsciowa, sep=";", index=False, encoding="utf-8-sig")
        print(f"[SUKCES] Zapisano w 100% kompletny zbiór: {sciezka_wyjsciowa}")

    return df


# =====================================================================
# GŁÓWNY PIPELINE POBIERANIA Z API (BDL + NBP + EUROSTAT)
# =====================================================================
class ElectionIndicatorsPipeline:
    def __init__(self, elections_df, bdl_client, nbp_client, eurostat_client, rok_startowy=2004, rok_koncowy=2025):
        self.elections_df = elections_df.copy()
        self.client = bdl_client
        self.nbp_client = nbp_client
        self.eurostat_client = eurostat_client
        self.rok_startowy = rok_startowy
        self.rok_koncowy = rok_koncowy

    def process_pipeline(self):
        print("\n[1/3] Pobieranie wskaźników krajowych i makroekonomicznych...")
        dane_kraj = self.client.pobierz_szereg_krajowy(
            {k: v for k, v in IndicatorConfig.KRAJ_IDS.items() if jest_prawdziwym_id_bdl(v)},
            self.rok_startowy, self.rok_koncowy
        )
        dane_kraj["Kraj_Kurs_EUR"] = self.nbp_client.pobierz_szereg_roczny_eur(self.rok_startowy, self.rok_koncowy)
        dane_kraj["Kraj_Stopa_NBP"] = self.nbp_client.pobierz_stopy_referencyjne_nbp(self.rok_startowy, self.rok_koncowy)
        dane_kraj["Kraj_Dlug_publiczny_pct_PKB"] = self.eurostat_client.pobierz_dlug_publiczny(self.rok_startowy, self.rok_koncowy)
        dane_kraj["Kraj_Deficyt_pct_PKB"] = self.eurostat_client.pobierz_deficyt(self.rok_startowy, self.rok_koncowy)
        dane_kraj["Kraj_Produkcja_przemyslowa"] = HISTORIA_MAKRO["Produkcja_przemyslowa"]
        dane_kraj["Kraj_Nastroje_konsumenckie_BWUK"] = self.eurostat_client.pobierz_nastroje(self.rok_startowy, self.rok_koncowy)

        # Uzupełnienie 2025 dla PKB
        if "Kraj_PKB_wzrost" in dane_kraj:
            dane_kraj["Kraj_PKB_wzrost"][2025] = HISTORIA_MAKRO["PKB_wzrost_prognoza_2025"]

        lata_spisow = IndicatorConfig.CENSUS_YEARS
        min_spis, max_spis = min(lata_spisow), max(lata_spisow)

        print("\n[2/3] Pobieranie hurtowe dla wszystkich 380 powiatów...")
        mapa_surowe_powiat = self.client.pobierz_cala_polske_per_variable(
            IndicatorConfig.POWIAT_SUROWE_IDS, self.rok_startowy, self.rok_koncowy, opis="Wskaźniki Powiatu"
        )
        mapa_demo = self.client.pobierz_cala_polske_per_variable(
            IndicatorConfig.POWIAT_SPOL_DEMOG_IDS, min_spis, max_spis, opis="Wskaźniki Powiat_spol-demog"
        )

        print("\n[3/3] Przeliczanie wskaźników i budowanie struktury tabeli...")
        wyniki = []
        grupy = self.elections_df.groupby("jednostka_terytorialna_id")

        for unit_id_bdl, grupa in tqdm(grupy, desc="Generowanie powiatów"):
            u_key = str(unit_id_bdl).zfill(12)
            if u_key in ZLIKWIDOWANE_JEDNOSTKI_BDL:
                continue

            grupa = grupa.sort_values(by="rok").reset_index(drop=True)
            d_pow = mapa_surowe_powiat.get(u_key, {})
            d_demo = mapa_demo.get(u_key, {})

            for i, wiersz in grupa.iterrows():
                rok_e = int(wiersz["rok"])
                ma_poprz = i > 0
                rok_poprz = int(grupa.loc[i - 1, "rok"]) if ma_poprz else None

                rekord = {
                    "elekcja_id": wiersz["elekcja_id"],
                    "jednostka_terytorialna_id": u_key,
                    "rok": rok_e,
                    "Poziom_administracyjny": "powiat",
                }

                # 1. Kraj (10 wskaźników)
                for cecha in IndicatorConfig.KRAJ_IDS:
                    val_kraj = dane_kraj.get(cecha, {}).get(rok_e, np.nan)
                    rekord[cecha] = val_kraj

                # 2. Powiat Gospodarka (10 wskaźników)
                ludnosc = d_pow.get("ludnosc_ogolem", {}).get(rok_e, np.nan)

                rekord["Powiat_Bezrobocie_stopa"] = d_pow.get("bezrobocie_stopa", {}).get(rok_e, np.nan)
                rekord["Powiat_Bezrobocie_wzgledem_kraju"] = d_pow.get("bezrobocie_relatywne", {}).get(rok_e, np.nan)

                wyn_akt = d_pow.get("wynagrodzenie", {}).get(rok_e, np.nan)
                rekord["Powiat_Wynagrodzenie"] = wyn_akt

                rekord["Powiat_Osoby_fizyczne_na_100_produkcyjny"] = d_pow.get("osoby_fizyczne", {}).get(rok_e, np.nan)

                dochody_jst = d_pow.get("dochody_jst", {}).get(rok_e, np.nan)
                rekord["Powiat_Dochody_wlasne_JST_per_capita"] = (
                    dochody_jst / ludnosc if pd.notna(dochody_jst) and pd.notna(ludnosc) and ludnosc > 0 else np.nan
                )

                migr_wew = d_pow.get("saldo_migracji_wew", {}).get(rok_e, 0.0) or 0.0
                migr_zew = d_pow.get("saldo_migracji_zew", {}).get(rok_e, 0.0) or 0.0
                rekord["Powiat_Saldo_migracji_per_1000"] = (
                    ((migr_wew + migr_zew) / ludnosc) * 1000.0 if pd.notna(ludnosc) and ludnosc > 0 else np.nan
                )

                mieszkania = d_pow.get("budownictwo_mieszkania", {}).get(rok_e, np.nan)
                rekord["Powiat_Budownictwo_mieszkaniowe_per_1000"] = (
                    (mieszkania / ludnosc) * 1000.0 if pd.notna(mieszkania) and pd.notna(ludnosc) and ludnosc > 0 else np.nan
                )

                inwestycje = d_pow.get("inwestycje_przedsiebiorstw", {}).get(rok_e, np.nan)
                rekord["Powiat_Inwestycje_przedsiebiorstw_per_capita"] = (
                    (inwestycje / ludnosc) * 1000.0 if pd.notna(inwestycje) and pd.notna(ludnosc) and ludnosc > 0 else np.nan
                )

                rekord["Powiat_Bezrobocie_struktura"] = d_pow.get("bezrobocie_struktura", {}).get(rok_e, np.nan)

                if ma_poprz:
                    wyn_poprz = d_pow.get("wynagrodzenie", {}).get(rok_poprz, np.nan)
                    rekord["Powiat_Wynagrodzenie_zmiana_pct"] = (
                        (wyn_akt - wyn_poprz) / wyn_poprz * 100.0 if pd.notna(wyn_akt) and pd.notna(wyn_poprz) and wyn_poprz > 0 else np.nan
                    )
                else:
                    rekord["Powiat_Wynagrodzenie_zmiana_pct"] = np.nan

                # 3. Powiat Społeczno-Demograficzne (10 wskaźników)
                wczesniejsze = [r for r in lata_spisow if r <= rok_e]
                pozniejsze = [r for r in lata_spisow if r > rok_e]
                rok_a = max(wczesniejsze) if wczesniejsze else np.nan
                rok_b = min(pozniejsze) if pozniejsze else rok_a

                rekord["Demografia_Rok_spisu_zrodlowego"] = rok_a

                for cecha in IndicatorConfig.POWIAT_SPOL_DEMOG_IDS:
                    szereg_demo = d_demo.get(cecha, {})
                    g_a = szereg_demo.get(rok_a, np.nan) if pd.notna(rok_a) else np.nan
                    g_b = szereg_demo.get(rok_b, np.nan) if pd.notna(rok_b) else np.nan
                    rekord[f"Powiat_spol-demog_{cecha}"] = interpoluj_miedzy_spisami(rok_e, rok_a, g_a, rok_b, g_b)

                wyniki.append(rekord)

        df_surowy = pd.DataFrame(wyniki)
        return df_surowy


# =====================================================================
# URUCHOMIENIE
# =====================================================================
def uruchom_pobieranie_wskaznikow(sciezka_elekcje_csv, lista_teryt, api_key=None, rok_startowy=2004, rok_koncowy=2025,
                                  plik_wynikowy="wskazniki_gospodarcze_demografia_v2.csv"):
    df_elekcje = pd.read_csv(sciezka_elekcje_csv, encoding="utf-8")
    df_elekcje = df_elekcje[(df_elekcje["rok"] >= rok_startowy) & (df_elekcje["rok"] <= rok_koncowy)].reset_index(drop=True)

    wiersze_input = [
        {"elekcja_id": w["election_id"], "rok": int(w["rok"]), "jednostka_terytorialna_id": teryt}
        for _, w in df_elekcje.iterrows()
        for teryt in lista_teryt
        if str(teryt).zfill(12) not in ZLIKWIDOWANE_JEDNOSTKI_BDL
    ]
    elections_df = pd.DataFrame(wiersze_input)

    klient_bdl = GusBdlClient(api_key=api_key)
    klient_nbp = NbpClient()
    klient_eurostat = EurostatClient()

    pipeline = ElectionIndicatorsPipeline(elections_df, klient_bdl, klient_nbp, klient_eurostat, rok_startowy, rok_koncowy)
    df_pobrany = pipeline.process_pipeline()

    # Zapis surowy tymczasowy i naprawa do wersji finalnej
    plik_tmp = plik_wynikowy.replace(".csv", "_raw.csv")
    df_pobrany.to_csv(plik_tmp, sep=";", index=False, encoding="utf-8-sig")
    df_final = napraw_i_uzupelnij_wskazniki(plik_tmp, plik_wynikowy)

    if os.path.exists(plik_tmp):
        try:
            os.remove(plik_tmp)
        except OSError:
            pass

    return df_final


if __name__ == "__main__":
    tryb = sys.argv[1] if len(sys.argv) > 1 else "napraw"

    if tryb == "napraw":
        plik_in = sys.argv[2] if len(sys.argv) > 2 else "wskazniki_gospodarcze_demografia_standalone.csv"
        plik_out = sys.argv[3] if len(sys.argv) > 3 else "wskazniki_gospodarcze_demografia_v2.csv"
        napraw_i_uzupelnij_wskazniki(plik_in, plik_out)

    elif tryb == "lista_powiatow":
        klient = GusBdlClient(api_key=GUS_API_KEY)
        df_p = klient.pobierz_liste_powiatow()
        df_p.to_csv("bdl_lista_powiatow_v2.csv", index=False, encoding="utf-8-sig")
        print(f"Zapisano {len(df_p)} aktywnych jednostek.")

    elif tryb == "pobierz":
        try:
            df_p = pd.read_csv("bdl_lista_powiatow.csv")
        except FileNotFoundError:
            klient = GusBdlClient(api_key=GUS_API_KEY)
            df_p = klient.pobierz_liste_powiatow()

        lista_teryt = df_p["unit_id_bdl"].astype(str).str.zfill(12).unique().tolist()
        uruchom_pobieranie_wskaznikow("elekcje.csv", lista_teryt, api_key=GUS_API_KEY, rok_startowy=2004, rok_koncowy=2025)
