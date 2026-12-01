import os
import shutil
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Calibri', 'Segoe UI']
plt.rcParams['axes.unicode_minus'] = False

ARTIFACT_DIR = r"C:\Users\admin\.gemini\antigravity\brain\a42cd43f-3c67-45a1-a52d-5f62c8c69ab5"

# Czytelne nazwy zmiennych po polsku
PRETTY_NAMES = {
    'sondaz': 'Sondaż (poparcie przedwyborcze)',
    'wiek': 'Wiek kandydata',
    'home': 'Efekt własnego regionu (home)',
    'duza_partia': 'Poparcie dużej partii',
    'blok_Centrum_liberalne': 'Blok: Centrum liberalne',
    'blok_Prawica_konserwatywna': 'Blok: Prawica konserwatywna',
    'blok_Antysystem_protest': 'Blok: Antysystem / protest',
    'blok_Lewica': 'Blok: Lewica',
    'blok_Nurt_ludowy': 'Blok: Nurt ludowy',
    'blok_Inne_niezalezny': 'Blok: Inne / niezależny',
    'bdl_Powiat_spol-demog_Struktura_wieku_65plus_pct': 'Ludność w wieku 65+ (%)',
    'bdl_Powiat_spol_demog_Struktura_wieku_65plus_pct': 'Ludność w wieku 65+ (%)',
    'bdl_Powiat_spol-demog_Gospodarstwa_domowe_srednia_wielkosc': 'Średnia wielkość gosp. domowego',
    'bdl_Powiat_spol_demog_Gospodarstwa_domowe_srednia_wielkosc': 'Średnia wielkość gosp. domowego',
    'bdl_Powiat_Osoby_fizyczne_na_100_produkcyjny': 'Przedsiębiorczość (os. fiz. / 100 prod.)',
    'bdl_Powiat_spol-demog_Urbanizacja_pct': 'Urbanizacja (%)',
    'bdl_Powiat_spol_demog_Urbanizacja_pct': 'Urbanizacja (%)',
    'bdl_Powiat_Bezrobocie_struktura': 'Struktura bezrobocia',
    'bdl_Powiat_spol-demog_Gestosc_zaludnienia': 'Gęstość zaludnienia',
    'bdl_Powiat_spol_demog_Gestosc_zaludnienia': 'Gęstość zaludnienia',
    'bdl_Powiat_Wynagrodzenie': 'Średnie wynagrodzenie',
    'bdl_Powiat_spol-demog_Wyksztalcenie_wyzsze_pct': 'Wykształcenie wyższe (%)',
    'bdl_Powiat_spol_demog_Wyksztalcenie_wyzsze_pct': 'Wykształcenie wyższe (%)',
    'bdl_Powiat_Budownictwo_mieszkaniowe_per_1000': 'Budownictwo mieszkaniowe (/1000)',
    'bdl_Powiat_Bezrobocie_stopa': 'Stopa bezrobocia (%)',
    'bdl_Powiat_spol-demog_Feminizacja_wspolczynnik': 'Współczynnik feminizacji',
    'bdl_Powiat_spol_demog_Feminizacja_wspolczynnik': 'Współczynnik feminizacji',
    'bdl_Powiat_spol-demog_Przyrost_naturalny_per_1000': 'Przyrost naturalny (/1000)',
    'bdl_Powiat_spol_demog_Przyrost_naturalny_per_1000': 'Przyrost naturalny (/1000)',
    'bdl_Powiat_Saldo_migracji_per_1000': 'Saldo migracji (/1000)',
    'bdl_Powiat_Dochody_wlasne_JST_per_capita': 'Dochody własne JST per capita',
    'bdl_Powiat_Wynagrodzenie_zmiana_pct': 'Dynamika wynagrodzeń (%)',
    'bdl_Powiat_Inwestycje_przedsiebiorstw_per_capita': 'Inwestycje przedsiębiorstw per capita',
    'bdl_Powiat_spol-demog_Struktura_wieku_produkcyjny_pct': 'Ludność w wieku produkcyjnym (%)',
    'bdl_Powiat_spol_demog_Struktura_wieku_produkcyjny_pct': 'Ludność w wieku produkcyjnym (%)',
    'bdl_Powiat_Bezrobocie_wzgledem_kraju': 'Bezrobocie względem kraju',
    'bdl_Powiat_spol_demog_Aktywnosc_zawodowa_pct': 'Aktywność zawodowa (%)',
    'bdl_Powiat_spol_demog_Wskaznik_obciazenia_demograficznego': 'Obciążenie demograficzne',
    'I_tura_Karol_Nawrocki': 'I tura: Karol Nawrocki',
    'I_tura_Rafal_Trzaskowski': 'I tura: Rafał Trzaskowski',
    'I_tura_Maciej_Maciak': 'I tura: Maciej Maciak',
    'I_tura_Joanna_Senyszyn': 'I tura: Joanna Senyszyn',
    'I_tura_Slawomir_Mentzen': 'I tura: Sławomir Mentzen',
    'I_tura_Krzysztof_Stanowski': 'I tura: Krzysztof Stanowski',
    'I_tura_Szymon_Holownia': 'I tura: Szymon Hołownia',
    'I_tura_Marek_Woch': 'I tura: Marek Woch',
    'I_tura_Grzegorz_Braun': 'I tura: Grzegorz Braun',
    'I_tura_Marek_Jakubiak': 'I tura: Marek Jakubiak',
    'I_tura_Artur_Bartoszewicz': 'I tura: Artur Bartoszewicz',
    'I_tura_Magdalena_Biejat': 'I tura: Magdalena Biejat',
    'I_tura_Adrian_Zandberg': 'I tura: Adrian Zandberg',
}

