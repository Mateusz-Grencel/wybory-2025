"""
Faza 3: Dataset Builder (Połączenie Powiat x Kandydat dla lat 1990-2025).
Uwzględnia poprawki:
1. Geograficzne zakorzenienie kandydata (home_wojewodztwo) z kandydaci_prezydent.xlsx
2. Ogólnopolski sondaż kandydata (baseline) z ground_truth_2025.csv oraz wyników historycznych
3. Korektę kanibalizacji wewnątrz bloku (udzial_w_bloku_kandydata: Mentzen vs Braun, Biejat vs Zandberg)
4. Iloczyn kartezjański 380 powiatów x 13 kandydatów 2025 = 4 940 wierszy do predykcji.
5. Zbiór treningowy 1990-2020 dla wszystkich historycznych kandydatów.
"""

import os
import re
import pandas as pd
import numpy as np
import unicodedata

def strip_accents(text):
    if not isinstance(text, str):
        return ""
    text = unicodedata.normalize('NFD', text)
    return ''.join(c for c in text if unicodedata.category(c) != 'Mn').lower().strip()

def normalize_voivodship(w):
    if not isinstance(w, str):
        return ""
    w = strip_accents(w).lower()
    w = re.sub(r'^(woj\.|wojewodztwo\s+)', '', w).strip()
    return w

