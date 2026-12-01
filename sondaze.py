import os
import re
import urllib.request
from datetime import datetime
import numpy as np
import pandas as pd
from bs4 import BeautifulSoup

WIKI_URL = "https://en.wikipedia.org/wiki/Opinion_polling_for_the_2025_Polish_presidential_election"

# Oficjalne wyniki PKW 2025
ELECTION_RESULTS = {
    "First_round": {
        "date": "2025-05-18",
        "Trzaskowski": 31.36,
        "Nawrocki": 29.54,
        "winner": "Trzaskowski",
        "lead": 1.82
    },
    "Second_round": {
        "date": "2025-06-01",
        "Trzaskowski": 49.11,
        "Nawrocki": 50.89,
        "winner": "Nawrocki",
        "lead": 1.78
    }
}


def load_html_content(file_name="opinion_polling.txt"):
    """Wczytuje HTML z pliku lokalnego lub pobiera bezpośrednio z Wikipedii w razie braku pliku."""
    if os.path.exists(file_name):
        with open(file_name, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    if os.path.exists("opinion_polling_2.txt"):
        with open("opinion_polling_2.txt", "r", encoding="utf-8", errors="ignore") as f:
            return f.read()

    print(f"Pobieranie danych bezpośrednio z Wikipedii: {WIKI_URL}")
    req = urllib.request.Request(WIKI_URL, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read().decode("utf-8")


def clean_str(val):
    if not val:
        return ""
    return re.sub(r"\[.*?\]", "", str(val)).strip()


def parse_num(val):
    if not val:
        return np.nan
    s = re.sub(r"\[.*?\]", "", str(val)).replace(",", ".").strip()
    match = re.search(r"\d+\.?\d*", s)
    return float(match.group()) if match else np.nan


def parse_date(date_raw, default_year=2025):
    """Konwertuje ciąg daty (np. '18 May 2025', 'Election result') na YYYY-MM-DD."""
    if not date_raw:
        return ""
    date_clean = clean_str(date_raw).lower()
    if "election" in date_clean:
        return "Dzień wyborów"

    months = {
        "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
        "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12
    }

    year_match = re.search(r"\b(2024|2025)\b", date_clean)
    year = int(year_match.group(1)) if year_match else default_year

    month_match = re.search(r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)", date_clean)
    if not month_match:
        return date_clean
    month = months[month_match.group(1)]

    day_matches = re.findall(r"\b\d{1,2}\b", date_clean.replace(str(year), ""))
    if not day_matches:
        return date_clean
    day = int(day_matches[-1])

    return f"{year:04d}-{month:02d}-{day:02d}"


def extract_firm_and_type(raw_name):
    clean = clean_str(raw_name)
    lower = clean.lower()

    if "election result" in lower or "presidential election" in lower:
        return "PKW", "Wynik oficjalny", clean

    # Pracownia
    if "ipsos" in lower:
        firm = "Ipsos"
    elif "ogb" in lower:
        firm = "OGB"
    else:
        firm = clean.split("/")[0].strip()

    # Typ badania
    if "2nd late poll" in lower or "2ndlate poll" in lower:
        poll_type = "2nd Late poll"
    elif "late poll" in lower:
        poll_type = "Late poll"
    elif "1st roundexit poll" in lower or "1st round exit poll" in lower:
        poll_type = "Exit poll (I tura - badanie II tury)"
    elif "exit poll" in lower:
        poll_type = "Exit poll"
    else:
        poll_type = "Sondaż"

    return firm, poll_type, clean


def process_round_exit_polls(tbody, round_key):
    cfg = ELECTION_RESULTS[round_key]
    rows = []

    for tr in tbody.find_all("tr"):
        txt = tr.get_text().lower()
        if not ("exit poll" in txt or "late poll" in txt or "election result" in txt):
            continue

        cells = [td.get_text(strip=True) for td in tr.find_all(["th", "td"])]
        if len(cells) < 5:
            continue

        firm_raw = cells[0]
        date_raw = cells[1]
        sample_raw = cells[2]
        nawr_raw = cells[3]
        trzask_raw = cells[4]
        lead_raw = cells[-1]

        firm, poll_type, full_name = extract_firm_and_type(firm_raw)
        parsed_dt = cfg["date"] if "wynik" in poll_type.lower() else parse_date(date_raw)

        val_t = parse_num(trzask_raw)
        val_n = parse_num(nawr_raw)
        val_lead = parse_num(lead_raw)
        if pd.isna(val_lead) and not pd.isna(val_t) and not pd.isna(val_n):
            val_lead = round(abs(val_t - val_n), 2)

        if val_t > val_n:
            winner_poll = "Trzaskowski"
        elif val_n > val_t:
            winner_poll = "Nawrocki"
        else:
            winner_poll = "Remis"

        err_t = round(val_t - cfg["Trzaskowski"], 4) if "wynik" not in poll_type.lower() else 0.0
        err_n = round(val_n - cfg["Nawrocki"], 4) if "wynik" not in poll_type.lower() else 0.0
        mae = round((abs(err_t) + abs(err_n)) / 2, 4)

        correct_winner = (winner_poll == cfg["winner"])

        sample_clean = clean_str(sample_raw)
        if not sample_clean or sample_clean in ["—", "–", "-"]:
            sample_clean = "b.d."

        rows.append({
            "Tura": "I tura" if round_key == "First_round" else "II tura",
            "Pracownia": firm,
            "Typ_Badania": poll_type,
            "Nazwa_Badania": full_name,
            "Data": parsed_dt,
            "Wielkosc_Proby": sample_clean,
            "Sondaz_25_Wynik_Kandydata_Trzaskowski": val_t,
            "Sondaz_25_Wynik_Kandydata_Nawrocki": val_n,
            "Sondaz_25_Przewaga_Lidera": val_lead,
            "Sondaz_25_Wskazany_Zwyciezca": winner_poll,
            "Oficjalny_Wynik_Trzaskowski": cfg["Trzaskowski"],
            "Oficjalny_Wynik_Nawrocki": cfg["Nawrocki"],
            "Oficjalny_Zwyciezca": cfg["winner"],
            "Sondaz_25_Blad_Wzgledem_Wyniku_Koncowego_Trzaskowski": err_t,
            "Sondaz_25_Blad_Wzgledem_Wyniku_Koncowego_Nawrocki": err_n,
            "Sondaz_25_Sredni_Blad_Bezwzgledny_MAE": mae,
            "Sondaz_25_Trafnosc_Wskazania_Zwyciezcy": "TAK" if correct_winner else "NIE"
        })

    df = pd.DataFrame(rows)
    # Sortowanie chronologiczne: najpierw exit polle, potem late polle, na końcu oficjalny wynik PKW
    type_order = {
        "Exit poll (I tura - badanie II tury)": 1,
        "Exit poll": 2,
        "Late poll": 3,
        "2nd Late poll": 4,
        "Wynik oficjalny": 5
    }
    df["order"] = df["Typ_Badania"].map(lambda x: type_order.get(x, 99))
    df = df.sort_values(by=["order", "Data"]).drop(columns=["order"]).reset_index(drop=True)
    return df


def analyze_exit_polls(file_name="opinion_polling.txt"):
    html_content = load_html_content(file_name)
    soup = BeautifulSoup(html_content, "html.parser")

    # Tabela I tury
    table_r1 = soup.find("table", id="mwAxk")
    if not table_r1:
        print("Błąd: Nie znaleziono tabeli I tury (mwAxk)")
        return
    df_r1 = process_round_exit_polls(table_r1, "First_round")

    # Tabela II tury
    table_r2 = soup.find("table", id="mwDSA")
    if not table_r2:
        print("Błąd: Nie znaleziono tabeli II tury (mwDSA)")
        return
    df_r2 = process_round_exit_polls(table_r2, "Second_round")

    # 1. Zapis I tury
    cols_round = [
        "Data", "Pracownia", "Typ_Badania", "Nazwa_Badania", "Wielkosc_Proby",
        "Sondaz_25_Wynik_Kandydata_Trzaskowski", "Sondaz_25_Wynik_Kandydata_Nawrocki",
        "Sondaz_25_Przewaga_Lidera", "Sondaz_25_Wskazany_Zwyciezca",
        "Sondaz_25_Blad_Wzgledem_Wyniku_Koncowego_Trzaskowski",
        "Sondaz_25_Blad_Wzgledem_Wyniku_Koncowego_Nawrocki",
        "Sondaz_25_Sredni_Blad_Bezwzgledny_MAE",
        "Sondaz_25_Trafnosc_Wskazania_Zwyciezcy"
    ]
    df_r1[cols_round].to_csv("analiza_first_round.csv", index=False)
    print(f"[OK] Wygenerowano 'analiza_first_round.csv' ({len(df_r1)} badań Exit/Late Poll I tury + wynik PKW)")

    # 2. Zapis II tury
    df_r2[cols_round].to_csv("analiza_second_round.csv", index=False)
    print(f"[OK] Wygenerowano 'analiza_second_round.csv' ({len(df_r2)} badań Exit/Late Poll II tury + wynik PKW)")

    # 3. Zapis porównania pracowni i błędów (analiza_daily_average.csv)
    # Zawiera wszystkie badania sondażowe exit/late poll bez wierszy oficjalnych wyników
    df_compare = pd.concat([df_r1, df_r2], ignore_index=True)
    df_compare_polls_only = df_compare[df_compare["Typ_Badania"] != "Wynik oficjalny"].copy().reset_index(drop=True)

    cols_compare = [
        "Tura", "Pracownia", "Typ_Badania", "Data", "Wielkosc_Proby",
        "Sondaz_25_Wynik_Kandydata_Trzaskowski", "Sondaz_25_Wynik_Kandydata_Nawrocki",
        "Sondaz_25_Przewaga_Lidera", "Sondaz_25_Wskazany_Zwyciezca",
        "Oficjalny_Wynik_Trzaskowski", "Oficjalny_Wynik_Nawrocki", "Oficjalny_Zwyciezca",
        "Sondaz_25_Blad_Wzgledem_Wyniku_Koncowego_Trzaskowski",
        "Sondaz_25_Blad_Wzgledem_Wyniku_Koncowego_Nawrocki",
        "Sondaz_25_Sredni_Blad_Bezwzgledny_MAE",
        "Sondaz_25_Trafnosc_Wskazania_Zwyciezcy"
    ]
    df_compare_polls_only[cols_compare].to_csv("analiza_daily_average.csv", index=False)
    # Dodatkowy czytelny alias
    df_compare_polls_only[cols_compare].to_csv("analiza_porownanie_pracowni.csv", index=False)
    print(f"[OK] Wygenerowano 'analiza_daily_average.csv' ({len(df_compare_polls_only)} badań Exit/Late Poll - porównanie pracowni i błędów)")


if __name__ == "__main__":
    analyze_exit_polls()
