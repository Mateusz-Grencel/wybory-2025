import os
import numpy as np
import pandas as pd
import lightgbm as lgb


def fix_pred_i_columns():
    """Poprawia nazwy kolumn kandydatów w pliku I tury na czysty UTF-8."""
    f_pred1 = 'v2_predykcja_prezydent_2025_powiaty.csv'
    if not os.path.exists(f_pred1):
        return
    df = pd.read_csv(f_pred1, sep=';', encoding='utf-8')
    cols = list(df.columns)
    new_cols = []
    for c in cols:
        if 'Trzaskowski' in c:
            new_cols.append('Rafał Trzaskowski')
        elif 'Ho' in c and 'ownia' in c:
            new_cols.append('Szymon Hołownia')
        elif 'Mentzen' in c:
            new_cols.append('Sławomir Mentzen')
        else:
            new_cols.append(c)
    df.columns = new_cols
    if 'Zwyciezca_Powiatu' in df.columns:
        df['Zwyciezca_Powiatu'] = df['Zwyciezca_Powiatu'].apply(
            lambda x: 'Rafał Trzaskowski' if 'Trzaskowski' in str(x)
            else ('Szymon Hołownia' if 'Ho' in str(x) and 'ownia' in str(x)
            else ('Sławomir Mentzen' if 'Mentzen' in str(x) else x))
        )
    df.to_csv(f_pred1, sep=';', index=False, encoding='utf-8-sig')
    print(f"-> Poprawiono kodowanie nazw kolumn w: {f_pred1}")