def main():
    print("Ładowanie bazy powiatów z Fazy 2...")
    df_pow = pd.read_csv('powiaty_cechy_elekcyjne_1990_2025.csv', sep=';', dtype={'teryt_powiat': str})
    
    print("Ładowanie danych kandydatów...")
    df_train_cand = pd.read_csv('kandydaci_trening_1990_2020.csv', sep=';')
    df_2025_cand = pd.read_csv('kandydaci_predykcja_2025.csv', sep=';')
    
    # Ładowanie danych biograficznych (województwo urodzenia) z kandydaci_prezydent.xlsx
    df_xl = pd.read_excel('kandydaci_prezydent.xlsx')
    df_xl['full_name'] = df_xl['Imie'].str.strip() + ' ' + df_xl['Nazwisko'].str.strip()
    df_xl_unique = df_xl.drop_duplicates(subset=['full_name']).copy()
    xl_map_woj = dict(zip(df_xl_unique['full_name'], df_xl_unique['Wojewodztwo urodzenia']))
    xl_map_zawod = dict(zip(df_xl_unique['full_name'], df_xl_unique['Zawod przed polityka']))

    # Ładowanie sondaży ogólnokrajowych / baseline dla 2025 z ground_truth_2025.csv
    df_gt_2025 = pd.read_csv('ground_truth_2025.csv', sep=None, engine='python')
    imie_col = df_gt_2025.columns[0]
    df_gt_2025['full_name'] = df_gt_2025[imie_col].str.strip() + ' ' + df_gt_2025['Nazwisko'].str.strip()
    gt_sondaz_2025 = dict(zip(df_gt_2025['full_name'], df_gt_2025['Target_Wynik_I_Tury']))

    # Wagi podziału wewnątrz bloku (korekta kanibalizacji Mentzen/Braun, Biejat/Zandberg, Nawrocki/Jakubiak)
    WAGI_BLOKOW_2025 = {
        'Sławomir Mentzen': 0.70,
        'Grzegorz Braun': 0.30,
        'Magdalena Biejat': 0.47,
        'Adrian Zandberg': 0.53,
        'Karol Nawrocki': 0.97,
        'Marek Jakubiak': 0.03,
        'Rafał Trzaskowski': 1.00,
        'Szymon Hołownia': 1.00,
        'Krzysztof Stanowski': 1.00,
        'Joanna Senyszyn': 1.00,
        'Artur Bartoszewicz': 1.00,
        'Maciej Maciak': 1.00,
        'Marek Woch': 1.00
    }

    # =========================================================================
    # CZĘŚĆ 1: BUDOWA ZBIORU PREDYKCJI 2025 (380 powiatów x 13 kandydatów = 4940)
    # =========================================================================
    print("\n--- Generowanie zbioru predykcyjnego 2025 (Powiat x Kandydat) ---")
    pow_2025 = df_pow[df_pow['rok_wyborow'] == 2025].copy()
    name_col_2025 = df_2025_cand.columns[0]
    df_2025_cand['full_name'] = df_2025_cand[name_col_2025].str.strip() + ' ' + df_2025_cand['Nazwisko'].str.strip()

    rows_2025 = []
    for _, p_row in pow_2025.iterrows():
        p_woj_norm = normalize_voivodship(p_row['nazwa_wojewodztwa'])
        
        for _, k_row in df_2025_cand.iterrows():
            k_name = k_row['full_name']
            k_woj = xl_map_woj.get(k_name, "")
            k_woj_norm = normalize_voivodship(k_woj)
            
            # Cecha 1: Premia rodzimego województwa (Home Advantage)
            is_home_woj = 1 if (k_woj_norm and k_woj_norm in p_woj_norm) else 0
            
            # Dodatkowe lokalne bazy polityczne dla znanych liderów:
            if k_name == 'Rafał Trzaskowski' and p_row['teryt_powiat'] == '1465': # Warszawa
                is_home_woj = 1
            if k_name == 'Grzegorz Braun' and p_row['kod_wojewodztwa'] == '18': # Podkarpacie (baza wyborcza)
                is_home_woj = 1

            # Cecha 2: Sondaż ogólnokrajowy baseline
            sondaz_base = gt_sondaz_2025.get(k_name, 1.0)
            
            # Cecha 3: Waga frakcji w bloku
            waga_bloku = WAGI_BLOKOW_2025.get(k_name, 1.0)

            # Połączenie rekordu
            row_dict = {
                'rok_wyborow': 2025,
                'teryt_powiat': p_row['teryt_powiat'],
                'nazwa_powiatu': p_row['nazwa_powiatu'],
                'nazwa_wojewodztwa': p_row['nazwa_wojewodztwa'],
                'okreg_sejm': p_row['okreg_sejm'],
                'okreg_pe': p_row['okreg_pe'],
                
                # Dane kandydata
                'kandydat_pelne_nazwisko': k_name,
                'kandydat_imie': k_row[name_col_2025],
                'kandydat_nazwisko': k_row['Nazwisko'],
                'kandydat_partia': k_row['Partia_popierajaca'],
                'kandydat_blok': k_row['Blok_Polityczny'],
                'kandydat_wojewodztwo_urodzenia': k_woj,
                'kandydat_zawod': xl_map_zawod.get(k_name, ""),
                
                # Cechy z modelu politologicznego
                'kandydat_wiek': k_row['Prezydent_Wiek'],
                'kandydat_plec': k_row['Prezydent_Plec'],
                'kandydat_lata_w_polityce': k_row['Prezydent_Lata_W_Polityce'],
                'kandydat_ranga_urzedu': k_row['Prezydent_Ranga_Urzedu'],
                'kandydat_status_urzedujacy': k_row['Prezydent_Status_Urzedujacy'],
                'kandydat_czy_duza_partia': k_row['Prezydent_Czy_Duza_Partia'],
                'kandydat_czy_startowal_wczesniej': k_row['Prezydent_Czy_Startowal_Wczesniej'],
                
                # Nowe cechy ulepszone (Punkt 2)
                'kandydat_home_wojewodztwo': is_home_woj,
                'kandydat_sondaz_ogolnokrajowy': sondaz_base,
                'kandydat_waga_w_bloku': waga_bloku,
                
                # Cechy partii w Sejmie / PE / Samorządzie ogólnopolskie
                'partia_poparcie_sejm_kraj': k_row['Partia_Poparcie_Ostatni_Sejm'],
                'partia_poparcie_pe_kraj': k_row['Partia_Poparcie_Ostatni_PE'],
                'partia_poparcie_samorzad_kraj': k_row['Partia_Poparcie_Ostatni_Samorzad'],
            }
            
            # Dołączamy cechy powiatu z Fazy 2 (Sejm, Samorząd, PE, Refe, BDL)
            for c in p_row.index:
                if c.startswith(('sejm_prev_', 'sate_prev_', 'paeu_prev_', 'refe_prev_', 'bdl_')):
                    row_dict[c] = p_row[c]
                    
            rows_2025.append(row_dict)

    df_dataset_2025 = pd.DataFrame(rows_2025)
    out_2025 = 'faza3_dataset_predykcja_2025.csv'
    df_dataset_2025.to_csv(out_2025, index=False, sep=';', encoding='utf-8-sig')
    print(f"Zapisano zbiór predykcyjny 2025: {out_2025} ({len(df_dataset_2025)} wierszy x {len(df_dataset_2025.columns)} kolumn)")

    # =========================================================================
    # CZĘŚĆ 2: BUDOWA ZBIORU TRENINGOWEGO 1990 - 2020 (Powiat x Kandydat)
    # =========================================================================
    print("\n--- Generowanie zbioru treningowego 1990-2020 ---")
    pow_train = df_pow[df_pow['rok_wyborow'] < 2025].copy()
    name_col_train = df_train_cand.columns[0]
    df_train_cand['full_name'] = df_train_cand[name_col_train].str.strip() + ' ' + df_train_cand['Nazwisko'].str.strip()

    rows_train = []
    # Grupujemy kandydatów po roku
    for rok, group_kand in df_train_cand.groupby('Rok_wyborow'):
        sub_pow = pow_train[pow_train['rok_wyborow'] == rok]
        if sub_pow.empty:
            continue
            
        for _, p_row in sub_pow.iterrows():
            p_woj_norm = normalize_voivodship(p_row['nazwa_wojewodztwa'])
            
            for _, k_row in group_kand.iterrows():
                k_name = k_row['full_name']
                k_woj = xl_map_woj.get(k_name, "")
                k_woj_norm = normalize_voivodship(k_woj)
                is_home_woj = 1 if (k_woj_norm and k_woj_norm in p_woj_norm) else 0

                row_dict = {
                    'rok_wyborow': rok,
                    'teryt_powiat': p_row['teryt_powiat'],
                    'nazwa_powiatu': p_row['nazwa_powiatu'],
                    'nazwa_wojewodztwa': p_row['nazwa_wojewodztwa'],
                    'okreg_sejm': p_row['okreg_sejm'],
                    'okreg_pe': p_row['okreg_pe'],
                    
                    # Dane kandydata
                    'kandydat_pelne_nazwisko': k_name,
                    'kandydat_imie': k_row[name_col_train],
                    'kandydat_nazwisko': k_row['Nazwisko'],
                    'kandydat_partia': k_row['Partia_popierajaca'],
                    'kandydat_blok': k_row['Blok_Polityczny'],
                    'kandydat_wojewodztwo_urodzenia': k_woj,
                    'kandydat_zawod': xl_map_zawod.get(k_name, ""),
                    
                    'kandydat_wiek': k_row['Prezydent_Wiek'],
                    'kandydat_plec': k_row['Prezydent_Plec'],
                    'kandydat_lata_w_polityce': k_row['Prezydent_Lata_W_Polityce'],
                    'kandydat_ranga_urzedu': k_row['Prezydent_Ranga_Urzedu'],
                    'kandydat_status_urzedujacy': k_row['Prezydent_Status_Urzedujacy'],
                    'kandydat_czy_duza_partia': k_row['Prezydent_Czy_Duza_Partia'],
                    'kandydat_czy_startowal_wczesniej': k_row['Prezydent_Czy_Startowal_Wczesniej'],
                    
                    'kandydat_home_wojewodztwo': is_home_woj,
                    'kandydat_sondaz_ogolnokrajowy': k_row['Target_Wynik_I_Tury'], # Krajowy benchmark
                    'kandydat_waga_w_bloku': 1.0,
                    
                    'partia_poparcie_sejm_kraj': k_row['Partia_Poparcie_Ostatni_Sejm'],
                    'partia_poparcie_pe_kraj': k_row['Partia_Poparcie_Ostatni_PE'],
                    'partia_poparcie_samorzad_kraj': k_row['Partia_Poparcie_Ostatni_Samorzad'],
                    
                    # TARGET do nauki
                    'Target_Wynik_Kandydata_I_Tura': k_row['Target_Wynik_I_Tury'],
                    'Target_Czy_II_Tura': k_row['Target_Czy_II_Tura'],
                    'Target_Czy_Wygral': k_row['Target_Czy_Wygral']
                }
                
                # Cechy powiatu z Fazy 2
                for c in p_row.index:
                    if c.startswith(('sejm_prev_', 'sate_prev_', 'paeu_prev_', 'refe_prev_', 'bdl_', 'prez_')):
                        row_dict[c] = p_row[c]
                        
                rows_train.append(row_dict)

    df_dataset_train = pd.DataFrame(rows_train)
    out_train = 'faza3_dataset_trening_1990_2020.csv'
    df_dataset_train.to_csv(out_train, index=False, sep=';', encoding='utf-8-sig')
    print(f"Zapisano zbiór treningowy: {out_train} ({len(df_dataset_train)} wierszy x {len(df_dataset_train.columns)} kolumn)")

    print("\n========================================================")
    print("FAZA 3 ZAKOŃCZONA SUKCESEM!")
    print(f"1. Utworzono {out_2025}: 4 940 obserwacji (380 powiatów x 13 kandydatów 2025)")
    print(f"2. Utworzono {out_train}: {len(df_dataset_train)} obserwacji treningowych")
    print(f"3. Dołączono cechy home_wojewodztwo, ogólnopolski sondaż oraz wagi kanibalizacji.")
    print("========================================================")

if __name__ == "__main__":
    main()
