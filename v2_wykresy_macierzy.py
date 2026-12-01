import os
import shutil
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Calibri', 'Segoe UI']
plt.rcParams['axes.unicode_minus'] = False

ARTIFACT_DIR = r"C:\Users\admin\.gemini\antigravity\brain\462c1671-963a-488d-83c1-05ac6ae56135"


def generate_plot_round1():
    csv_file = 'v2_korelacja_I_tura.csv'
    png_file = 'v2_korelacja_I_tura.png'

    if not os.path.exists(csv_file):
        print(f"Brak pliku {csv_file}")
        return

    df_corr = pd.read_csv(csv_file, sep=';', index_col=0)

    plt.figure(figsize=(12, 10), dpi=300)
    cmap = sns.diverging_palette(240, 10, as_cmap=True)

    sns.heatmap(
        df_corr,
        cmap=cmap,
        vmin=-1.0,
        vmax=1.0,
        center=0.0,
        square=True,
        linewidths=0.8,
        linecolor='#ffffff',
        annot=True,
        fmt='.2f',
        annot_kws={'size': 9.5, 'weight': 'bold'},
        cbar_kws={'shrink': 0.8, 'label': 'Współczynnik korelacji Pearsona (r)'}
    )

    plt.title("MACIERZ KORELACJI CECH BDL GUS – I TURA WYBORÓW PREZYDENCKICH 2025",
              fontsize=13, weight='bold', pad=15)
    plt.xticks(rotation=40, ha='right', fontsize=9.5, weight='bold')
    plt.yticks(rotation=0, fontsize=9.5, weight='bold')
    plt.tight_layout()

    if os.path.exists(png_file):
        try:
            os.remove(png_file)
        except Exception:
            pass
    plt.savefig(png_file, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"-> Zapisano wykres I tury do: {png_file}")

    if os.path.exists(ARTIFACT_DIR):
        shutil.copy2(png_file, os.path.join(ARTIFACT_DIR, png_file))
        print(f"-> Skopiowano {png_file} do artefaktów.")


def generate_plot_round2():
    csv_file = 'v2_korelacja_II_tura.csv'
    png_file = 'v2_korelacja_II_tura.png'

    if not os.path.exists(csv_file):
        print(f"Brak pliku {csv_file}")
        return

    df_corr = pd.read_csv(csv_file, sep=';', index_col=0)

    friendly_labels = {
        'Glosy_Mentzen': 'Głosy: Mentzen (%)',
        'Glosy_Braun': 'Głosy: Braun (%)',
        'Glosy_Centrum_Lewica': 'Głosy: Centrum i Lewica (%)',
        'Glosy_Prawica_Mniejsi': 'Głosy: Prawica mniejsi (%)',
        'Glosy_Stanowski': 'Głosy: Stanowski (%)',
        'Glosy_Antysystem_Inni': 'Głosy: Antysystem inni (%)',
        'BDL_Bezrobocie': 'BDL: Stopa bezrobocia (%)',
        'BDL_Urbanizacja': 'BDL: Urbanizacja (%)',
        'BDL_Wyksztalcenie': 'BDL: Wykształcenie wyższe (%)',
        'BDL_Wynagrodzenie': 'BDL: Wynagrodzenie (zł)',
        'BDL_Przedsiebiorczosc': 'BDL: Przedsiębiorczość (firmy)',
        'BDL_Dochody_JST': 'BDL: Dochody JST per capita',
        'BDL_Wiek_65plus': 'BDL: Osoby w wieku 65+ (%)',
        'BDL_Saldo_migracji': 'BDL: Saldo migracji (na 1000)'
    }

    df_corr = df_corr.rename(index=friendly_labels, columns=friendly_labels)

    plt.figure(figsize=(14, 11), dpi=300)
    cmap = sns.diverging_palette(240, 10, as_cmap=True)

    sns.heatmap(
        df_corr,
        cmap=cmap,
        vmin=-1.0,
        vmax=1.0,
        center=0.0,
        square=True,
        linewidths=0.8,
        linecolor='#ffffff',
        annot=True,
        fmt='.2f',
        annot_kws={'size': 8.5, 'weight': 'bold'},
        cbar_kws={'shrink': 0.8, 'label': 'Współczynnik korelacji Pearsona (r)'}
    )

    plt.title("MACIERZ KORELACJI CECH MODELU PRZESTRZENNEGO – II TURA WYBORÓW PREZYDENCKICH 2025",
              fontsize=13, weight='bold', pad=15)
    plt.xticks(rotation=40, ha='right', fontsize=9, weight='bold')
    plt.yticks(rotation=0, fontsize=9, weight='bold')
    plt.tight_layout()

    if os.path.exists(png_file):
        try:
            os.remove(png_file)
        except Exception:
            pass
    plt.savefig(png_file, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"-> Zapisano wykres II tury do: {png_file}")

    if os.path.exists(ARTIFACT_DIR):
        shutil.copy2(png_file, os.path.join(ARTIFACT_DIR, png_file))
        print(f"-> Skopiowano {png_file} do artefaktów.")


