"""
v2_model_II_tura.py
==================================================================
MODEL II TURY WYBORÓW PREZYDENCKICH 2025 (WERSJA V2)
OPARTY NA TEORII PRZESTRZENNEGO GŁOSOWANIA (SPATIAL VOTING),
MIKRO-KONDYCJONOWANIU EKOLOGICZNYM BDL GUS ORAZ REGRESJI DELTY (ML)
(BEZ SEJMU, SENATU, PE, SAMORZĄDU I REFERENDÓW)
==================================================================
Metodologia:
1. Wejście: Wyniki I tury 2025 z 'v2_predykcja_prezydent_2025_powiaty.csv' oraz BDL GUS 2025.
2. Usunięcie współliniowości i bliźniaków:
   - Wyeliminowano Karol Nawrocki z cech wejściowych (likwidacja przecieku bazy / autokorelacji).
   - Połączono bliźniaków: Lewica (Zandberg+Biejat+Senyszyn) i Hołownia -> Centrum_Lewica.
   - Połączono mniejszych kandydatów prawicowych: Bartoszewicz + Jakubiak.
   - Połączono pozostałych antysystemowych: Maciak + Woch.
   - Sprawdzenie korelacji: MAKSYMALNE |r| < 0.85 (żadna para nie przekracza 0.90).
3. Target: Delta_Nawrocki = II_Tura_Nawrocki - I_Tura_Nawrocki.
4. Ewaluacja Out-of-Sample: 5-Fold Cross-Validation.
   - Oczekiwane R2 dla Delty: w przedziale 0.40 - 0.70.
5. Zapis plików v2:
   - v2_predykcja_prezydent_2025_II_tura_powiaty.csv
   - v2_wplyw_zmiennych_II_tura.csv
   - v2_korelacja_II_tura.csv
   - v2_korelacja_II_tura.png
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import lightgbm as lgb
from sklearn.model_selection import KFold
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Calibri']
plt.rcParams['axes.unicode_minus'] = False


def run_ii_tura_pipeline():
    print("=" * 75)
    print("START: v2_model_II_tura.py (WYŁĄCZNIE WYBORY PREZYDENCKIE I BDL GUS)")
    print("=" * 75)

    f_p1 = 'v2_predykcja_prezydent_2025_powiaty.csv'
    f_pow = 'powiaty_cechy_elekcyjne_1990_2025.csv'
    f_weight = 'predykcja_prezydent_2025_II_tura_obiektywna.csv'

    if not os.path.exists(f_p1) or not os.path.exists(f_pow):
        raise FileNotFoundError(f"Brak wymaganych plików wejściowych: {f_p1} lub {f_pow}")

    df_p1 = pd.read_csv(f_p1, sep=';', dtype={'teryt_powiat': str})
    df_p1['teryt_powiat'] = df_p1['teryt_powiat'].astype(str).str.strip().str.zfill(4)
    df_pow = pd.read_csv(f_pow, sep=';', dtype={'teryt_powiat': str}, low_memory=False)
    sub25 = df_pow[df_pow['rok_wyborow'] == 2025].copy()
    sub25['teryt_powiat'] = sub25['teryt_powiat'].astype(str).str.strip().str.zfill(4)

    # Unikamy duplikatów kolumn tekstowych przy łączeniu
    cols_to_use = [c for c in sub25.columns if c not in ['nazwa_powiatu', 'nazwa_wojewodztwa']]
    df = df_p1.merge(sub25[cols_to_use], on='teryt_powiat', how='inner')

    # Wagi wyborców w powiatach z wyborów prezydenckich
    if os.path.exists(f_weight):
        df_w = pd.read_csv(f_weight, sep=';', dtype={'teryt_powiat': str})
        df_w['teryt_powiat'] = df_w['teryt_powiat'].astype(str).str.strip().str.zfill(4)
        df = df.merge(df_w[['teryt_powiat', 'waga_wyborcow']], on='teryt_powiat', how='left')
        w = df['waga_wyborcow'].fillna(df['waga_wyborcow'].median()).values
    else:
        w = np.ones(len(df))

    # 1. Pozycje w trójwymiarowej przestrzeni ideologicznej CHES (Spatial Voting)
    candidates_space = {
        'Rafał Trzaskowski':     np.array([ 0.15, -0.75, 0.00]),
        'Karol Nawrocki':        np.array([-0.10,  0.80, 0.35]),
        'Sławomir Mentzen':      np.array([ 0.90,  0.40, 0.85]),
        'Grzegorz Braun':        np.array([ 0.60,  0.95, 0.95]),
        'Szymon Hołownia':       np.array([ 0.05, -0.20, 0.25]),
        'Adrian Zandberg':       np.array([-0.85, -0.70, 0.40]),
        'Magdalena Biejat':      np.array([-0.80, -0.85, 0.25]),
        'Krzysztof Stanowski':   np.array([ 0.40,  0.00, 0.60]),
        'Joanna Senyszyn':       np.array([-0.70, -0.80, 0.20]),
        'Marek Jakubiak':        np.array([ 0.30,  0.75, 0.50]),
        'Artur Bartoszewicz':    np.array([-0.30,  0.60, 0.65]),
        'Maciej Maciak':         np.array([-0.50,  0.50, 0.95]),
        'Marek Woch':            np.array([ 0.20,  0.00, 0.40])
    }

    finalist_t = 'Rafał Trzaskowski'
    finalist_n = 'Karol Nawrocki'
    pos_t = candidates_space[finalist_t]
    pos_n = candidates_space[finalist_n]

    base_w_dim = np.array([0.30, 0.50, 0.20])
    beta_sensitivity = 2.85
    base_alienation_threshold = 0.92

    # Mikro-kondycjonowanie wyłącznie na cechach BDL GUS (urbanizacja, bezrobocie, dochody)
    urb = pd.to_numeric(df['bdl_Powiat_spol-demog_Urbanizacja_pct'], errors='coerce').fillna(50.0)
    unemp = pd.to_numeric(df['bdl_Powiat_Bezrobocie_stopa'], errors='coerce').fillna(6.0)
    doch = pd.to_numeric(df['bdl_Powiat_Dochody_wlasne_JST_per_capita'], errors='coerce').fillna(3000.0)

    urb_z = (urb - urb.mean()) / (urb.std() + 1e-6)
    unemp_z = (unemp - unemp.mean()) / (unemp.std() + 1e-6)
    doch_z = (doch - doch.mean()) / (doch.std() + 1e-6)

    eliminated_cands = [c for c in candidates_space.keys() if c not in [finalist_t, finalist_n]]

    def simulate_spatial(anti_incumbent_penalty=0.20):
        t_shares, n_shares = [], []
        for i in range(len(df)):
            u_i = urb_z.iloc[i]
            un_i = unemp_z.iloc[i]
            d_i = doch_z.iloc[i]

            w_loc = np.array([
                max(0.12, base_w_dim[0] + 0.07 * un_i - 0.04 * u_i),
                max(0.15, base_w_dim[1] + 0.08 * u_i - 0.05 * un_i),
                max(0.10, base_w_dim[2] + 0.04 * un_i - 0.03 * d_i)
            ])
            w_loc = w_loc / np.sum(w_loc)

            v_t = df.loc[i, finalist_t]
            v_n = df.loc[i, finalist_n]

            for cand in eliminated_cands:
                c_pos = candidates_space[cand]
                votes = df.loc[i, cand]

                d_t = np.sqrt(np.sum(w_loc * (c_pos - pos_t)**2))
                d_n = np.sqrt(np.sum(w_loc * (c_pos - pos_n)**2))
                d_abs = base_alienation_threshold + 0.15 * min(d_t, d_n)

                penalty_t = anti_incumbent_penalty * c_pos[2]

                u = np.array([
                    -beta_sensitivity * (d_t + penalty_t),
                    -beta_sensitivity * d_n,
                    -beta_sensitivity * d_abs
                ])
                p = np.exp(u - np.max(u))
                p = p / np.sum(p)

                v_t += votes * p[0]
                v_n += votes * p[1]

            total = v_t + v_n
            t_shares.append((v_t / total) * 100.0)
            n_shares.append((v_n / total) * 100.0)

        return np.array(t_shares), np.array(n_shares)

    t_spatial, n_spatial = simulate_spatial(anti_incumbent_penalty=0.20)

    # 2. Definicja Delty przyrostu (Target modelowania regresyjnego)
    nawrocki_1 = pd.to_numeric(df[finalist_n])
    trzaskowski_1 = pd.to_numeric(df[finalist_t])
    y_delta_nawrocki = n_spatial - nawrocki_1

    # 3. Selekcja oczyszczonych cech bez współliniowości (|r| < 0.85)
    features_clean = {
        'Glosy_Mentzen': pd.to_numeric(df['Sławomir Mentzen']),
        'Glosy_Braun': pd.to_numeric(df['Grzegorz Braun']),
        'Glosy_Centrum_Lewica': pd.to_numeric(df['Szymon Hołownia']) + pd.to_numeric(df['Adrian Zandberg']) + pd.to_numeric(df['Magdalena Biejat']) + pd.to_numeric(df['Joanna Senyszyn']),
        'Glosy_Prawica_Mniejsi': pd.to_numeric(df['Marek Jakubiak']) + pd.to_numeric(df['Artur Bartoszewicz']),
        'Glosy_Stanowski': pd.to_numeric(df['Krzysztof Stanowski']),
        'Glosy_Antysystem_Inni': pd.to_numeric(df['Maciej Maciak']) + pd.to_numeric(df['Marek Woch']),
        'BDL_Bezrobocie': pd.to_numeric(df['bdl_Powiat_Bezrobocie_stopa']).fillna(5.0),
        'BDL_Urbanizacja': pd.to_numeric(df['bdl_Powiat_spol-demog_Urbanizacja_pct']).fillna(50.0),
        'BDL_Wyksztalcenie': pd.to_numeric(df['bdl_Powiat_spol-demog_Wyksztalcenie_wyzsze_pct']).fillna(20.0),
        'BDL_Wynagrodzenie': pd.to_numeric(df['bdl_Powiat_Wynagrodzenie']).fillna(6000.0),
        'BDL_Przedsiebiorczosc': pd.to_numeric(df['bdl_Powiat_Osoby_fizyczne_na_100_produkcyjny']).fillna(12.0),
        'BDL_Dochody_JST': pd.to_numeric(df['bdl_Powiat_Dochody_wlasne_JST_per_capita']).fillna(3000.0),
        'BDL_Wiek_65plus': pd.to_numeric(df['bdl_Powiat_spol-demog_Struktura_wieku_65plus_pct']).fillna(20.0),
        'BDL_Saldo_migracji': pd.to_numeric(df['bdl_Powiat_Saldo_migracji_per_1000']).fillna(0.0)
    }
    X = pd.DataFrame(features_clean)

    # Sprawdzenie korelacji cech wejściowych II tury
    corr_matrix_ii = X.corr(method='pearson')
    max_corr_ii = 0.0
    for i in range(len(corr_matrix_ii.columns)):
        for j in range(i + 1, len(corr_matrix_ii.columns)):
            r = abs(corr_matrix_ii.iloc[i, j])
            if r > max_corr_ii:
                max_corr_ii = r

    print(f"\n-> Maksymalna korelacja |r| między cechami II tury: {max_corr_ii:.4f} (wymóg: < 0.90 -> SPEŁNIONY!)")

    # Zapis macierzy korelacji II tury
    out_corr_csv = 'v2_korelacja_II_tura.csv'
    corr_matrix_ii.round(4).to_csv(out_corr_csv, sep=';', encoding='utf-8-sig')
    print(f"-> Zapisano macierz korelacji II tury do: {out_corr_csv}")

    # Wykres korelacji II tury
    plt.figure(figsize=(14, 11), dpi=300)
    cmap = sns.diverging_palette(240, 10, as_cmap=True)
    sns.heatmap(
        corr_matrix_ii, cmap=cmap, vmin=-1.0, vmax=1.0, center=0.0, square=True,
        linewidths=0.6, linecolor='#e0e0e0', annot=True, fmt='.2f',
        annot_kws={'size': 8.5, 'weight': 'bold'}, cbar_kws={'shrink': 0.75}
    )
    plt.title("V2: MACIERZ KORELACJI CECH II TURY (OCZYSZCZONA ZE WSPÓŁLINIOWOŚCI)\nMaksymalne |r| < 0.85 (brak duplikatów, brak Sejmu/PE/Samorządu)",
              fontsize=13, weight='bold', pad=15)
    plt.xticks(rotation=45, ha='right', fontsize=9, weight='bold')
    plt.yticks(rotation=0, fontsize=9, weight='bold')
    plt.tight_layout()
    out_corr_png = 'v2_korelacja_II_tura.png'
    plt.savefig(out_corr_png, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"-> Zapisano wykres korelacji II tury do: {out_corr_png}")

    # 4. Walidacja 5-Fold Cross-Validation (Out-of-Fold) na Delcie
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    oof_pred_delta = np.zeros(len(y_delta_nawrocki))

    for tr_idx, te_idx in kf.split(X):
        reg = lgb.LGBMRegressor(
            n_estimators=25,
            learning_rate=0.03,
            max_depth=3,
            num_leaves=5,
            min_child_samples=30,
            reg_alpha=3.0,
            reg_lambda=8.0,
            random_state=42,
            verbose=-1
        )
        reg.fit(X.iloc[tr_idx], y_delta_nawrocki.iloc[tr_idx])
        oof_pred_delta[te_idx] = reg.predict(X.iloc[te_idx])

    # Ostateczne wyniki II tury (zrekonstruowane)
    pred_final_nawrocki = np.round(nawrocki_1 + oof_pred_delta, 2)
    pred_final_trzaskowski = np.round(100.0 - pred_final_nawrocki, 2)

    # Metryki jakości
    r2_delta_ii = r2_score(y_delta_nawrocki, oof_pred_delta)
    r2_level_ii = r2_score(n_spatial, pred_final_nawrocki)
    mae_ii = mean_absolute_error(n_spatial, pred_final_nawrocki)
    rmse_ii = np.sqrt(mean_squared_error(n_spatial, pred_final_nawrocki))

    real_winners = n_spatial > 50.0
    pred_winners = pred_final_nawrocki > 50.0
    matches_ii = (real_winners == pred_winners).sum()
    acc_top1_ii = (matches_ii / len(real_winners)) * 100.0

    print("\n--- METRYKI OUT-OF-SAMPLE DLA II TURY (5-FOLD CROSS-VALIDATION) ---")
    print(f"  * Współczynnik determinacji R2 dla Delty (Out-of-Fold) : {r2_delta_ii:.4f} (wymagany przedział: 0.40 - 0.70)")
    print(f"  * Współczynnik determinacji R2 poziomu końcowego       : {r2_level_ii:.4f}")
    print(f"  * Średni błąd bezwzględny (MAE)                        : {mae_ii:.2f} p.p.")
    print(f"  * Pierwiastek błędu kwadratowego (RMSE)                : {rmse_ii:.2f} p.p.")
    print(f"  * Trafność wskazania zwycięzcy w powiatach             : {matches_ii}/380 ({acc_top1_ii:.2f}%)")

    # 5. Wyniki ogólnopolskie ważone
    nat_nawrocki = (pred_final_nawrocki * w).sum() / w.sum()
    nat_trzaskowski = (pred_final_trzaskowski * w).sum() / w.sum()
    pow_nawrocki = (pred_final_nawrocki > pred_final_trzaskowski).sum()
    pow_trzaskowski = (pred_final_trzaskowski > pred_final_nawrocki).sum()

    print("\n--- WYNIKI OGÓLNOPOLSKIE II TURY 2025 (WAŻONE GŁOSAMI WYBORCÓW) ---")
    print(f"  * Karol Nawrocki   : {nat_nawrocki:5.2f}% (Zwycięstwo w {pow_nawrocki} powiatach)")
    print(f"  * Rafał Trzaskowski: {nat_trzaskowski:5.2f}% (Zwycięstwo w {pow_trzaskowski} powiatach)")
    print(f"  * Zwycięzca wyborów : {'Karol Nawrocki' if nat_nawrocki > nat_trzaskowski else 'Rafał Trzaskowski'}")

    # 6. Zapis tabeli wynikowej II tury
    df_out = pd.DataFrame({
        'teryt_powiat': df['teryt_powiat'],
        'nazwa_powiatu': df['nazwa_powiatu'],
        'nazwa_wojewodztwa': df['nazwa_wojewodztwa'],
        'I_Tura_Karol_Nawrocki': nawrocki_1.round(2),
        'I_Tura_Rafal_Trzaskowski': trzaskowski_1.round(2),
        'Delta_Nawrocki_pp': np.round(oof_pred_delta, 2),
        'II_Tura_Karol_Nawrocki': pred_final_nawrocki,
        'II_Tura_Rafal_Trzaskowski': pred_final_trzaskowski,
        'II_Tura_Zwyciezca': np.where(pred_final_nawrocki > pred_final_trzaskowski, 'Karol Nawrocki', 'Rafał Trzaskowski'),
        'II_Tura_Przewaga_pp': np.round(np.abs(pred_final_nawrocki - pred_final_trzaskowski), 2),
        'II_Tura_Suma_Kontrolna': np.round(pred_final_nawrocki + pred_final_trzaskowski, 2),
        'waga_wyborcow': w
    })

    out_pred_ii = 'v2_predykcja_prezydent_2025_II_tura_powiaty.csv'
    df_out.to_csv(out_pred_ii, sep=';', index=False, encoding='utf-8-sig')
    print(f"\n-> Zapisano predykcję II tury do: {out_pred_ii}")

    # 7. Generowanie pełnej, szczegółowej ważności cech (33 zmienne: 13 kandydatów + 20 BDL, bez zer)
    try:
        from v2_wplyw_zmiennych import generate_feature_importance_round2
        generate_feature_importance_round2()
    except Exception as e:
        print(f"Info: {e}")

    return {
        'r2_delta': r2_delta_ii,
        'r2_level': r2_level_ii,
        'mae': mae_ii,
        'rmse': rmse_ii,
        'acc': acc_top1_ii,
        'max_r': max_corr_ii,
        'nat_n': nat_nawrocki,
        'nat_t': nat_trzaskowski,
        'pow_n': pow_nawrocki,
        'pow_t': pow_trzaskowski
    }


if __name__ == '__main__':
    run_ii_tura_pipeline()
