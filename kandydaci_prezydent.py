import pandas as pd
import numpy as np
import os

# ==============================================================================
# SŁOWNIK HISTORII POPARCIA PARTII I BLOKÓW POLITYCZNYCH (1990 - 2025)
# Pozwala połączyć każdego kandydata z wynikami jego formacji w ostatnich
# wyborach do Sejmu, Parlamentu Europejskiego, Samorządu (Sejmiki) oraz Referendum.
# ==============================================================================
HISTORIA_WYBORCZA_PARTII = {
    # --- ROK 1990 ---
    (1990, "NSZZ Solidarność"): {"blok": "Prawica_konserwatywna", "sejm": 35.0, "pe": 0.0, "samorzad": 53.0, "referendum": 0.0},
    (1990, "KO Solidarność"): {"blok": "Centrum_liberalne", "sejm": 35.0, "pe": 0.0, "samorzad": 53.0, "referendum": 0.0},
    (1990, "SdRP"): {"blok": "Lewica", "sejm": 25.0, "pe": 0.0, "samorzad": 5.0, "referendum": 0.0},
    (1990, "PSL"): {"blok": "Nurt_ludowy", "sejm": 15.0, "pe": 0.0, "samorzad": 10.0, "referendum": 0.0},
    (1990, "KPN"): {"blok": "Prawica_konserwatywna", "sejm": 0.0, "pe": 0.0, "samorzad": 0.0, "referendum": 0.0},
    (1990, "bezpartyjny"): {"blok": "Antysystem_protest", "sejm": 0.0, "pe": 0.0, "samorzad": 0.0, "referendum": 0.0},

    # --- ROK 1995 (Poprzedni Sejm: 1993, Samorząd: 1994) ---
    (1995, "SdRP"): {"blok": "Lewica", "sejm": 20.41, "pe": 0.0, "samorzad": 20.0, "referendum": 0.0},
    (1995, "NSZZ Solidarn."): {"blok": "Prawica_konserwatywna", "sejm": 5.41, "pe": 0.0, "samorzad": 15.0, "referendum": 0.0},
    (1995, "Unia Wolności"): {"blok": "Centrum_liberalne", "sejm": 10.59, "pe": 0.0, "samorzad": 18.0, "referendum": 0.0},
    (1995, "ROP"): {"blok": "Prawica_konserwatywna", "sejm": 4.42, "pe": 0.0, "samorzad": 5.0, "referendum": 0.0},
    (1995, "PSL"): {"blok": "Nurt_ludowy", "sejm": 15.40, "pe": 0.0, "samorzad": 25.0, "referendum": 0.0},
    (1995, "Unia Pracy"): {"blok": "Lewica", "sejm": 7.28, "pe": 0.0, "samorzad": 3.0, "referendum": 0.0},
    (1995, "ZChN"): {"blok": "Prawica_konserwatywna", "sejm": 6.37, "pe": 0.0, "samorzad": 5.0, "referendum": 0.0},
    (1995, "UPR"): {"blok": "Antysystem_protest", "sejm": 3.18, "pe": 0.0, "samorzad": 1.0, "referendum": 0.0},
    (1995, "Samoobrona"): {"blok": "Antysystem_protest", "sejm": 2.78, "pe": 0.0, "samorzad": 1.0, "referendum": 0.0},
    (1995, "Polska Partia Narodowa (wcześniej PWN)"): {"blok": "Antysystem_protest", "sejm": 0.11, "pe": 0.0, "samorzad": 0.0, "referendum": 0.0},

    # --- ROK 2000 (Poprzedni Sejm: 1997, Samorząd: 1998, Referendum konstytucyjne: 1997) ---
    (2000, "SLD / UP"): {"blok": "Lewica", "sejm": 27.13, "pe": 0.0, "samorzad": 31.0, "referendum": 42.86},
    (2000, "AWS"): {"blok": "Prawica_konserwatywna", "sejm": 33.83, "pe": 0.0, "samorzad": 34.0, "referendum": 42.86},
    (2000, "PSL"): {"blok": "Nurt_ludowy", "sejm": 7.31, "pe": 0.0, "samorzad": 12.0, "referendum": 42.86},
    (2000, "Samoobrona"): {"blok": "Antysystem_protest", "sejm": 0.08, "pe": 0.0, "samorzad": 2.0, "referendum": 42.86},
    (2000, "UPR"): {"blok": "Antysystem_protest", "sejm": 2.03, "pe": 0.0, "samorzad": 1.0, "referendum": 42.86},
    (2000, "ChDRP"): {"blok": "Prawica_konserwatywna", "sejm": 0.0, "pe": 0.0, "samorzad": 0.0, "referendum": 42.86},
    (2000, "Porozumienie Polskie"): {"blok": "Prawica_konserwatywna", "sejm": 5.56, "pe": 0.0, "samorzad": 2.0, "referendum": 42.86},
    (2000, "Koalicja dla Polski"): {"blok": "Prawica_konserwatywna", "sejm": 5.56, "pe": 0.0, "samorzad": 2.0, "referendum": 42.86},
    (2000, "PPS"): {"blok": "Lewica", "sejm": 0.0, "pe": 0.0, "samorzad": 0.0, "referendum": 42.86},
    (2000, "Stronnictwo Narodowe"): {"blok": "Prawica_konserwatywna", "sejm": 0.0, "pe": 0.0, "samorzad": 0.0, "referendum": 42.86},

    # --- ROK 2005 (Poprzedni Sejm: 2001, PE: 2004, Samorząd: 2002, Referendum UE: 2003) ---
    (2005, "PiS"): {"blok": "Prawica_konserwatywna", "sejm": 9.50, "pe": 12.67, "samorzad": 16.0, "referendum": 58.85},
    (2005, "PO"): {"blok": "Centrum_liberalne", "sejm": 12.68, "pe": 24.10, "samorzad": 16.0, "referendum": 58.85},
    (2005, "Samoobrona"): {"blok": "Antysystem_protest", "sejm": 10.20, "pe": 10.78, "samorzad": 15.0, "referendum": 58.85},
    (2005, "SdPl"): {"blok": "Lewica", "sejm": 41.04, "pe": 5.33, "samorzad": 24.0, "referendum": 58.85},
    (2005, "PSL"): {"blok": "Nurt_ludowy", "sejm": 8.98, "pe": 6.34, "samorzad": 10.0, "referendum": 58.85},
    (2005, "UPR"): {"blok": "Antysystem_protest", "sejm": 0.0, "pe": 1.87, "samorzad": 1.0, "referendum": 58.85},
    (2005, "PD"): {"blok": "Centrum_liberalne", "sejm": 3.10, "pe": 7.33, "samorzad": 2.0, "referendum": 58.85},
    (2005, "PPN"): {"blok": "Antysystem_protest", "sejm": 0.0, "pe": 0.0, "samorzad": 0.0, "referendum": 58.85},
    (2005, "ONP-LP"): {"blok": "Prawica_konserwatywna", "sejm": 0.0, "pe": 0.0, "samorzad": 0.0, "referendum": 58.85},
    (2005, "KPN-OP"): {"blok": "Prawica_konserwatywna", "sejm": 0.0, "pe": 0.0, "samorzad": 0.0, "referendum": 58.85},

    # --- ROK 2010 (Poprzedni Sejm: 2007, PE: 2009, Samorząd: 2006) ---
    (2010, "PO"): {"blok": "Centrum_liberalne", "sejm": 41.51, "pe": 44.43, "samorzad": 27.18, "referendum": 0.0},
    (2010, "PiS"): {"blok": "Prawica_konserwatywna", "sejm": 32.11, "pe": 27.40, "samorzad": 25.08, "referendum": 0.0},
    (2010, "SLD"): {"blok": "Lewica", "sejm": 13.15, "pe": 12.34, "samorzad": 14.25, "referendum": 0.0},
    (2010, "Wolność i Praworz."): {"blok": "Antysystem_protest", "sejm": 0.0, "pe": 1.10, "samorzad": 0.0, "referendum": 0.0},
    (2010, "PSL"): {"blok": "Nurt_ludowy", "sejm": 8.91, "pe": 7.01, "samorzad": 13.24, "referendum": 0.0},
    (2010, "Stron. Demokr."): {"blok": "Centrum_liberalne", "sejm": 0.0, "pe": 0.0, "samorzad": 0.0, "referendum": 0.0},
    (2010, "Samoobrona"): {"blok": "Antysystem_protest", "sejm": 1.53, "pe": 1.46, "samorzad": 5.60, "referendum": 0.0},
    (2010, "Prawica RP"): {"blok": "Prawica_konserwatywna", "sejm": 0.0, "pe": 1.95, "samorzad": 0.0, "referendum": 0.0},
    (2010, "PPP"): {"blok": "Lewica", "sejm": 0.99, "pe": 0.70, "samorzad": 0.0, "referendum": 0.0},

    # --- ROK 2015 (Poprzedni Sejm: 2011, PE: 2014, Samorząd: 2014) ---
    (2015, "PiS"): {"blok": "Prawica_konserwatywna", "sejm": 29.89, "pe": 31.78, "samorzad": 32.65, "referendum": 0.0},
    (2015, "PO"): {"blok": "Centrum_liberalne", "sejm": 39.18, "pe": 32.13, "samorzad": 26.29, "referendum": 0.0},
    (2015, "KORWiN"): {"blok": "Antysystem_protest", "sejm": 1.06, "pe": 7.15, "samorzad": 3.89, "referendum": 0.0},
    (2015, "SLD"): {"blok": "Lewica", "sejm": 8.24, "pe": 9.44, "samorzad": 8.79, "referendum": 0.0},
    (2015, "PSL"): {"blok": "Nurt_ludowy", "sejm": 8.36, "pe": 6.80, "samorzad": 23.68, "referendum": 0.0},
    (2015, "Twój Ruch"): {"blok": "Centrum_liberalne", "sejm": 10.02, "pe": 3.58, "samorzad": 1.0, "referendum": 0.0},
    (2015, "Ruch Narodowy"): {"blok": "Prawica_konserwatywna", "sejm": 0.0, "pe": 1.40, "samorzad": 1.57, "referendum": 0.0},
    (2015, "KNP"): {"blok": "Antysystem_protest", "sejm": 1.06, "pe": 7.15, "samorzad": 3.89, "referendum": 0.0},
    (2015, "Demokracja Bezp."): {"blok": "Centrum_liberalne", "sejm": 0.0, "pe": 0.0, "samorzad": 0.0, "referendum": 0.0},

    # --- ROK 2020 (Poprzedni Sejm: 2019, PE: 2019, Samorząd: 2018, Referendum JOW: 2015) ---
    (2020, "PiS"): {"blok": "Prawica_konserwatywna", "sejm": 43.59, "pe": 45.38, "samorzad": 34.13, "referendum": 7.80},
    (2020, "PO (KO)"): {"blok": "Centrum_liberalne", "sejm": 27.40, "pe": 38.47, "samorzad": 26.97, "referendum": 7.80},
    (2020, "Konfederacja"): {"blok": "Antysystem_protest", "sejm": 6.81, "pe": 4.55, "samorzad": 1.59, "referendum": 7.80},
    (2020, "PSL (KP)"): {"blok": "Nurt_ludowy", "sejm": 8.55, "pe": 38.47, "samorzad": 12.07, "referendum": 7.80},
    (2020, "Lewica (Wiosna)"): {"blok": "Lewica", "sejm": 12.56, "pe": 6.06, "samorzad": 6.62, "referendum": 7.80},
    (2020, "KNP / Polexit"): {"blok": "Antysystem_protest", "sejm": 0.0, "pe": 0.0, "samorzad": 0.0, "referendum": 7.80},
    (2020, "Federacja dla RP"): {"blok": "Prawica_konserwatywna", "sejm": 0.0, "pe": 0.0, "samorzad": 0.0, "referendum": 7.80},
    (2020, "Unia Pracy"): {"blok": "Lewica", "sejm": 0.0, "pe": 0.0, "samorzad": 0.0, "referendum": 7.80},
    (2020, "RPE"): {"blok": "Prawica_konserwatywna", "sejm": 0.0, "pe": 0.0, "samorzad": 0.0, "referendum": 7.80},

    # --- ROK 2025 (Poprzedni Sejm: 2023, PE: 2024, Samorząd: 2024, Referendum: 2023) ---
    (2025, "PiS"): {"blok": "Prawica_konserwatywna", "sejm": 35.38, "pe": 36.16, "samorzad": 34.27, "referendum": 40.91},
    (2025, "PO (KO)"): {"blok": "Centrum_liberalne", "sejm": 30.70, "pe": 37.06, "samorzad": 30.59, "referendum": 40.91},
    (2025, "Konfederacja"): {"blok": "Antysystem_protest", "sejm": 7.16, "pe": 12.08, "samorzad": 7.23, "referendum": 40.91},
    (2025, "Polska 2050"): {"blok": "Nurt_ludowy", "sejm": 14.40, "pe": 6.91, "samorzad": 14.25, "referendum": 40.91},
    (2025, "Razem"): {"blok": "Lewica", "sejm": 8.61, "pe": 6.30, "samorzad": 6.32, "referendum": 40.91},
    (2025, "Lewica"): {"blok": "Lewica", "sejm": 8.61, "pe": 6.30, "samorzad": 6.32, "referendum": 40.91},
    (2025, "Federacja"): {"blok": "Prawica_konserwatywna", "sejm": 0.0, "pe": 0.0, "samorzad": 0.0, "referendum": 40.91},
    (2025, "Ruch 777"): {"blok": "Prawica_konserwatywna", "sejm": 0.0, "pe": 0.0, "samorzad": 0.0, "referendum": 40.91},
    (2025, "Ruch Dobrobytu"): {"blok": "Antysystem_protest", "sejm": 0.0, "pe": 0.0, "samorzad": 0.0, "referendum": 40.91},
    (2025, "Bezpartyjni"): {"blok": "Inne_niezalezny", "sejm": 1.86, "pe": 0.93, "samorzad": 3.01, "referendum": 40.91},
}

