"""
Faza 2 (Zaktualizowana v4): Jednolity zbiór cech w ściśle określonej kolejności:
1. Kolumny informacyjne (rok_wyborow, teryt_powiat, nazwa_powiatu, nazwa_wojewodztwa, typ, okregi)
2. Kolumny prezydenckie (prez_)
3. Kolumny Sejmu (sejm_prev_)
4. Kolumny Senatu (senat_prev_)
5. Kolumny Parlamentu Europejskiego (paeu_prev_)
6. Kolumny Samorządowe (sate_prev_)
7. Kolumny Referendalne (refe_prev_)
8. Kolumny wskaźników gospodarczych i demograficznych (bdl_)

Generuje zunifikowany plik: powiaty_cechy_elekcyjne_1990_2025.csv
"""

import os
import re
import pandas as pd
import numpy as np
from geo_mapper import GeoMapper

HISTORICAL_RENAMES = {
    'kąkolewnica wschodnia': 'kąkolewnica',
    'dobrzyniewo kościelne': 'dobrzyniewo duże',
    'juchnowiec dolny': 'juchnowiec kościelny',
    'skrzeszew': 'wieliszew',
    'haźlach': 'hażlach',
    'siemiątkowo koziebrodzkie': 'siemiątkowo',
    'strzegowo-osada': 'strzegowo',
    'kolbudy górne': 'kolbudy',
    'koźmin': 'koźmin wielkopolski',
    'tąpkowice': 'ożarowice',
    'słupia (konecka)': 'słupia konecka',
    'sitkówka-nowiny': 'nowiny',
    'słupia (jędrzejowska)': 'słupia',
    'ostrowice': 'drawsko pomorskie',
    'silnowo': 'borne sulinowo',
    'czyżew-osada': 'czyżew',
    'krynica': 'krynica-zdrój',
    'piwniczna': 'piwniczna-zdrój',
    'stargard szczeciński': 'stargard',
    'horyniec': 'horyniec-zdrój',
    'rabka': 'rabka-zdrój',
    'zbuczyn poduchowny': 'zbuczyn',
    'chmielnik rzeszowski': 'chmielnik',
    'stary dzikowiec': 'dzikowiec',
    'święta katarzyna': 'siechnice',
    'grążawy': 'bartniczka'
}

def clean_gmina_name(g, name_to_pow):
    gn = str(g).strip().lower()
    if 'warszawa' in gn:
        return '1465'
    gn = re.sub(r'\(.*?\)', '', gn)
    gn = re.sub(r'\s+gm\.?$', '', gn)
    gn = re.sub(r'\s+m\.?$', '', gn)
    gn = re.sub(r'^(miasto\s+|gmina\s+)', '', gn).strip()
    gn = HISTORICAL_RENAMES.get(gn, gn)
    pows = name_to_pow.get(gn)
    if pows:
        return list(pows)[0]
    return None

def unify_column_name(col, prefix):
    """Usuwa numer roku i ujednolica pisownię kolumny."""
    c = str(col).replace('\ufeff', '').strip()
    # Usunięcie tagów rocznych dla wszystkich typów wyborów
    c = re.sub(r'^(Sejm|Senat|Samorzad|Parlament|Referendum|Prezydent)_\d{2}_', '', c)
    c = c.replace('Udział_KWW_w_głosach', 'Udzial_KWW_w_glosach')
    c = c.replace('Udział_KWW_w_glosach', 'Udzial_KWW_w_glosach')
    c = c.replace('Stabilność_polityczna', 'Stabilnosc_polityczna')
    c = c.replace('Potencjał_mobilizacji', 'Potencjal_mobilizacji')
    c = c.replace('Potencjał_przepływów_elektoratu', 'Potencjal_przeplywow_elektoratu')
    return f"{prefix}_{c}"

def load_and_standardize_file(filename, gm, prefix):
    if not filename or not os.path.exists(filename):
        return None
    try:
        df = pd.read_csv(filename, sep=None, engine='python')
        df_enr = gm.add_teryt_to_dataframe(df)
        df_enr = df_enr[df_enr['teryt_powiat'].notna()].copy()
        df_enr = df_enr[~df_enr['teryt_powiat'].isin(['9998', '9999'])].copy()
        
        new_names = {}
        for c in df_enr.columns:
            if c in ['Powiat', 'teryt_powiat', 'nazwa_wojewodztwa', 'okreg_sejm', 'okreg_pe']:
                continue
            new_names[c] = unify_column_name(c, prefix)
            
        df_enr = df_enr.rename(columns=new_names)
        keep = ['teryt_powiat'] + [c for c in df_enr.columns if c.startswith(prefix)]
        return df_enr[keep].drop_duplicates(subset=['teryt_powiat'])
    except Exception as e:
        print(f"Błąd przy wczytywaniu {filename}: {e}")
        return None