# Kolory bazowe dla kategorii
CATEGORY_COLORS = {
    'Cechy Kandydata i Kampanii': '#D95F02',
    'Poparcie z I tury (Głosy kandydatów)': '#D95F02',
    'Społeczno-demograficzne (BDL GUS)': '#1F77B4',
    'Ekonomiczne (BDL GUS)': '#2CA02C',
    'Cechy rynkowe i mieszkaniowe (BDL GUS)': '#9467BD',
    'Pozostałe': '#7F7F7F',
}

# Paleta wyraźnych, harmonijnych kolorów dla wycinków (Top N + Pozostałe)
SLICE_PALETTE = [
    '#1f4e78',  # głęboki granat
    '#d95f02',  # pomarańczowy
    '#2ca02c',  # zielony
    '#3b82f6',  # niebieski
    '#e67e22',  # bursztynowy
    '#16a085',  # morski
    '#8e44ad',  # fioletowy
    '#c0392b',  # czerwony
    '#2980b9',  # błękitny
    '#27ae60',  # szmaragdowy
    '#f39c12',  # złoty
    '#7f8c8d',  # szary (Pozostałe)
]


def load_and_prepare(csv_path, top_n=10):
    df = pd.read_csv(csv_path, sep=';', encoding='utf-8')
    df['Waga_Gain'] = pd.to_numeric(df['Waga_Gain'], errors='coerce').fillna(0.0)
    total_gain = df['Waga_Gain'].sum()
    df['Pct'] = (df['Waga_Gain'] / total_gain) * 100.0 if total_gain > 0 else 0.0
    df = df.sort_values(by='Pct', ascending=False).reset_index(drop=True)
    df['Nazwa'] = df['Cecha'].map(lambda c: PRETTY_NAMES.get(c, c))

    # Podsumowanie wg kategorii (z pełnego zbioru zmiennych)
    cat_summary = (
        df.groupby('Kategoria', as_index=False)['Pct']
        .sum()
        .sort_values(by='Pct', ascending=False)
    )

    # Top N + Pozostałe
    if len(df) > top_n:
        top_df = df.iloc[:top_n].copy()
        rest_df = df.iloc[top_n:]
        rest_pct = rest_df['Pct'].sum()
        rest_count = len(rest_df)
        rest_row = pd.DataFrame([{
            'Cecha': 'Pozostałe',
            'Nazwa': f'Pozostałe zmienne ({rest_count} cech)',
            'Waga_Gain': rest_df['Waga_Gain'].sum(),
            'Pct': rest_pct,
            'Kategoria': 'Pozostałe',
        }])
        plot_df = pd.concat([top_df, rest_row], ignore_index=True)
    else:
        plot_df = df.copy()

    return df, plot_df, cat_summary


