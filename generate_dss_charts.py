# -*- coding: utf-8 -*-
"""
generate_dss_charts.py
Generates clean, high-DPI English charts for the Data Science Summit presentation:
1. en_pie_round1.png - Feature importance pie/donut chart (Round 1)
2. en_pie_round2.png - Feature importance pie/donut chart (Round 2)
3. en_vote_transfer_round2.png - Round 1 -> Round 2 vote transfer stacked bar chart
4. en_round1_results.png - Round 1 2025: Model vs Actual results
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Calibri', 'Segoe UI']
plt.rcParams['axes.unicode_minus'] = False

os.makedirs('_dss_charts', exist_ok=True)

PRETTY_NAMES_EN = {
    'sondaz': 'National Poll (pre-election anchor)',
    'wiek': 'Candidate Age',
    'home': 'Home Region Effect',
    'duza_partia': 'Major Party Backing',
    'blok_Centrum_liberalne': 'Bloc: Liberal Center',
    'blok_Prawica_konserwatywna': 'Bloc: Conservative Right',
    'blok_Antysystem_protest': 'Bloc: Anti-system / Protest',
    'blok_Lewica': 'Bloc: Left',
    'blok_Nurt_ludowy': 'Bloc: Agrarian / People’s',
    'blok_Inne_niezalezny': 'Bloc: Other / Independent',
    'bdl_Powiat_spol-demog_Struktura_wieku_65plus_pct': 'Population Aged 65+ (%)',
    'bdl_Powiat_spol_demog_Struktura_wieku_65plus_pct': 'Population Aged 65+ (%)',
    'bdl_Powiat_spol-demog_Gospodarstwa_domowe_srednia_wielkosc': 'Avg. Household Size',
    'bdl_Powiat_spol_demog_Gospodarstwa_domowe_srednia_wielkosc': 'Avg. Household Size',
    'bdl_Powiat_Osoby_fizyczne_na_100_produkcyjny': 'Entrepreneurship (sole prop. / 100)',
    'bdl_Powiat_spol-demog_Urbanizacja_pct': 'Urbanization Rate (%)',
    'bdl_Powiat_spol_demog_Urbanizacja_pct': 'Urbanization Rate (%)',
    'bdl_Powiat_Bezrobocie_struktura': 'Long-Term Unemployment Structure',
    'bdl_Powiat_spol-demog_Gestosc_zaludnienia': 'Population Density',
    'bdl_Powiat_spol_demog_Gestosc_zaludnienia': 'Population Density',
    'bdl_Powiat_Wynagrodzenie': 'Average Gross Wage',
    'bdl_Powiat_spol-demog_Wyksztalcenie_wyzsze_pct': 'Higher Education Share (%)',
    'bdl_Powiat_spol_demog_Wyksztalcenie_wyzsze_pct': 'Higher Education Share (%)',
    'bdl_Powiat_Budownictwo_mieszkaniowe_per_1000': 'Housing Construction (/1,000)',
    'bdl_Powiat_Bezrobocie_stopa': 'Unemployment Rate (%)',
    'bdl_Powiat_spol-demog_Feminizacja_wspolczynnik': 'Feminization Ratio',
    'bdl_Powiat_spol_demog_Feminizacja_wspolczynnik': 'Feminization Ratio',
    'bdl_Powiat_spol-demog_Przyrost_naturalny_per_1000': 'Natural Population Growth (/1,000)',
    'bdl_Powiat_spol_demog_Przyrost_naturalny_per_1000': 'Natural Population Growth (/1,000)',
    'bdl_Powiat_Saldo_migracji_per_1000': 'Net Migration Rate (/1,000)',
    'bdl_Powiat_Dochody_wlasne_JST_per_capita': 'Local Gov. Own Revenue per Capita',
    'bdl_Powiat_Wynagrodzenie_zmiana_pct': 'Wage Growth YoY (%)',
    'bdl_Powiat_Inwestycje_przedsiebiorstw_per_capita': 'Corporate Investment per Capita',
    'bdl_Powiat_spol-demog_Struktura_wieku_produkcyjny_pct': 'Working-Age Population (%)',
    'bdl_Powiat_spol_demog_Struktura_wieku_produkcyjny_pct': 'Working-Age Population (%)',
    'bdl_Powiat_Bezrobocie_wzgledem_kraju': 'Unemployment vs. National Avg.',
    'bdl_Powiat_spol-demog_Aktywnosc_zawodowa_pct': 'Labor Force Participation (%)',
    'bdl_Powiat_spol-demog_Wskaznik_obciazenia_demograficznego': 'Demographic Dependency Ratio',
    'I_tura_Karol_Nawrocki': 'Round 1: Karol Nawrocki',
    'I_tura_Rafal_Trzaskowski': 'Round 1: Rafał Trzaskowski',
    'I_tura_Maciej_Maciak': 'Round 1: Maciej Maciak',
    'I_tura_Joanna_Senyszyn': 'Round 1: Joanna Senyszyn',
    'I_tura_Slawomir_Mentzen': 'Round 1: Sławomir Mentzen',
    'I_tura_Krzysztof_Stanowski': 'Round 1: Krzysztof Stanowski',
    'I_tura_Szymon_Holownia': 'Round 1: Szymon Hołownia',
    'I_tura_Marek_Woch': 'Round 1: Marek Woch',
    'I_tura_Grzegorz_Braun': 'Round 1: Grzegorz Braun',
    'I_tura_Marek_Jakubiak': 'Round 1: Marek Jakubiak',
    'I_tura_Artur_Bartoszewicz': 'Round 1: Artur Bartoszewicz',
    'I_tura_Magdalena_Biejat': 'Round 1: Magdalena Biejat',
    'I_tura_Adrian_Zandberg': 'Round 1: Adrian Zandberg',
}

CAT_EN = {
    'Cechy Kandydata i Kampanii': 'Candidate & Campaign Features',
    'Poparcie z I tury (Głosy kandydatów)': 'Round 1 Candidate Support',
    'Społeczno-demograficzne (BDL GUS)': 'Socio-Demographic (Statistics Poland)',
    'Ekonomiczne (BDL GUS)': 'Economic Indicators (Statistics Poland)',
    'Cechy rynkowe i mieszkaniowe (BDL GUS)': 'Housing & Migration (Statistics Poland)',
}

CATEGORY_COLORS = {
    'Candidate & Campaign Features': '#D95F02',
    'Round 1 Candidate Support': '#D95F02',
    'Socio-Demographic (Statistics Poland)': '#1F77B4',
    'Economic Indicators (Statistics Poland)': '#2CA02C',
    'Housing & Migration (Statistics Poland)': '#9467BD',
}

SLICE_PALETTE = [
    '#1f4e78', '#d95f02', '#2ca02c', '#3b82f6', '#e67e22',
    '#16a085', '#8e44ad', '#c0392b', '#2980b9', '#27ae60',
]


def draw_en_pie(csv_path, out_png, top_n=10):
    df = pd.read_csv(csv_path, sep=';', encoding='utf-8')
    df['Waga_Gain'] = pd.to_numeric(df['Waga_Gain'], errors='coerce').fillna(0.0)
    total = df['Waga_Gain'].sum()
    df['Pct'] = (df['Waga_Gain'] / total) * 100.0 if total > 0 else 0.0
    df = df.sort_values(by='Pct', ascending=False).reset_index(drop=True)
    df['Name'] = df['Cecha'].map(lambda c: PRETTY_NAMES_EN.get(c, c))
    df['Cat_EN'] = df['Kategoria'].map(lambda k: CAT_EN.get(k, k))

    cat_summary = df.groupby('Cat_EN', as_index=False)['Pct'].sum().sort_values(by='Pct', ascending=False)

    top_df = df.iloc[:top_n].copy()
    rest_df = df.iloc[top_n:]
    rest_row = pd.DataFrame([{
        'Name': f'Other Features ({len(rest_df)} variables)',
        'Pct': rest_df['Pct'].sum(),
    }])
    plot_df = pd.concat([top_df[['Name', 'Pct']], rest_row], ignore_index=True)

    fig = plt.figure(figsize=(14.5, 7.6), dpi=300, facecolor='white')
    ax = fig.add_axes([0.02, 0.05, 0.52, 0.88])

    sizes = plot_df['Pct'].values
    colors = SLICE_PALETTE[:top_n] + ['#95a5a6']
    explode = [0.035 if i == 0 else 0.01 for i in range(len(plot_df))]

    ax.pie(
        sizes,
        explode=explode,
        labels=None,
        autopct=lambda p: f'{p:.1f}%' if p >= 2.7 else '',
        pctdistance=0.76,
        startangle=90,
        counterclock=False,
        colors=colors,
        wedgeprops=dict(width=0.58, edgecolor='white', linewidth=2.2),
        textprops=dict(color='white', fontsize=10, fontweight='bold'),
    )
    ax.text(0, 0.06, f'{len(df)}', ha='center', va='center', fontsize=28, fontweight='bold', color='#1f2937')
    ax.text(0, -0.11, 'model\nfeatures', ha='center', va='center', fontsize=11, color='#4b5563', linespacing=1.2)
    ax.axis('equal')

    ax_leg = fig.add_axes([0.56, 0.05, 0.42, 0.88])
    ax_leg.set_xlim(0, 1)
    ax_leg.set_ylim(0, 1)
    ax_leg.axis('off')

    ax_leg.text(0.0, 0.96, f'Top {top_n} Features & Remaining Group', fontsize=12.5, fontweight='bold', color='#111827', va='top', transform=ax_leg.transAxes)

    y_pos = 0.89
    step = 0.056
    for i, row in plot_df.iterrows():
        rect = mpatches.FancyBboxPatch(
            (0.0, y_pos - 0.015), 0.038, 0.030,
            boxstyle='round,pad=0.004', facecolor=colors[i], edgecolor='none',
            transform=ax_leg.transAxes
        )
        ax_leg.add_patch(rect)
        fw = 'bold' if i < 3 or i == len(plot_df) - 1 else 'normal'
        ax_leg.text(0.055, y_pos, row['Name'], fontsize=10.5, fontweight=fw, color='#1f2937', va='center', ha='left', transform=ax_leg.transAxes)
        ax_leg.text(0.98, y_pos, f"{row['Pct']:.2f}%", fontsize=10.5, fontweight='bold', color='#111827', va='center', ha='right', transform=ax_leg.transAxes)
        y_pos -= step

    box_top = y_pos - 0.03
    ax_leg.plot([0.0, 0.98], [box_top + 0.015, box_top + 0.015], color='#d1d5db', lw=1.0, transform=ax_leg.transAxes)
    ax_leg.text(0.0, box_top - 0.015, 'Total Share by Feature Category (All Variables):', fontsize=10.5, fontweight='bold', color='#111827', va='top', transform=ax_leg.transAxes)

    cy = box_top - 0.068
    for _, crow in cat_summary.iterrows():
        dot = mpatches.Circle((0.015, cy), 0.010, facecolor=CATEGORY_COLORS.get(crow['Cat_EN'], '#6b7280'), transform=ax_leg.transAxes)
        ax_leg.add_patch(dot)
        ax_leg.text(0.04, cy, crow['Cat_EN'], fontsize=9.8, color='#374151', va='center', ha='left', transform=ax_leg.transAxes)
        ax_leg.text(0.98, cy, f"{crow['Pct']:.1f}%", fontsize=9.8, fontweight='bold', color='#111827', va='center', ha='right', transform=ax_leg.transAxes)
        cy -= 0.046

    plt.savefig(out_png, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)


def draw_vote_transfer():
    df = pd.read_csv('v2_macierz_przeplywow_II_tura.csv', sep=';', encoding='utf-8')
    df = df.sort_values(by='Poparcie_I_Tura_pct', ascending=True).reset_index(drop=True)

    fig, ax = plt.subplots(figsize=(12.5, 6.4), dpi=300, facecolor='white')
    y = np.arange(len(df))
    labels = [f"{r['Kandydat_I_Tura']} ({r['Poparcie_I_Tura_pct']:.2f}%)" for _, r in df.iterrows()]

    t_naw = df['Transfer_Nawrocki_pct'].values
    t_trz = df['Transfer_Trzaskowski_pct'].values
    t_abs = df['Absencja_pct'].values

    ax.barh(y, t_naw, color='#1f4e78', height=0.68, label='To Karol Nawrocki (%)')
    ax.barh(y, t_trz, left=t_naw, color='#d95f02', height=0.68, label='To Rafał Trzaskowski (%)')
    ax.barh(y, t_abs, left=t_naw + t_trz, color='#9ca3af', height=0.68, label='Abstention / Stayed Home (%)')

    for i in range(len(df)):
        if t_naw[i] >= 8:
            ax.text(t_naw[i] / 2, y[i], f'{t_naw[i]:.1f}%', va='center', ha='center', color='white', fontsize=8.8, fontweight='bold')
        if t_trz[i] >= 8:
            ax.text(t_naw[i] + t_trz[i] / 2, y[i], f'{t_trz[i]:.1f}%', va='center', ha='center', color='white', fontsize=8.8, fontweight='bold')
        if t_abs[i] >= 8:
            ax.text(t_naw[i] + t_trz[i] + t_abs[i] / 2, y[i], f'{t_abs[i]:.1f}%', va='center', ha='center', color='#111827', fontsize=8.5, fontweight='bold')

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=10, fontweight='bold', color='#1f2937')
    ax.set_xlim(0, 100)
    ax.set_xlabel('Share of Round 1 Voters (%)', fontsize=10.5, fontweight='bold', color='#374151')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, 1.11), ncol=3, frameon=False, fontsize=10.5)
    plt.tight_layout()
    plt.savefig('_dss_charts/en_vote_transfer_round2.png', dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)


def draw_round1_comparison():
    # Exact values from Slide 28 of original presentation
    data = [
        ('Rafał Trzaskowski', 31.36, 31.50),
        ('Karol Nawrocki', 29.54, 28.50),
        ('Sławomir Mentzen', 14.81, 15.01),
        ('Grzegorz Braun', 6.34, 6.75),
        ('Szymon Hołownia', 4.99, 5.03),
        ('Adrian Zandberg', 4.86, 4.80),
        ('Magdalena Biejat', 4.23, 4.18),
        ('Krzysztof Stanowski', 1.24, 1.23),
        ('Joanna Senyszyn', 1.09, 1.24),
        ('Marek Jakubiak', 0.77, 0.51),
        ('Maciej Maciak', 0.19, 0.52),
        ('Artur Bartoszewicz', 0.49, 0.47),
        ('Marek Woch', 0.09, 0.25),
    ]
    df = pd.DataFrame(data, columns=['Candidate', 'Actual', 'Model']).iloc[::-1].reset_index(drop=True)
    y = np.arange(len(df))
    h = 0.36

    fig, ax = plt.subplots(figsize=(11.5, 6.4), dpi=300, facecolor='white')
    ax.barh(y + h / 2, df['Actual'], height=h, color='#1f4e78', label='Actual Result (%)')
    ax.barh(y - h / 2, df['Model'], height=h, color='#d95f02', label='Model Prediction (%)')

    for i, r in df.iterrows():
        diff = r['Model'] - r['Actual']
        sign = '+' if diff >= 0 else ''
        ax.text(max(r['Actual'], r['Model']) + 0.4, y[i], f"{r['Actual']:.2f}% vs {r['Model']:.2f}% ({sign}{diff:.2f} pp)",
                va='center', ha='left', fontsize=8.5, color='#1f2937')

    ax.set_yticks(y)
    ax.set_yticklabels(df['Candidate'], fontsize=10, fontweight='bold', color='#1f2937')
    ax.set_xlim(0, 41)
    ax.set_xlabel('Vote Share (%)', fontsize=10.5, fontweight='bold', color='#374151')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(axis='x', linestyle='--', alpha=0.35)
    ax.legend(loc='lower right', frameon=True, facecolor='white', edgecolor='#e5e7eb', fontsize=10.5)
    plt.tight_layout()
    plt.savefig('_dss_charts/en_round1_results.png', dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    draw_en_pie('v2_wplyw_zmiennych_I_tura.csv', '_dss_charts/en_pie_round1.png', top_n=10)
    draw_en_pie('v2_wplyw_zmiennych_II_tura.csv', '_dss_charts/en_pie_round2.png', top_n=10)
    draw_vote_transfer()
    draw_round1_comparison()
    print('All 4 English DSS charts generated successfully.')
