# Dokumentacja projektu: Prognoza Wyborów Prezydenckich 2025 (Wersja v2)

Niniejszy dokument opisuje krok po kroku architekturę, źródła danych, przetwarzanie (ETL), modelowanie uczenia maszynowego oraz warstwę wizualizacji i raportowania dla **wersji 2 (`v2`)** systemu prognozowania wyników wyborów prezydenckich w Polsce w 2025 roku na poziomie **380 powiatów**.

---

## 1. Założenia i filozofia wersji 2 (`v2`)

Wersja `v2` powstała jako rygorystyczne metodologicznie uproszczenie i oczyszczenie wcześniejszego potoku wieloźródłowego:
1. **Ograniczenie źródeł elekcyjnych wyłącznie do wyborów prezydenckich (1990–2020) oraz danych społeczno-demograficznych i gospodarczych BDL GUS** – w modelach `v2` usunięto cechy z wyborów do Sejmu, Senatu, Parlamentu Europejskiego, wyborów samorządowych oraz referendów, aby uniknąć szumu międzywyborczego i nadmiernej wymiarowości.
2. **Modelowanie przyrostu (`Delta`) zamiast surowego poparcia**:
   - W I turze model uczy się odchylenia lokalnego w powiecie od poziomu ogólnopolskiego (`Delta_Target = wynik_powiat - baza_krajowa`), a następnie wyniki 13 kandydatów są normalizowane do 100% w każdym powiecie (normalizacja *Simplex*).
   - W II turze model uczy się przepływu netto na rzecz Karola Nawrockiego względem I tury (`Delta_Nawrocki = II_Tura_Nawrocki - I_Tura_Nawrocki`).
3. **Kontrola współliniowości i brak przecieku danych**:
   - W I turze usunięto 3 dokładne duble wskaźników BDL GUS ($r = 1.000$): `bdl_Powiat_Bezrobocie_wzgledem_kraju`, `bdl_Powiat_spol-demog_Wskaznik_obciazenia_demograficznego`, `bdl_Powiat_spol-demog_Aktywnosc_zawodowa_pct`. Maksymalna korelacja między cechami wynosi $|r| = 0.7052$ (poniżej progu `0.90`).
   - W II turze wyeliminowano `Karol Nawrocki` z cech wejściowych (brak autokorelacji z targetem) oraz połączono mniejszych, zbliżonych ideologicznie kandydatów w agregaty (`Centrum_Lewica`, `Prawica Mniejsi`, `Antysystem Inni`). Maksymalna korelacja między cechami wynosi $|r| = 0.8449 < 0.90$.
4. **Rzetelna walidacja Out-of-Sample**:
   - I tura: *Leave-2020-Out Backtesting* (trening na latach 2005–2015, test na wyborach 2020).
   - II tura: 5-krotna walidacja krzyżowa (*5-Fold Cross-Validation*) na 380 powiatach.

---

## 2. Zawartość katalogu `Git-Wybory-2025`

Katalog zawiera kompletny, samowystarczalny zestaw plików potrzebnych do odtworzenia, uruchomienia i prezentacji wersji `v2`:

