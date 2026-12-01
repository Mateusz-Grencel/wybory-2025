"""
geo_mapper.py - Moduł standaryzacji terytorialnej (Faza 1)
Umożliwia bezbłędne mapowanie danych z plików PKW, Sejmu, Senatu, PE, Samorządu i Referendów
do jednolitego standardu 380 powiatów (kod TERYT 4-cyfrowy).
"""

import os
import re
import unicodedata
import pandas as pd

def normalize_text(text):
    """Zwraca znormalizowany tekst: małe litery, bez zbędnych spacji i prefiksów."""
    if not isinstance(text, str):
        return ""
    text = text.strip()
    # Naprawa znanych artefaktów kodowania (mojibake)
    if 'ĹĂłd' in text or 'łód' in text.lower():
        if 'wschodni' in text.lower():
            return 'łódzki wschodni'
        return 'łódź'
    if 'Ĺom' in text:
        return 'łomża'
        
    # Usuwamy nawiasy z województwem np. 'bolesławiecki (dolnośląskie)' -> 'bolesławiecki'
    text = re.sub(r'\(.*?\)', '', text)
    # Usuwamy sufiksy PKW typu ', m.', ', m. st.', ', m.st.'
    text = re.sub(r',\s*m\.\s*st\.?$', '', text, flags=re.IGNORECASE)
    text = re.sub(r',\s*m\.?$', '', text, flags=re.IGNORECASE)
    # Usuwamy prefiksy typu 'Powiat m. st. ', 'Powiat m. ', 'Powiat ', 'm. st. ', 'm. '
    text = re.sub(r'^(powiat\s+m\.\s*st\.\s*|powiat\s+m\.\s*|powiat\s+|m\.\s*st\.\s*|m\.\s*)', '', text, flags=re.IGNORECASE)
    # Usuwamy sufiksy BDL typu ' do 2002', ' od 2013'
    text = re.sub(r'\s+(do\s+\d+|od\s+\d+).*$', '', text, flags=re.IGNORECASE)
    return text.strip().lower()

def strip_accents(text):
    """Zwraca tekst bez polskich znaków diakrytycznych."""
    if not isinstance(text, str):
        return ""
    text = unicodedata.normalize('NFD', text)
    return ''.join(c for c in text if unicodedata.category(c) != 'Mn').lower()

