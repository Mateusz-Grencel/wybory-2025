"""
generuj_model_3d_html.py
Tworzy kompletny, samodzielny plik HTML 'model_3d_prezydent_2025.html'
z interaktywną przestrzenią 3D (Plotly.js), wyszukiwarką 380 powiatów,
dynamicznymi suwakami symulacji i macierzą przepływów.
"""

import os
import json
import pandas as pd
import numpy as np

def generate_interactive_app():
    print("Ładowanie danych...")
    df_p1 = pd.read_csv('v2_predykcja_prezydent_2025_powiaty.csv', sep=';', dtype={'teryt_powiat': str})
    df_p2 = pd.read_csv('v2_predykcja_prezydent_2025_II_tura_powiaty.csv', sep=';', dtype={'teryt_powiat': str})
    df_pow = pd.read_csv('powiaty_cechy_elekcyjne_1990_2025.csv', sep=';', dtype={'teryt_powiat': str}, low_memory=False)

    df_p1['teryt_powiat'] = df_p1['teryt_powiat'].astype(str).str.strip().str.zfill(4)
    df_p2['teryt_powiat'] = df_p2['teryt_powiat'].astype(str).str.strip().str.zfill(4)
    sub25 = df_pow[df_pow['rok_wyborow'] == 2025].copy()
    sub25['teryt_powiat'] = sub25['teryt_powiat'].astype(str).str.strip().str.zfill(4)

    m = df_p1.merge(df_p2[['teryt_powiat', 'II_Tura_Karol_Nawrocki', 'II_Tura_Rafal_Trzaskowski', 'II_Tura_Zwyciezca', 'II_Tura_Przewaga_pp', 'waga_wyborcow']], on='teryt_powiat')
    cols_pow = ['teryt_powiat', 'bdl_Powiat_spol-demog_Urbanizacja_pct', 'bdl_Powiat_Bezrobocie_stopa', 'bdl_Powiat_Dochody_wlasne_JST_per_capita', 'bdl_Powiat_Wynagrodzenie']
    m = m.merge(sub25[cols_pow], on='teryt_powiat', how='left')

    urb = pd.to_numeric(m['bdl_Powiat_spol-demog_Urbanizacja_pct'], errors='coerce').fillna(50.0)
    unemp = pd.to_numeric(m['bdl_Powiat_Bezrobocie_stopa'], errors='coerce').fillna(6.0)
    doch = pd.to_numeric(m['bdl_Powiat_Dochody_wlasne_JST_per_capita'], errors='coerce').fillna(3000.0)
    wynag = pd.to_numeric(m['bdl_Powiat_Wynagrodzenie'], errors='coerce').fillna(7500.0)

    urb_z = (urb - urb.mean()) / (urb.std() + 1e-6)
    unemp_z = (unemp - unemp.mean()) / (unemp.std() + 1e-6)
    doch_z = (doch - doch.mean()) / (doch.std() + 1e-6)

    m['urb'] = urb.round(1)
    m['unemp'] = unemp.round(1)
    m['doch'] = doch.round(0)
    m['wynag'] = wynag.round(0)
    m['urb_z'] = urb_z.round(4)
    m['unemp_z'] = unemp_z.round(4)
    m['doch_z'] = doch_z.round(4)

    cands = [
        'Rafał Trzaskowski', 'Karol Nawrocki', 'Sławomir Mentzen', 'Grzegorz Braun',
        'Szymon Hołownia', 'Adrian Zandberg', 'Magdalena Biejat', 'Krzysztof Stanowski',
        'Joanna Senyszyn', 'Marek Jakubiak', 'Artur Bartoszewicz', 'Maciej Maciak', 'Marek Woch'
    ]

    candidates_space = {
        'Rafał Trzaskowski':     {'x':  0.15, 'y': -0.75, 'z': 0.00, 'color': '#2563EB', 'party': 'Koalicja Obywatelska / Rząd'},
        'Karol Nawrocki':        {'x': -0.10, 'y':  0.80, 'z': 0.35, 'color': '#DC2626', 'party': 'Prawo i Sprawiedliwość / Opozycja'},
        'Sławomir Mentzen':      {'x':  0.90, 'y':  0.40, 'z': 0.85, 'color': '#0284C7', 'party': 'Konfederacja'},
        'Grzegorz Braun':        {'x':  0.60, 'y':  0.95, 'z': 0.95, 'color': '#9333EA', 'party': 'Konfederacja Korony Polskiej'},
        'Szymon Hołownia':       {'x':  0.05, 'y': -0.20, 'z': 0.25, 'color': '#EAB308', 'party': 'Trzecia Droga / Polska 2050'},
        'Adrian Zandberg':       {'x': -0.85, 'y': -0.70, 'z': 0.40, 'color': '#C026D3', 'party': 'Lewica Razem'},
        'Magdalena Biejat':      {'x': -0.80, 'y': -0.85, 'z': 0.25, 'color': '#E11D48', 'party': 'Nowa Lewica'},
        'Krzysztof Stanowski':   {'x':  0.40, 'y':  0.00, 'z': 0.60, 'color': '#F97316', 'party': 'Niezależny / Media'},
        'Joanna Senyszyn':       {'x': -0.70, 'y': -0.80, 'z': 0.40, 'color': '#F43F5E', 'party': 'Lewica Demokratyczna'},
        'Marek Jakubiak':        {'x':  0.50, 'y':  0.80, 'z': 0.50, 'color': '#4F46E5', 'party': 'Wolni Republikanie'},
        'Artur Bartoszewicz':    {'x': -0.20, 'y':  0.60, 'z': 0.65, 'color': '#0D9488', 'party': 'Niezależny konserwatywny'},
        'Maciej Maciak':         {'x': -0.50, 'y':  0.50, 'z': 0.95, 'color': '#64748B', 'party': 'Ruch Dobrobytu i Pokoju'},
        'Marek Woch':            {'x':  0.20, 'y':  0.00, 'z': 0.40, 'color': '#14B8A6', 'party': 'Bezpartyjni Samorządowcy'}
    }

    # Ładowanie współrzędnych i granic województw oraz powiatów
    coords_file = 'teryt_coords_cached.json'
    woj_file = 'wojewodztwa_cached.json'
    pow_file = 'powiaty_cached.json'
    
    teryt_coords = {}
    if os.path.exists(coords_file):
        with open(coords_file, 'r', encoding='utf-8') as f:
            teryt_coords = json.load(f)
            
    geo_w = {'features': []}
    if os.path.exists(woj_file):
        with open(woj_file, 'r', encoding='utf-8') as f:
            geo_w = json.load(f)

    geo_pow = {'features': []}
    if os.path.exists(pow_file):
        with open(pow_file, 'r', encoding='utf-8') as f:
            geo_pow = json.load(f)

    powiaty_data = []
    w_sum = m['waga_wyborcow'].sum()
    nat_r1 = {c: round(float((m[c] * m['waga_wyborcow']).sum() / w_sum), 2) for c in cands}
    nat_r2_n = round(float((m['II_Tura_Karol_Nawrocki'] * m['waga_wyborcow']).sum() / w_sum), 2)
    nat_r2_t = round(float((m['II_Tura_Rafal_Trzaskowski'] * m['waga_wyborcow']).sum() / w_sum), 2)

    powiaty_data.append({
        'teryt': '0000',
        'nazwa': 'POLSKA (Średnia ogólnokrajowa)',
        'woj': 'CAŁY KRAJ',
        'lat': 52.0693,
        'lon': 19.4803,
        'waga': int(w_sum),
        'urb': round(float((m['urb'] * m['waga_wyborcow']).sum() / w_sum), 1),
        'unemp': round(float((m['unemp'] * m['waga_wyborcow']).sum() / w_sum), 1),
        'doch': round(float((m['doch'] * m['waga_wyborcow']).sum() / w_sum), 0),
        'wynag': round(float((m['wynag'] * m['waga_wyborcow']).sum() / w_sum), 0),
        'urb_z': 0.0,
        'unemp_z': 0.0,
        'doch_z': 0.0,
        'r1': nat_r1,
        'v2_r2': {
            'Nawrocki': nat_r2_n,
            'Trzaskowski': nat_r2_t,
            'Zwyciezca': 'Karol Nawrocki' if nat_r2_n > nat_r2_t else 'Rafał Trzaskowski',
            'Przewaga': round(abs(nat_r2_n - nat_r2_t), 2)
        }
    })

    for _, row in m.iterrows():
        t_id = str(row['teryt_powiat']).strip().zfill(4)
        c_pos = teryt_coords.get(t_id, {'lat': 52.0, 'lon': 19.0})
        r1_p = {c: round(float(row[c]), 2) for c in cands}
        powiaty_data.append({
            'teryt': t_id,
            'nazwa': str(row['nazwa_powiatu']),
            'woj': str(row['nazwa_wojewodztwa']),
            'lat': float(c_pos['lat']),
            'lon': float(c_pos['lon']),
            'waga': int(row['waga_wyborcow']) if pd.notna(row['waga_wyborcow']) else 40000,
            'urb': float(row['urb']),
            'unemp': float(row['unemp']),
            'doch': float(row['doch']),
            'wynag': float(row['wynag']),
            'urb_z': float(row['urb_z']),
            'unemp_z': float(row['unemp_z']),
            'doch_z': float(row['doch_z']),
            'r1': r1_p,
            'v2_r2': {
                'Nawrocki': round(float(row['II_Tura_Karol_Nawrocki']), 2),
                'Trzaskowski': round(float(row['II_Tura_Rafal_Trzaskowski']), 2),
                'Zwyciezca': str(row['II_Tura_Zwyciezca']),
                'Przewaga': round(float(row['II_Tura_Przewaga_pp']), 2)
            }
        })

    json_powiaty = json.dumps(powiaty_data, ensure_ascii=False)
    json_candidates = json.dumps(candidates_space, ensure_ascii=False)
    json_wojewodztwa = json.dumps(geo_w, ensure_ascii=False)
    json_powiaty_geo = json.dumps(geo_pow, ensure_ascii=False)

    html_content = f"""<!DOCTYPE html>
<html lang="pl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Eksplorator Modelu Przestrzenno-Instytucjonalnego 3D | Wybory 2025</title>
  <!-- Tailwind CSS CDN -->
  <script src="https://cdn.tailwindcss.com"></script>
  <!-- Plotly.js CDN -->
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
  <!-- Leaflet Map CDN -->
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="" />
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin=""></script>
  <!-- Google Fonts -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    body {{
      font-family: 'Inter', sans-serif;
      background-color: #0b0f19;
      color: #f1f5f9;
    }}
    .glass {{
      background: rgba(17, 24, 39, 0.75);
      backdrop-filter: blur(12px);
      border: 1px solid rgba(255, 255, 255, 0.08);
    }}
    .glass-card {{
      background: rgba(30, 41, 59, 0.7);
      backdrop-filter: blur(8px);
      border: 1px solid rgba(255, 255, 255, 0.06);
    }}
    /* Custom Scrollbar */
    ::-webkit-scrollbar {{
      width: 6px;
      height: 6px;
    }}
    ::-webkit-scrollbar-track {{
      background: #0f172a;
    }}
    ::-webkit-scrollbar-thumb {{
      background: #334155;
      border-radius: 3px;
    }}
    ::-webkit-scrollbar-thumb:hover {{
      background: #475569;
    }}
    .glow-blue {{
      box-shadow: 0 0 15px rgba(37, 99, 235, 0.3);
    }}
    .glow-red {{
      box-shadow: 0 0 15px rgba(220, 38, 38, 0.3);
    }}
    /* Fullscreen Mode for 3D Viewport */
    .card-fullscreen {{
      position: fixed !important;
      inset: 0 !important;
      z-index: 99999 !important;
      width: 100vw !important;
      height: 100vh !important;
      max-width: 100vw !important;
      max-height: 100vh !important;
      border-radius: 0 !important;
      margin: 0 !important;
      padding: 1rem 1.5rem !important;
      background: #080c16 !important;
      box-shadow: none !important;
    }}
    .card-fullscreen #plot3d {{
      min-height: calc(100vh - 130px) !important;
      height: 100% !important;
    }}
    /* Leaflet Dark Theme & Map Styling */
    .leaflet-container {{
      background: #0b0f19 !important;
      font-family: 'Inter', sans-serif !important;
    }}
    .leaflet-popup-content-wrapper {{
      background: rgba(15, 23, 42, 0.95) !important;
      backdrop-filter: blur(10px);
      color: #f1f5f9 !important;
      border: 1px solid rgba(255, 255, 255, 0.15);
      border-radius: 12px !important;
      box-shadow: 0 12px 30px rgba(0, 0, 0, 0.6) !important;
      padding: 4px !important;
    }}
    .leaflet-popup-tip {{
      background: rgba(15, 23, 42, 0.95) !important;
    }}
    .leaflet-popup-content {{
      margin: 8px 12px !important;
      line-height: 1.4 !important;
    }}
    .leaflet-control-zoom {{
      border: 1px solid rgba(255, 255, 255, 0.1) !important;
      border-radius: 8px !important;
      overflow: hidden;
    }}
    .leaflet-control-zoom a {{
      background: #1e293b !important;
      color: #cbd5e1 !important;
      border-color: #334155 !important;
    }}
    .leaflet-control-zoom a:hover {{
      background: #334155 !important;
      color: #ffffff !important;
    }}
    .leaflet-control-attribution {{
      background: rgba(11, 15, 25, 0.8) !important;
      color: #64748b !important;
      font-size: 9px !important;
      border-top-left-radius: 6px;
    }}
    .leaflet-control-attribution a {{
      color: #94a3b8 !important;
    }}
    .leaflet-control-layers {{
      background: rgba(15, 23, 42, 0.95) !important;
      color: #e2e8f0 !important;
      border: 1px solid rgba(255, 255, 255, 0.15) !important;
      border-radius: 8px !important;
      font-size: 11px !important;
      box-shadow: 0 4px 15px rgba(0,0,0,0.5) !important;
      padding: 4px 8px !important;
    }}
    .leaflet-control-layers-toggle {{
      background-color: #1e293b !important;
      border-radius: 6px !important;
    }}
  </style>
</head>
<body class="min-h-screen flex flex-col">

  <!-- TOP NAVBAR -->
  <header class="glass sticky top-0 z-50 px-6 py-3 border-b border-slate-800 flex flex-wrap items-center justify-between gap-4">
    <div class="flex items-center gap-3">
      <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-blue-600 via-indigo-600 to-rose-600 flex items-center justify-center font-black text-xl shadow-lg">
        3D
      </div>
      <div>
        <h1 class="text-lg font-bold text-white tracking-tight flex items-center gap-2">
          Model Przestrzenno-Instytucjonalny II Tury 2025
          <span class="text-xs font-semibold px-2 py-0.5 rounded-full bg-blue-500/20 text-blue-400 border border-blue-500/30">Wersja V2</span>
        </h1>
        <p class="text-xs text-slate-400">Trójwymiarowa Przestrzeń Ideologiczna CHES • Mikro-kondycjonowanie BDL GUS • 380 Powiatów</p>
      </div>
    </div>

    <!-- Quick info badge -->
    <div class="flex items-center gap-2 text-xs">
      <span class="px-3 py-1.5 rounded-lg bg-slate-800 border border-slate-700 text-slate-300">
        🏛️ Finaliści: <strong class="text-blue-400">R. Trzaskowski</strong> vs <strong class="text-red-400">K. Nawrocki</strong>
      </span>
      <button onclick="toggleModal('infoModal')" class="px-3 py-1.5 rounded-lg bg-indigo-600/30 hover:bg-indigo-600/50 text-indigo-300 border border-indigo-500/40 font-medium transition flex items-center gap-1.5">
        ℹ️ O Metodologii Modelu
      </button>
    </div>
  </header>

  <!-- MAIN CONTAINER -->
  <main class="flex-1 grid grid-cols-1 lg:grid-cols-12 gap-5 p-5 max-w-[1900px] w-full mx-auto">

    <!-- LEFT COLUMN: 3D VIEWPORT & SIMULATION CONTROLS (7 Cols) -->
    <div class="lg:col-span-7 flex flex-col gap-4">
      
      <!-- 3D Card -->
      <div id="card3d" class="glass rounded-2xl p-4 flex-1 flex flex-col shadow-2xl relative min-h-[660px] lg:min-h-[720px] transition-all duration-200">
        
        <!-- Viewport Toolbar -->
        <div class="flex flex-wrap items-center justify-between gap-3 pb-3 border-b border-slate-800/80 mb-2">
          
          <!-- Lewa strona: Tryb modelowania -->
          <div class="flex flex-wrap items-center gap-2">
            <span class="text-xs font-bold uppercase tracking-wider text-slate-400">Tryb:</span>
            
            <!-- Model 1: Przestrzenno-Instytucjonalny -->
            <div class="relative group">
              <button id="btnModeInst" onclick="setPresetMode('inst')" class="px-3 py-1.5 text-xs font-semibold rounded-lg bg-blue-600 text-white shadow transition flex items-center">
                Przestrzenno-Instytucjonalny (Spatial-Institutional)
              </button>
              <div class="absolute top-full left-0 mt-2 hidden group-hover:flex flex-col w-72 p-3 bg-slate-900/95 border border-slate-700 rounded-xl shadow-2xl z-50 text-left pointer-events-none backdrop-blur-md">
                <span class="text-xs font-bold text-blue-400 mb-1">Model Przestrzenno-Instytucjonalny (Spatial-Institutional)</span>
                <p class="text-[11px] text-slate-300 leading-snug">
                  Model łączy ocenę poglądów ideologicznych kandydatów z ich pozycją władza-opozycja na scenie politycznej. Oblicza dystans wyborcy w 3 wymiarach, doliczając asymetryczną karę dla kandydata partii rządzącej za niezadowolenie z rządów.
                </p>
              </div>
            </div>

            <!-- Model 2: Przestrzenny -->
            <div class="relative group">
              <button id="btnModePure" onclick="setPresetMode('pure')" class="px-3 py-1.5 text-xs font-semibold rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 transition flex items-center">
                Przestrzenny (Spatial Voting)
              </button>
              <div class="absolute top-full left-0 mt-2 hidden group-hover:flex flex-col w-72 p-3 bg-slate-900/95 border border-slate-700 rounded-xl shadow-2xl z-50 text-left pointer-events-none backdrop-blur-md">
                <span class="text-xs font-bold text-cyan-400 mb-1">Model Przestrzenny (Spatial Voting)</span>
                <p class="text-[11px] text-slate-300 leading-snug">
                  Klasyczny model Anthony'ego Downsa oparty na czystej geometrii preferencji ideologicznych. Wyborcy wybierają kandydata leżącego najbliżej ich poglądów w 3D, traktując obóz rządzący i opozycję w 100% symetrycznie.
                </p>
              </div>
            </div>
          </div>

          <!-- Prawa strona: Wybór rzutu osi (Wszystkie 3D / 2 Osie / 1 Oś) + Pełny ekran -->
          <div class="flex flex-wrap items-center gap-1.5 text-xs">
            <span class="text-[11px] font-bold uppercase tracking-wider text-slate-400">Rzut / Osie:</span>

            <!-- Wszystkie 3 osie -->
            <button id="btnView3D" onclick="setViewMode('3d')" class="px-2.5 py-1.5 rounded-lg bg-blue-600 text-white font-semibold text-xs shadow transition flex items-center justify-center">
              3d
            </button>

            <!-- 2 osie -->
            <select id="select2D" onchange="setViewMode(this.value)" class="bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs px-2 py-1.5 rounded-lg border border-slate-700 focus:outline-none cursor-pointer">
              <option value="" disabled selected>2d</option>
              <option value="2d-xy">Gospodarka × Światopogląd (X-Y)</option>
              <option value="2d-xz">Gospodarka × Relacja do władzy (X-Z)</option>
              <option value="2d-yz">Światopogląd × Relacja do władzy (Y-Z)</option>
            </select>

            <!-- 1 oś -->
            <select id="select1D" onchange="setViewMode(this.value)" class="bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs px-2 py-1.5 rounded-lg border border-slate-700 focus:outline-none cursor-pointer">
              <option value="" disabled selected>1d</option>
              <option value="1d-x">Tylko Gospodarka (Oś X)</option>
              <option value="1d-y">Tylko Światopogląd (Oś Y)</option>
              <option value="1d-z">Tylko Relacja do władzy (Oś Z)</option>
            </select>

            <!-- Pełny ekran -->
            <button id="btnFullscreen" onclick="toggleFullscreen3D()" class="px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white font-medium text-xs flex items-center gap-1.5 shadow transition">
              <span id="fsIcon">⛶</span> <span id="fsText">Pełny ekran</span>
            </button>
          </div>
        </div>

        <!-- 3D Plot Container -->
        <div id="plot3d" class="w-full flex-1 rounded-xl overflow-hidden min-h-[540px] lg:min-h-[600px]"></div>

        <!-- Legend / Axis helper with Interactive Tooltips -->
        <div class="grid grid-cols-3 gap-2 mt-2 pt-2 border-t border-slate-800 text-[11px] text-slate-400 text-center">
          
          <!-- Axis X Tooltip -->
          <div id="axisBoxX" class="relative group cursor-help p-1.5 rounded-lg bg-slate-900/60 hover:bg-slate-800/80 border border-slate-800 hover:border-emerald-500/40 transition">
            <span class="text-emerald-400 font-semibold flex items-center justify-center gap-1">
              Gospodarka <span class="text-[9px] opacity-70">ℹ️</span>
            </span>
            <span class="text-[10px] text-slate-400">-1.0 Socjal ↔ +1.0 Wolny rynek</span>
            <div class="absolute bottom-full left-0 mb-2 hidden group-hover:flex flex-col w-80 p-3 bg-slate-900/95 border border-slate-700 rounded-xl shadow-2xl z-50 text-left pointer-events-none backdrop-blur-md">
              <span class="text-xs font-bold text-emerald-400 mb-1">Gospodarka (-1.0 do +1.0)</span>
              <p class="text-[11px] text-slate-300 leading-snug">
                Określa podejście do podatków, socjalu i roli państwa w gospodarce. Wartości ujemne (-1.0) oznaczają etatyzm, wysokie transfery socjalne (800+) i państwo opiekuńcze, natomiast dodatnie (+1.0) to wolny rynek, niskie podatki i deregulacja.
              </p>
            </div>
          </div>

          <!-- Axis Y Tooltip -->
          <div id="axisBoxY" class="relative group cursor-help p-1.5 rounded-lg bg-slate-900/60 hover:bg-slate-800/80 border border-slate-800 hover:border-cyan-500/40 transition">
            <span class="text-cyan-400 font-semibold flex items-center justify-center gap-1">
              Światopogląd <span class="text-[9px] opacity-70">ℹ️</span>
            </span>
            <span class="text-[10px] text-slate-400">-1.0 Liberalizm ↔ +1.0 Naród</span>
            <div class="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 hidden group-hover:flex flex-col w-80 p-3 bg-slate-900/95 border border-slate-700 rounded-xl shadow-2xl z-50 text-left pointer-events-none backdrop-blur-md">
              <span class="text-xs font-bold text-cyan-400 mb-1">Światopogląd (-1.0 do +1.0)</span>
              <p class="text-[11px] text-slate-300 leading-snug">
                Europejska oś wartości społeczno-kulturowych. Biegun GAL (-1.0) to wartości liberalne, prawa mniejszości, świeckość państwa i integracja z UE. Biegun TAN (+1.0) oznacza tradycję, wartości chrześcijańskie, tożsamość narodową i sceptycyzm wobec unijnych regulacji.
              </p>
            </div>
          </div>

          <!-- Axis Z Tooltip -->
          <div id="axisBoxZ" class="relative group cursor-help p-1.5 rounded-lg bg-slate-900/60 hover:bg-slate-800/80 border border-slate-800 hover:border-rose-500/40 transition">
            <span class="text-rose-400 font-semibold flex items-center justify-center gap-1">
              Relacja do władzy <span class="text-[9px] opacity-70">ℹ️</span>
            </span>
            <span class="text-[10px] text-slate-400">0.0 Rząd ↔ +1.0 Antysystem</span>
            <div class="absolute bottom-full right-0 mb-2 hidden group-hover:flex flex-col w-80 p-3 bg-slate-900/95 border border-slate-700 rounded-xl shadow-2xl z-50 text-left pointer-events-none backdrop-blur-md">
              <span class="text-xs font-bold text-rose-400 mb-1">Relacja do władzy (0.0 do +1.0)</span>
              <p class="text-[11px] text-slate-300 leading-snug">
                Mierzy poziom buntu przeciwko obecnemu establishmentowi rządowemu. Wartość 0.0 to bezpośrednia partia rządząca (Rafał Trzaskowski), wartości pośrednie (0.2–0.4) to opozycja parlamentarna (Karol Nawrocki), a wartości wysokie (+1.0) to radykalny antysystem odrzucający duopol.
              </p>
            </div>
          </div>

        </div>

      </div>

      <!-- LIVE PARAMETERS CONTROLS SLIDERS -->
      <div class="glass rounded-2xl p-4 shadow-xl">
        <div class="flex items-center justify-between mb-3">
          <h2 class="text-sm font-bold text-slate-200 flex items-center gap-2">
            ⚙️ Parametry Silnika Symulacji w Czasie Rzeczywistym
          </h2>
          <span id="activePresetLabel" class="text-xs px-2.5 py-0.5 rounded-full bg-blue-500/20 text-blue-400 border border-blue-500/30 font-semibold">
            Tryb Przestrzenno-Instytucjonalny (Spatial-Institutional)
          </span>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
          <!-- Slider 1: Anti-Incumbent Penalty -->
          <div class="glass-card p-3 rounded-xl flex flex-col justify-between">
            <div class="flex justify-between items-center mb-1">
              <label class="text-xs font-semibold text-slate-300">Kara Władzy (Anti-Incumbent):</label>
              <span id="valPenalty" class="text-xs font-mono font-bold text-amber-400">0.20</span>
            </div>
            <input id="sliderPenalty" type="range" min="0.00" max="0.40" step="0.01" value="0.20" oninput="onParamChange()" class="w-full accent-amber-400 cursor-pointer">
            <p class="text-[10px] text-slate-400 mt-1">Kara nakładana przez wyborców antysystemowych na kandydata rządu.</p>
          </div>

          <!-- Slider 2: Beta Sensitivity -->
          <div class="glass-card p-3 rounded-xl flex flex-col justify-between">
            <div class="flex justify-between items-center mb-1">
              <label class="text-xs font-semibold text-slate-300">Czułość Wyborców (&beta;):</label>
              <span id="valBeta" class="text-xs font-mono font-bold text-indigo-400">2.85</span>
            </div>
            <input id="sliderBeta" type="range" min="1.50" max="4.00" step="0.05" value="2.85" oninput="onParamChange()" class="w-full accent-indigo-400 cursor-pointer">
            <p class="text-[10px] text-slate-400 mt-1">Im wyższa beta, tym bardziej wyborcy dyscyplinują się ideologicznie.</p>
          </div>

          <!-- Slider 3: Alienation Threshold -->
          <div class="glass-card p-3 rounded-xl flex flex-col justify-between">
            <div class="flex justify-between items-center mb-1">
              <label class="text-xs font-semibold text-slate-300">Próg Alienacji (Absencja):</label>
              <span id="valAlienation" class="text-xs font-mono font-bold text-rose-400">0.92</span>
            </div>
            <input id="sliderAlienation" type="range" min="0.70" max="1.20" step="0.02" value="0.92" oninput="onParamChange()" class="w-full accent-rose-400 cursor-pointer">
            <p class="text-[10px] text-slate-400 mt-1">Odległość, powyżej której wyborca woli zostać w domu w II turze.</p>
          </div>
        </div>
      </div>

    </div>

    <!-- RIGHT COLUMN: SEARCH, COUNTY PROFILE & RESULTS (5 Cols) -->
    <div class="lg:col-span-5 flex flex-col gap-4">

      <!-- SEARCH ENGINE & COUNTY SELECTOR -->
      <div class="glass rounded-2xl p-4 shadow-xl">
        <label class="text-xs font-bold uppercase tracking-wider text-slate-400 mb-1.5 block">
          🔍 Wyszukiwarka Powiatu (Baza 380 Powiatów):
        </label>
        
        <div class="flex gap-2 mb-2">
          <div class="relative flex-1">
            <input 
              id="countySearchInput" 
              type="text" 
              placeholder="Wpisz nazwę powiatu (np. Warszawa, tatrzański, poznański)..." 
              oninput="filterCountyDropdown()"
              onkeydown="if(event.key === 'Enter') selectFirstFilteredCounty()"
              class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3.5 py-2.5 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 shadow-inner"
            >
          </div>
          <select id="voivodeshipFilter" onchange="onVoivodeshipChange()" class="bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-xs text-slate-300 focus:outline-none focus:border-blue-500">
            <option value="ALL">Wszystkie Województwa</option>
          </select>
        </div>

        <!-- County Dropdown Select -->
        <select 
          id="countySelect" 
          size="4" 
          onchange="onCountySelected(this.value)" 
          class="w-full bg-slate-950/80 border border-slate-800 rounded-xl p-1.5 text-xs text-slate-300 focus:outline-none focus:border-blue-500 max-h-28 overflow-y-auto"
        >
        </select>

        <!-- Quick Pills for Popular Counties -->
        <div class="flex flex-wrap gap-1.5 mt-2.5 items-center">
          <span class="text-[10px] text-slate-500 font-bold uppercase">Szybki wybór:</span>
          <button onclick="selectQuickCounty('0000')" class="px-2 py-0.5 rounded-md bg-blue-900/40 hover:bg-blue-800/60 text-blue-300 text-[11px] border border-blue-700/50">POLSKA (Kraj)</button>
          <button onclick="selectQuickCounty('1465')" class="px-2 py-0.5 rounded-md bg-slate-800 hover:bg-slate-700 text-slate-300 text-[11px]">m. Warszawa</button>
          <button onclick="selectQuickCounty('1217')" class="px-2 py-0.5 rounded-md bg-slate-800 hover:bg-slate-700 text-slate-300 text-[11px]">tatrzański</button>
          <button onclick="selectQuickCounty('1261')" class="px-2 py-0.5 rounded-md bg-slate-800 hover:bg-slate-700 text-slate-300 text-[11px]">m. Kraków</button>
          <button onclick="selectQuickCounty('2261')" class="px-2 py-0.5 rounded-md bg-slate-800 hover:bg-slate-700 text-slate-300 text-[11px]">m. Gdańsk</button>
          <button onclick="selectQuickCounty('1863')" class="px-2 py-0.5 rounded-md bg-slate-800 hover:bg-slate-700 text-slate-300 text-[11px]">m. Rzeszów</button>
          <button onclick="selectQuickCounty('2011')" class="px-2 py-0.5 rounded-md bg-slate-800 hover:bg-slate-700 text-slate-300 text-[11px]">sejneński</button>
        </div>
      </div>

      <!-- MAP CARD: POLAND VOIVODESHIPS & COUNTY ZOOM -->
      <div class="glass rounded-2xl p-4 shadow-xl flex flex-col gap-2.5 relative">
        <div class="flex items-center justify-between pb-2 border-b border-slate-800">
          <div class="flex items-center gap-2">
            <span class="text-xs font-bold uppercase tracking-wider text-slate-300 flex items-center gap-1.5">
              Mapa Polski i powiatów
            </span>
            <span id="mapZoomBadge" class="text-[10px] px-2 py-0.5 rounded-full bg-slate-800 text-indigo-300 border border-slate-700">
              Widok ogólny (Województwa)
            </span>
          </div>
          <button onclick="resetMapToPoland()" class="text-[11px] px-2.5 py-1 rounded-lg bg-indigo-600/30 hover:bg-indigo-600/60 text-indigo-300 border border-indigo-500/40 font-medium transition flex items-center gap-1">
            ↺ Widok ogólny (Polska)
          </button>
        </div>

        <!-- Leaflet Map Container -->
        <div id="mapPoland" class="w-full h-[320px] rounded-xl overflow-hidden border border-slate-800/90 shadow-inner z-10 relative"></div>

        <div class="flex items-center justify-between text-[10px] text-slate-400 px-0.5">
          <span class="flex items-center gap-1.5">
            <span class="inline-block w-2 h-2 rounded-full bg-indigo-500"></span>
            Województwa (kliknij aby przefiltrować) • Wyszukaj powiat, aby przybliżyć
          </span>
          <span id="mapCountyCoord" class="font-mono text-slate-500">Polska (52.07°N, 19.48°E)</span>
        </div>
      </div>

      <!-- ACTIVE COUNTY RESULTS & SCOREBOARD -->
      <div class="glass rounded-2xl p-4 shadow-xl flex flex-col gap-3">
        
        <!-- Header Info -->
        <div class="flex justify-between items-start pb-2 border-b border-slate-800">
          <div>
            <h3 id="currentCountyName" class="text-base font-extrabold text-white">POLSKA (Średnia ogólnokrajowa)</h3>
            <p id="currentCountyMeta" class="text-xs text-slate-400">TERYT: 0000 • Województwo: CAŁY KRAJ • Waga wyborców: 100%</p>
          </div>
          <div id="winnerBadge" class="px-3 py-1 rounded-xl bg-red-600/20 text-red-400 border border-red-500/30 text-xs font-bold uppercase tracking-wider">
            Zwycięża: K. Nawrocki
          </div>
        </div>

        <!-- Big Progress Bar for Runoff -->
        <div class="p-3.5 rounded-xl bg-slate-900/90 border border-slate-800">
          <div class="flex justify-between items-end mb-1.5 font-bold">
            <div class="text-left">
              <span class="text-xs text-blue-400 block font-semibold">Rafał Trzaskowski</span>
              <span id="scoreTrzaskowski" class="text-2xl text-blue-300 font-extrabold font-mono">49.4%</span>
            </div>
            <div class="text-center text-xs text-slate-500 mb-1">
              Przewaga: <span id="leadMargin" class="text-white font-mono font-bold">1.2 p.p.</span>
            </div>
            <div class="text-right">
              <span class="text-xs text-red-400 block font-semibold">Karol Nawrocki</span>
              <span id="scoreNawrocki" class="text-2xl text-red-400 font-extrabold font-mono">50.6%</span>
            </div>
          </div>

          <!-- Dual Color Bar -->
          <div class="w-full h-4 bg-slate-800 rounded-full overflow-hidden flex shadow-inner">
            <div id="barTrzaskowski" class="h-full bg-gradient-to-r from-blue-600 to-sky-400 transition-all duration-300" style="width: 49.4%"></div>
            <div id="barNawrocki" class="h-full bg-gradient-to-r from-rose-400 to-red-600 transition-all duration-300" style="width: 50.6%"></div>
          </div>

          <div class="flex justify-between text-[10px] text-slate-400 mt-1 font-mono">
            <span>I Tura: <strong id="r1Trzask" class="text-blue-300">31.4%</strong> (Delta: <strong id="deltaTrzask">+18.0</strong>)</span>
            <span>I Tura: <strong id="r1Nawroc" class="text-red-300">29.5%</strong> (Delta: <strong id="deltaNawroc">+21.1</strong>)</span>
          </div>
        </div>

        <!-- BDL Indicators & Local Spatial Weights -->
        <div class="grid grid-cols-2 gap-2 text-xs">
          <!-- BDL GUS Indicators -->
          <div class="p-2.5 rounded-xl bg-slate-900/70 border border-slate-800">
            <span class="text-[10px] font-bold uppercase text-slate-400 tracking-wider block mb-1.5">📊 Wskaźniki BDL GUS:</span>
            <div class="space-y-1 font-mono text-[11px]">
              <div class="flex justify-between">
                <span class="text-slate-400">Bezrobocie:</span>
                <span id="statUnemp" class="font-bold text-white">5.8%</span>
              </div>
              <div class="flex justify-between">
                <span class="text-slate-400">Urbanizacja:</span>
                <span id="statUrb" class="font-bold text-white">59.8%</span>
              </div>
              <div class="flex justify-between">
                <span class="text-slate-400">Śr. Wynagrodzenie:</span>
                <span id="statWynag" class="font-bold text-white">7 820 PLN</span>
              </div>
              <div class="flex justify-between">
                <span class="text-slate-400">Dochody JST p.c.:</span>
                <span id="statDoch" class="font-bold text-white">3 450 PLN</span>
              </div>
            </div>
          </div>

          <!-- Local Weights -->
          <div class="p-2.5 rounded-xl bg-slate-900/70 border border-slate-800">
            <span class="text-[10px] font-bold uppercase text-slate-400 tracking-wider block mb-1.5">📐 Wagi Lokalne Powiatu:</span>
            <div class="space-y-1 font-mono text-[11px]">
              <div>
                <div class="flex justify-between text-[10px]">
                  <span class="text-emerald-400">Gospodarka:</span>
                  <span id="weightGosp">30%</span>
                </div>
                <div class="w-full h-1.5 bg-slate-800 rounded-full overflow-hidden mt-0.5">
                  <div id="barWeightGosp" class="h-full bg-emerald-500" style="width: 30%"></div>
                </div>
              </div>
              <div>
                <div class="flex justify-between text-[10px]">
                  <span class="text-cyan-400">Światopogląd:</span>
                  <span id="weightKult">50%</span>
                </div>
                <div class="w-full h-1.5 bg-slate-800 rounded-full overflow-hidden mt-0.5">
                  <div id="barWeightKult" class="h-full bg-cyan-500" style="width: 50%"></div>
                </div>
              </div>
              <div>
                <div class="flex justify-between text-[10px]">
                  <span class="text-rose-400">Relacja do władzy:</span>
                  <span id="weightAnty">20%</span>
                </div>
                <div class="w-full h-1.5 bg-slate-800 rounded-full overflow-hidden mt-0.5">
                  <div id="barWeightAnty" class="h-full bg-rose-500" style="width: 20%"></div>
                </div>
              </div>
            </div>
          </div>
        </div>

      </div>

      <!-- DETAILED VOTER TRANSFER BREAKDOWN TABLE -->
      <div class="glass rounded-2xl p-4 shadow-xl flex-1 flex flex-col min-h-[220px]">
        <div class="flex justify-between items-center mb-2">
          <h4 class="text-xs font-bold uppercase tracking-wider text-slate-300">
            🔄 Transfery Elektoratu w Wybranym Powiecie:
          </h4>
          <span class="text-[10px] text-slate-400">Rozkład głosów z I tury</span>
        </div>

        <div class="flex-1 overflow-y-auto max-h-[240px] rounded-xl border border-slate-800">
          <table class="w-full text-left text-[11px]">
            <thead class="bg-slate-900/90 text-slate-400 uppercase text-[10px] sticky top-0 border-b border-slate-800">
              <tr>
                <th class="p-2">Kandydat (I Tura)</th>
                <th class="p-2 text-right">I Tura %</th>
                <th class="p-2 text-center text-blue-400">-> Trzaskowski</th>
                <th class="p-2 text-center text-red-400">-> Nawrocki</th>
                <th class="p-2 text-center text-slate-400">Absencja</th>
              </tr>
            </thead>
            <tbody id="transferTableBody" class="divide-y divide-slate-800/60 font-mono">
              <!-- Rendered via JS -->
            </tbody>
          </table>
        </div>
      </div>

    </div>

  </main>

  <!-- MODAL: METHODOLOGY EXPLANATION -->
  <div id="infoModal" class="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 hidden flex items-center justify-center p-4">
    <div class="glass max-w-2xl w-full rounded-2xl p-6 shadow-2xl border border-slate-700 max-h-[85vh] overflow-y-auto">
      <div class="flex justify-between items-center pb-3 border-b border-slate-800 mb-4">
        <h3 class="text-lg font-bold text-white flex items-center gap-2">
          📚 Metodologia Modelowania II Tury (Spatial Voting)
        </h3>
        <button onclick="toggleModal('infoModal')" class="text-slate-400 hover:text-white text-xl font-bold">&times;</button>
      </div>

      <div class="space-y-4 text-xs text-slate-300 leading-relaxed">
        <div class="p-3 rounded-xl bg-slate-900 border border-slate-800">
          <h4 class="font-bold text-blue-400 text-sm mb-1">1. Czysty Model Przestrzenny (Anthony Downs 1957)</h4>
          <p>Wyborcy podejmują decyzje w oparciu o odległość euklidesową w 3-wymiarowej przestrzeni ideologicznej CHES (Gospodarka, GAL-TAN, Antysystem). Im bliżej ideologicznie stoi kandydat, tym wyższa użyteczność wyboru.</p>
        </div>

        <div class="p-3 rounded-xl bg-slate-900 border border-slate-800">
          <h4 class="font-bold text-amber-400 text-sm mb-1">2. Model Przestrzenno-Instytucjonalny (Meguid 2005, Hobolt & de Vries)</h4>
          <p>Uwzględnia asymetrię władzy: Rafał Trzaskowski reprezentuje obóz rządowy, a Karol Nawrocki opozycję. Wyborcy antysystemowi (np. Sławomira Mentzena czy Grzegorza Brauna) nakładają na kandydata władzy dodatkową <strong>karę instytucjonalną (Anti-Incumbent Penalty)</strong>, co sprawia, że znacznie rzadziej popierają kandydata rządu, nawet jeśli w wymiarze gospodarczym byłby im bliski.</p>
        </div>

        <div class="p-3 rounded-xl bg-slate-900 border border-slate-800">
          <h4 class="font-bold text-emerald-400 text-sm mb-1">3. Mikro-kondycjonowanie Ekologiczne BDL GUS (Gary King 1997)</h4>
          <p>Wagi poszczególnych osi ideologicznych ulegają lokalnemu odkształceniu w każdym z 380 powiatów:</p>
          <ul class="list-disc pl-5 mt-1 space-y-0.5 text-slate-400">
            <li><strong>Wysokie bezrobocie / niższe dochody</strong> zwiększają wagę osi gospodarczo-socjalnej.</li>
            <li><strong>Wyższa urbanizacja / wykształcenie</strong> zwiększają wagę osi obyczajowej GAL-TAN.</li>
            <li><strong>Młodszy profil demograficzny</strong> potęguje wagę antysystemu.</li>
          </ul>
        </div>
      </div>

      <div class="mt-6 flex justify-end">
        <button onclick="toggleModal('infoModal')" class="px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white font-semibold text-xs">
          Rozumiem, zamknij
        </button>
      </div>
    </div>
  </div>

  <!-- SCRIPT WITH LOGIC & DATA -->
  <script>
    // Embedded Data
    const POWIATY = {json_powiaty};
    const CANDIDATES = {json_candidates};
    const VOIVODESHIPS = {json_wojewodztwa};
    const POWIATY_GEOJSON = {json_powiaty_geo};

    const FINALIST_T = 'Rafał Trzaskowski';
    const FINALIST_N = 'Karol Nawrocki';

    let currentCounty = POWIATY[0]; // Domyślnie POLSKA
    let plotInitialized = false;

    // Zmienne mapy Leaflet
    let map = null;
    let countyMarker = null;
    let selectedCountyLayer = null;
    let voivodeshipGeoJsonLayer = null;
    let lastFlyToTeryt = null;

    // Inicjalizacja
    window.addEventListener('DOMContentLoaded', () => {{
      populateVoivodeships();
      populateCountiesDropdown(POWIATY);
      initLeafletMap();
      render3DPlot();
      updateSimulation();
    }});

    function toggleModal(id) {{
      const el = document.getElementById(id);
      el.classList.toggle('hidden');
    }}

    function initLeafletMap() {{
      try {{
        // Domyślny widok ogólny Polski z granicami województw
        map = L.map('mapPoland', {{
          center: [52.0693, 19.4803],
          zoom: 6,
          minZoom: 5,
          maxZoom: 18,
          zoomControl: true,
          scrollWheelZoom: true
        }});

        // Warstwy kafelkowe bez wymogu kluczy API i bez blokad file:// (Esri World Street Map)
        const esriStreet = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{{z}}/{{y}}/{{x}}', {{
          maxZoom: 18,
          attribution: '&copy; Esri, DeLorme, TomTom, USGS'
        }});

        const esriTopo = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{{z}}/{{y}}/{{x}}', {{
          maxZoom: 18,
          attribution: '&copy; Esri, DeLorme, TomTom, USGS'
        }});

        const osmDe = L.tileLayer('https://{{s}}.tile.openstreetmap.de/{{z}}/{{x}}/{{y}}.png', {{
          maxZoom: 18,
          subdomains: ['a', 'b', 'c'],
          attribution: '&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank">OpenStreetMap</a>'
        }});

        const esriSat = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{{z}}/{{y}}/{{x}}', {{
          maxZoom: 18,
          attribution: '&copy; Esri, DigitalGlobe'
        }});

        // Domyślnie dodajemy szczegółową mapę uliczną Esri
        esriStreet.addTo(map);

        // Przełącznik stylów mapy
        L.control.layers({{
          'Mapa Uliczna (Esri Street)': esriStreet,
          'Topograficzna (Esri Topo)': esriTopo,
          'OpenStreetMap (Mirror DE)': osmDe,
          'Satelitarna (Esri)': esriSat
        }}, null, {{ position: 'topright' }}).addTo(map);

        // Granice województw
        if (VOIVODESHIPS && VOIVODESHIPS.features && VOIVODESHIPS.features.length > 0) {{
          voivodeshipGeoJsonLayer = L.geoJSON(VOIVODESHIPS, {{
            style: function(feature) {{
              return {{
                color: '#3730a3',
                weight: 2,
                opacity: 0.9,
                fillColor: '#4f46e5',
                fillOpacity: 0.05
              }};
            }},
            onEachFeature: function(feature, layer) {{
              const wojName = feature.properties ? feature.properties.nazwa : '';
              if (wojName) {{
                layer.bindTooltip(`Województwo: <strong>${{wojName}}</strong>`, {{
                  sticky: true,
                  className: 'glass-card text-xs text-white px-2 py-1 rounded shadow'
                }});

                layer.on('mouseover', function() {{
                  layer.setStyle({{
                    weight: 3,
                    color: '#1e1b4b',
                    fillColor: '#6366f1',
                    fillOpacity: 0.22
                  }});
                }});

                layer.on('mouseout', function() {{
                  voivodeshipGeoJsonLayer.resetStyle(layer);
                }});

                layer.on('click', function() {{
                  const filterSel = document.getElementById('voivodeshipFilter');
                  if (filterSel) {{
                    for (let i = 0; i < filterSel.options.length; i++) {{
                      if (filterSel.options[i].value.toLowerCase() === wojName.toLowerCase()) {{
                        filterSel.selectedIndex = i;
                        break;
                      }}
                    }}
                    onVoivodeshipChange();
                  }}
                  map.fitBounds(layer.getBounds(), {{ padding: [15, 15], maxZoom: 8 }});
                  document.getElementById('mapZoomBadge').textContent = `Woj. ${{wojName}}`;
                }});
              }}
            }}
          }}).addTo(map);
        }}

        setTimeout(() => {{
          if (map) map.invalidateSize();
        }}, 250);
      }} catch (err) {{
        console.error('Błąd inicjalizacji mapy Leaflet:', err);
      }}
    }}

    function resetMapToPoland() {{
      if (!map) return;
      lastFlyToTeryt = '0000';
      map.flyTo([52.0693, 19.4803], 6, {{ duration: 1.2 }});

      if (countyMarker) {{
        map.removeLayer(countyMarker);
        countyMarker = null;
      }}

      if (selectedCountyLayer) {{
        map.removeLayer(selectedCountyLayer);
        selectedCountyLayer = null;
      }}

      document.getElementById('voivodeshipFilter').value = 'ALL';
      document.getElementById('countySearchInput').value = '';
      onVoivodeshipChange();
      selectQuickCounty('0000');

      document.getElementById('mapZoomBadge').textContent = 'Widok ogólny (Województwa)';
      document.getElementById('mapCountyCoord').textContent = 'Polska (52.07°N, 19.48°E)';
    }}

    function zoomMapToCounty(county, res) {{
      if (!map || !county) return;

      if (county.teryt === '0000') {{
        if (lastFlyToTeryt !== '0000') {{
          lastFlyToTeryt = '0000';
          map.flyTo([52.0693, 19.4803], 6, {{ duration: 1.2 }});
          if (countyMarker) {{
            map.removeLayer(countyMarker);
            countyMarker = null;
          }}
          if (selectedCountyLayer) {{
            map.removeLayer(selectedCountyLayer);
            selectedCountyLayer = null;
          }}
          document.getElementById('mapZoomBadge').textContent = 'Widok ogólny (Województwa)';
          document.getElementById('mapCountyCoord').textContent = 'Polska (52.07°N, 19.48°E)';
        }}
        return;
      }}

      const lat = county.lat || 52.0;
      const lon = county.lon || 19.0;
      const isWinnerT = res && (res.shareT > res.shareN);
      const strokeColor = isWinnerT ? '#1d4ed8' : '#b91c1c';
      const fillColor = isWinnerT ? '#2563eb' : '#dc2626';
      const winnerName = isWinnerT ? 'R. Trzaskowski' : 'K. Nawrocki';

      document.getElementById('mapZoomBadge').textContent = `Obszar: ${{county.nazwa}}`;
      document.getElementById('mapCountyCoord').textContent = `${{lat.toFixed(2)}}°N, ${{lon.toFixed(2)}}°E`;

      // 1. Zaznaczenie obszaru (poligonu granic) powiatu
      if (selectedCountyLayer) {{
        map.removeLayer(selectedCountyLayer);
        selectedCountyLayer = null;
      }}

      let matchedFeature = null;
      if (POWIATY_GEOJSON && POWIATY_GEOJSON.features) {{
        matchedFeature = POWIATY_GEOJSON.features.find(f => f.properties && f.properties.teryt === county.teryt);
      }}

      if (matchedFeature) {{
        selectedCountyLayer = L.geoJSON(matchedFeature, {{
          style: {{
            color: strokeColor,
            weight: 3.5,
            opacity: 0.95,
            fillColor: fillColor,
            fillOpacity: 0.30,
            dashArray: null
          }}
        }}).addTo(map);

        // Płynne dopasowanie widoku do dokładnego obrysu wybranego powiatu
        if (lastFlyToTeryt !== county.teryt) {{
          lastFlyToTeryt = county.teryt;
          map.fitBounds(selectedCountyLayer.getBounds(), {{
            padding: [28, 28],
            maxZoom: 12,
            animate: true,
            duration: 1.2
          }});
        }}
      }} else {{
        // Rezerwowe przybliżenie punktowe, jeśli brak geometrii
        if (lastFlyToTeryt !== county.teryt) {{
          lastFlyToTeryt = county.teryt;
          map.flyTo([lat, lon], 11, {{
            duration: 1.2,
            easeLinearity: 0.25
          }});
        }}
      }}

      // 2. Punkt (marker) w centrum powiatu z dymkiem wyników
      if (countyMarker) {{
        map.removeLayer(countyMarker);
      }}

      countyMarker = L.circleMarker([lat, lon], {{
        radius: 11,
        fillColor: fillColor,
        color: '#ffffff',
        weight: 2.5,
        opacity: 1.0,
        fillOpacity: 0.9
      }}).addTo(map);

      const popContent = `
        <div style="font-family: 'Inter', sans-serif; min-width: 175px;">
          <div style="font-weight: 800; font-size: 13px; color: #ffffff; border-bottom: 1px solid rgba(255,255,255,0.15); padding-bottom: 4px; margin-bottom: 6px;">
            ${{county.nazwa}}
          </div>
          <div style="font-size: 11px; color: #94a3b8; margin-bottom: 4px;">
            Województwo: <strong style="color: #cbd5e1;">${{county.woj}}</strong>
          </div>
          <div style="font-size: 11px; margin-bottom: 2px;">
            Trzaskowski: <strong style="color: #60a5fa;">${{res ? res.shareT.toFixed(1) : '-'}}%</strong>
          </div>
          <div style="font-size: 11px; margin-bottom: 6px;">
            Nawrocki: <strong style="color: #f87171;">${{res ? res.shareN.toFixed(1) : '-'}}%</strong>
          </div>
          <div style="font-size: 10px; font-weight: 700; color: ${{isWinnerT ? '#60a5fa' : '#f87171'}}; background: rgba(255,255,255,0.06); padding: 3px 6px; border-radius: 6px; text-align: center;">
            Wygrywa: ${{winnerName}}
          </div>
        </div>
      `;
      countyMarker.bindPopup(popContent).openPopup();
    }}

    function populateVoivodeships() {{
      const voivs = Array.from(new Set(POWIATY.map(p => p.woj))).filter(w => w !== 'CAŁY KRAJ').sort();
      const sel = document.getElementById('voivodeshipFilter');
      voivs.forEach(v => {{
        const opt = document.createElement('option');
        opt.value = v;
        opt.textContent = v;
        sel.appendChild(opt);
      }});
    }}

    function populateCountiesDropdown(list) {{
      const sel = document.getElementById('countySelect');
      sel.innerHTML = '';
      list.forEach(p => {{
        const opt = document.createElement('option');
        opt.value = p.teryt;
        opt.textContent = `${{p.nazwa}} (${{p.woj}})`;
        if (p.teryt === currentCounty.teryt) opt.selected = true;
        sel.appendChild(opt);
      }});
    }}

    function onVoivodeshipChange() {{
      const v = document.getElementById('voivodeshipFilter').value;
      const q = document.getElementById('countySearchInput').value.toLowerCase().trim();
      let filtered = POWIATY;
      if (v !== 'ALL') {{
        filtered = filtered.filter(p => p.woj === v || p.teryt === '0000');
      }}
      if (q) {{
        filtered = filtered.filter(p => p.nazwa.toLowerCase().includes(q) || p.teryt.includes(q));
      }}
      populateCountiesDropdown(filtered);
    }}

    function filterCountyDropdown() {{
      onVoivodeshipChange();
      const q = document.getElementById('countySearchInput').value.toLowerCase().trim();
      const sel = document.getElementById('countySelect');
      if (q.length >= 3 && sel && sel.options.length > 0) {{
        const exact = POWIATY.find(p => p.nazwa.toLowerCase() === q && p.teryt !== '0000');
        if (exact) {{
          onCountySelected(exact.teryt);
        }}
      }}
    }}

    function selectFirstFilteredCounty() {{
      const sel = document.getElementById('countySelect');
      if (sel && sel.options.length > 0) {{
        let chosenTeryt = sel.options[0].value;
        if (chosenTeryt === '0000' && sel.options.length > 1) {{
          chosenTeryt = sel.options[1].value;
        }}
        onCountySelected(chosenTeryt);
      }}
    }}

    function selectQuickCounty(teryt) {{
      const found = POWIATY.find(p => p.teryt === teryt);
      if (found) {{
        currentCounty = found;
        document.getElementById('countySelect').value = teryt;
        updateSimulation();
      }}
    }}

    function onCountySelected(teryt) {{
      const found = POWIATY.find(p => p.teryt === teryt);
      if (found) {{
        currentCounty = found;
        const sel = document.getElementById('countySelect');
        if (sel) sel.value = teryt;
        updateSimulation();
      }}
    }}

    // Presets
    function setPresetMode(mode) {{
      const pSlider = document.getElementById('sliderPenalty');
      const bSlider = document.getElementById('sliderBeta');
      const aSlider = document.getElementById('sliderAlienation');
      const label = document.getElementById('activePresetLabel');

      document.getElementById('btnModeInst').className = 'px-3 py-1.5 text-xs font-semibold rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 transition flex items-center gap-1';
      document.getElementById('btnModePure').className = 'px-3 py-1.5 text-xs font-semibold rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 transition flex items-center gap-1';

      if (mode === 'inst') {{
        pSlider.value = 0.20;
        bSlider.value = 2.85;
        aSlider.value = 0.92;
        label.textContent = 'Tryb Przestrzenno-Instytucjonalny (Spatial-Institutional)';
        document.getElementById('btnModeInst').className = 'px-3 py-1.5 text-xs font-semibold rounded-lg bg-blue-600 text-white shadow transition flex items-center gap-1';
      }} else if (mode === 'pure') {{
        pSlider.value = 0.00;
        bSlider.value = 2.85;
        aSlider.value = 0.92;
        label.textContent = 'Model Przestrzenny (Spatial Voting)';
        document.getElementById('btnModePure').className = 'px-3 py-1.5 text-xs font-semibold rounded-lg bg-blue-600 text-white shadow transition flex items-center gap-1';
      }}
      onParamChange();
    }}

    function onParamChange() {{
      document.getElementById('valPenalty').textContent = parseFloat(document.getElementById('sliderPenalty').value).toFixed(2);
      document.getElementById('valBeta').textContent = parseFloat(document.getElementById('sliderBeta').value).toFixed(2);
      document.getElementById('valAlienation').textContent = parseFloat(document.getElementById('sliderAlienation').value).toFixed(2);
      updateSimulation();
    }}

    // GŁÓWNA KALKULACJA SPATIAL VOTING (Identyczna jak w Pythonie)
    function calculateSimulation() {{
      const penalty = parseFloat(document.getElementById('sliderPenalty').value);
      const beta = parseFloat(document.getElementById('sliderBeta').value);
      const alienationThresh = parseFloat(document.getElementById('sliderAlienation').value);

      const baseW = [0.30, 0.50, 0.20];
      const u_i = currentCounty.urb_z;
      const un_i = currentCounty.unemp_z;
      const d_i = currentCounty.doch_z;

      // Wagi lokalne z mikro-kondycjonowaniem
      let w_loc = [
        Math.max(0.12, baseW[0] + 0.07 * un_i - 0.04 * u_i),
        Math.max(0.15, baseW[1] + 0.08 * u_i - 0.05 * un_i),
        Math.max(0.10, baseW[2] + 0.04 * un_i - 0.03 * d_i)
      ];
      const sumW = w_loc[0] + w_loc[1] + w_loc[2];
      w_loc = [w_loc[0] / sumW, w_loc[1] / sumW, w_loc[2] / sumW];

      const posT = CANDIDATES[FINALIST_T];
      const posN = CANDIDATES[FINALIST_N];

      let vT = currentCounty.r1[FINALIST_T] || 0;
      let vN = currentCounty.r1[FINALIST_N] || 0;

      const transfers = [];

      for (const [cand, pos] of Object.entries(CANDIDATES)) {{
        if (cand === FINALIST_T || cand === FINALIST_N) continue;

        const votes = currentCounty.r1[cand] || 0;

        // Odległość euklidesowa ważona
        const dT = Math.sqrt(
          w_loc[0] * Math.pow(pos.x - posT.x, 2) +
          w_loc[1] * Math.pow(pos.y - posT.y, 2) +
          w_loc[2] * Math.pow(pos.z - posT.z, 2)
        );

        const dN = Math.sqrt(
          w_loc[0] * Math.pow(pos.x - posN.x, 2) +
          w_loc[1] * Math.pow(pos.y - posN.y, 2) +
          w_loc[2] * Math.pow(pos.z - posN.z, 2)
        );

        const dAbs = alienationThresh + 0.15 * Math.min(dT, dN);
        const penaltyT = penalty * pos.z;

        const uT = -beta * (dT + penaltyT);
        const uN = -beta * dN;
        const uAbs = -beta * dAbs;

        // Softmax
        const maxU = Math.max(uT, uN, uAbs);
        const expT = Math.exp(uT - maxU);
        const expN = Math.exp(uN - maxU);
        const expAbs = Math.exp(uAbs - maxU);
        const sumExp = expT + expN + expAbs;

        const pT = expT / sumExp;
        const pN = expN / sumExp;
        const pAbs = expAbs / sumExp;

        vT += votes * pT;
        vN += votes * pN;

        transfers.push({{
          cand: cand,
          r1: votes,
          dT: dT,
          dN: dN,
          pT: pT * 100,
          pN: pN * 100,
          pAbs: pAbs * 100,
          addedT: votes * pT,
          addedN: votes * pN
        }});
      }}

      const totalValid = vT + vN;
      const shareT = (vT / totalValid) * 100;
      const shareN = (vN / totalValid) * 100;

      return {{
        w_loc: w_loc,
        shareT: shareT,
        shareN: shareN,
        transfers: transfers
      }};
    }}

    function updateSimulation() {{
      const res = calculateSimulation();

      // Aktualizacja nagłówka powiatu
      document.getElementById('currentCountyName').textContent = currentCounty.nazwa;
      document.getElementById('currentCountyMeta').textContent = 
        `TERYT: ${{currentCounty.teryt}} • Województwo: ${{currentCounty.woj}} • Szac. wyborcy: ${{currentCounty.waga.toLocaleString('pl-PL')}}`;

      // Aktualizacja wskaźników BDL
      document.getElementById('statUnemp').textContent = `${{currentCounty.unemp}}%`;
      document.getElementById('statUrb').textContent = `${{currentCounty.urb}}%`;
      document.getElementById('statWynag').textContent = `${{currentCounty.wynag.toLocaleString('pl-PL')}} PLN`;
      document.getElementById('statDoch').textContent = `${{currentCounty.doch.toLocaleString('pl-PL')}} PLN`;

      // Wagi lokalne
      const wG = Math.round(res.w_loc[0] * 100);
      const wK = Math.round(res.w_loc[1] * 100);
      const wA = Math.round(res.w_loc[2] * 100);

      document.getElementById('weightGosp').textContent = `${{wG}}%`;
      document.getElementById('barWeightGosp').style.width = `${{wG}}%`;
      document.getElementById('weightKult').textContent = `${{wK}}%`;
      document.getElementById('barWeightKult').style.width = `${{wK}}%`;
      document.getElementById('weightAnty').textContent = `${{wA}}%`;
      document.getElementById('barWeightAnty').style.width = `${{wA}}%`;

      // Wyniki
      const sT = res.shareT;
      const sN = res.shareN;

      document.getElementById('scoreTrzaskowski').textContent = `${{sT.toFixed(1)}}%`;
      document.getElementById('scoreNawrocki').textContent = `${{sN.toFixed(1)}}%`;
      document.getElementById('barTrzaskowski').style.width = `${{sT}}%`;
      document.getElementById('barNawrocki').style.width = `${{sN}}%`;

      const diff = Math.abs(sN - sT).toFixed(1);
      document.getElementById('leadMargin').textContent = `${{diff}} p.p.`;

      const winnerBadge = document.getElementById('winnerBadge');
      if (sN > sT) {{
        winnerBadge.textContent = 'Zwycięża: K. Nawrocki';
        winnerBadge.className = 'px-3 py-1 rounded-xl bg-red-600/20 text-red-400 border border-red-500/30 text-xs font-bold uppercase tracking-wider glow-red';
      }} else {{
        winnerBadge.textContent = 'Zwycięża: R. Trzaskowski';
        winnerBadge.className = 'px-3 py-1 rounded-xl bg-blue-600/20 text-blue-400 border border-blue-500/30 text-xs font-bold uppercase tracking-wider glow-blue';
      }}

      // I tura & delty
      const r1T = currentCounty.r1[FINALIST_T] || 0;
      const r1N = currentCounty.r1[FINALIST_N] || 0;
      const delT = (sT - r1T).toFixed(1);
      const delN = (sN - r1N).toFixed(1);

      document.getElementById('r1Trzask').textContent = `${{r1T.toFixed(1)}}%`;
      document.getElementById('r1Nawroc').textContent = `${{r1N.toFixed(1)}}%`;
      document.getElementById('deltaTrzask').textContent = `${{delT >= 0 ? '+' : ''}}${{delT}} p.p.`;
      document.getElementById('deltaNawroc').textContent = `${{delN >= 0 ? '+' : ''}}${{delN}} p.p.`;

      // Tabela transferów
      const tbody = document.getElementById('transferTableBody');
      tbody.innerHTML = '';
      res.transfers.sort((a, b) => b.r1 - a.r1).forEach(tr => {{
        const row = document.createElement('tr');
        row.className = 'hover:bg-slate-800/40 transition';
        row.innerHTML = `
          <td class="p-2 font-sans font-medium text-slate-200">${{tr.cand}}</td>
          <td class="p-2 text-right text-slate-400">${{tr.r1.toFixed(1)}}%</td>
          <td class="p-2 text-center text-blue-300 font-bold bg-blue-950/20">${{tr.pT.toFixed(1)}}%</td>
          <td class="p-2 text-center text-red-300 font-bold bg-red-950/20">${{tr.pN.toFixed(1)}}%</td>
          <td class="p-2 text-center text-slate-400 font-sans">${{tr.pAbs.toFixed(1)}}%</td>
        `;
        tbody.appendChild(row);
      }});

      // Aktualizacja mapy Polski i przybliżenie do powiatu
      zoomMapToCounty(currentCounty, res);

      // Odświeżenie wielkości sfer na wykresie 3D
      update3DSpheres();
    }}

    // 3D PLOTLY RENDER
    function render3DPlot() {{
      const x = [], y = [], z = [], text = [], colors = [], sizes = [];

      for (const [cand, pos] of Object.entries(CANDIDATES)) {{
        x.push(pos.x);
        y.push(pos.y);
        z.push(pos.z);
        colors.push(pos.color);

        const r1Val = currentCounty.r1[cand] || 1.0;
        sizes.push(Math.max(14, Math.min(44, 12 + r1Val * 0.85)));

        text.push(`<b>${{cand}}</b><br>Ugrupowanie: ${{pos.party}}<br>Gospodarka (X): ${{pos.x}}<br>Światopogląd (Y): ${{pos.y}}<br>Relacja do władzy (Z): ${{pos.z}}<br>Poparcie I Tura: ${{r1Val.toFixed(1)}}%`);
      }}

      // Główny scatter kandydatów
      const traceCandidates = {{
        type: 'scatter3d',
        mode: 'markers+text',
        x: x,
        y: y,
        z: z,
        text: Object.keys(CANDIDATES).map(c => c.split(' ').pop()), // nazwisko
        textposition: 'top center',
        textfont: {{
          family: 'Inter, sans-serif',
          size: 11,
          color: '#ffffff'
        }},
        hoverinfo: 'text',
        hovertext: text,
        marker: {{
          size: sizes,
          color: colors,
          opacity: 0.95,
          line: {{
            color: '#ffffff',
            width: 1.5
          }}
        }},
        name: 'Kandydaci'
      }};

      // Wektory połączeń od kandydatów odpadających do finalistów
      const posT = CANDIDATES[FINALIST_T];
      const posN = CANDIDATES[FINALIST_N];
      const lineX = [], lineY = [], lineZ = [];

      for (const [cand, pos] of Object.entries(CANDIDATES)) {{
        if (cand === FINALIST_T || cand === FINALIST_N) continue;
        // Linia do T
        lineX.push(pos.x, posT.x, null);
        lineY.push(pos.y, posT.y, null);
        lineZ.push(pos.z, posT.z, null);
        // Linia do N
        lineX.push(pos.x, posN.x, null);
        lineY.push(pos.y, posN.y, null);
        lineZ.push(pos.z, posN.z, null);
      }}

      const traceVectors = {{
        type: 'scatter3d',
        mode: 'lines',
        x: lineX,
        y: lineY,
        z: lineZ,
        line: {{
          color: 'rgba(148, 163, 184, 0.25)',
          width: 1.5,
          dash: 'dot'
        }},
        hoverinfo: 'none',
        name: 'Relacje Odległości'
      }};

      const layout = {{
        paper_bgcolor: 'rgba(0,0,0,0)',
        plot_bgcolor: 'rgba(0,0,0,0)',
        margin: {{ l: 0, r: 0, b: 0, t: 0 }},
        showlegend: false,
        scene: {{
          xaxis: {{
            title: {{ text: 'Gospodarka', font: {{ size: 10, color: '#34d399' }} }},
            range: [-1.05, 1.05],
            dtick: 0.2,
            tick0: 0.0,
            tickmode: 'linear',
            tickformat: '.1f',
            tickfont: {{ size: 9, color: '#94a3b8' }},
            backgroundcolor: 'rgba(15, 23, 42, 0.6)',
            gridcolor: 'rgba(255, 255, 255, 0.08)',
            zerolinecolor: 'rgba(52, 211, 153, 0.5)'
          }},
          yaxis: {{
            title: {{ text: 'Światopogląd', font: {{ size: 10, color: '#22d3ee' }} }},
            range: [-1.05, 1.05],
            dtick: 0.2,
            tick0: 0.0,
            tickmode: 'linear',
            tickformat: '.1f',
            tickfont: {{ size: 9, color: '#94a3b8' }},
            backgroundcolor: 'rgba(15, 23, 42, 0.6)',
            gridcolor: 'rgba(255, 255, 255, 0.08)',
            zerolinecolor: 'rgba(34, 211, 238, 0.5)'
          }},
          zaxis: {{
            title: {{ text: 'Relacja do władzy', font: {{ size: 10, color: '#fb7185' }} }},
            range: [-0.02, 1.02],
            dtick: 0.2,
            tick0: 0.0,
            tickmode: 'linear',
            tickformat: '.1f',
            tickfont: {{ size: 9, color: '#94a3b8' }},
            backgroundcolor: 'rgba(15, 23, 42, 0.6)',
            gridcolor: 'rgba(255, 255, 255, 0.08)',
            zerolinecolor: 'rgba(251, 113, 133, 0.5)'
          }},
          camera: {{
            eye: {{ x: 1.25, y: -1.35, z: 0.95 }}
          }}
        }}
      }};

      Plotly.newPlot('plot3d', [traceVectors, traceCandidates], layout, {{
        responsive: true,
        displayModeBar: false
      }});

      plotInitialized = true;
    }}

    function update3DSpheres() {{
      if (!plotInitialized) return;
      const sizes = [];
      const text = [];

      for (const [cand, pos] of Object.entries(CANDIDATES)) {{
        const r1Val = currentCounty.r1[cand] || 1.0;
        sizes.push(Math.max(14, Math.min(44, 12 + r1Val * 0.85)));
        text.push(`<b>${{cand}}</b><br>Powiat: ${{currentCounty.nazwa}}<br>Poparcie I Tura: <b>${{r1Val.toFixed(1)}}%</b><br>Gospodarka: ${{pos.x}}<br>Światopogląd: ${{pos.y}}<br>Relacja do władzy: ${{pos.z}}`);
      }}

      Plotly.restyle('plot3d', {{
        'marker.size': [sizes],
        hovertext: [text]
      }}, [1]);
    }}

    let currentViewMode = '3d';

    function getProjectedCoordinates(mode) {{
      const candX = [], candY = [], candZ = [];
      const lineX = [], lineY = [], lineZ = [];
      const posT = CANDIDATES[FINALIST_T];
      const posN = CANDIDATES[FINALIST_N];

      for (const [cand, pos] of Object.entries(CANDIDATES)) {{
        let px = pos.x, py = pos.y, pz = pos.z;
        if (mode === '2d-xy') {{ pz = 0; }}
        else if (mode === '2d-xz') {{ py = 0; }}
        else if (mode === '2d-yz') {{ px = 0; }}
        else if (mode === '1d-x') {{ py = 0; pz = 0; }}
        else if (mode === '1d-y') {{ px = 0; pz = 0; }}
        else if (mode === '1d-z') {{ px = 0; py = 0; }}

        candX.push(px);
        candY.push(py);
        candZ.push(pz);
      }}

      // Finaliści
      let tx = posT.x, ty = posT.y, tz = posT.z;
      let nx = posN.x, ny = posN.y, nz = posN.z;
      if (mode === '2d-xy') {{ tz = 0; nz = 0; }}
      else if (mode === '2d-xz') {{ ty = 0; ny = 0; }}
      else if (mode === '2d-yz') {{ tx = 0; nx = 0; }}
      else if (mode === '1d-x') {{ ty = 0; tz = 0; ny = 0; nz = 0; }}
      else if (mode === '1d-y') {{ tx = 0; tz = 0; nx = 0; nz = 0; }}
      else if (mode === '1d-z') {{ tx = 0; ty = 0; nx = 0; ny = 0; }}

      for (const [cand, pos] of Object.entries(CANDIDATES)) {{
        if (cand === FINALIST_T || cand === FINALIST_N) continue;
        let px = pos.x, py = pos.y, pz = pos.z;
        if (mode === '2d-xy') {{ pz = 0; }}
        else if (mode === '2d-xz') {{ py = 0; }}
        else if (mode === '2d-yz') {{ px = 0; }}
        else if (mode === '1d-x') {{ py = 0; pz = 0; }}
        else if (mode === '1d-y') {{ px = 0; pz = 0; }}
        else if (mode === '1d-z') {{ px = 0; py = 0; }}

        lineX.push(px, tx, null);
        lineY.push(py, ty, null);
        lineZ.push(pz, tz, null);

        lineX.push(px, nx, null);
        lineY.push(py, ny, null);
        lineZ.push(pz, nz, null);
      }}

      return {{ candX, candY, candZ, lineX, lineY, lineZ }};
    }}

    // Zmiana perspektywy / rzutu (Wszystkie 3D, 2 Osie, 1 Oś)
    function setViewMode(mode) {{
      currentViewMode = mode;
      let eye = {{ x: 1.25, y: -1.35, z: 0.95 }};
      let up = {{ x: 0, y: 0, z: 1 }};
      let visX = true, visY = true, visZ = true;

      const btn3D = document.getElementById('btnView3D');
      const sel2D = document.getElementById('select2D');
      const sel1D = document.getElementById('select1D');
      const boxX = document.getElementById('axisBoxX');
      const boxY = document.getElementById('axisBoxY');
      const boxZ = document.getElementById('axisBoxZ');

      if (mode === '3d') {{
        eye = {{ x: 1.25, y: -1.35, z: 0.95 }};
        up = {{ x: 0, y: 0, z: 1 }};
        visX = true; visY = true; visZ = true;
        btn3D.className = 'px-2.5 py-1.5 rounded-lg bg-blue-600 text-white font-semibold text-xs shadow transition flex items-center gap-1';
        sel2D.value = '';
        sel1D.value = '';
      }} 
      // --- 2 OSIE ---
      else if (mode === '2d-xy') {{
        // Tylko X i Y (Gospodarka x Światopogląd)
        eye = {{ x: 0.0001, y: 0.0001, z: 2.2 }};
        up = {{ x: 0, y: 1, z: 0 }};
        visX = true; visY = true; visZ = false;
        btn3D.className = 'px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 font-semibold text-xs transition flex items-center gap-1';
        sel1D.value = '';
      }} else if (mode === '2d-xz') {{
        // Tylko X i Z (Gospodarka x Antysystem)
        eye = {{ x: 0.0001, y: -2.3, z: 0.0001 }};
        up = {{ x: 0, y: 0, z: 1 }};
        visX = true; visY = false; visZ = true;
        btn3D.className = 'px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 font-semibold text-xs transition flex items-center gap-1';
        sel1D.value = '';
      }} else if (mode === '2d-yz') {{
        // Tylko Y i Z (Światopogląd x Antysystem)
        eye = {{ x: 2.3, y: 0.0001, z: 0.0001 }};
        up = {{ x: 0, y: 0, z: 1 }};
        visX = false; visY = true; visZ = true;
        btn3D.className = 'px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 font-semibold text-xs transition flex items-center gap-1';
        sel1D.value = '';
      }}
      // --- 1 OŚ ---
      else if (mode === '1d-x') {{
        // Tylko X (Gospodarka)
        eye = {{ x: 0.0001, y: -2.5, z: 0.0001 }};
        up = {{ x: 0, y: 0, z: 1 }};
        visX = true; visY = false; visZ = false;
        btn3D.className = 'px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 font-semibold text-xs transition flex items-center gap-1';
        sel2D.value = '';
      }} else if (mode === '1d-y') {{
        // Tylko Y (Światopogląd)
        eye = {{ x: 2.5, y: 0.0001, z: 0.0001 }};
        up = {{ x: 0, y: 0, z: 1 }};
        visX = false; visY = true; visZ = false;
        btn3D.className = 'px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 font-semibold text-xs transition flex items-center gap-1';
        sel2D.value = '';
      }} else if (mode === '1d-z') {{
        // Tylko Z (Antysystem)
        eye = {{ x: 1.8, y: -1.8, z: 0.0001 }};
        up = {{ x: 0, y: 0, z: 1 }};
        visX = false; visY = false; visZ = true;
        btn3D.className = 'px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 font-semibold text-xs transition flex items-center gap-1';
        sel2D.value = '';
      }}

      // Podświetlenie aktywnych osi w panelu legendy
      if (boxX) boxX.className = visX 
        ? "relative group cursor-help p-1.5 rounded-lg bg-emerald-950/40 border border-emerald-500/60 ring-1 ring-emerald-500/40 transition opacity-100" 
        : "relative group cursor-help p-1.5 rounded-lg bg-slate-900/30 border border-slate-800/40 transition opacity-25";

      if (boxY) boxY.className = visY 
        ? "relative group cursor-help p-1.5 rounded-lg bg-cyan-950/40 border border-cyan-500/60 ring-1 ring-cyan-500/40 transition opacity-100" 
        : "relative group cursor-help p-1.5 rounded-lg bg-slate-900/30 border border-slate-800/40 transition opacity-25";

      if (boxZ) boxZ.className = visZ 
        ? "relative group cursor-help p-1.5 rounded-lg bg-rose-950/40 border border-rose-500/60 ring-1 ring-rose-500/40 transition opacity-100" 
        : "relative group cursor-help p-1.5 rounded-lg bg-slate-900/30 border border-slate-800/40 transition opacity-25";

      const proj = getProjectedCoordinates(mode);

      // Aktualizacja widoczności osi oraz kamery w Plotly
      Plotly.relayout('plot3d', {{
        'scene.xaxis.visible': visX,
        'scene.yaxis.visible': visY,
        'scene.zaxis.visible': visZ,
        'scene.xaxis.showgrid': visX,
        'scene.yaxis.showgrid': visY,
        'scene.zaxis.showgrid': visZ,
        'scene.xaxis.showline': visX,
        'scene.yaxis.showline': visY,
        'scene.zaxis.showline': visZ,
        'scene.xaxis.dtick': 0.2,
        'scene.yaxis.dtick': 0.2,
        'scene.zaxis.dtick': 0.2,
        'scene.xaxis.tick0': 0.0,
        'scene.yaxis.tick0': 0.0,
        'scene.zaxis.tick0': 0.0,
        'scene.xaxis.tickmode': 'linear',
        'scene.yaxis.tickmode': 'linear',
        'scene.zaxis.tickmode': 'linear',
        'scene.xaxis.tickformat': '.1f',
        'scene.yaxis.tickformat': '.1f',
        'scene.zaxis.tickformat': '.1f',
        'scene.camera': {{ eye: eye, up: up }}
      }});

      // Aktualizacja rzutów współrzędnych punktów i linii
      Plotly.restyle('plot3d', {{
        x: [proj.lineX, proj.candX],
        y: [proj.lineY, proj.candY],
        z: [proj.lineZ, proj.candZ]
      }});
    }}

    // Przełączanie trybu pełnoekranowego dla widoku 3D
    function toggleFullscreen3D() {{
      const card = document.getElementById('card3d');
      const icon = document.getElementById('fsIcon');
      const text = document.getElementById('fsText');
      const btn = document.getElementById('btnFullscreen');

      const isFs = card.classList.toggle('card-fullscreen');

      if (isFs) {{
        icon.textContent = '🗗';
        text.textContent = 'Zwiń widok (ESC)';
        btn.classList.remove('bg-indigo-600', 'hover:bg-indigo-500');
        btn.classList.add('bg-rose-600', 'hover:bg-rose-500');
        document.body.style.overflow = 'hidden';
      }} else {{
        icon.textContent = '⛶';
        text.textContent = 'Pełny ekran';
        btn.classList.remove('bg-rose-600', 'hover:bg-rose-500');
        btn.classList.add('bg-indigo-600', 'hover:bg-indigo-500');
        document.body.style.overflow = '';
      }}

      // Wymuszenie dopasowania rozmiaru wykresu Plotly do całego okna
      setTimeout(() => {{
        Plotly.Plots.resize('plot3d');
        Plotly.relayout('plot3d', {{ autosize: true }});
      }}, 60);
    }}

    // Obsługa klawisza Escape do wyjścia z pełnego ekranu
    document.addEventListener('keydown', (e) => {{
      if (e.key === 'Escape') {{
        const card = document.getElementById('card3d');
        if (card && card.classList.contains('card-fullscreen')) {{
          toggleFullscreen3D();
        }}
      }}
    }});
  </script>
</body>
</html>
"""

    out_file = 'model_3d_prezydent_2025.html'
    with open(out_file, 'w', encoding='utf-8') as f:
        f.write(html_content)

    print(f"SUKCES! Wygenerowano kompletną aplikację 3D: {out_file} (rozmiar: {os.path.getsize(out_file)} bajtów)")

if __name__ == '__main__':
    generate_interactive_app()