| Grupa | Przykładowe pliki | Rola w projekcie |
| :--- | :--- | :--- |
| **Kręgosłup terytorialny (TERYT)** | `build_faza1_spine.py`, `geo_mapper.py`, `Kody_terytorialne_2025.xlsx`, `slownik_powiatow_380.csv`, `slownik_gmin_do_powiatow.csv` | Jednolity słownik 380 powiatów i mapowanie historycznych nazw gmin |
| **BDL GUS i makroekonomia** | `wskazniki_v2.py`, `wskazniki_gospodarcze_demografia_v2.csv`, `bdl_lista_powiatow.csv`, `elekcje.csv` | Pobieranie i unifikacja wskaźników powiatowych oraz krajowych (GUS BDL, NBP, Eurostat) |
| **Historyczne wybory prezydenckie** | `prez1990_*.csv` – `prez2020_*.csv`, `analiza_prezydent.py` | Surowe dane PKW z wyborów prezydenckich (obwody, gminy, powiaty, województwa) |
| **ETL i budowa zbioru cech** | `faza2_etl_cechy.py`, `faza3_dataset_builder.py`, `powiaty_cechy_elekcyjne_1990_2025.csv`, `v2_powiaty_cechy_elekcyjne_1990_2025.csv` | Połączenie historii wyborczej i wskaźników BDL w spójny panel powiatowy |
| **Sondaże przedwyborcze** | `sondaze.py`, `opinion_polling.txt`, `analiza_first_round.csv`, `analiza_second_round.csv`, `analiza_porownanie_pracowni.csv` | Parsowanie sondaży (Ipsos, OGB) i zestawienie z oficjalnymi wynikami PKW |
| **Kandydaci i kontekst partyjny** | `kandydaci_prezydent.py`, `kandydaci_prezydent.xlsx`, `kandydaci_trening_1990_2020.csv`, `kandydaci_predykcja_2025.csv`, `ground_truth_2025.csv`, `wyniki_kandydaci.csv`, `wyniki_lata_wyborow.csv` | Słownik bloków politycznych, dane demograficzne kandydatów i wyniki referencyjne |
| **Modele i wyniki `v2`** | `v2_model_I_tura.py`, `v2_model_II_tura.py`, `v2_predykcja_prezydent_2025_powiaty.csv`, `v2_predykcja_prezydent_2025_II_tura_powiaty.csv`, `predykcja_prezydent_2025_II_tura_obiektywna.csv` | Trening modeli LightGBM, symulacja Spatial Voting i predykcje powiatowe |
| **Diagnostyka i wykresy `v2`** | `v2_podsumowanie.py`, `v2_wplyw_zmiennych.py`, `v2_wykresy_macierzy.py`, `v2_wykresy_kolowe.py`, `v2_podsumowanie_metryk.csv`, `v2_macierz_przeplywow_II_tura.csv`, `v2_korelacja_*.png/csv`, `v2_wykres_kolowy_*.png` | Macierze korelacji, wagi cech (Gain), wykresy kołowe i tabela metryk |
| **Wizualizacja 3D i prezentacje** | `model_3d_html.py`, `model_3d_prezydent_2025.html`, `model_3d_data.json`, `*_cached.json`, `v2.Prognoza wyborów prezydenckich 2025.pptx`, `generate_dss_charts.py`, `build_dss_presentation.py`, `DSS_2025_Presidential_Election_Prediction.pptx`, `DSS_Transcript_EN.md` | Interaktywna aplikacja 3D (Plotly.js) z mapą powiatów oraz prezentacje PL i EN |

---

## 3. Jak to wszystko powstało – krok po kroku od początku do końca

### Krok 1: Kręgosłup terytorialny Polski (`build_faza1_spine.py`, `geo_mapper.py`)
Aby połączyć dane z lat 1990–2025 (mimo reformy administracyjnej z 1999 r. oraz późniejszych zmian nazw i granic gmin), najpierw zbudowano jednolity układ odniesienia dla **380 współczesnych powiatów i miast na prawach powiatu**:
- Skrypt `build_faza1_spine.py` wczytuje `Kody_terytorialne_2025.xlsx`.
- Generuje słownik powiatów `slownik_powiatow_380.csv` (4-cyfrowe kody `teryt_powiat`, nazwy powiatów, województwa, typy jednostek).
- Generuje mapowanie gmin na powiaty `slownik_gmin_do_powiatow.csv` oraz moduł pomocniczy `geo_mapper.py` normalizujący nazwy bez polskich znaków i obsługujący przypadki specjalne (np. Warszawa jako `1465`).

### Krok 2: Wskaźniki społeczno-demograficzne i gospodarcze (`wskazniki_v2.py`)
Równolegle przygotowano warstwę danych strukturalnych dla każdego powiatu i roku wyborczego:
- Skrypt `wskazniki_v2.py` pobiera wskaźniki z **Banku Danych Lokalnych GUS (BDL API)** oraz kursy i stopy z **NBP API**, uzupełniając je o zweryfikowane szeregi makroekonomiczne (`HISTORIA_MAKRO` – dług publiczny, deficyt ESA2010, produkcja przemysłowa, benchmarki wieku 65+ i wykształcenia wyższego).
- Odfiltrowuje archiwalne, zlikwidowane jednostki (`071412831000` – dawny powiat warszawski, `030210363000` – dawny powiat m. Wałbrzych).
- Zapisuje wynik do `wskazniki_gospodarcze_demografia_v2.csv` (m.in. stopa bezrobocia, bezrobocie strukturalne, urbanizacja, wykształcenie wyższe, wynagrodzenia, dochody własne JST per capita, przedsiębiorczość, saldo migracji, budownictwo mieszkaniowe, przyrost naturalny, struktura wieku 65+ i produkcyjnego, gęstość zaludnienia, feminizacja, wielkość gospodarstw domowych).