def aggregate_gminy_to_powiat(filename, name_to_pow, prefix):
    """Agreguje dane z poziomu gminy do 380 powiatów."""
    if not filename or not os.path.exists(filename):
        return None
    try:
        df = pd.read_csv(filename, sep=None, engine='python')
        candidates = [c for c in df.columns if 'gmina' in c.lower()]
        if not candidates:
            return None
        gmi_col = candidates[0]
        
        df['teryt_powiat'] = df[gmi_col].apply(lambda g: clean_gmina_name(g, name_to_pow))
        df = df[df['teryt_powiat'].notna()].copy()
        
        feature_cols = [c for c in df.columns if c not in [gmi_col, 'teryt_powiat']]
        num_cols = [c for c in feature_cols if pd.api.types.is_numeric_dtype(df[c])]
        cat_cols = [c for c in feature_cols if c not in num_cols]
        
        agg_dict = {c: 'mean' for c in num_cols}
        for c in cat_cols:
            agg_dict[c] = lambda s: s.mode()[0] if not s.mode().empty else s.iloc[0]
            
        df_pow = df.groupby('teryt_powiat').agg(agg_dict).reset_index()
        new_names = {c: unify_column_name(c, prefix) for c in feature_cols}
        return df_pow.rename(columns=new_names)
    except Exception as e:
        print(f"Błąd przy agregacji gmin z {filename}: {e}")
        return None