def generate_feature_importance_round2():
    print("\n" + "=" * 70)
    print("GENEROWANIE WPŁYWU ZMIENNYCH DLA II TURY (OBIEKTYWNY / SZCZEGÓŁOWY)")
    print("Target: II_Tura_Karol_Nawrocki (380 powiatów)")
    print("=" * 70)

    f_pred2 = 'v2_predykcja_prezydent_2025_II_tura_powiaty.csv'
    f_pred1 = 'v2_predykcja_prezydent_2025_powiaty.csv'
    f_pow = 'powiaty_cechy_elekcyjne_1990_2025.csv'

    df_ii = pd.read_csv(f_pred2, sep=';', dtype={'teryt_powiat': str})
    df_i = pd.read_csv(f_pred1, sep=';', dtype={'teryt_powiat': str}, encoding='utf-8-sig')
    df_pow = pd.read_csv(f_pow, sep=';', dtype={'teryt_powiat': str})
    df_pow_25 = df_pow[df_pow['rok_wyborow'] == 2025].copy()

    # 1. Głosy poszczególnych kandydatów z I tury
    cands_all = [
        ('Karol Nawrocki', 'I_tura_Karol_Nawrocki'),
        ('Rafał Trzaskowski', 'I_tura_Rafal_Trzaskowski'),
        ('Sławomir Mentzen', 'I_tura_Slawomir_Mentzen'),
        ('Grzegorz Braun', 'I_tura_Grzegorz_Braun'),
        ('Szymon Hołownia', 'I_tura_Szymon_Holownia'),
        ('Adrian Zandberg', 'I_tura_Adrian_Zandberg'),
        ('Magdalena Biejat', 'I_tura_Magdalena_Biejat'),
        ('Krzysztof Stanowski', 'I_tura_Krzysztof_Stanowski'),
        ('Joanna Senyszyn', 'I_tura_Joanna_Senyszyn'),
        ('Marek Jakubiak', 'I_tura_Marek_Jakubiak'),
        ('Artur Bartoszewicz', 'I_tura_Artur_Bartoszewicz'),
        ('Maciej Maciak', 'I_tura_Maciej_Maciak'),
        ('Marek Woch', 'I_tura_Marek_Woch')
    ]

    feature_dict = {}
    feature_cols = []

    m_i = df_ii.merge(df_i[['teryt_powiat'] + [c[0] for c in cands_all if c[0] in df_i.columns]], on='teryt_powiat', how='left')

    for orig_c, clean_c in cands_all:
        if orig_c in m_i.columns:
            vals = pd.to_numeric(m_i[orig_c], errors='coerce').fillna(0).values
            feature_dict[clean_c] = vals
            feature_cols.append(clean_c)

    # 2. Cechy BDL na poziomie powiatu (tylko bdl_Powiat_, bez cech wyborów nieprezydenckich)
    m_full = m_i.merge(df_pow_25, on='teryt_powiat', how='left')

    for col in df_pow_25.columns:
        if col.startswith('bdl_Powiat_'):
            s = pd.to_numeric(m_full[col], errors='coerce')
            if s.notna().sum() > 50 and s.std() > 0:
                clean_name = col.replace('-', '_').replace(' ', '_')
                feature_dict[clean_name] = s.fillna(s.median()).values
                feature_cols.append(clean_name)

    X = pd.DataFrame(feature_dict)
    y = pd.to_numeric(df_ii['II_Tura_Karol_Nawrocki'], errors='coerce').values

    print(f"Liczba powiatów: {len(X)}")
    print(f"Liczba analizowanych zmiennych: {len(feature_cols)}")

    # Model regresyjny LightGBM z sub-samplingiem cech
    model_ii = lgb.LGBMRegressor(
        n_estimators=180,
        learning_rate=0.03,
        num_leaves=16,
        min_child_samples=6,
        subsample=0.85,
        colsample_bytree=0.75,
        random_state=42,
        verbose=-1
    )
    model_ii.fit(X, y)

    importances = model_ii.feature_importances_
    total_imp = importances.sum()
    pct_imp = (importances / total_imp) * 100.0 if total_imp > 0 else importances

    def classify_feature(col):
        c = col.lower()
        if c.startswith('i_tura'):
            return 'Poparcie z I tury (Głosy kandydatów)'
        elif any(k in c for k in ['bezrobocie', 'dochody', 'wynagrodzenie', 'inwestycje', 'osoby_fizyczne']):
            return 'Ekonomiczne (BDL GUS)'
        elif any(k in c for k in ['urbanizacja', 'wyksztalcenie', 'wiek', 'gestosc', 'przyrost', 'feminizacja', 'gospodarstwa', 'aktywnosc', 'obciazenia']):
            return 'Społeczno-demograficzne (BDL GUS)'
        elif any(k in c for k in ['budownictwo', 'mieszkaniowe', 'saldo_migracji']):
            return 'Cechy rynkowe i mieszkaniowe (BDL GUS)'
        elif c.startswith('bdl_'):
            return 'Strukturalne (BDL GUS)'
        else:
            return 'Inne cechy prezydenckie'

    df_out_ii = pd.DataFrame({
        'Cecha': feature_cols,
        'Waga_Gain': np.round(importances, 2),
        'Udzial_Procentowy': np.round(pct_imp, 4),
        'Kategoria': [classify_feature(c) for c in feature_cols]
    }).sort_values(by='Waga_Gain', ascending=False).reset_index(drop=True)

    # Wyrównanie sumy udziałów dokładnie do 100.0000%
    diff = 100.0 - df_out_ii['Udzial_Procentowy'].sum()
    if abs(diff) > 0:
        df_out_ii.loc[0, 'Udzial_Procentowy'] = np.round(df_out_ii.loc[0, 'Udzial_Procentowy'] + diff, 4)

    out_file_ii = 'v2_wplyw_zmiennych_II_tura.csv'
    df_out_ii.to_csv(out_file_ii, sep=';', index=False, encoding='utf-8-sig')
    print(f"-> Zapisano pełny wpływ zmiennych II tury do: {out_file_ii}")

    print("\nTOP 15 ZMIENNYCH W II TURZE:")
    for idx, row in df_out_ii.head(15).iterrows():
        print(f"  {idx+1:2d}. {row['Cecha']:<48} | Gain: {row['Waga_Gain']:5.1f} | Udział: {row['Udzial_Procentowy']:7.4f}% | {row['Kategoria']}")

    print("\nROZKŁAD WG KATEGORII W II TURZE:")
    cat_summary = df_out_ii.groupby('Kategoria')['Udzial_Procentowy'].sum().sort_values(ascending=False)
    for cat, val in cat_summary.items():
        print(f"  * {cat:<38}: {val:6.2f}%")