### Krok 3: Dane historyczne PKW (`prez*.csv`) i unifikacja cech (`faza2_etl_cechy.py`)
Następnie zebrano historyczne protokoły PKW dla wszystkich wyborów prezydenckich z lat 1990–2020 (pliki `prez1990_*.csv` do `prez2020_*.csv`) oraz obliczono wskaźniki wyborcze (m.in. w `analiza_prezydent.py`).
- Skrypt `faza2_etl_cechy.py` wykorzystuje `GeoMapper` oraz słownik `HISTORICAL_RENAMES` (mapujący historyczne nazwy gmin, np. `kąkolewnica wschodnia` -> `kąkolewnica`, `stargard szczeciński` -> `stargard`) do zagregowania starszych danych gminnych i powiatowych do 380 współczesnych powiatów.
- Łączy cechy elekcyjne z `wskazniki_gospodarcze_demografia_v2.csv`, tworząc zunifikowaną tabelę panelową **`powiaty_cechy_elekcyjne_1990_2025.csv`** (oraz jej wariant `v2_powiaty_cechy_elekcyjne_1990_2025.csv`).

### Krok 4: Sondaże przedwyborcze i punkt odniesienia PKW (`sondaze.py`)
Aby modele mogły korygować bazowe poparcie ogólnopolskie o specyfikę lokalną, potrzebny był moduł sondażowy:
- Skrypt `sondaze.py` wczytuje zrzut strony Wikipedii (`opinion_polling.txt`, z możliwością pobrania online), parsuje tabele sondażowe I i II tury, standaryzuje nazwy pracowni (`Ipsos`, `OGB`) i daty.
- Porównuje sondaże oraz badania *exit poll* / *late poll* z oficjalnymi wynikami PKW 2025:
  - **I tura (18.05.2025)**: Rafał Trzaskowski `31.36%`, Karol Nawrocki `29.54%` (przewaga `1.82 p.p.`, łącznie `19 603 784` głosów).
  - **II tura (01.06.2025)**: Karol Nawrocki `50.89%`, Rafał Trzaskowski `49.11%` (przewaga `1.78 p.p.`, łącznie `20 844 163` głosów).
- Generuje pliki `analiza_first_round.csv`, `analiza_second_round.csv` oraz `analiza_porownanie_pracowni.csv`.

### Krok 5: Profile kandydatów i bloki polityczne (`kandydaci_prezydent.py`, `faza3_dataset_builder.py`)
Każdy kandydat z lat 1990–2025 został opisany zestawem cech (wiek, przynależność do dużej partii, efekt kandydata rządzącego/urzędującego `home`, blok ideologiczny):
- `kandydaci_prezydent.py` definiuje 6 bloków (`Prawica_konserwatywna`, `Centrum_liberalne`, `Lewica`, `Nurt_ludowy`, `Antysystem_protest`, `Inne_niezalezny`) oraz słownik `HISTORIA_WYBORCZA_PARTII`, zapisując `kandydaci_trening_1990_2020.csv`, `kandydaci_predykcja_2025.csv`, `ground_truth_2025.csv`, `wyniki_kandydaci.csv`, `wyniki_lata_wyborow.csv`.
- `faza3_dataset_builder.py` łączy cechy kandydatów z panelem powiatowym.