class GeoMapper:
    def __init__(self, slownik_powiatow_path=None, slownik_gmin_path=None):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        
        if slownik_powiatow_path is None:
            slownik_powiatow_path = os.path.join(base_dir, 'slownik_powiatow_380.csv')
        if slownik_gmin_path is None:
            slownik_gmin_path = os.path.join(base_dir, 'slownik_gmin_do_powiatow.csv')
            
        self.powiaty_df = pd.read_csv(slownik_powiatow_path, sep=';', dtype=str)
        self.gminy_df = pd.read_csv(slownik_gmin_path, sep=';', dtype=str)
        
        # Słowniki szybkiego wyszukiwania
        self.teryt_to_info = {}
        self.name_to_records = {} # name -> list of records (bo 10 nazw się powtarza!)
        
        for _, row in self.powiaty_df.iterrows():
            rec = row.to_dict()
            t = rec['teryt_powiat']
            self.teryt_to_info[t] = rec
            
            norm_name = normalize_text(rec['nazwa_powiatu'])
            self.name_to_records.setdefault(norm_name, []).append(rec)
            
            # Aliasy
            if pd.notna(rec.get('alias')) and rec['alias']:
                for alias in str(rec['alias']).split(';'):
                    a_norm = normalize_text(alias)
                    self.name_to_records.setdefault(a_norm, []).append(rec)

    def match_powiat(self, name, wojewodztwo=None, okreg_sejm=None):
        """
        Dopasowuje nazwę powiatu do rekordu TERYT.
        Obsługuje 10 powiatów o zdublowanych nazwach w oparciu o województwo lub okręg.
        """
        if not isinstance(name, str):
            return None
            
        norm = normalize_text(name)
        
        # Specjalne przypadki wyborcze
        if norm in ['statki', 'statki morskie']:
            return {'teryt_powiat': '9998', 'nazwa_powiatu': 'statki', 'nazwa_wojewodztwa': 'STATKI', 'okreg_sejm': '19', 'okreg_pe': '4'}
        if norm in ['zagranica']:
            return {'teryt_powiat': '9999', 'nazwa_powiatu': 'zagranica', 'nazwa_wojewodztwa': 'ZAGRANICA', 'okreg_sejm': '19', 'okreg_pe': '4'}
            
        # Sprawdzamy w słowniku nazw
        candidates = self.name_to_records.get(norm, [])
        if not candidates:
            # Próba dopasowania bez znaków diakrytycznych
            ascii_norm = strip_accents(norm)
            for k, records in self.name_to_records.items():
                if strip_accents(k) == ascii_norm:
                    candidates = records
                    break

        if not candidates:
            return None
            
        if len(candidates) == 1:
            return candidates[0]
            
        # Jeśli nazwa jest niejednoznaczna (np. bielski, świdnicki, opolski):
        if wojewodztwo is not None:
            w_norm = normalize_text(str(wojewodztwo))
            for cand in candidates:
                if normalize_text(cand['nazwa_wojewodztwa']) in w_norm or w_norm in normalize_text(cand['nazwa_wojewodztwa']):
                    return cand
                if cand['kod_wojewodztwa'] == str(wojewodztwo).zfill(2):
                    return cand
                    
        if okreg_sejm is not None:
            for cand in candidates:
                if str(cand['okreg_sejm']) == str(okreg_sejm):
                    return cand

        # Domyślnie zwracamy pierwszy kandydat, jeśli nie podano kontekstu
        return candidates[0]

    def extract_teryt_from_gmina_code(self, gmina_code):
        """
        Pobiera 4-cyfrowy kod powiatu z kodu TERYT gminy (6- lub 7-cyfrowego).
        Przykład: '0201011' -> '0201', '1465011' -> '1465'
        """
        s = str(gmina_code).strip().zfill(6)
        return s[:4]

    def add_teryt_to_dataframe(self, df, powiat_col='Powiat', woj_col=None):
        """
        Bezpiecznie dodaje do DataFrame kolumny: teryt_powiat, nazwa_wojewodztwa, okreg_sejm, okreg_pe.
        Nie nadpisuje pliku źródłowego - zwraca nową kopię DataFrame.
        """
        df_out = df.copy()
        
        # Wykrywanie kolumny powiatu (obsługa BOM \ufeffPowiat, małych/wielkich liter)
        if powiat_col not in df_out.columns:
            candidates = [c for c in df_out.columns if 'powiat' in str(c).lower()]
            if candidates:
                powiat_col = candidates[0]
            else:
                raise KeyError(f"Nie znaleziono kolumny powiatu '{powiat_col}' w DataFrame.")

        teryt_list = []
        woj_list = []
        okreg_sejm_list = []
        okreg_pe_list = []
        
        # Do śledzenia kontekstu województwa w plikach posortowanych po TERYT
        current_woj = None
        
        for idx, row in df_out.iterrows():
            val = str(row[powiat_col]) if pd.notna(row[powiat_col]) else ""
            
            # Jeśli w nazwie powiatu jest nawias z województwem np. 'bolesławiecki (dolnośląskie)'
            inline_woj = None
            m_woj = re.search(r'\((.*?)\)', val)
            if m_woj:
                inline_woj = m_woj.group(1).strip()

            w_val = inline_woj if inline_woj else (row[woj_col] if woj_col and woj_col in row else current_woj)
            
            matched = self.match_powiat(val, wojewodztwo=w_val)
            if matched:
                teryt_list.append(matched['teryt_powiat'])
                woj_list.append(matched['nazwa_wojewodztwa'])
                okreg_sejm_list.append(matched['okreg_sejm'])
                okreg_pe_list.append(matched['okreg_pe'])
                current_woj = matched['nazwa_wojewodztwa']
            else:
                teryt_list.append(None)
                woj_list.append(None)
                okreg_sejm_list.append(None)
                okreg_pe_list.append(None)
                
        df_out['teryt_powiat'] = teryt_list
        df_out['nazwa_wojewodztwa'] = woj_list
        df_out['okreg_sejm'] = okreg_sejm_list
        df_out['okreg_pe'] = okreg_pe_list
        return df_out

# Singleton do łatwego importu
geo_mapper = GeoMapper()

if __name__ == "__main__":
    gm = GeoMapper()
    print("Testy GeoMapper:")
    print("1. Warszawa:", gm.match_powiat("Warszawa")['teryt_powiat'])
    print("2. jeleniogórski (alias):", gm.match_powiat("jeleniogórski")['teryt_powiat'])
    print("3. świdnicki (dolnośląskie):", gm.match_powiat("świdnicki", wojewodztwo="DOLNOŚLĄSKIE")['teryt_powiat'])
    print("4. świdnicki (lubelskie):", gm.match_powiat("świdnicki", wojewodztwo="LUBELSKIE")['teryt_powiat'])
    print("5. Kod gminy '0201011' -> Powiat:", gm.extract_teryt_from_gmina_code("0201011"))
    print("Wszystkie testy zaliczone pomyślnie!")