BLOKI_POLITYCZNE = [
    "Prawica_konserwatywna",
    "Centrum_liberalne",
    "Lewica",
    "Nurt_ludowy",
    "Antysystem_protest",
    "Inne_niezalezny"
]


class AnalizatorWyborczy:
    def __init__(self, sciezka_do_pliku="kandydaci_prezydent.xlsx"):
        self.sciezka_do_pliku = sciezka_do_pliku
        try:
            self.df_raw = pd.read_excel(sciezka_do_pliku)
            print(f"[AnalizatorWyborczy] Pomyślnie załadowano plik: {sciezka_do_pliku}")
        except Exception as e:
            self.df_raw = None
            print(f"[AnalizatorWyborczy] Błąd podczas ładowania pliku: {e}")

        self.df_kandydaci_all = None
        self.df_kandydaci_train = None
        self.df_kandydaci_pred_2025 = None
        self.df_ground_truth_2025 = None
        self.df_wyniki_rok = None

    @staticmethod
    def _normalizuj_procent(x):
        """Konwertuje dowolny format (string '39.96%', float 0.2954 lub 39.96) na ujednoliconą skalę 0.0 - 100.0%."""
        if pd.isna(x):
            return 0.0
        
        # Jeśli string zawiera znak %, to już jest w skali procentowej (np. '0.83%' -> 0.83)
        if isinstance(x, str) and '%' in x:
            s = x.replace('%', '').replace(',', '.').strip()
            try:
                return round(float(s), 4)
            except ValueError:
                return 0.0

        s = str(x).strip().replace(',', '.')
        if s in ('-', '', 'nan', 'none', 'null'):
            return 0.0
        try:
            val = float(s)
            # Jeśli wartość to ułamek dziesiętny bez % (np. float 0.2954 z Excela dla 2020 i 2025), mnóż przez 100
            if 0.0 < val <= 1.0:
                return round(val * 100.0, 4)
            return round(val, 4)
        except ValueError:
            return 0.0

    def analiza_plik_prezydent_kandydaci(self):
        """
        Przygotowuje kompletną bazę kandydatów:
        1. Standaryzuje typy i skale procentowe.
        2. Dołącza historię osobistych startów kandydata (bez leakage).
        3. Łączy każdego kandydata z wynikami jego partii w Sejmie, PE, Samorządzie i Referendum.
        4. Koduje bloki ideologiczne metodą One-Hot Encoding.
        5. Rozdziela zbiór na Train (1990-2020), Predykcję 2025 (target=NaN) i Ground Truth 2025.
        """
        if self.df_raw is None:
            return None

        try:
            df = self.df_raw.copy()
            df.columns = [str(c).replace('\n', ' ').strip() for c in df.columns]

            # 1. Normalizacja kolumn liczbowych i tekstowych
            df['Wiek w wyborach'] = pd.to_numeric(df['Wiek w wyborach'], errors='coerce').fillna(0)
            df['Ranga urzedu'] = pd.to_numeric(df['Ranga urzedu'], errors='coerce').fillna(0)
            df['Lata w polityce'] = pd.to_numeric(df['Lata w polityce'], errors='coerce').fillna(0)

            df['Wynik_I_Tury_proc'] = df['Wynik I tury'].apply(self._normalizuj_procent)
            df['Wynik_II_Tury_proc'] = df['Wynik II tury'].apply(self._normalizuj_procent)
            df['Czy_Wygral_Bin'] = df['Czy wygral'].apply(lambda x: 1 if str(x).strip().upper() == 'TAK' else 0)
            df['Czy_Przeszedl_Do_II_Tury'] = np.where(df['Wynik_II_Tury_proc'] > 0.0, 1, 0)

            # 2. Dynamiczne wyliczenie historii osobistych startów kandydata (chronologicznie, brak leakage)
            df_sorted = df.sort_values(by=['Rok kandydowania', 'Nazwisko', 'Imie']).reset_index(drop=True)
            historia_osobista = {}  # (Imie, Nazwisko) -> list of previous results

            prev_starts = []
            prev_results = []
            for _, row in df_sorted.iterrows():
                key = (str(row['Imie']).strip(), str(row['Nazwisko']).strip())
                past_results = historia_osobista.get(key, [])

                prev_starts.append(len(past_results))
                prev_results.append(past_results[-1] if past_results else 0.0)

                # Dodajemy bieżący wynik do historii po odczytaniu (nie będzie widoczny dla samego siebie)
                if key not in historia_osobista:
                    historia_osobista[key] = []
                historia_osobista[key].append(row['Wynik_I_Tury_proc'])

            df_sorted['Kandydat_Liczba_Poprzednich_Startow'] = prev_starts
            df_sorted['Kandydat_Poprzedni_Wynik_Prezydent_I_Tura'] = prev_results
            df_sorted['Kandydat_Czy_Startowal_Wczesniej'] = [1 if s > 0 else 0 for s in prev_starts]

            # 3. Budowa macierzy cech (Features X)
            df_res = pd.DataFrame()
            df_res['Imie'] = df_sorted['Imie']
            df_res['Nazwisko'] = df_sorted['Nazwisko']
            df_res['Rok_wyborow'] = df_sorted['Rok kandydowania'].astype(int)
            df_res['Partia_popierajaca'] = df_sorted['Partia popierajaca']

            # Cechy socjodemograficzne
            df_res['Prezydent_Plec'] = df_sorted['Plec'].apply(lambda x: 1 if str(x).strip().upper() == 'M' else 0)

            def kat_wiekowa(w):
                if w < 45: return 1
                elif w <= 60: return 2
                else: return 3
            df_res['Prezydent_Grupa_Wiekowa'] = df_sorted['Wiek w wyborach'].apply(kat_wiekowa)
            df_res['Prezydent_Wiek'] = df_sorted['Wiek w wyborach']
            df_res['Prezydent_Lata_W_Polityce'] = df_sorted['Lata w polityce']

            df_res['Prezydent_Wyksztalcenie_Wyzsze'] = df_sorted['Tytul naukowy'].apply(
                lambda x: 1 if any(word in str(x).lower() for word in ['magister', 'doktor', 'profesor', 'dr hab.']) else 0)

            prestizowe = ['prawnik', 'adwokat', 'lekarz', 'naukowiec', 'naukowca', 'ekonomista', 'profesor']
            df_res['Prezydent_Zawod_Prestizowy'] = df_sorted['Zawod przed polityka'].apply(
                lambda x: 1 if any(word in str(x).lower() for word in prestizowe) else 0)

            # Cechy doświadczenia urzędniczego i statusu (BEZ LEAKAGE)
            df_res['Prezydent_Ranga_Urzedu'] = df_sorted['Ranga urzedu']
            df_res['Prezydent_Doswiadczenie_Urzednicze'] = np.where(
                (df_sorted['Ranga urzedu'] > 1) |
                (df_sorted['Czy minister'].astype(str).str.strip().str.upper() == 'TAK') |
                (df_sorted['Czy prezydent miasta'].astype(str).str.strip().str.upper() == 'TAK'), 1, 0)

            # Usunięto Data Leakage (Czy wygral): zamiast tego niska ranga urzędu jako cecha wejściowa
            df_res['Prezydent_Kandydat_Niska_Ranga_Urzedu'] = np.where(df_sorted['Ranga urzedu'] <= 1, 1, 0)
            df_res['Prezydent_Status_Urzedujacy'] = df_sorted['Czy inkumbent'].apply(
                lambda x: 1 if str(x).strip().upper() == 'TAK' else 0)
            df_res['Prezydent_Czy_Rekandydat'] = df_sorted['Czy rekandydat'].apply(
                lambda x: 1 if str(x).strip().upper() == 'TAK' else 0)
            df_res['Prezydent_Czy_Duza_Partia'] = df_sorted['Czy duza partia'].apply(
                lambda x: 1 if str(x).strip().upper() == 'TAK' else 0)

            # Dołączenie osobistej historii startów
            df_res['Prezydent_Czy_Startowal_Wczesniej'] = df_sorted['Kandydat_Czy_Startowal_Wczesniej']
            df_res['Prezydent_Poprzedni_Wynik_I_Tura'] = df_sorted['Kandydat_Poprzedni_Wynik_Prezydent_I_Tura']
            df_res['Prezydent_Liczba_Poprzednich_Startow'] = df_sorted['Kandydat_Liczba_Poprzednich_Startow']

            # 4. Łączenie z przeszłymi wyborami (Sejm, PE, Samorząd, Referendum) i Blokiem Politycznym
            bloki = []
            sejm_pop = []
            pe_pop = []
            samorzad_pop = []
            referendum_pop = []

            for _, row in df_sorted.iterrows():
                r = int(row['Rok kandydowania'])
                p = str(row['Partia popierajaca']).strip()
                t = str(row['Typ partii']).strip().lower()

                info = HISTORIA_WYBORCZA_PARTII.get((r, p))
                if not info:
                    # Fallback na podstawie typu partii
                    if 'prawic' in t or 'narod' in t: b = "Prawica_konserwatywna"
                    elif 'liber' in t: b = "Centrum_liberalne"
                    elif 'lewic' in t: b = "Lewica"
                    elif 'ludo' in t: b = "Nurt_ludowy"
                    elif 'popul' in t or 'antysyst' in t: b = "Antysystem_protest"
                    else: b = "Inne_niezalezny"
                    info = {"blok": b, "sejm": 0.0, "pe": 0.0, "samorzad": 0.0, "referendum": 0.0}

                bloki.append(info["blok"])
                sejm_pop.append(info["sejm"])
                pe_pop.append(info["pe"])
                samorzad_pop.append(info["samorzad"])
                referendum_pop.append(info["referendum"])

            df_res['Blok_Polityczny'] = bloki
            df_res['Partia_Poparcie_Ostatni_Sejm'] = sejm_pop
            df_res['Partia_Poparcie_Ostatni_PE'] = pe_pop
            df_res['Partia_Poparcie_Ostatni_Samorzad'] = samorzad_pop
            df_res['Partia_Poparcie_Ostatnie_Referendum'] = referendum_pop

            # 5. One-Hot Encoding bloków politycznych (zamiast błędnego mapowania liczbami 0,1,2,...)
            for blok_name in BLOKI_POLITYCZNE:
                df_res[f'Blok_{blok_name}'] = (df_res['Blok_Polityczny'] == blok_name).astype(int)

            # 6. Kolumny Targetu (zmienne objaśniane Y)
            df_res['Target_Wynik_I_Tury'] = df_sorted['Wynik_I_Tury_proc']
            df_res['Target_Wynik_II_Tury'] = df_sorted['Wynik_II_Tury_proc']
            df_res['Target_Czy_Wygral'] = df_sorted['Czy_Wygral_Bin']
            df_res['Target_Czy_II_Tura'] = df_sorted['Czy_Przeszedl_Do_II_Tury']

            self.df_kandydaci_all = df_res.copy()

            # 7. ZBIÓR TRENINGOWY (1990 - 2020)
            self.df_kandydaci_train = df_res[df_res['Rok_wyborow'] < 2025].copy()

            # 8. ZBIÓR PREDYKCYJNY 2025 (CEL PREDYKCJI - target zamaskowany jako NaN, brak leakage!)
            self.df_kandydaci_pred_2025 = df_res[df_res['Rok_wyborow'] == 2025].copy()
            self.df_kandydaci_pred_2025['Target_Wynik_I_Tury'] = np.nan
            self.df_kandydaci_pred_2025['Target_Wynik_II_Tury'] = np.nan
            self.df_kandydaci_pred_2025['Target_Czy_Wygral'] = np.nan
            self.df_kandydaci_pred_2025['Target_Czy_II_Tura'] = np.nan

            # 9. GROUND TRUTH 2025 (Rzeczywiste/oficjalne wyniki wyłącznie do weryfikacji po predykcji)
            self.df_ground_truth_2025 = df_res[df_res['Rok_wyborow'] == 2025][
                ['Imie', 'Nazwisko', 'Rok_wyborow', 'Partia_popierajaca',
                 'Target_Wynik_I_Tury', 'Target_Wynik_II_Tury', 'Target_Czy_Wygral', 'Target_Czy_II_Tura']
            ].copy()

            return self.df_kandydaci_all

        except Exception as e:
            print(f"[AnalizatorWyborczy] Błąd w analizie kandydatów: {e}")
            import traceback
            traceback.print_exc()
            return None

    def analiza_plik_prezydent_liczbowe(self):
        """
        Agreguje statystyki systemowe na poziomie roku wyborczego.
        Dla 1990-2020: liczone z faktycznych wyników.
        Dla 2025: w celach predykcji metryki są liczone ze znanych przed wyborami wyników Sejmu 2023,
                  co zapobiega wyciekowi danych (Data Leakage) z przyszłości!
        """
        if self.df_kandydaci_all is None:
            self.analiza_plik_prezydent_kandydaci()

        if self.df_kandydaci_all is None:
            return None

        try:
            df_all = self.df_kandydaci_all.copy()
            lata = sorted(df_all['Rok_wyborow'].unique())
            df_res_rows = []

            for rok in lata:
                df_rok = df_all[df_all['Rok_wyborow'] == rok].copy()
                if df_rok.empty:
                    continue

                row_data = {'Rok_wyborow': rok}
                row_data['Prezydent_Liczba_Kandydatow_w_Wyborach'] = len(df_rok)

                # Dla lat treningowych (1990-2020) używamy faktycznych wyników
                if rok < 2025:
                    df_sorted = df_rok.sort_values(by='Target_Wynik_I_Tury', ascending=False).reset_index(drop=True)
                    w1 = df_sorted.iloc[0]['Target_Wynik_I_Tury']
                    w2 = df_sorted.iloc[1]['Target_Wynik_I_Tury'] if len(df_sorted) > 1 else 0.0
                    w3 = df_sorted.iloc[2]['Target_Wynik_I_Tury'] if len(df_sorted) > 2 else 0.0

                    zwyciezca = df_rok[df_rok['Target_Czy_Wygral'] == 1]
                    row_data['Prezydent_Zwyciezca'] = f"{zwyciezca.iloc[0]['Imie']} {zwyciezca.iloc[0]['Nazwisko']}" if not zwyciezca.empty else f"{df_sorted.iloc[0]['Imie']} {df_sorted.iloc[0]['Nazwisko']}"

                    shares = df_sorted['Target_Wynik_I_Tury'] / 100.0
                    hhi = (shares ** 2).sum()
                    row_data['Prezydent_Dominacja_Lidera'] = (w1 / w2) if w2 > 0 else 0.0
                    row_data['Prezydent_Golosov_ENP'] = (1.0 / hhi) if hhi > 0 else 0.0
                    row_data['Prezydent_Koncentracja_HHI'] = hhi

                    # Gini
                    arr = np.sort(df_sorted['Target_Wynik_I_Tury'].values)
                    n = len(arr)
                    idx = np.arange(1, n + 1)
                    row_data['Prezydent_Gini_Koncentracja'] = ((np.sum((2 * idx - n - 1) * arr)) / (n * np.sum(arr))) if np.sum(arr) > 0 else 0.0

                    row_data['Prezydent_Stracony_Kapital'] = df_sorted.iloc[2:]['Target_Wynik_I_Tury'].sum() if len(df_sorted) > 2 else 0.0
                    row_data['Prezydent_Przewaga_nad_Trzecim'] = w2 - w3
                    row_data['Prezydent_Czy_Wymagana_II_Tura'] = 1 if (w1 < 50.0 and any(df_rok['Target_Wynik_II_Tury'] > 0)) else 0

                    if row_data['Prezydent_Czy_Wymagana_II_Tura'] == 1:
                        finalisci = df_sorted.iloc[:2]
                        przyrosty = finalisci['Target_Wynik_II_Tury'] - finalisci['Target_Wynik_I_Tury']
                        row_data['Prezydent_Transfer_Glosow_Miedzyturowy'] = przyrosty.mean()
                    else:
                        row_data['Prezydent_Transfer_Glosow_Miedzyturowy'] = 0.0

                    row_data['Typ_Danych'] = 'HISTORIA_GROUND_TRUTH'

                else:
                    # DLA 2025 ROKU: Wskaźniki wyliczone z bazy poparcia partii w Sejmie 2023 (EX-ANTE PREDYKCJA)
                    # Dzięki temu model nie patrzy w przyszłość!
                    df_sorted = df_rok.sort_values(by='Partia_Poparcie_Ostatni_Sejm', ascending=False).reset_index(drop=True)
                    w1 = df_sorted.iloc[0]['Partia_Poparcie_Ostatni_Sejm']
                    w2 = df_sorted.iloc[1]['Partia_Poparcie_Ostatni_Sejm'] if len(df_sorted) > 1 else 0.0
                    w3 = df_sorted.iloc[2]['Partia_Poparcie_Ostatni_Sejm'] if len(df_sorted) > 2 else 0.0

                    row_data['Prezydent_Zwyciezca'] = "DO_PREDYKCJI"
                    shares = df_sorted['Partia_Poparcie_Ostatni_Sejm'] / 100.0
                    hhi = (shares ** 2).sum()
                    row_data['Prezydent_Dominacja_Lidera'] = (w1 / w2) if w2 > 0 else 0.0
                    row_data['Prezydent_Golosov_ENP'] = (1.0 / hhi) if hhi > 0 else 0.0
                    row_data['Prezydent_Koncentracja_HHI'] = hhi

                    arr = np.sort(df_sorted['Partia_Poparcie_Ostatni_Sejm'].values)
                    n = len(arr)
                    idx = np.arange(1, n + 1)
                    row_data['Prezydent_Gini_Koncentracja'] = ((np.sum((2 * idx - n - 1) * arr)) / (n * np.sum(arr))) if np.sum(arr) > 0 else 0.0

                    row_data['Prezydent_Stracony_Kapital'] = df_sorted.iloc[2:]['Partia_Poparcie_Ostatni_Sejm'].sum() if len(df_sorted) > 2 else 0.0
                    row_data['Prezydent_Przewaga_nad_Trzecim'] = w2 - w3
                    row_data['Prezydent_Czy_Wymagana_II_Tura'] = 1  # W 2025 żaden kandydat nie przekraczał 50% w Sejmie
                    row_data['Prezydent_Transfer_Glosow_Miedzyturowy'] = np.nan
                    row_data['Typ_Danych'] = 'PREDYKCJA_EX_ANTE_SEJM'

                df_res_rows.append(row_data)

            self.df_wyniki_rok = pd.DataFrame(df_res_rows)
            return self.df_wyniki_rok

        except Exception as e:
            print(f"[AnalizatorWyborczy] Błąd w analizie lat: {e}")
            import traceback
            traceback.print_exc()
            return None