### Krok 6: Model I Tury v2 (`v2_model_I_tura.py`)
Skrypt `v2_model_I_tura.py` realizuje kompletny potok I tury wyłącznie na danych prezydenckich i BDL GUS:
1. Wczytuje `powiaty_cechy_elekcyjne_1990_2025.csv` (uzupełniając brakujący rekord powiatu brzeskiego `1601` dla 2020 r.) i odrzuca 3 zdublowane cechy BDL.
2. Buduje zbiór treningowy dla wyborów 2005, 2010, 2015 i 2020, obliczając zmienną celu `delta_y = target_y - sondaz`.
3. Przeprowadza walidację **Leave-2020-Out** (trening LightGBM na 2005–2015, predykcja na 2020 + normalizacja Simplex do sumy w powiecie):
   - $R^2$ poziomu poparcia: **`0.8457`** (w docelowym przedziale `0.80–0.90`), $R^2$ delty: **`0.1405`**.
   - MAE: **`3.87 p.p.`**, RMSE: **`6.82 p.p.`**.
   - Trafność wskazania zwycięzcy w powiatach: **`319/380` (`83.95%`)**.
4. Trenuje model produkcyjny na wszystkich latach (2005–2020) i generuje prognozę dla **13 kandydatów w 380 powiatach** na 2025 r. (`v2_predykcja_prezydent_2025_powiaty.csv`).
5. Ważone wyniki krajowe I tury w modelu `v2`:
   - Rafał Trzaskowski: `31.50%` | Karol Nawrocki: `28.50%` | Sławomir Mentzen: `15.01%` | Grzegorz Braun: `6.75%` | Szymon Hołownia: `5.03%` | Adrian Zandberg: `4.80%` | Magdalena Biejat: `4.18%` | Joanna Senyszyn: `1.24%` | Krzysztof Stanowski: `1.23%` | Maciej Maciak: `0.52%` | Marek Jakubiak: `0.51%` | Artur Bartoszewicz: `0.47%` | Marek Woch: `0.25%`.
6. Najważniejsze cechy I tury wg LightGBM (`Gain` w `v2_wplyw_zmiennych_I_tura.csv`): `sondaz` (`14.63%`), `bdl_Powiat_spol-demog_Struktura_wieku_65plus_pct` (`11.00%`), `bdl_Powiat_spol-demog_Gospodarstwa_domowe_srednia_wielkosc`, `bdl_Powiat_Osoby_fizyczne_na_100_produkcyjny`, `bdl_Powiat_spol-demog_Urbanizacja_pct` (`6.19%`).

### Krok 7: Model II Tury v2 (`v2_model_II_tura.py`)
Skrypt `v2_model_II_tura.py` prognozuje wynik starcia **Karol Nawrocki vs Rafał Trzaskowski** w II turze:
1. Wczytuje wyniki I tury z `v2_predykcja_prezydent_2025_powiaty.csv`, cechy BDL GUS z `powiaty_cechy_elekcyjne_1990_2025.csv` oraz wagi wyborców (`waga_wyborcow`) z `predykcja_prezydent_2025_II_tura_obiektywna.csv`.
2. **Model przestrzenny (*Spatial Voting* w 3D CHES)**:
   - Każdy z 13 kandydatów ma współrzędne w 3-wymiarowej przestrzeni ideologicznej: oś ekonomiczna, oś społeczno-kulturowa oraz oś antyestablishmentowa.
   - W każdym powiecie wagi tych 3 osi oraz skłonność do przepływu/absencji są mikro-kondycjonowane lokalnymi wskaźnikami BDL GUS (urbanizacja, bezrobocie, dochody JST), z uwzględnieniem premii/kary antyrządowej.
   - Zapisuje macierz przepływów elektoratu do `v2_macierz_przeplywow_II_tura.csv` (np. Sławomir Mentzen: `64.81%` do K. Nawrockiego, `13.81%` do R. Trzaskowskiego, `21.38%` absencja; Szymon Hołownia: `58.79%` do R. Trzaskowskiego, `27.39%` do K. Nawrockiego).
3. **Regresja ML (`Delta_Nawrocki`) i walidacja 5-Fold CV**:
   - Model LightGBM uczy się `Delta_Nawrocki = II_Tura_Nawrocki - I_Tura_Nawrocki` bez udziału cechy `I_tura_Karol_Nawrocki` w predyktorach i po złączeniu mniejszych kandydatów w bloki.
   - Wyniki walidacji *5-Fold CV*: $R^2$ dla Delty = **`0.6404`** (w docelowym przedziale `0.40–0.70`), $R^2$ poziomu = **`0.9417`**, MAE = **`0.74 p.p.`**, RMSE = **`0.91 p.p.`**, trafność lidera powiatu: **`361/380` (`95.00%`)**.
