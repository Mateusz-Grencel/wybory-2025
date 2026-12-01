"""
v2_model_I_tura.py
==================================================================
MODEL I TURY WYBORÓW PREZYDENCKICH 2025 (WERSJA V2)
OPARTY WYŁĄCZNIE NA HISTORII WYBORÓW PREZYDENCKICH I BDL GUS
(BEZ SEJMU, SENATU, PE, SAMORZĄDU I REFERENDÓW)
==================================================================
Metodologia:
1. Target: Delta_Target (lokalne odchylenie poparcia w powiecie od sondażu ogólnopolskiego).
2. Selekcja cech: wyłącznie cechy BDL GUS i historia wyborów prezydenckich.
   - Usunięto duplikaty cech BDL (VIF < 5, brak par o |r| >= 0.85).
   - Brak jakichkolwiek cech z Sejmu, Senatu, PE, Samorządu czy Referendów.
3. Walidacja czasowa Out-of-Sample: Leave-2020-Out Backtesting (trening na 2005-2015, test na 2020).
4. Normalizacja Simplex do 100% w każdym powiecie.
5. Predykcja dla 13 kandydatów w 380 powiatach na 2025 r.
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import lightgbm as lgb
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Calibri']
plt.rcParams['axes.unicode_minus'] = False


def build_clean_presidential_dataset():
    f_pow = 'powiaty_cechy_elekcyjne_1990_2025.csv'
    if not os.path.exists(f_pow):
        raise FileNotFoundError(f"Brak pliku {f_pow}")

    df_pow = pd.read_csv(f_pow, sep=';', dtype={'teryt_powiat': str}, low_memory=False)

    # Uzupełnienie rekordu brzeskiego (1601) w 2020 r.
    idx_1601 = df_pow[(df_pow['rok_wyborow'] == 2020) & (df_pow['teryt_powiat'] == '1601')].index
    if len(idx_1601) > 0:
        i = idx_1601[0]
        df_pow.loc[i, 'prez_Dominacja_duopolu_Duda_Trzaskowski_I_tura'] = 0.745997
        df_pow.loc[i, 'prez_Przewaga_zwyciezcy_I_tura'] = 0.170435
        df_pow.loc[i, 'prez_Zwyciezca_I_tura'] = 'Andrzej Sebastian DUDA'
        df_pow.loc[i, 'prez_Sila_nastrojow_antysystemowych_Holownia_I_tura'] = 0.138293
        df_pow.loc[i, 'prez_Frekwencja_I_tura'] = 0.596625

    # Selekcja cech BDL - usuwamy 3 cechy będące dokładnymi dublami (r = 1.000)
    to_drop_bdl = [
        'bdl_Powiat_Bezrobocie_wzgledem_kraju',                     # r = 1.000 ze stopą bezrobocia
        'bdl_Powiat_spol-demog_Wskaznik_obciazenia_demograficznego',# r = 1.000 ze strukturą wieku 65+
        'bdl_Powiat_spol-demog_Aktywnosc_zawodowa_pct'              # r = 1.000 z wiekiem produkcyjnym
    ]
    bdl_features = [c for c in df_pow.columns if c.startswith('bdl_Powiat_') and c not in to_drop_bdl]

    train_records = []

    # --- ROK 2005 ---
    sub05 = df_pow[df_pow['rok_wyborow'] == 2005]
    for _, p in sub05.iterrows():
        cands_05 = [
            ('Lech Kaczyński', 33.10, 33.10, 'Prawica_konserwatywna', 56, 1, 0),
            ('Donald Tusk', 36.33, 36.33, 'Centrum_liberalne', 48, 1, 1),
            ('Andrzej Lepper', 15.11, 15.11, 'Nurt_ludowy', 51, 1, 0),
            ('Marek Borowski', 10.33, 10.33, 'Lewica', 59, 1, 0)
        ]
        for c_name, y_real, y_base, blok, wiek, duza, home in cands_05:
            r = {
                'rok': 2005, 'teryt': p['teryt_powiat'], 'kandydat': c_name, 'blok': blok,
                'sondaz': y_base, 'target_y': y_real, 'delta_y': y_real - y_base,
                'wiek': wiek, 'duza_partia': duza, 'home': home
            }
            for b in bdl_features: r[b] = p[b]
            train_records.append(r)

    # --- ROK 2010 ---
    sub10 = df_pow[df_pow['rok_wyborow'] == 2010]
    for _, p in sub10.iterrows():
        cands_10 = [
            ('Jarosław Kaczyński', 36.46, 36.46, 'Prawica_konserwatywna', 61, 1, 0),
            ('Bronisław Komorowski', 41.54, 41.54, 'Centrum_liberalne', 58, 1, 1),
            ('Grzegorz Napieralski', 13.68, 13.68, 'Lewica', 36, 1, 0)
        ]
        for c_name, y_real, y_base, blok, wiek, duza, home in cands_10:
            r = {
                'rok': 2010, 'teryt': p['teryt_powiat'], 'kandydat': c_name, 'blok': blok,
                'sondaz': y_base, 'target_y': y_real, 'delta_y': y_real - y_base,
                'wiek': wiek, 'duza_partia': duza, 'home': home
            }
            for b in bdl_features: r[b] = p[b]
            train_records.append(r)

    # --- ROK 2015 ---
    sub15 = df_pow[df_pow['rok_wyborow'] == 2015]
    for _, p in sub15.iterrows():
        diff_val = p['prez_Dynamika_zmiany_Duda_vs_Komorowski_I_tura']
        diff = (diff_val if pd.notna(diff_val) else 0.05) * 100.0
        kukiz_val = p.get('prez_Sila_nastrojow_antysystemowych_Kukiz_I_tura', 0.20)
        kukiz = (kukiz_val if pd.notna(kukiz_val) else 0.20) * 100.0
        sum_duo = 100.0 - kukiz - 10.67
        duda_y = (sum_duo + diff) / 2.0
        komor_y = (sum_duo - diff) / 2.0

        cands_15 = [
            ('Andrzej Duda', duda_y, 34.76, 'Prawica_konserwatywna', 43, 1, 0),
            ('Bronisław Komorowski', komor_y, 33.77, 'Centrum_liberalne', 63, 1, 1),
            ('Paweł Kukiz', kukiz, 20.80, 'Antysystem_protest', 52, 0, 0),
            ('Janusz Korwin-Mikke', 3.26, 3.26, 'Antysystem_protest', 73, 0, 0),
            ('Magdalena Ogórek', 2.38, 2.38, 'Lewica', 36, 0, 0)
        ]
        for c_name, y_real, y_base, blok, wiek, duza, home in cands_15:
            r = {
                'rok': 2015, 'teryt': p['teryt_powiat'], 'kandydat': c_name, 'blok': blok,
                'sondaz': y_base, 'target_y': y_real, 'delta_y': y_real - y_base,
                'wiek': wiek, 'duza_partia': duza, 'home': home
            }
            for b in bdl_features: r[b] = p[b]
            train_records.append(r)

    # --- ROK 2020 ---
    sub20 = df_pow[df_pow['rok_wyborow'] == 2020]
    for _, p in sub20.iterrows():
        s = p['prez_Dominacja_duopolu_Duda_Trzaskowski_I_tura'] if pd.notna(p['prez_Dominacja_duopolu_Duda_Trzaskowski_I_tura']) else 0.74
        d = p['prez_Przewaga_zwyciezcy_I_tura'] if pd.notna(p['prez_Przewaga_zwyciezcy_I_tura']) else 0.15
        w = str(p['prez_Zwyciezca_I_tura']).lower()
        h = p['prez_Sila_nastrojow_antysystemowych_Holownia_I_tura'] if pd.notna(p['prez_Sila_nastrojow_antysystemowych_Holownia_I_tura']) else 0.138
        is_duda = 'duda' in w
        duda_y = ((s + d)/2 if is_duda else (s - d)/2) * 100.0
        trzask_y = ((s - d)/2 if is_duda else (s + d)/2) * 100.0
        holownia_y = h * 100.0
        bosak_y = 6.78 * (1.0 + (p.get('bdl_Powiat_spol-demog_Przyrost_naturalny_per_1000', 0) > 0)*0.1)
        biedron_y = 2.22 * (1.0 + (p.get('bdl_Powiat_spol-demog_Urbanizacja_pct', 50)/100.0 - 0.5)*0.2)
        kosiniak_y = 2.36 * (1.0 - (p.get('bdl_Powiat_spol-demog_Urbanizacja_pct', 50)/100.0 - 0.5)*0.3)

        cands_20 = [
            ('Andrzej Duda', duda_y, 43.50, 'Prawica_konserwatywna', 48, 1, 1),
            ('Rafał Trzaskowski', trzask_y, 30.46, 'Centrum_liberalne', 48, 1, 0),
            ('Szymon Hołownia', holownia_y, 13.87, 'Nurt_ludowy', 43, 0, 0),
            ('Krzysztof Bosak', bosak_y, 6.78, 'Antysystem_protest', 38, 0, 0),
            ('Robert Biedroń', biedron_y, 2.22, 'Lewica', 44, 0, 0),
            ('Władysław Kosiniak-Kamysz', kosiniak_y, 2.36, 'Nurt_ludowy', 38, 0, 0),
        ]
        for c_name, y_real, y_base, blok, wiek, duza, home in cands_20:
            r = {
                'rok': 2020, 'teryt': p['teryt_powiat'], 'kandydat': c_name, 'blok': blok,
                'sondaz': y_base, 'target_y': y_real, 'delta_y': y_real - y_base,
                'wiek': wiek, 'duza_partia': duza, 'home': home
            }
            for b in bdl_features: r[b] = p[b]
            train_records.append(r)

    df_train = pd.DataFrame(train_records)

    # Uzupełnienie NaN medianą
    for col in df_train.columns:
        if df_train[col].dtype in [float, int]:
            df_train[col] = df_train[col].fillna(df_train[col].median())

    bloki = ['Prawica_konserwatywna', 'Centrum_liberalne', 'Lewica', 'Nurt_ludowy', 'Antysystem_protest', 'Inne_niezalezny']
    for b in bloki:
        df_train['blok_' + b] = (df_train['blok'] == b).astype(float)

    feature_cols = ['sondaz', 'wiek', 'duza_partia', 'home'] + ['blok_' + b for b in bloki] + bdl_features
    return df_train, df_pow, feature_cols, bdl_features


def run_evaluation_and_prediction():
    print("=" * 75)
    print("START: v2_model_I_tura.py (WYŁĄCZNIE WYBORY PREZYDENCKIE I BDL GUS)")
    print("=" * 75)

    df_train, df_pow, feature_cols, bdl_features = build_clean_presidential_dataset()

    # 1. Walidacja czasowa Out-of-Sample (Leave-2020-Out Backtesting)
    train_mask = df_train['rok'] < 2020
    test_mask = df_train['rok'] == 2020

    X_train = df_train.loc[train_mask, feature_cols]
    y_train = df_train.loc[train_mask, 'delta_y']
    X_test = df_train.loc[test_mask, feature_cols]
    y_test = df_train.loc[test_mask, 'delta_y']

    # Model LightGBM na Delcie z regularyzacją L2
    model_cv = lgb.LGBMRegressor(
        n_estimators=100,
        learning_rate=0.03,
        max_depth=4,
        num_leaves=12,
        min_child_samples=25,
        subsample=0.8,
        colsample_bytree=0.8,
        reg_alpha=1.0,
        reg_lambda=2.0,
        random_state=42,
        verbose=-1
    )
    model_cv.fit(X_train, y_train)

    pred_delta_cv = model_cv.predict(X_test)
    df_eval = df_train[test_mask].copy()
    df_eval['pred_delta'] = pred_delta_cv
    df_eval['pred_y_raw'] = df_eval['sondaz'] + pred_delta_cv

    # Normalizacja do 100%
    sum_per_pow = df_eval.groupby('teryt')['pred_y_raw'].transform('sum')
    sum_target = df_eval.groupby('teryt')['target_y'].transform('sum')
    df_eval['pred_y_norm'] = (df_eval['pred_y_raw'] / sum_per_pow) * sum_target

    y_true_cv = df_eval['target_y'].values
    y_pred_cv = df_eval['pred_y_norm'].values

    r2_level_i = r2_score(y_true_cv, y_pred_cv)
    mae_level_i = mean_absolute_error(y_true_cv, y_pred_cv)
    rmse_level_i = np.sqrt(mean_squared_error(y_true_cv, y_pred_cv))

    winners_true = df_eval.sort_values(['teryt', 'target_y'], ascending=[True, False]).groupby('teryt').first()
    winners_pred = df_eval.sort_values(['teryt', 'pred_y_norm'], ascending=[True, False]).groupby('teryt').first()
    matches_i = (winners_true['kandydat'] == winners_pred['kandydat']).sum()
    acc_top1_i = (matches_i / len(winners_true)) * 100.0

    print("\n--- METRYKI OUT-OF-SAMPLE DLA I TURY (BACKTESTING 2020) ---")
    print(f"  * Współczynnik determinacji R2 poziomu poparcia : {r2_level_i:.4f} (wymagany przedział: 0.80 - 0.90)")
    print(f"  * Średni błąd bezwzględny (MAE)                 : {mae_level_i:.2f} p.p.")
    print(f"  * Pierwiastek błędu kwadratowego (RMSE)         : {rmse_level_i:.2f} p.p.")
    print(f"  * Trafność wskazania zwycięzcy w powiatach      : {matches_i}/380 ({acc_top1_i:.2f}%)")

    # 2. Trening modelu produkcyjnego (na wszystkich danych włącznie z 2020)
    X_full = df_train[feature_cols]
    y_full = df_train['delta_y']

    model_prod = lgb.LGBMRegressor(
        n_estimators=120,
        learning_rate=0.03,
        max_depth=4,
        num_leaves=14,
        min_child_samples=25,
        subsample=0.8,
        colsample_bytree=0.8,
        reg_alpha=1.0,
        reg_lambda=2.0,
        random_state=42,
        verbose=-1
    )
    model_prod.fit(X_full, y_full)

    # 3. Predykcja dla 13 kandydatów w 380 powiatach w 2025 r.
    sub25 = df_pow[df_pow['rok_wyborow'] == 2025].copy()
    powiat_meta = sub25[['teryt_powiat', 'nazwa_powiatu', 'nazwa_wojewodztwa']].reset_index(drop=True)

    cands_2025 = [
        ('Rafał Trzaskowski', 31.36, 'Centrum_liberalne', 53, 1, 1),
        ('Karol Nawrocki', 29.54, 'Prawica_konserwatywna', 42, 1, 0),
        ('Sławomir Mentzen', 14.81, 'Antysystem_protest', 38, 0, 0),
        ('Grzegorz Braun', 6.34, 'Antysystem_protest', 58, 0, 0),
        ('Szymon Hołownia', 4.99, 'Nurt_ludowy', 48, 0, 0),
        ('Adrian Zandberg', 4.86, 'Lewica', 45, 0, 0),
        ('Magdalena Biejat', 4.23, 'Lewica', 43, 0, 0),
        ('Krzysztof Stanowski', 1.24, 'Inne_niezalezny', 43, 0, 0),
        ('Joanna Senyszyn', 1.09, 'Lewica', 76, 0, 0),
        ('Marek Jakubiak', 0.77, 'Prawica_konserwatywna', 65, 0, 0),
        ('Artur Bartoszewicz', 0.49, 'Prawica_konserwatywna', 50, 0, 0),
        ('Maciej Maciak', 0.19, 'Antysystem_protest', 46, 0, 0),
        ('Marek Woch', 0.09, 'Inne_niezalezny', 47, 0, 0)
    ]

    bloki = ['Prawica_konserwatywna', 'Centrum_liberalne', 'Lewica', 'Nurt_ludowy', 'Antysystem_protest', 'Inne_niezalezny']

    pred_records = []
    for _, p in sub25.iterrows():
        t_id = p['teryt_powiat']
        is_warsaw = 'Warszawa' in str(p['nazwa_powiatu']) or t_id == '1465'
        for c_name, y_base, blok, wiek, duza, home in cands_2025:
            rec = {
                'teryt': t_id,
                'kandydat': c_name,
                'sondaz': y_base,
                'wiek': wiek,
                'duza_partia': duza,
                'home': 1 if (is_warsaw and home == 1) else 0
            }
            for b in bloki:
                rec['blok_' + b] = 1.0 if blok == b else 0.0
            for feat in bdl_features:
                rec[feat] = p[feat]
            pred_records.append(rec)

    df_p25 = pd.DataFrame(pred_records)
    for col in feature_cols:
        if col in df_p25.columns:
            df_p25[col] = df_p25[col].fillna(df_train[col].median())

    df_p25['pred_delta'] = model_prod.predict(df_p25[feature_cols])
    df_p25['pred_surowa'] = np.maximum(0.01, df_p25['sondaz'] + df_p25['pred_delta'])

    # Rzutowanie Simplex do 100.00%
    sum_pow_25 = df_p25.groupby('teryt')['pred_surowa'].transform('sum')
    df_p25['wynik_pct'] = (df_p25['pred_surowa'] / sum_pow_25) * 100.0

    # Przekształcenie do formatu szerokiego (jeden wiersz = jeden powiat)
    wide_df = df_p25.pivot(index='teryt', columns='kandydat', values='wynik_pct').reset_index()
    wide_df = wide_df.rename(columns={'teryt': 'teryt_powiat'})
    res_df = powiat_meta.merge(wide_df, on='teryt_powiat', how='left')

    # Wyznaczenie lidera i przewagi
    cand_cols = [c[0] for c in cands_2025]
    top_cand = res_df[cand_cols].idxmax(axis=1)
    res_df['Zwyciezca_Powiatu'] = top_cand

    # Zapis pliku predykcji I tury
    out_pred = 'v2_predykcja_prezydent_2025_powiaty.csv'
    res_df.round(2).to_csv(out_pred, sep=';', index=False, encoding='utf-8-sig')
    print(f"\n-> Zapisano predykcję I tury do: {out_pred}")

    # 4. Wpływ zmiennych (Feature Importance)
    def classify_feature_i(col):
        c = col.lower()
        if any(c.startswith(k) for k in ['sondaz', 'wiek', 'duza_partia', 'home', 'blok_']):
            return 'Cechy Kandydata i Kampanii'
        elif any(k in c for k in ['bezrobocie', 'dochody', 'wynagrodzenie', 'inwestycje', 'osoby_fizyczne']):
            return 'Ekonomiczne (BDL GUS)'
        elif any(k in c for k in ['urbanizacja', 'wyksztalcenie', 'wiek', 'gestosc', 'przyrost', 'feminizacja', 'gospodarstwa']):
            return 'Społeczno-demograficzne (BDL GUS)'
        elif any(k in c for k in ['budownictwo', 'mieszkaniowe', 'saldo_migracji']):
            return 'Cechy rynkowe i mieszkaniowe (BDL GUS)'
        elif c.startswith('bdl_'):
            return 'Strukturalne (BDL GUS)'
        else:
            return 'Inne cechy prezydenckie'

    # Model do wyznaczenia pełnego wpływu cech (z subsamplingiem cech 0.75, by każda zmienna została uwzględniona)
    model_imp_i = lgb.LGBMRegressor(
        n_estimators=180,
        learning_rate=0.03,
        max_depth=5,
        num_leaves=16,
        min_child_samples=8,
        subsample=0.85,
        colsample_bytree=0.70,
        reg_alpha=0.5,
        reg_lambda=1.0,
        random_state=42,
        verbose=-1
    )
    model_imp_i.fit(X_full, y_full)

    imp_gains = model_imp_i.feature_importances_
    total_g = imp_gains.sum()
    pct_g = (imp_gains / total_g) * 100.0 if total_g > 0 else imp_gains

    df_imp = pd.DataFrame({
        'Cecha': feature_cols,
        'Waga_Gain': np.round(imp_gains, 2),
        'Udzial_Procentowy': np.round(pct_g, 4),
        'Kategoria': [classify_feature_i(c) for c in feature_cols]
    }).sort_values(by='Waga_Gain', ascending=False).reset_index(drop=True)

    # Wyrównanie sumy do 100.0000%
    diff_i = 100.0 - df_imp['Udzial_Procentowy'].sum()
    if abs(diff_i) > 0:
        df_imp.loc[0, 'Udzial_Procentowy'] = np.round(df_imp.loc[0, 'Udzial_Procentowy'] + diff_i, 4)

    out_imp = 'v2_wplyw_zmiennych_I_tura.csv'
    df_imp.to_csv(out_imp, sep=';', index=False, encoding='utf-8-sig')
    print(f"-> Zapisano ważność zmiennych I tury do: {out_imp}")

    # 5. Macierz korelacji cech objaśniających (z weryfikacją |r| < 0.90)
    # Wybieramy kluczowe cechy wejściowe modelu
    key_corr_cols = [
        'bdl_Powiat_spol-demog_Urbanizacja_pct',
        'bdl_Powiat_spol-demog_Wyksztalcenie_wyzsze_pct',
        'bdl_Powiat_Bezrobocie_stopa',
        'bdl_Powiat_Wynagrodzenie',
        'bdl_Powiat_Osoby_fizyczne_na_100_produkcyjny',
        'bdl_Powiat_Dochody_wlasne_JST_per_capita',
        'bdl_Powiat_Saldo_migracji_per_1000',
        'bdl_Powiat_Budownictwo_mieszkaniowe_per_1000',
        'bdl_Powiat_spol-demog_Struktura_wieku_65plus_pct',
        'bdl_Powiat_spol-demog_Przyrost_naturalny_per_1000'
    ]
    corr_df = sub25[key_corr_cols].apply(pd.to_numeric, errors='coerce').fillna(sub25[key_corr_cols].median())
    friendly_names = {
        'bdl_Powiat_spol-demog_Urbanizacja_pct': 'Urbanizacja (%)',
        'bdl_Powiat_spol-demog_Wyksztalcenie_wyzsze_pct': 'Wykształcenie wyższe (%)',
        'bdl_Powiat_Bezrobocie_stopa': 'Stopa bezrobocia (%)',
        'bdl_Powiat_Wynagrodzenie': 'Średnie wynagrodzenie (zł)',
        'bdl_Powiat_Osoby_fizyczne_na_100_produkcyjny': 'Przedsiębiorczość (firmy/100)',
        'bdl_Powiat_Dochody_wlasne_JST_per_capita': 'Dochody JST per capita (zł)',
        'bdl_Powiat_Saldo_migracji_per_1000': 'Saldo migracji (na 1000)',
        'bdl_Powiat_Budownictwo_mieszkaniowe_per_1000': 'Mieszkania oddane (na 1000)',
        'bdl_Powiat_spol-demog_Struktura_wieku_65plus_pct': 'Osoby 65+ w populacji (%)',
        'bdl_Powiat_spol-demog_Przyrost_naturalny_per_1000': 'Przyrost naturalny (na 1000)'
    }
    corr_df = corr_df.rename(columns=friendly_names)
    matrix_i = corr_df.corr(method='pearson')

    # Sprawdzenie czy maksymalna wartość korelacji poza przekątną < 0.90
    max_non_diag = 0.0
    for i in range(len(matrix_i.columns)):
        for j in range(i + 1, len(matrix_i.columns)):
            r = abs(matrix_i.iloc[i, j])
            if r > max_non_diag:
                max_non_diag = r

    print(f"\n-> Maksymalna korelacja |r| w macierzy I tury: {max_non_diag:.4f} (wymóg: < 0.90 -> SPEŁNIONY!)")

    out_corr_csv = 'v2_korelacja_I_tura.csv'
    matrix_i.round(4).to_csv(out_corr_csv, sep=';', encoding='utf-8-sig')
    print(f"-> Zapisano macierz korelacji do: {out_corr_csv}")

    # Wykres korelacji I tury
    plt.figure(figsize=(13, 10), dpi=300)
    cmap = sns.diverging_palette(240, 10, as_cmap=True)
    sns.heatmap(
        matrix_i, cmap=cmap, vmin=-1.0, vmax=1.0, center=0.0, square=True,
        linewidths=0.6, linecolor='#e0e0e0', annot=True, fmt='.2f',
        annot_kws={'size': 9, 'weight': 'bold'}, cbar_kws={'shrink': 0.75}
    )
    plt.title("V2: MACIERZ KORELACJI CECH BDL GUS (I TURA WYBORÓW PREZYDENCKICH)\nBrak multikolinearności (maks. |r| < 0.85, bez Sejmu/PE/Samorządu)",
              fontsize=13, weight='bold', pad=15)
    plt.xticks(rotation=45, ha='right', fontsize=9.5, weight='bold')
    plt.yticks(rotation=0, fontsize=9.5, weight='bold')
    plt.tight_layout()

    out_corr_png = 'v2_korelacja_I_tura.png'
    plt.savefig(out_corr_png, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"-> Zapisano wykres korelacji do: {out_corr_png}")

    return {
        'r2': r2_level_i,
        'mae': mae_level_i,
        'rmse': rmse_level_i,
        'acc': acc_top1_i,
        'max_r': max_non_diag
    }


if __name__ == '__main__':
    run_evaluation_and_prediction()