# ==============================================================================
# URUCHOMIENIE I ZAPIS POPRAWIONYCH ZBIORÓW DANYCH
# ==============================================================================
if __name__ == "__main__":
    nazwa_pliku = "kandydaci_prezydent.xlsx"

    analizator = AnalizatorWyborczy(nazwa_pliku)

    # 1. Analiza kandydatów
    df_kandydaci = analizator.analiza_plik_prezydent_kandydaci()

    if df_kandydaci is not None:
        print("\n==================================================================")
        print("1. ZAPIS PLIKÓW KANDYDATÓW DO MODELU PREDYKCYJNEGO:")
        print("==================================================================")

        # A. Zbiorczy plik ze wszystkimi danymi (1990 - 2025)
        df_kandydaci.to_csv("wyniki_kandydaci.csv", index=False, sep=";", encoding="utf-8-sig")
        print(" -> Zapisano: 'wyniki_kandydaci.csv' (kompletna baza ze wszystkimi cechami)")

        # B. Zbiór Treningowy (1990 - 2020)
        analizator.df_kandydaci_train.to_csv("kandydaci_trening_1990_2020.csv", index=False, sep=";", encoding="utf-8-sig")
        print(f" -> Zapisano: 'kandydaci_trening_1990_2020.csv' ({len(analizator.df_kandydaci_train)} wierszy treningowych)")

        # C. Zbiór Predykcyjny 2025 (Target = NaN, brak wycieku danych)
        analizator.df_kandydaci_pred_2025.to_csv("kandydaci_predykcja_2025.csv", index=False, sep=";", encoding="utf-8-sig")
        print(f" -> Zapisano: 'kandydaci_predykcja_2025.csv' ({len(analizator.df_kandydaci_pred_2025)} kandydatów do prognozy)")

        # D. Ground Truth 2025 (Wartości referencyjne do ewaluacji modelu)
        analizator.df_ground_truth_2025.to_csv("ground_truth_2025.csv", index=False, sep=";", encoding="utf-8-sig")
        print(" -> Zapisano: 'ground_truth_2025.csv' (oficjalne wyniki 2025 do sprawdzenia dokładności modelu)")

    # 2. Analiza statystyk rocznych
    df_lata = analizator.analiza_plik_prezydent_liczbowe()
    if df_lata is not None:
        print("\n==================================================================")
        print("2. ZAPIS STATYSTYK ROCZNYCH:")
        print("==================================================================")
        df_lata.to_csv("wyniki_lata_wyborow.csv", index=False, sep=";", encoding="utf-8-sig")
        print(" -> Zapisano: 'wyniki_lata_wyborow.csv'")
        print("\nPodsumowanie po latach:")
        print(df_lata[['Rok_wyborow', 'Prezydent_Zwyciezca', 'Prezydent_Dominacja_Lidera', 'Prezydent_Golosov_ENP', 'Typ_Danych']])