4. **Prognoza końcowa II tury w modelu `v2`** (`v2_predykcja_prezydent_2025_II_tura_powiaty.csv`):
   - **Karol Nawrocki: `52.20%`** (wygrana w **329** powiatach)
   - **Rafał Trzaskowski: `47.80%`** (wygrana w **51** powiatach)

### Krok 8: Diagnostyka, podsumowanie metryk i wykresy (`v2_*.py`)
Po uruchomieniu modeli I i II tury zestaw 4 skryptów raportowych generuje komplet materiałów analitycznych:
- `v2_podsumowanie.py` -> tworzy zbiorczą macierz korelacji `v2_korelacja_ogolna.csv` oraz tabelę `v2_podsumowanie_metryk.csv`.
- `v2_wplyw_zmiennych.py` -> porządkuje i zapisuje ważność cech (`v2_wplyw_zmiennych_I_tura.csv`, `v2_wplyw_zmiennych_II_tura.csv`).
- `v2_wykresy_macierzy.py` -> renderuje mapy ciepła korelacji (`v2_korelacja_I_tura.png`, `v2_korelacja_I_tura_27_cech.png`, `v2_korelacja_II_tura.png`, `v2_korelacja_II_tura_33_cechy.png`, `v2_korelacja_ogolna.png`).
- `v2_wykresy_kolowe.py` -> tworzy wykresy kołowe struktury wpływu zmiennych (`v2_wykres_kolowy_I_tura.png`, `v2_wykres_kolowy_II_tura.png`).

### Krok 9: Interaktywna aplikacja 3D i prezentacje wynikowe
- `model_3d_html.py` łączy `v2_predykcja_prezydent_2025_powiaty.csv`, `v2_predykcja_prezydent_2025_II_tura_powiaty.csv`, `powiaty_cechy_elekcyjne_1990_2025.csv` oraz pliki geograficzne (`teryt_coords_cached.json`, `wojewodztwa_cached.json`, `powiaty_cached.json`), tworząc samodzielny plik HTML **`model_3d_prezydent_2025.html`** (wizualizacja 3D przestrzeni ideologicznej w Plotly.js, wyszukiwarka 380 powiatów, suwaki symulacyjne i macierz przepływów).
- Wyniki zostały zebrane w prezentacji polskiej **`v2.Prognoza wyborów prezydenckich 2025.pptx`** oraz w wersji anglojęzycznej **`DSS_2025_Presidential_Election_Prediction.pptx`** (generowanej przez `generate_dss_charts.py` i `build_dss_presentation.py` wraz z transkryptem `DSS_Transcript_EN.md`).

---

## 4. Kolejność odtworzenia potoku z poziomu `Git-Wybory-2025`

Aby odtworzyć cały proces obliczeniowy od zera w tym katalogu (w środowisku Python z zainstalowanymi pakietami `pandas`, `numpy`, `scikit-learn`, `lightgbm`, `matplotlib`, `seaborn`, `beautifulsoup4`, `openpyxl`, `python-pptx`, `requests`, `tqdm`):

```bash
# 1. (Opcjonalnie) Odbudowa kręgosłupa TERYT i wskaźników BDL GUS
python build_faza1_spine.py
python wskazniki_v2.py

# 2. (Opcjonalnie) Odbudowa zbioru cech z plików prez*.csv i wskaźników BDL
python faza2_etl_cechy.py

# 3. (Opcjonalnie) Aktualizacja sondaży i słownika kandydatów
python sondaze.py
python kandydaci_prezydent.py

# 4. Uruchomienie modeli wersji v2 (I i II tura)
python v2_model_I_tura.py
python v2_model_II_tura.py

# 5. Wygenerowanie podsumowań, macierzy korelacji i wykresów v2
python v2_podsumowanie.py
python v2_wplyw_zmiennych.py
python v2_wykresy_macierzy.py
python v2_wykresy_kolowe.py

# 6. Wygenerowanie interaktywnego modelu 3D HTML oraz wykresów/prezentacji DSS
python model_3d_html.py
python generate_dss_charts.py
python build_dss_presentation.py
```