def draw_pie_chart(csv_path, out_png, title, subtitle, top_n=10):
    full_df, plot_df, cat_summary = load_and_prepare(csv_path, top_n=top_n)

    fig = plt.figure(figsize=(15.5, 8.8), dpi=300, facecolor='white')
    # Lewa strona: wykres kołowy; Prawa strona: legenda + podsumowanie kategorii
    ax = fig.add_axes([0.03, 0.06, 0.54, 0.80])

    sizes = plot_df['Pct'].values
    labels = plot_df['Nazwa'].values
    colors = SLICE_PALETTE[:len(plot_df) - 1] + ['#95a5a6'] if len(plot_df) > top_n else SLICE_PALETTE[:len(plot_df)]

    explode = [0.035 if i == 0 else 0.01 for i in range(len(plot_df))]

    def autopct_fmt(pct):
        return f'{pct:.1f}%' if pct >= 2.7 else ''

    wedges, texts, autotexts = ax.pie(
        sizes,
        explode=explode,
        labels=None,
        autopct=autopct_fmt,
        pctdistance=0.76,
        startangle=90,
        counterclock=False,
        colors=colors,
        wedgeprops=dict(width=0.58, edgecolor='white', linewidth=2.2),
        textprops=dict(color='white', fontsize=9.8, fontweight='bold'),
    )

    # Tekst w środku pierścienia
    ax.text(
        0, 0.06, f'{len(full_df)}',
        ha='center', va='center', fontsize=26, fontweight='bold', color='#1f2937'
    )
    ax.text(
        0, -0.11, 'zmiennych\nw modelu',
        ha='center', va='center', fontsize=10.5, color='#4b5563', linespacing=1.25
    )
    ax.axis('equal')

    # Tytuł i podtytuł na górze figury
    fig.text(
        0.50, 0.945, title,
        ha='center', va='center', fontsize=16, fontweight='bold', color='#111827'
    )
    fig.text(
        0.50, 0.905, subtitle,
        ha='center', va='center', fontsize=11, color='#4b5563'
    )

    # Prawa strona: czytelna legenda z udziałem procentowym
    ax_leg = fig.add_axes([0.58, 0.06, 0.40, 0.80])
    ax_leg.set_xlim(0, 1)
    ax_leg.set_ylim(0, 1)
    ax_leg.axis('off')

    ax_leg.text(
        0.0, 0.96, f'Top {top_n} zmiennych i grupa pozostałych',
        fontsize=12, fontweight='bold', color='#111827', va='top',
        transform=ax_leg.transAxes
    )

    y_pos = 0.90
    step = 0.056
    for i, row in plot_df.iterrows():
        color = colors[i]
        rect = mpatches.FancyBboxPatch(
            (0.0, y_pos - 0.015), 0.038, 0.030,
            boxstyle='round,pad=0.004', facecolor=color, edgecolor='none',
            transform=ax_leg.transAxes
        )
        ax_leg.add_patch(rect)

        name_txt = row['Nazwa']
        pct_txt = f"{row['Pct']:.2f}%"
        fontweight = 'bold' if i < 3 or i == len(plot_df) - 1 else 'normal'

        ax_leg.text(
            0.055, y_pos, name_txt,
            fontsize=10.2, fontweight=fontweight, color='#1f2937',
            va='center', ha='left', transform=ax_leg.transAxes
        )
        ax_leg.text(
            0.98, y_pos, pct_txt,
            fontsize=10.2, fontweight='bold', color='#111827',
            va='center', ha='right', transform=ax_leg.transAxes
        )
        y_pos -= step

    # Ramka podsumowania kategorii na dole po prawej
    box_top = y_pos - 0.03
    ax_leg.plot([0.0, 0.98], [box_top + 0.015, box_top + 0.015], color='#d1d5db', lw=1.0, transform=ax_leg.transAxes)
    ax_leg.text(
        0.0, box_top - 0.015, 'Udział łączny wg kategorii (wszystkie zmienne):',
        fontsize=10.5, fontweight='bold', color='#111827', va='top', transform=ax_leg.transAxes
    )

    cy = box_top - 0.065
    for _, crow in cat_summary.iterrows():
        cat_name = crow['Kategoria']
        cat_pct = crow['Pct']
        cat_col = CATEGORY_COLORS.get(cat_name, '#6b7280')
        dot = mpatches.Circle((0.015, cy), 0.010, facecolor=cat_col, transform=ax_leg.transAxes)
        ax_leg.add_patch(dot)
        ax_leg.text(
            0.04, cy, cat_name,
            fontsize=9.5, color='#374151', va='center', ha='left', transform=ax_leg.transAxes
        )
        ax_leg.text(
            0.98, cy, f'{cat_pct:.1f}%',
            fontsize=9.5, fontweight='bold', color='#111827', va='center', ha='right', transform=ax_leg.transAxes
        )
        cy -= 0.045

    # Stopka
    fig.text(
        0.03, 0.018,
        'Źródło: obliczenia własne na podstawie wag Gain modelu LightGBM (v2_wplyw_zmiennych). Suma udziałów = 100%.',
        fontsize=8.5, color='#6b7280'
    )

    plt.savefig(out_png, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print(f'-> Zapisano: {out_png}')

    if os.path.exists(ARTIFACT_DIR):
        shutil.copy2(out_png, os.path.join(ARTIFACT_DIR, out_png))
        print(f'-> Skopiowano do artefaktów: {os.path.join(ARTIFACT_DIR, out_png)}')


def main():
    draw_pie_chart(
        csv_path='v2_wplyw_zmiennych_I_tura.csv',
        out_png='v2_wykres_kolowy_I_tura.png',
        title='WPŁYW ZMIENNYCH NA WYNIK – I TURA WYBORÓW PREZYDENCKICH 2025',
        subtitle='Udział procentowy ważności cech (Gain) w modelu LightGBM — Top 10 zmiennych oraz kategoria pozostałych',
        top_n=10,
    )
    draw_pie_chart(
        csv_path='v2_wplyw_zmiennych_II_tura.csv',
        out_png='v2_wykres_kolowy_II_tura.png',
        title='WPŁYW ZMIENNYCH NA WYNIK – II TURA WYBORÓW PREZYDENCKICH 2025',
        subtitle='Udział procentowy ważności cech (Gain) w modelu LightGBM — Top 10 zmiennych oraz kategoria pozostałych',
        top_n=10,
    )


if __name__ == '__main__':
    main()