def generate_feature_importance_round1():
    print("\n" + "=" * 70)
    print("GENEROWANIE WPŁYWU ZMIENNYCH DLA I TURY (Z KATEGORIAMI I PEŁNĄ PRECYZJĄ)")
    print("=" * 70)

    from v2_model_I_tura import df_train, feature_cols, model_prod

    # Zastosowanie modelu z większą liczbą drzew i colsample_bytree, aby każda cecha otrzymała oszacowanie
    X = df_train[feature_cols]
    y = df_train['delta_y']

    model_exp_i = lgb.LGBMRegressor(
        n_estimators=180,
        learning_rate=0.03,
        max_depth=5,
        num_leaves=16,
        min_child_samples=15,
        subsample=0.85,
        colsample_bytree=0.75,
        reg_alpha=0.5,
        reg_lambda=1.0,
        random_state=42,
        verbose=-1
    )
    model_exp_i.fit(X, y)

    imp_i = model_exp_i.feature_importances_
    tot_i = imp_i.sum()
    pct_i = (imp_i / tot_i) * 100.0 if tot_i > 0 else imp_i

    def classify_feature_i(col):
        c = col.lower()
        if any(c.startswith(k) for k in ['sondaz', 'wiek', 'duza_partia', 'home', 'blok_']):
            return 'Cechy Kandydata i Kampanii'
        elif any(k in c for k in ['bezrobocie', 'dochody', 'wynagrodzenie', 'inwestycje', 'osoby_fizyczne']):
            return 'Ekonomiczne (BDL GUS)'
        elif any(k in c for k in ['urbanizacja', 'wyksztalcenie', 'wiek', 'gestosc', 'przyrost', 'feminizacja', 'gospodarstwa', 'aktywnosc', 'obciazenia']):
            return 'Społeczno-demograficzne (BDL GUS)'
        elif any(k in c for k in ['budownictwo', 'mieszkaniowe', 'saldo_migracji']):
            return 'Cechy rynkowe i mieszkaniowe (BDL GUS)'
        elif c.startswith('bdl_'):
            return 'Strukturalne (BDL GUS)'
        else:
            return 'Inne cechy prezydenckie'

    df_out_i = pd.DataFrame({
        'Cecha': feature_cols,
        'Waga_Gain': np.round(imp_i, 2),
        'Udzial_Procentowy': np.round(pct_i, 4),
        'Kategoria': [classify_feature_i(c) for c in feature_cols]
    }).sort_values(by='Waga_Gain', ascending=False).reset_index(drop=True)

    # Wyrównanie sumy do 100.0000%
    diff_i = 100.0 - df_out_i['Udzial_Procentowy'].sum()
    if abs(diff_i) > 0:
        df_out_i.loc[0, 'Udzial_Procentowy'] = np.round(df_out_i.loc[0, 'Udzial_Procentowy'] + diff_i, 4)

    out_file_i = 'v2_wplyw_zmiennych_I_tura.csv'
    df_out_i.to_csv(out_file_i, sep=';', index=False, encoding='utf-8-sig')
    print(f"-> Zapisano pełny wpływ zmiennych I tury do: {out_file_i}")

    print("\nTOP 15 ZMIENNYCH W I TURZE:")
    for idx, row in df_out_i.head(15).iterrows():
        print(f"  {idx+1:2d}. {row['Cecha']:<48} | Gain: {row['Waga_Gain']:5.1f} | Udział: {row['Udzial_Procentowy']:7.4f}% | {row['Kategoria']}")

    print("\nROZKŁAD WG KATEGORII W I TURZE:")
    cat_summary_i = df_out_i.groupby('Kategoria')['Udzial_Procentowy'].sum().sort_values(ascending=False)
    for cat, val in cat_summary_i.items():
        print(f"  * {cat:<38}: {val:6.2f}%")


if __name__ == '__main__':
    fix_pred_i_columns()
    generate_feature_importance_round2()
