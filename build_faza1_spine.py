"""
Faza 1: Generator szkieletu terytorialnego (Spine TERYT) dla Polski.
Tworzy nowe pliki:
- slownik_powiatow_380.csv
- slownik_gmin_do_powiatow.csv
- geo_mapper.py
Nie modyfikuje ani nie nadpisuje żadnych istniejących plików źródłowych PKW/GUS.
"""

import pandas as pd
import unicodedata
import re

def strip_accents(text):
    if not isinstance(text, str):
        return ""
    text = unicodedata.normalize('NFD', text)
    return ''.join(c for c in text if unicodedata.category(c) != 'Mn').lower()

def main():
    print("Wczytywanie Kody_terytorialne_2025.xlsx...")
    df_kody = pd.read_excel('Kody_terytorialne_2025.xlsx')

    # 1. Województwa
    woj_df = df_kody[df_kody['WOJ'].notna() & df_kody['POW'].isna()].copy()
    woj_map = dict(zip(woj_df['WOJ'].astype(int).apply(lambda x: f"{x:02d}"), woj_df['NAZWA'].str.strip()))

    # 2. Powiaty
    pow_df = df_kody[df_kody['POW'].notna() & df_kody['GMI'].isna()].copy()
    pow_df['kod_wojewodztwa'] = pow_df['WOJ'].astype(int).apply(lambda x: f"{x:02d}")
    pow_df['kod_powiatu_2c'] = pow_df['POW'].astype(int).apply(lambda x: f"{x:02d}")
    pow_df['teryt_powiat'] = pow_df['kod_wojewodztwa'] + pow_df['kod_powiatu_2c']
    pow_df['nazwa_powiatu'] = pow_df['NAZWA'].str.strip()
    pow_df['typ_jednostki'] = pow_df['NAZWA_DOD'].str.strip()
    pow_df['nazwa_wojewodztwa'] = pow_df['kod_wojewodztwa'].map(woj_map)
    pow_df['nazwa_kanoniczna'] = pow_df['nazwa_powiatu'].apply(strip_accents)

    # 3. Przypisanie okręgów Sejmu (1-41) i PE (1-13)
    # Wykorzystujemy oficjalny podział Kodeksu Wyborczego (art. 201 i załącznik nr 1 oraz art. 331):
    
    # Okręgi PE:
    # 1: Pomorskie (22)
    # 2: Kujawsko-Pomorskie (04)
    # 3: Podlaskie (20) i Warmińsko-Mazurskie (28)
    # 4: m.st. Warszawa (1465) + pow. grodziski (1405), legionowski (1408), nowodworski (1414),
    #    otwocki (1417), piaseczyński (1418), pruszkowski (1421), warszawski zachodni (1432), wołomiński (1434)
    # 5: Mazowieckie pozostałe
    # 6: Łódzkie (10)
    # 7: Wielkopolskie (30)
    # 8: Lubelskie (06)
    # 9: Podkarpackie (18)
    # 10: Małopolskie (12) i Świętokrzyskie (26)
    # 11: Śląskie (24)
    # 12: Dolnośląskie (02) i Opolskie (16)
    # 13: Lubuskie (08) i Zachodniopomorskie (32)
    
    pe_warszawa_powiaty = {'1465', '1405', '1408', '1414', '1417', '1418', '1421', '1432', '1434'}
    
    def get_pe_okreg(row):
        w = row['kod_wojewodztwa']
        p = row['teryt_powiat']
        if w == '22': return 1
        if w == '04': return 2
        if w in ['20', '28']: return 3
        if w == '14':
            return 4 if p in pe_warszawa_powiaty else 5
        if w == '10': return 6
        if w == '30': return 7
        if w == '06': return 8
        if w == '18': return 9
        if w in ['12', '26']: return 10
        if w == '24': return 11
        if w in ['02', '16']: return 12
        if w in ['08', '32']: return 13
        return 0

    pow_df['okreg_pe'] = pow_df.apply(get_pe_okreg, axis=1)

    # Okręgi Sejm (1-41) - definicja po kodach TERYT:
    sejm_dict = {
        # Dolnośląskie (02):
        '0201': 1, '0203': 1, '0205': 1, '0206': 1, '0207': 1, '0209': 1, '0210': 1, '0211': 1,
        '0212': 1, '0214': 1, '0215': 1, '0216': 1, '0261': 1, '0262': 1, # Okręg 1: Legnica/Jelenia Góra
        '0202': 2, '0208': 2, '0219': 2, '0221': 2, '0222': 2, '0265': 2, # Okręg 2: Wałbrzych
        '0204': 3, '0213': 3, '0217': 3, '0218': 3, '0220': 3, '0223': 3, '0224': 3, '0225': 3, '0226': 3, '0264': 3, # Okręg 3: Wrocław
        
        # Kujawsko-Pomorskie (04):
        '0403': 4, '0407': 4, '0409': 4, '0410': 4, '0413': 4, '0414': 4, '0416': 4, '0419': 4, '0461': 4, # Okręg 4: Bydgoszcz
        '0401': 5, '0402': 5, '0404': 5, '0405': 5, '0406': 5, '0408': 5, '0411': 5, '0412': 5, '0415': 5, '0417': 5, '0418': 5, '0462': 5, '0463': 5, '0464': 5, # Okręg 5: Toruń/Włocławek
        
        # Lubelskie (06):
        '0605': 6, '0607': 6, '0608': 6, '0609': 6, '0610': 6, '0611': 6, '0612': 6, '0614': 6, '0616': 6, '0617': 6, '0663': 6, # Okręg 6: Lublin
        '0601': 7, '0602': 7, '0603': 7, '0604': 7, '0606': 7, '0613': 7, '0615': 7, '0618': 7, '0619': 7, '0620': 7, '0661': 7, '0662': 7, '0664': 7, # Okręg 7: Chełm/Zamość/Biała Podl.
        
        # Lubuskie (08) - cały okręg 8:
        '0801': 8, '0802': 8, '0803': 8, '0804': 8, '0805': 8, '0806': 8, '0807': 8, '0808': 8, '0809': 8, '0810': 8, '0811': 8, '0812': 8, '0861': 8, '0862': 8,
        
        # Łódzkie (10):
        '1006': 9, '1021': 9, '1061': 9, # Okręg 9: Łódź
        '1001': 10, '1007': 10, '1010': 10, '1012': 10, '1013': 10, '1015': 10, '1016': 10, '1062': 10, '1063': 10, # Okręg 10: Piotrków Tryb.
        '1002': 11, '1003': 11, '1004': 11, '1005': 11, '1008': 11, '1009': 11, '1011': 11, '1014': 11, '1017': 11, '1018': 11, '1019': 11, '1020': 11, # Okręg 11: Sieradz
        
        # Małopolskie (12):
        '1203': 12, '1212': 12, '1213': 12, '1215': 12, '1218': 12, # Okręg 12: Chrzanów
        '1206': 13, '1208': 13, '1214': 13, '1219': 13, '1261': 13, # Okręg 13: Kraków
        '1205': 14, '1207': 14, '1209': 14, '1210': 14, '1211': 14, '1217': 14, '1262': 14, # Okręg 14: Nowy Sącz
        '1201': 15, '1202': 15, '1204': 15, '1216': 15, '1263': 15, # Okręg 15: Tarnów
        
        # Mazowieckie (14):
        '1402': 16, '1404': 16, '1413': 16, '1419': 16, '1420': 16, '1422': 16, '1424': 16, '1427': 16, '1428': 16, '1437': 16, '1438': 16, '1462': 16, # Okręg 16: Płock
        '1401': 17, '1406': 17, '1407': 17, '1409': 17, '1423': 17, '1425': 17, '1430': 17, '1436': 17, '1463': 17, # Okręg 17: Radom
        '1403': 18, '1410': 18, '1411': 18, '1412': 18, '1415': 18, '1416': 18, '1426': 18, '1429': 18, '1433': 18, '1435': 18, '1461': 18, '1464': 18, # Okręg 18: Siedlce/Ostrołęka
        '1465': 19, # Okręg 19: Warszawa
        '1405': 20, '1408': 20, '1414': 20, '1417': 20, '1418': 20, '1421': 20, '1431': 20, '1432': 20, '1434': 20, # Okręg 20: Warszawa-podmiejski
        
        # Opolskie (16) - cały okręg 21:
        '1601': 21, '1602': 21, '1603': 21, '1604': 21, '1605': 21, '1606': 21, '1607': 21, '1608': 21, '1609': 21, '1610': 21, '1611': 21, '1612': 21, '1661': 21,
        
        # Podkarpackie (18):
        '1801': 22, '1802': 22, '1804': 22, '1805': 22, '1807': 22, '1813': 22, '1814': 22, '1817': 22, '1821': 22, '1861': 22, '1862': 22, # Okręg 22: Krosno/Przemyśl
        '1803': 23, '1806': 23, '1808': 23, '1809': 23, '1810': 23, '1811': 23, '1812': 23, '1815': 23, '1816': 23, '1818': 23, '1819': 23, '1820': 23, '1863': 23, '1864': 23, # Okręg 23: Rzeszów/Tarnobrzeg
        
        # Podlaskie (20) - cały okręg 24:
        '2001': 24, '2002': 24, '2003': 24, '2004': 24, '2005': 24, '2006': 24, '2007': 24, '2008': 24, '2009': 24, '2010': 24, '2011': 24, '2012': 24, '2013': 24, '2014': 24, '2061': 24, '2062': 24, '2063': 24,
        
        # Pomorskie (22):
        '2204': 25, '2207': 25, '2209': 25, '2210': 25, '2213': 25, '2214': 25, '2216': 25, '2261': 25, '2264': 25, # Okręg 25: Gdańsk
        '2201': 26, '2202': 26, '2203': 26, '2205': 26, '2206': 26, '2208': 26, '2211': 26, '2212': 26, '2215': 26, '2262': 26, '2263': 26, # Okręg 26: Gdynia/Słupsk
        
        # Śląskie (24):
        '2402': 27, '2403': 27, '2410': 27, '2417': 27, '2461': 27, # Okręg 27: Bielsko-Biała
        '2404': 28, '2406': 28, '2407': 28, '2409': 28, '2464': 28, # Okręg 28: Częstochowa
        '2405': 29, '2413': 29, '2462': 29, '2466': 29, '2470': 29, # Okręg 29: Gliwice/Bytom/Zabrze
        '2411': 30, '2412': 30, '2414': 30, '2415': 30, '2467': 30, '2473': 30, '2479': 30, # Okręg 30: Rybnik
        '2408': 31, '2416': 31, '2463': 31, '2468': 31, '2469': 31, '2471': 31, '2472': 31, '2474': 31, '2476': 31, '2477': 31, # Okręg 31: Katowice
        '2401': 32, '2418': 32, '2465': 32, '2475': 32, '2478': 32, # Okręg 32: Sosnowiec/Dąbrowa
        
        # Świętokrzyskie (26) - cały okręg 33:
        '2601': 33, '2602': 33, '2603': 33, '2604': 33, '2605': 33, '2606': 33, '2607': 33, '2608': 33, '2609': 33, '2610': 33, '2611': 33, '2612': 33, '2613': 33, '2614': 33, '2661': 33,
        
        # Warmińsko-Mazurskie (28):
        '2801': 34, '2802': 34, '2803': 34, '2804': 34, '2807': 34, '2809': 34, '2812': 34, '2815': 34, '2861': 34, # Okręg 34: Elbląg
        '2805': 35, '2806': 35, '2808': 35, '2810': 35, '2811': 35, '2813': 35, '2814': 35, '2816': 35, '2817': 35, '2818': 35, '2819': 35, '2862': 35, # Okręg 35: Olsztyn
        
        # Wielkopolskie (30):
        '3004': 36, '3006': 36, '3007': 36, '3009': 36, '3011': 36, '3012': 36, '3013': 36, '3017': 36, '3018': 36, '3020': 36, '3022': 36, '3024': 36, '3061': 36, '3063': 36, # Okręg 36: Kalisz/Leszno
        '3003': 37, '3008': 37, '3010': 37, '3023': 37, '3027': 37, '3030': 37, '3062': 37, # Okręg 37: Konin/Gniezno
        '3001': 38, '3002': 38, '3005': 38, '3014': 38, '3015': 38, '3016': 38, '3019': 38, '3025': 38, '3026': 38, '3028': 38, '3029': 38, '3031': 38, # Okręg 38: Piła
        '3021': 39, '3064': 39, # Okręg 39: Poznań + pow. poznański
        
        # Zachodniopomorskie (32):
        '3201': 40, '3202': 40, '3203': 40, '3204': 40, '3206': 40, '3208': 40, '3209': 40, '3213': 40, '3215': 40, '3216': 40, '3217': 40, '3261': 40, # Okręg 40: Koszalin
        '3205': 41, '3207': 41, '3210': 41, '3211': 41, '3212': 41, '3214': 41, '3218': 41, '3262': 41, '3263': 41 # Okręg 41: Szczecin/Świnoujście
    }

    pow_df['okreg_sejm'] = pow_df['teryt_powiat'].map(sejm_dict).fillna(0).astype(int)

    # Aliasy historyczne (np. jeleniogórski -> karkonoski)
    pow_df['alias'] = ""
    pow_df.loc[pow_df['teryt_powiat'] == '0206', 'alias'] = "jeleniogórski"
    pow_df.loc[pow_df['teryt_powiat'] == '1465', 'alias'] = "m. st. warszawa;miasto warszawa;warszawski"

    # Wybór i sortowanie kolumn
    cols_pow = [
        'teryt_powiat', 'nazwa_powiatu', 'typ_jednostki', 
        'kod_wojewodztwa', 'nazwa_wojewodztwa', 
        'okreg_sejm', 'okreg_pe', 
        'nazwa_kanoniczna', 'alias'
    ]
    pow_out = pow_df[cols_pow].sort_values('teryt_powiat').reset_index(drop=True)
    pow_out.to_csv('slownik_powiatow_380.csv', index=False, sep=';', encoding='utf-8-sig')
    print(f"Zapisano slownik_powiatow_380.csv ({len(pow_out)} wierszy)")

    # 4. Gminy
    gmi_df = df_kody[df_kody['GMI'].notna()].copy()
    gmi_df['kod_woj'] = gmi_df['WOJ'].astype(int).apply(lambda x: f"{x:02d}")
    gmi_df['kod_pow'] = gmi_df['POW'].astype(int).apply(lambda x: f"{x:02d}")
    gmi_df['kod_gmi'] = gmi_df['GMI'].astype(int).apply(lambda x: f"{x:02d}")
    gmi_df['rodz'] = gmi_df['RODZ'].astype(int).astype(str)
    
    gmi_df['teryt_powiat'] = gmi_df['kod_woj'] + gmi_df['kod_pow']
    gmi_df['teryt_gmina'] = gmi_df['teryt_powiat'] + gmi_df['kod_gmi']
    gmi_df['teryt_pelny'] = gmi_df['teryt_gmina'] + gmi_df['rodz']
    
    gmi_df['nazwa_gminy'] = gmi_df['NAZWA'].str.strip()
    gmi_df['rodzaj_gminy'] = gmi_df['NAZWA_DOD'].str.strip()
    gmi_df['nazwa_powiatu'] = gmi_df['teryt_powiat'].map(dict(zip(pow_out['teryt_powiat'], pow_out['nazwa_powiatu'])))
    gmi_df['nazwa_wojewodztwa'] = gmi_df['kod_woj'].map(woj_map)
    gmi_df['nazwa_kanoniczna'] = gmi_df['nazwa_gminy'].apply(strip_accents)

    cols_gmi = [
        'teryt_gmina', 'teryt_pelny', 'nazwa_gminy', 'rodzaj_gminy',
        'teryt_powiat', 'nazwa_powiatu', 'nazwa_wojewodztwa', 'nazwa_kanoniczna'
    ]
    gmi_out = gmi_df[cols_gmi].sort_values('teryt_pelny').reset_index(drop=True)
    gmi_out.to_csv('slownik_gmin_do_powiatow.csv', index=False, sep=';', encoding='utf-8-sig')
    print(f"Zapisano slownik_gmin_do_powiatow.csv ({len(gmi_out)} wierszy)")

if __name__ == "__main__":
    main()