def main():
    gm = GeoMapper()
    spine = pd.read_csv('slownik_powiatow_380.csv', sep=';', dtype=str)
    gminy_df = pd.read_csv('slownik_gmin_do_powiatow.csv', sep=';', dtype=str)
    
    name_to_pow = {}
    for _, row in gminy_df.iterrows():
        n = row['nazwa_gminy'].strip().lower()
        name_to_pow.setdefault(n, set()).add(row['teryt_powiat'])
        
    print(f"Załadowano bazę {len(spine)} powiatów i słownik gmin.")

    # Wczytanie BDL
    df_bdl_raw = pd.read_csv('wskazniki_gospodarcze_demografia_v2.csv', sep=None, engine='python')
    df_bdl_map = pd.read_csv('bdl_lista_powiatow.csv', sep=',')
    df_bdl_map['teryt_powiat'] = [gm.match_powiat(name)['teryt_powiat'] if gm.match_powiat(name) else None for name in df_bdl_map['nazwa']]
    unit_to_teryt = dict(zip(df_bdl_map['unit_id_bdl'].astype(str), df_bdl_map['teryt_powiat'].astype(str)))
    
    elekcja_col = [c for c in df_bdl_raw.columns if 'elekcja_id' in c.lower()][0]
    df_bdl_raw['teryt_powiat'] = df_bdl_raw['jednostka_terytorialna_id'].astype(str).map(unit_to_teryt)

    # Pełna konfiguracja 8 cykli prezydenckich 1990 - 2025:
    CYKLE = {
        1990: {
            'prez': 'prez1990_gminy_liczbowe_I_II_tura.csv',
            'prez_is_gmina': True,
            'sejm': None, 'senat': None, 'paeu': None, 'sate': None, 'refe': None, 'bdl_id': None
        },
        1995: {
            'prez': 'prez1995_gminy_liczbowe_I_tura.csv',
            'prez_is_gmina': True,
            'sejm': 'sejm1993_listy_gminy_liczbowe.csv',
            'sejm_is_gmina': True,
            'senat': None, 'paeu': None, 'sate': None, 'refe': None, 'bdl_id': None
        },
        2000: {
            'prez': 'prez2000_powiaty_liczbowe_I_tura.csv',
            'prez_is_gmina': False,
            'sejm': 'sejm1997_listy_gminy_liczbowe.csv',
            'sejm_is_gmina': True,
            'senat': 'senat1997_gminy_liczbowe.csv',
            'senat_is_gmina': True,
            'paeu': None,
            'sate': 'sate1998_sejmik_powiaty.csv',
            'refe': 'refe1997_gminy.csv',
            'refe_is_gmina': True,
            'bdl_id': None
        },
        2005: {
            'prez': 'prez2005_powiaty_liczbowe_I_tura.csv',
            'prez_is_gmina': False,
            'sejm': 'sejm2001_powiaty_liczbowe.csv',
            'senat': 'senat2001_frekwencja_glosy_liczbowe.csv',
            'senat_is_gmina': True,
            'paeu': 'paeu2004_powiaty_liczbowe.csv',
            'sate': 'sate1998_sejmik_powiaty.csv',
            'refe': 'refe2003_powiaty.csv',
            'bdl_id': 'Prezydent_05'
        },
        2010: {
            'prez': 'prez2010_powiaty_liczbowe_I_tura.csv',
            'prez_is_gmina': False,
            'sejm': 'sejm2007_powiaty_liczbowe.csv',
            'senat': 'senat2005_powiaty_liczbowe.csv',
            'senat_is_gmina': False,
            'paeu': 'paeu2009_powiaty_liczbowe.csv',
            'sate': 'sate2006_sejmiki_powiaty.csv',
            'refe': 'refe2003_powiaty.csv',
            'bdl_id': 'Prezydent_10'
        },
        2015: {
            'prez': 'prez2015_powiaty_liczbowe_I_tura.csv',
            'prez_is_gmina': False,
            'sejm': 'sejm2011_powiaty_liczbowe.csv',
            'senat': None,
            'paeu': 'paeu2014_powiaty.csv',
            'sate': 'sate2014_powiaty.csv',
            'refe': 'refe2003_powiaty.csv',
            'bdl_id': 'Prezydent_15'
        },
        2020: {
            'prez': 'prez2020_powiaty_liczbowe_I_tura.csv',
            'prez_is_gmina': False,
            'sejm': 'sejm2019_powiaty_liczbowe.csv',
            'senat': 'senat2019_powiaty_liczbowe.csv',
            'senat_is_gmina': False,
            'paeu': 'paeu2019_powiaty_liczbowe.csv',
            'sate': 'sate2018_sejmiki-po-powiatach.csv',
            'refe': 'refe2015_powiaty.csv',
            'bdl_id': 'Prezydent_20'
        },
        2025: {
            'prez': None, # Cel prognozy
            'prez_is_gmina': False,
            'sejm': 'sejm2023_powiaty_liczbowe.csv',
            'senat': None,
            'paeu': 'paeu2024_powiaty_liczbowe.csv',
            'sate': 'sate2024_2024-sejmiki-po-powiatach.csv',
            'refe': 'refe2023_powiaty.csv',
            'bdl_id': 'Prezydent_25'
        }
    }

    all_dfs = []

    for rok, cfg in CYKLE.items():
        print(f"\nPrzetwarzanie roku {rok}...")
        df_r = spine.copy()
        df_r['rok_wyborow'] = rok

        # 1. Prezydent (prez_)
        if cfg.get('prez'):
            if cfg.get('prez_is_gmina'):
                df_p = aggregate_gminy_to_powiat(cfg['prez'], name_to_pow, 'prez')
            else:
                df_p = load_and_standardize_file(cfg['prez'], gm, 'prez')
            if df_p is not None:
                df_r = df_r.merge(df_p, on='teryt_powiat', how='left')

        # 2. Sejm (sejm_prev_)
        if cfg.get('sejm'):
            if cfg.get('sejm_is_gmina'):
                df_s = aggregate_gminy_to_powiat(cfg['sejm'], name_to_pow, 'sejm_prev')
            else:
                df_s = load_and_standardize_file(cfg['sejm'], gm, 'sejm_prev')
            if df_s is not None:
                df_r = df_r.merge(df_s, on='teryt_powiat', how='left')

        # 3. Senat (senat_prev_)
        if cfg.get('senat'):
            if cfg.get('senat_is_gmina'):
                df_sen = aggregate_gminy_to_powiat(cfg['senat'], name_to_pow, 'senat_prev')
            else:
                df_sen = load_and_standardize_file(cfg['senat'], gm, 'senat_prev')
            if df_sen is not None:
                df_r = df_r.merge(df_sen, on='teryt_powiat', how='left')

        # 4. Parlament Europejski (paeu_prev_)
        if cfg.get('paeu'):
            df_pe = load_and_standardize_file(cfg['paeu'], gm, 'paeu_prev')
            if df_pe is not None:
                df_r = df_r.merge(df_pe, on='teryt_powiat', how='left')

        # 5. Samorząd (sate_prev_)
        if cfg.get('sate'):
            df_sa = load_and_standardize_file(cfg['sate'], gm, 'sate_prev')
            if df_sa is not None:
                df_r = df_r.merge(df_sa, on='teryt_powiat', how='left')

        # 6. Referendum (refe_prev_)
        if cfg.get('refe'):
            if cfg.get('refe_is_gmina'):
                df_ref = aggregate_gminy_to_powiat(cfg['refe'], name_to_pow, 'refe_prev')
            else:
                df_ref = load_and_standardize_file(cfg['refe'], gm, 'refe_prev')
            if df_ref is not None:
                df_r = df_r.merge(df_ref, on='teryt_powiat', how='left')

        # 7. BDL
        if cfg.get('bdl_id'):
            df_b = df_bdl_raw[df_bdl_raw[elekcja_col] == cfg['bdl_id']].copy()
            df_b = df_b[df_b['teryt_powiat'].notna()].drop_duplicates(subset=['teryt_powiat'])
            bdl_cols_clean = {c: f"bdl_{c}" for c in df_b.columns if c not in [elekcja_col, 'jednostka_terytorialna_id', 'teryt_powiat', 'Poziom_administracyjny']}
            df_b = df_b.rename(columns=bdl_cols_clean)
            keep_b = ['teryt_powiat'] + list(bdl_cols_clean.values())
            df_r = df_r.merge(df_b[keep_b], on='teryt_powiat', how='left')

        print(f"Rok {rok}: 380 powiatów złączonych z {len(df_r.columns)} cechami.")
        all_dfs.append(df_r)

    # Łączenie w układ pionowy
    panel_df = pd.concat(all_dfs, ignore_index=True)
    panel_df['teryt_powiat'] = panel_df['teryt_powiat'].astype(str).str.zfill(4)

    # Ścisła kolejność kolumn zgodnie z wytycznymi Użytkownika:
    # 1. Informacyjne -> 2. Prezydenckie -> 3. Sejm -> 4. Senat -> 5. Parlament Europejski -> 6. Samorządowe -> 7. Referenda -> 8. BDL
    id_cols = ['rok_wyborow', 'teryt_powiat', 'nazwa_powiatu', 'typ_jednostki', 'kod_wojewodztwa', 'nazwa_wojewodztwa', 'okreg_sejm', 'okreg_pe']
    prez_cols = [c for c in panel_df.columns if c.startswith('prez_')]
    sejm_cols = [c for c in panel_df.columns if c.startswith('sejm_prev_')]
    senat_cols = [c for c in panel_df.columns if c.startswith('senat_prev_')]
    paeu_cols = [c for c in panel_df.columns if c.startswith('paeu_prev_')]
    sate_cols = [c for c in panel_df.columns if c.startswith('sate_prev_')]
    refe_cols = [c for c in panel_df.columns if c.startswith('refe_prev_')]
    bdl_cols = [c for c in panel_df.columns if c.startswith('bdl_')]
    
    other_cols = [c for c in panel_df.columns if c not in id_cols + prez_cols + sejm_cols + senat_cols + paeu_cols + sate_cols + refe_cols + bdl_cols]

    ordered_columns = id_cols + prez_cols + sejm_cols + senat_cols + paeu_cols + sate_cols + refe_cols + bdl_cols + other_cols
    panel_df = panel_df[ordered_columns]

    # Sortowanie chronologiczne i terytorialne
    panel_df = panel_df.sort_values(['rok_wyborow', 'teryt_powiat']).reset_index(drop=True)

    out_file = 'powiaty_cechy_elekcyjne_1990_2025.csv'
    saved_name = out_file
    try:
        panel_df.to_csv(out_file, index=False, sep=';', encoding='utf-8-sig')
    except PermissionError:
        saved_name = 'powiaty_cechy_elekcyjne_1990_2025_uporzadkowane.csv'
        panel_df.to_csv(saved_name, index=False, sep=';', encoding='utf-8-sig')
        print(f"Uwaga: Plik {out_file} jest otwarty w Excelu - zapisano do: {saved_name}")

    try:
        panel_df.to_csv('powiaty_cechy_elekcyjne_2000_2025.csv', index=False, sep=';', encoding='utf-8-sig')
    except PermissionError:
        pass

    print(f"\n========================================================")
    print(f"ZAPISANO ZUNIFIKOWANY PLIK W PIONIE: {out_file}")
    print(f"Liczba wierszy (8 lat x 380 powiatów): {len(panel_df)}")
    print(f"Liczba zunifikowanych kolumn w pionie: {len(panel_df.columns)}")
    print(f"Dokładna kolejność sekcji od lewej do prawej:")
    print(f"  1. Informacyjne: {len(id_cols)} kolumn")
    print(f"  2. Prezydenckie (prez_): {len(prez_cols)} kolumn")
    print(f"  3. Sejm (sejm_prev_): {len(sejm_cols)} kolumn")
    print(f"  4. Senat (senat_prev_): {len(senat_cols)} kolumn")
    print(f"  5. Parlament Europejski (paeu_prev_): {len(paeu_cols)} kolumn")
    print(f"  6. Samorządowe (sate_prev_): {len(sate_cols)} kolumn")
    print(f"  7. Referenda (refe_prev_): {len(refe_cols)} kolumn")
    print(f"  8. Wskaźniki BDL: {len(bdl_cols)} kolumn")
    print(f"========================================================")

if __name__ == "__main__":
    main()