def generate_plot_unified():
    csv_file = 'v2_korelacja_ogolna.csv'
    png_file = 'v2_korelacja_ogolna.png'

    if not os.path.exists(csv_file):
        print(f"Brak pliku {csv_file}")
        return

    df_corr = pd.read_csv(csv_file, sep=';', index_col=0)

    plt.figure(figsize=(16, 13), dpi=300)
    cmap = sns.diverging_palette(240, 10, as_cmap=True)

    sns.heatmap(
        df_corr,
        cmap=cmap,
        vmin=-1.0,
        vmax=1.0,
        center=0.0,
        square=True,
        linewidths=0.6,
        linecolor='#ffffff',
        annot=True,
        fmt='.2f',
        annot_kws={'size': 8.0, 'weight': 'bold'},
        cbar_kws={'shrink': 0.8, 'label': 'Współczynnik korelacji Pearsona (r)'}
    )

    plt.title("ZBIORCZA MACIERZ KORELACJI ZMIENNYCH – WYBORY PREZYDENCKIE 2025 (I I II TURA)",
              fontsize=14, weight='bold', pad=15)
    plt.xticks(rotation=42, ha='right', fontsize=8.5, weight='bold')
    plt.yticks(rotation=0, fontsize=8.5, weight='bold')
    plt.tight_layout()

    if os.path.exists(png_file):
        try:
            os.remove(png_file)
        except Exception:
            pass
    plt.savefig(png_file, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"-> Zapisano zbiorczy wykres do: {png_file}")

    if os.path.exists(ARTIFACT_DIR):
        shutil.copy2(png_file, os.path.join(ARTIFACT_DIR, png_file))
        print(f"-> Skopiowano {png_file} do artefaktów.")



def generate_plot_round1_full27():
    csv_file = 'v2_korelacja_I_tura_27_cech.csv'
    png_file = 'v2_korelacja_I_tura_27_cech.png'

    if not os.path.exists(csv_file):
        print(f"Brak pliku {csv_file}")
        return

    df_corr = pd.read_csv(csv_file, sep=';', index_col=0)

    plt.figure(figsize=(18, 16), dpi=300)
    cmap = sns.diverging_palette(240, 10, as_cmap=True)

    sns.heatmap(
        df_corr,
        cmap=cmap,
        vmin=-1.0,
        vmax=1.0,
        center=0.0,
        square=True,
        linewidths=0.5,
        linecolor='#ffffff',
        annot=True,
        fmt='.2f',
        annot_kws={'size': 7.5, 'weight': 'bold'},
        cbar_kws={'shrink': 0.75, 'label': 'Współczynnik korelacji Pearsona (r)'}
    )

    plt.title("MACIERZ KORELACJI WSZYSTKICH 27 CECH WEJŚCIOWYCH – I TURA WYBORÓW PREZYDENCKICH 2025",
              fontsize=14, weight='bold', pad=18)
    plt.xticks(rotation=45, ha='right', fontsize=8.5, weight='bold')
    plt.yticks(rotation=0, fontsize=8.5, weight='bold')
    plt.tight_layout()

    if os.path.exists(png_file):
        try:
            os.remove(png_file)
        except Exception:
            pass
    plt.savefig(png_file, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"-> Zapisano pełny wykres I tury (27 cech) do: {png_file}")

    if os.path.exists(ARTIFACT_DIR):
        shutil.copy2(png_file, os.path.join(ARTIFACT_DIR, png_file))
        print(f"-> Skopiowano {png_file} do artefaktów.")


def generate_plot_round2_full33():
    csv_file = 'v2_korelacja_II_tura_33_cechy.csv'
    png_file = 'v2_korelacja_II_tura_33_cechy.png'

    if not os.path.exists(csv_file):
        print(f"Brak pliku {csv_file}")
        return

    df_corr = pd.read_csv(csv_file, sep=';', index_col=0)

    plt.figure(figsize=(20, 18), dpi=300)
    cmap = sns.diverging_palette(240, 10, as_cmap=True)

    sns.heatmap(
        df_corr,
        cmap=cmap,
        vmin=-1.0,
        vmax=1.0,
        center=0.0,
        square=True,
        linewidths=0.4,
        linecolor='#ffffff',
        annot=True,
        fmt='.2f',
        annot_kws={'size': 6.5, 'weight': 'bold'},
        cbar_kws={'shrink': 0.75, 'label': 'Współczynnik korelacji Pearsona (r)'}
    )

    plt.title("PEŁNA MACIERZ KORELACJI 33 CECH (KANDYDACI I TURA + BDL GUS) – II TURA WYBORÓW PREZYDENCKICH 2025",
              fontsize=14, weight='bold', pad=18)
    plt.xticks(rotation=45, ha='right', fontsize=8.0, weight='bold')
    plt.yticks(rotation=0, fontsize=8.0, weight='bold')
    plt.tight_layout()

    if os.path.exists(png_file):
        try:
            os.remove(png_file)
        except Exception:
            pass
    plt.savefig(png_file, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"-> Zapisano pełny wykres II tury (33 cechy) do: {png_file}")

    if os.path.exists(ARTIFACT_DIR):
        shutil.copy2(png_file, os.path.join(ARTIFACT_DIR, png_file))
        print(f"-> Skopiowano {png_file} do artefaktów.")


if __name__ == '__main__':
    generate_plot_round1()
    generate_plot_round1_full27()
    generate_plot_round2()
    generate_plot_round2_full33()
    generate_plot_unified()
