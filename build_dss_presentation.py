# -*- coding: utf-8 -*-
"""
build_dss_presentation.py
Creates a 20-slide English Data Science Summit presentation:
"Psychology, the economy and data in predicting the 2025 presidential election"
with embedded speaker notes (natural, expert-level English transcript with smooth transitions)
and exports a standalone markdown transcript (DSS_Transcript_EN.md).
"""

import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# Colors
NAVY = RGBColor(0x1B, 0x36, 0x5D)
DARK_NAVY = RGBColor(0x10, 0x22, 0x3E)
ORANGE = RGBColor(0xD9, 0x5F, 0x02)
TEAL = RGBColor(0x16, 0xA0, 0x85)
TEXT_DARK = RGBColor(0x1F, 0x29, 0x37)
TEXT_MUTED = RGBColor(0x4B, 0x55, 0x63)
LIGHT_BG = RGBColor(0xF4, 0xF7, 0xFB)
BORDER_GRAY = RGBColor(0xD1, 0xD5, 0xDB)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SOFT_ORANGE = RGBColor(0xFE, 0xF3, 0xEB)
SOFT_BLUE = RGBColor(0xEB, 0xF2, 0xFA)

FONT_MAIN = "Calibri"


def set_slide_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, section, title, slide_num, total_slides=20):
    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.10))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    # Section pill
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(0.28), Inches(3.2), Inches(0.32))
    pill.fill.solid()
    pill.fill.fore_color.rgb = SOFT_ORANGE
    pill.line.color.rgb = ORANGE
    pill.line.width = Pt(1)
    tf = pill.text_frame
    tf.word_wrap = False
    tf.margin_left = Inches(0.1)
    tf.margin_right = Inches(0.1)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.text = section.upper()
    p.font.name = FONT_MAIN
    p.font.size = Pt(10.5)
    p.font.bold = True
    p.font.color.rgb = ORANGE
    p.alignment = PP_ALIGN.CENTER

    # Title
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.66), Inches(12.1), Inches(0.6))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_top = 0
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = FONT_MAIN
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = NAVY

    # Divider line
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.26), Inches(12.133), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = BORDER_GRAY
    line.line.fill.background()

    # Footer
    ft = slide.shapes.add_textbox(Inches(0.6), Inches(7.12), Inches(9.5), Inches(0.28))
    p_ft = ft.text_frame.paragraphs[0]
    p_ft.text = "Data Science Summit  |  Psychology, the Economy & Data in Predicting the 2025 Presidential Election"
    p_ft.font.name = FONT_MAIN
    p_ft.font.size = Pt(9.5)
    p_ft.font.color.rgb = TEXT_MUTED

    pg = slide.shapes.add_textbox(Inches(11.5), Inches(7.12), Inches(1.233), Inches(0.28))
    p_pg = pg.text_frame.paragraphs[0]
    p_pg.text = f"{slide_num} / {total_slides}"
    p_pg.alignment = PP_ALIGN.RIGHT
    p_pg.font.name = FONT_MAIN
    p_pg.font.size = Pt(10)
    p_pg.font.bold = True
    p_pg.font.color.rgb = NAVY


def add_card(slide, left, top, width, height, title, bullets, accent_color=NAVY, bg_color=LIGHT_BG, title_size=15, body_size=13):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = bg_color
    card.line.color.rgb = BORDER_GRAY
    card.line.width = Pt(1)

    # Top strip
    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.08))
    strip.fill.solid()
    strip.fill.fore_color.rgb = accent_color
    strip.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.22), Inches(top + 0.18), Inches(width - 0.44), Inches(height - 0.28))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0

    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.name = FONT_MAIN
    p0.font.size = Pt(title_size)
    p0.font.bold = True
    p0.font.color.rgb = accent_color
    p0.space_after = Pt(8)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = f"•  {b}"
        p.font.name = FONT_MAIN
        p.font.size = Pt(body_size)
        p.font.color.rgb = TEXT_DARK
        p.space_after = Pt(6)
        p.line_spacing = 1.15


def add_kpi_box(slide, left, top, width, height, value, label, sublabel="", accent=ORANGE):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = WHITE
    box.line.color.rgb = accent
    box.line.width = Pt(1.8)

    tb = slide.shapes.add_textbox(Inches(left + 0.15), Inches(top + 0.15), Inches(width - 0.3), Inches(height - 0.3))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE

    p1 = tf.paragraphs[0]
    p1.text = value
    p1.alignment = PP_ALIGN.CENTER
    p1.font.name = FONT_MAIN
    p1.font.size = Pt(30)
    p1.font.bold = True
    p1.font.color.rgb = accent

    p2 = tf.add_paragraph()
    p2.text = label
    p2.alignment = PP_ALIGN.CENTER
    p2.font.name = FONT_MAIN
    p2.font.size = Pt(13)
    p2.font.bold = True
    p2.font.color.rgb = NAVY
    p2.space_before = Pt(4)

    if sublabel:
        p3 = tf.add_paragraph()
        p3.text = sublabel
        p3.alignment = PP_ALIGN.CENTER
        p3.font.name = FONT_MAIN
        p3.font.size = Pt(10.5)
        p3.font.color.rgb = TEXT_MUTED
        p3.space_before = Pt(3)


def add_styled_table(slide, left, top, width, height, headers, rows, col_widths=None):
    table_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    table = table_shape.table
    if col_widths:
        for i, w in enumerate(col_widths):
            table.columns[i].width = Inches(w)

    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = FONT_MAIN
        p.font.size = Pt(12.5)
        p.font.bold = True
        p.font.color.rgb = WHITE

    for i, row in enumerate(rows):
        bg = WHITE if i % 2 == 0 else LIGHT_BG
        for j, val in enumerate(row):
            cell = table.cell(i + 1, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT_MAIN
            p.font.size = Pt(11.5)
            p.font.bold = (j == 0 or j == 1)
            p.font.color.rgb = ORANGE if j == 1 else TEXT_DARK


def set_notes(slide, text):
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = text.strip()


def build_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    transcripts = []

    def record(num, title, note):
        set_notes(prs.slides[-1], note)
        transcripts.append((num, title, note.strip()))

    # =========================================================================
    # SLIDE 1: TITLE SLIDE
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, DARK_NAVY)

    # Decorative accent bar
    bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.7), Inches(1.4), Inches(0.10))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ORANGE
    bar.line.fill.background()

    tag = s1.shapes.add_textbox(Inches(0.8), Inches(1.2), Inches(8.0), Inches(0.4))
    p = tag.text_frame.paragraphs[0]
    p.text = "DATA SCIENCE SUMMIT"
    p.font.name = FONT_MAIN
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = ORANGE

    tb = s1.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(11.5), Inches(2.2))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Psychology, the economy and data\nin predicting the 2025 presidential election"
    p.font.name = FONT_MAIN
    p.font.size = Pt(40)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.line_spacing = 1.15

    sub = s1.shapes.add_textbox(Inches(0.8), Inches(4.35), Inches(10.5), Inches(0.8))
    p_sub = sub.text_frame.paragraphs[0]
    p_sub.text = "County-level machine learning & spatial-institutional modeling across 380 Polish powiats"
    p_sub.font.name = FONT_MAIN
    p_sub.font.size = Pt(18)
    p_sub.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    auth = s1.shapes.add_textbox(Inches(0.8), Inches(5.65), Inches(8.0), Inches(1.0))
    tf_a = auth.text_frame
    p_a1 = tf_a.paragraphs[0]
    p_a1.text = "Mateusz Grencel"
    p_a1.font.name = FONT_MAIN
    p_a1.font.size = Pt(20)
    p_a1.font.bold = True
    p_a1.font.color.rgb = WHITE
    p_a2 = tf_a.add_paragraph()
    p_a2.text = "mgrencel@cdv.edu.pl  |  cdv.pl"
    p_a2.font.name = FONT_MAIN
    p_a2.font.size = Pt(14)
    p_a2.font.color.rgb = ORANGE

    record(1, "Title Slide", """
Hello everyone, and thank you for joining me today at Data Science Summit.
My name is Mateusz Grencel, and today I want to share a project that combines machine learning, economics, and political psychology to answer a deceptively difficult question: how do we predict the 2025 Polish presidential election—not just at the national level, but across all 380 Polish counties?

Most election forecasts stop at national polling averages. In this talk, I’ll walk you through how we built a 35-year spatial-temporal dataset, why a gradient-boosted tree model worked remarkably well for Round 1, and why Round 2 required us to go beyond pure ML and bring in spatial voting theory and voter psychology. Let’s start with why this problem is so challenging.
""")

    # =========================================================================
    # SLIDE 2: THE CHALLENGE & RESEARCH QUESTION
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "01 | Problem Statement", "Why National Polls Are Not Enough", 2)

    add_kpi_box(s2, 0.6, 1.65, 2.8, 1.85, "380", "Polish Counties (Powiats)", "314 land counties + 66 cities", NAVY)
    add_kpi_box(s2, 3.7, 1.65, 2.8, 1.85, "13", "Round 1 Candidates", "Fragmented ideological space", ORANGE)
    add_kpi_box(s2, 6.8, 1.65, 2.8, 1.85, "2 Rounds", "Two Distinct Regimes", "Choice vs. head-to-head runoff", TEAL)
    add_kpi_box(s2, 9.9, 1.65, 2.83, 1.85, "35 Years", "Historical Depth", "1990–2025 presidential cycles", NAVY)

    add_card(s2, 0.6, 3.85, 5.9, 2.9, "The Core Forecasting Challenge", [
        "National polls tell us the macro headline, but elections are decided by local turnout and regional dynamics.",
        "A 1% national shift hides massive variance between metropolitan hubs, industrial towns, and rural counties.",
        "Round 1 and Round 2 are fundamentally different mathematical problems."
    ], accent_color=NAVY)

    add_card(s2, 6.83, 3.85, 5.9, 2.9, "Our Two-Stage Approach", [
        "Round 1 (13 candidates): LightGBM + Delta Modeling anchored to national polling baselines.",
        "Round 2 (2 finalists): Spatial-Institutional Voting Model capturing ideological distance and anti-incumbent psychology.",
        "Goal: High county-level accuracy without overfitting to noisy historical artifacts."
    ], accent_color=ORANGE)

    record(2, "Why National Polls Are Not Enough", """
To set the stage, why do we even need a county-level model if we already have national polls?
National polls give us a single headline number, but Poland is not a monolith. Across 380 counties—314 rural and suburban counties plus 66 cities—voter behavior varies dramatically based on local demographics, wages, and unemployment.

On top of that, we had 13 candidates in Round 1 and a two-round system. That means we are actually solving two very different problems: first, predicting how 13 candidates split the vote in Round 1; and second, predicting how voters from 11 eliminated candidates redistribute—or stay home—in Round 2.

To solve both, we needed a rock-solid data foundation. Let’s look at the three data pillars behind this project.
""")

    # =========================================================================
    # SLIDE 3: THREE PILLARS OF DATA
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "02 | Data Architecture", "Three Pillars of Historical & Socio-Economic Data", 3)

    add_card(s3, 0.6, 1.65, 3.85, 5.1, "1. Electoral History (PKW)", [
        "All presidential elections from 1990 to 2020 (Round 1 & Round 2, except 2000).",
        "98 source files processed into 980 granular analyses.",
        "Strictly excluded non-presidential elections (parliamentary, local, EU) to avoid regime noise.",
        "Standardized 5 political blocs: Conservative Right, Liberal Center, Left, Agrarian, Anti-system."
    ], accent_color=NAVY)

    add_card(s3, 4.74, 1.65, 3.85, 5.1, "2. Candidates & Polling", [
        "Comprehensive database of all 66 presidential candidates (1990–2025).",
        "16 repeat candidates tracked across multiple cycles (22 repeat runs).",
        "Captured demographics, party backing, incumbency, political tenure, and home voivodeship.",
        "Pre-election national polling averages used strictly as macro anchors."
    ], accent_color=ORANGE)

    add_card(s3, 8.88, 1.65, 3.85, 5.1, "3. Economy & Society (BDL GUS)", [
        "Official county-level data from Statistics Poland (Local Data Bank).",
        "Economic: unemployment rate, long-term unemployment, gross wages, wage growth, corporate investment, local gov. revenue.",
        "Socio-demographic: 65+ share, urbanization, higher education, household size, population density, migration, housing."
    ], accent_color=TEAL)

    record(3, "Three Pillars of Historical & Socio-Economic Data", """
Our dataset rests on three pillars.
First, electoral history from the National Electoral Commission covering every presidential race from 1990 to 2020—98 files and nearly a thousand analytical tables. Importantly, we strictly excluded parliamentary and local elections because voter psychology in presidential races is uniquely personal.

Second, we built a complete profile database of all 66 candidates who ran between 1990 and 2025—tracking their age, party backing, home region, and ideological bloc.

Third, we pulled county-level economic and demographic indicators from Statistics Poland: wages, unemployment structure, entrepreneurship, urbanization, education, and age structure.

Raw vote shares alone aren’t enough, though—we also engineered domain-specific political science features.
""")

    # =========================================================================
    # SLIDE 4: POLITICAL SCIENCE INDICATORS
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "02 | Data Architecture", "Turning Political Theory into Engineered Features", 4)

    add_card(s4, 0.6, 1.65, 5.9, 2.45, "Fragmentation & Concentration", [
        "Golosov Effective Number of Candidates: measures true political competition in each county.",
        "Gini Concentration Index: captures how heavily votes cluster around top contenders vs. dispersing."
    ], accent_color=NAVY)

    add_card(s4, 6.83, 1.65, 5.9, 2.45, "Anti-Establishment & Duopoly Rejection", [
        "Duopoly Rejection Index: combined share of votes outside the two dominant parties (PO / PiS).",
        "Anti-System Strength: historical protest vote baseline (e.g., Kukiz ’15, Konfederacja)."
    ], accent_color=ORANGE)

    add_card(s4, 0.6, 4.35, 5.9, 2.45, "Orphan & Margin Dynamics", [
        "Orphan Vote Pool: total votes cast for marginal candidates (< 5%) available for Round 2 realignment.",
        "Winner’s Margin & Turnout: local mobilization capacity and competitiveness."
    ], accent_color=TEAL)

    add_card(s4, 6.83, 4.35, 5.9, 2.45, "Why This Matters for ML", [
        "Tree models struggle to infer abstract concepts like 'duopoly fatigue' from raw percentages alone.",
        "Explicit political indicators give the model structural memory across changing candidate names."
    ], accent_color=NAVY, bg_color=SOFT_BLUE)

    record(4, "Turning Political Theory into Engineered Features", """
In political science, raw vote percentages don’t tell the whole story. A county where the top two candidates get 80% behaves very differently from one where they only get 55%.
So we engineered structural indicators: the Golosov index for effective number of candidates, the Gini index for vote concentration, a Duopoly Rejection index measuring how strongly a county rejects the two main parties, and an Orphan Vote pool tracking voters who backed minor candidates.

Why does this matter for machine learning? Candidate names change every five years, but a county’s underlying appetite for anti-establishment or fragmented politics persists. These features give our model long-term structural memory.

Of course, before we could compute any of this, we had to solve a classic data engineering headache: changing administrative borders.
""")

    # =========================================================================
    # SLIDE 5: SPATIAL STANDARDIZATION (380 COUNTIES)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "03 | Data Engineering", "Spatial Standardization: The 380-County Spine", 5)

    add_card(s5, 0.6, 1.65, 5.9, 5.1, "The Territorial & Naming Challenge", [
        "Poland’s 380 modern counties (314 land + 66 city counties) were established in 1999—earlier elections used different units.",
        "10 county names are duplicated across different regions (e.g., świdnicki, bielski, grodziski, nowodworski).",
        "Inconsistent prefixes, encoding glitches, and BDL historical suffixes like '(od 2013)'."
    ], accent_color=NAVY)

    add_card(s5, 6.83, 1.65, 5.9, 3.1, "Automated Geo-Mapping Engine (geo_mapper.py)", [
        "Maps every historical record to official 4-digit TERYT GUS codes (0201–3263).",
        "Normalizes Polish diacritics, strips prefixes, and resolves duplicate names using voivodeship context."
    ], accent_color=ORANGE)

    add_kpi_box(s5, 6.83, 5.0, 2.8, 1.75, "3,040", "Panel Rows", "8 elections × 380 counties", TEAL)
    add_kpi_box(s5, 9.93, 5.0, 2.8, 1.75, "83", "Unified Features", "Electoral + BDL + Candidate", NAVY)

    record(5, "Spatial Standardization: The 380-County Spine", """
If you’ve ever worked with 35 years of public-sector data, you know the pain of shifting borders and messy naming. Poland’s current 380-county map didn’t even exist in 1990 or 1995. On top of that, ten county names appear in multiple regions—for example, there are two separate counties named Świdnicki and two named Bielski.

To fix this, we built a dedicated geo-mapping engine that normalizes text, resolves duplicate names using voivodeship context, and locks every historical observation onto official 4-digit TERYT codes.

The result is a clean spatial-temporal spine: 3,040 rows—exactly 8 presidential elections times 380 counties—with 83 unified features. Now let’s see how we split this panel for training and validation without leaking the future.
""")

    # =========================================================================
    # SLIDE 6: DATASET DESIGN & LEAKAGE PREVENTION
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "03 | Data Engineering", "Dataset Design & Strict Temporal Validation", 6)

    add_card(s6, 0.6, 1.65, 5.9, 3.25, "Temporal Split Strategy", [
        "1990–2000 (Historical Context): captures long-term regional voting traditions.",
        "2005–2020 (Training Panel): full Statistics Poland (BDL) coverage and stable party-bloc structure.",
        "Leave-Year-Out Validation: trained strictly on 2005–2015 to predict unseen 2020 Round 1 across all 380 counties."
    ], accent_color=NAVY)

    add_card(s6, 6.83, 1.65, 5.9, 3.25, "Candidate-Level Feature Engineering", [
        "Bloc Weight (kandydat_waga_w_bloku): splits bloc base when multiple candidates share an ideological lane (e.g., 0.70 / 0.30).",
        "Home Region Flag: binary indicator when a county lies in the candidate’s home voivodeship.",
        "National Poll Anchor: macro baseline used for Delta Modeling."
    ], accent_color=ORANGE)

    add_card(s6, 0.6, 5.15, 12.13, 1.65, "Zero Data Leakage Guarantee", [
        "Multicollinearity pruning applied before training; 2020 validation uses zero 2020 outcomes and zero non-presidential data."
    ], accent_color=TEAL, bg_color=SOFT_BLUE)

    record(6, "Dataset Design & Strict Temporal Validation", """
A common mistake in election modeling is random train-test splitting, which leaks national trends across counties in the same election year. Instead, we used strict temporal Leave-Year-Out validation: we trained solely on 2005 to 2015 and tested out-of-sample on the entire 2020 election across all 380 counties.

We also transformed the dataset into a long candidate-county format and added three key candidate features: a bloc weight that splits ideological support when multiple candidates compete in the same lane, a home-region bonus flag, and the national polling anchor.

That polling anchor brings us directly to the core modeling trick we used for Round 1.
""")

    # =========================================================================
    # SLIDE 7: ROUND 1 ARCHITECTURE (LIGHTGBM + DELTA MODELING)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "04 | Round 1 Modeling", "LightGBM + Econometric Delta Modeling", 7)

    add_card(s7, 0.6, 1.65, 5.9, 5.1, "Why LightGBM?", [
        "Histogram-based gradient-boosted trees handle mixed continuous (wages, demographics) and categorical (political bloc, region) features efficiently.",
        "Captures non-linear interactions—for example, how urbanization interacts with candidate age or bloc.",
        "Strong regularization prevents overfitting on 380-county panels."
    ], accent_color=NAVY)

    add_card(s7, 6.83, 1.65, 5.9, 5.1, "The Secret Sauce: Delta Modeling", [
        "Instead of predicting raw county vote shares directly, the model predicts the local deviation (Delta) from the national polling baseline.",
        "Ensures macro consistency: weighted county deltas balance to zero nationwide.",
        "Post-processing applies demographic weighting and projects all 13 candidates’ county shares cleanly to 100%."
    ], accent_color=ORANGE)

    record(7, "LightGBM + Econometric Delta Modeling", """
For Round 1, we used LightGBM, which excels on tabular datasets mixing continuous economic indicators with categorical political blocs.

But here is the most important architectural choice: Delta Modeling. Rather than asking the tree model to predict raw vote shares from scratch—which can drift away from reality when a new candidate enters—we anchor every candidate to their national polling baseline and train LightGBM to predict only the local county deviation, or Delta.

Weighted across the country, those local deviations sum to zero, and a final projection normalizes all 13 candidates in every county to 100%. Let’s see how well this held up in our strict 2020 out-of-sample test.
""")

    # =========================================================================
    # SLIDE 8: ROUND 1 VALIDATION (2020 OUT-OF-SAMPLE)
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "04 | Round 1 Modeling", "Out-of-Sample Validation on 2020 Election", 8)

    add_kpi_box(s8, 0.6, 1.65, 2.8, 1.9, "0.22 pp", "MAE", "Mean Absolute Error across counties", ORANGE)
    add_kpi_box(s8, 3.7, 1.65, 2.8, 1.9, "0.34 pp", "RMSE", "Close to MAE = no extreme outliers", NAVY)
    add_kpi_box(s8, 6.8, 1.65, 2.8, 1.9, "100%", "Finalists Identified", "Correctly predicted Round 2 pair", TEAL)
    add_kpi_box(s8, 9.9, 1.65, 2.83, 1.9, "100%", "Top-6 Ranking", "Exact order of all major contenders", NAVY)

    add_card(s8, 0.6, 3.9, 12.13, 2.85, "Validation Takeaway (Trained on 2005–2015 → Tested on 2020)", [
        "Even with zero exposure to 2020 data, the model reproduced local geographic patterns across all 380 counties with sub-half-point error.",
        "The tight gap between MAE (0.22 pp) and RMSE (0.34 pp) confirms uniform stability—no catastrophic misses in major cities or rural counties.",
        "Minor rank swaps occurred only at the very bottom of the ballot (< 1% vote share)."
    ], accent_color=TEAL)

    record(8, "Out-of-Sample Validation on 2020 Election", """
Here are the results of our 2020 out-of-sample validation—remember, the model had never seen 2020.
Across all 380 counties and all candidates, we achieved a Mean Absolute Error of just 0.22 percentage points and an RMSE of 0.34 percentage points. Because RMSE is so close to MAE, we know there are no wild outlier counties blowing up the error.

It also nailed 100% of the Round 2 finalists and 100% of the Top-6 national ranking. With validation passed, we applied this exact pipeline to 2025.
""")

    # =========================================================================
    # SLIDE 9: ROUND 1 2025 RESULTS (MODEL VS ACTUAL)
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "04 | Round 1 Results", "2025 Round 1: Model Prediction vs. Actual Outcome", 9)

    s9.shapes.add_picture('_dss_charts/en_round1_results.png', Inches(0.55), Inches(1.45), width=Inches(8.5))

    add_card(s9, 9.25, 1.55, 3.5, 5.2, "Key Highlights", [
        "Trzaskowski: 31.50% predicted vs. 31.36% actual (+0.14 pp).",
        "Nawrocki: 28.50% predicted vs. 29.54% actual (-1.04 pp).",
        "Mentzen: 15.01% vs. 14.81% (+0.20 pp).",
        "Exact Top-7 order predicted; average error across all 13 candidates is minimal."
    ], accent_color=ORANGE, title_size=15, body_size=12.5)

    record(9, "2025 Round 1: Model Prediction vs. Actual Outcome", """
And here is how our Round 1 model performed on the actual 2025 election.
Rafał Trzaskowski was predicted at 31.50% and finished at 31.36%—an error of just 0.14 percentage points. Karol Nawrocki was predicted at 28.50% versus 29.54% actual, and Sławomir Mentzen at 15.01% versus 14.81% actual.

Across all 13 candidates, the model captured the exact Top-7 hierarchy and tracked even mid-tier and minor candidates within fractions of a percentage point.

So, what actually drove these predictions inside LightGBM? Let’s open the black box.
""")

    # =========================================================================
    # SLIDE 10: ROUND 1 FEATURE IMPORTANCE (PIE CHART)
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "04 | Round 1 Explainability", "What Drove Round 1? (27 Model Features)", 10)

    s10.shapes.add_picture('_dss_charts/en_pie_round1.png', Inches(0.55), Inches(1.42), width=Inches(12.2))

    record(10, "What Drove Round 1? (27 Model Features)", """
Looking at the feature importance breakdown by Gain across all 27 variables in our Round 1 model, three insights stand out.
First, while the national poll is the single largest feature at 14.6%, it accounts for less than one-sixth of total model decisions.
Second, socio-demographic indicators from Statistics Poland—like the 65+ population share, average household size, and urbanization—actually account for the largest category overall at 41.2%.
Third, economic indicators such as entrepreneurship, unemployment structure, and wages contribute another 24.4%.

In short, Round 1 is strongly anchored by demographics and local economic structure. Now, let’s turn to Round 2—where everything changes.
""")

    # =========================================================================
    # SLIDE 11: ROUND 2 CHALLENGE
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    add_header(s11, "05 | Round 2 Modeling", "The Round 2 Challenge: Decomposing Voter Transfers", 11)

    add_card(s11, 0.6, 1.65, 5.9, 5.1, "Why Round 1 ML Isn’t Enough for Round 2", [
        "11 of 13 candidates are eliminated—their voters must make a new binary or abstention choice.",
        "Historical Round 2 data is sparse (only a handful of past runoffs with different candidate pairs).",
        "Pure tree models struggle to generalize voter transfers without structural theory."
    ], accent_color=NAVY)

    add_card(s11, 6.83, 1.65, 5.9, 5.1, "3-Stream County Decomposition", [
        "In each of the 380 counties, votes for the 11 eliminated candidates split into 3 streams:",
        "1. Transfer to Rafał Trzaskowski",
        "2. Transfer to Karol Nawrocki",
        "3. Abstention (voters staying home in Round 2)",
        "We tested two competing mathematical frameworks to model these flows."
    ], accent_color=ORANGE)

    record(11, "The Round 2 Challenge: Decomposing Voter Transfers", """
Round 2 is a completely different beast. Eleven candidates are eliminated, and their voters suddenly face a binary choice—or the choice to stay home. Because presidential runoffs only happen every five years with different pairs of finalists, we don’t have enough historical runoff combinations for a pure black-box tree model to learn voter transfers reliably.

So we framed Round 2 as a 3-stream decomposition problem across all 380 counties: for each eliminated candidate, what share of their voters goes to Trzaskowski, what share goes to Nawrocki, and what share abstains?

To answer this, we built and compared two theoretical models—starting with classical spatial voting theory.
""")

    # =========================================================================
    # SLIDE 12: MODEL 1 - SPATIAL VOTING THEORY
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    add_header(s12, "05 | Round 2 — Model 1", "Spatial Voting Theory in 3D Ideological Space", 12)

    s12.shapes.add_picture('_pptx_assets/slide_41_img_1.png', Inches(0.6), Inches(1.5), width=Inches(7.35))

    add_card(s12, 8.2, 1.55, 4.53, 5.2, "Downs / Enelow-Hinich Framework", [
        "Transfers are not hardcoded—they emerge from Euclidean distance in 3D ideological space:",
        "Axis 1: Economy (Social ↔ Free Market)",
        "Axis 2: Culture (GAL-TAN: Liberal ↔ Traditional)",
        "Axis 3: Establishment vs. Anti-System",
        "Closer distance to a finalist = higher transfer probability."
    ], accent_color=NAVY, title_size=14.5, body_size=12.5)

    record(12, "Spatial Voting Theory in 3D Ideological Space", """
Our first model is rooted in classical Spatial Voting Theory, pioneered by Anthony Downs and Enelow & Hinich.
Instead of guessing or hardcoding transfer percentages, we map all 13 candidates into a 3D ideological space: economic left-to-right, cultural liberal-to-traditional, and establishment versus anti-system.

Voter transfers then fall out naturally from Euclidean geometry: the closer an eliminated candidate is to a finalist in this 3D space, the higher the probability that their voters migrate to that finalist.

It’s an elegant, mathematically principled baseline. Let’s see how well pure geometry performed.
""")

    # =========================================================================
    # SLIDE 13: MODEL 1 PERFORMANCE
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    add_header(s13, "05 | Round 2 — Model 1", "Model 1 Performance: Spatial Baseline", 13)

    add_kpi_box(s13, 0.8, 1.7, 3.6, 2.0, "2.20 pp", "MAE", "Mean Absolute Error per county", NAVY)
    add_kpi_box(s13, 4.85, 1.7, 3.6, 2.0, "2.85 pp", "RMSE", "Uniform error distribution nationwide", ORANGE)
    add_kpi_box(s13, 8.9, 1.7, 3.6, 2.0, "91.58%", "County Winner Accuracy", "348 of 380 counties called correctly", TEAL)

    add_card(s13, 0.8, 4.1, 11.7, 2.65, "Where Pure Geometry Falls Short", [
        "91.58% county accuracy is strong, but 2.20 pp MAE shows systematic bias in counties with high anti-establishment turnout.",
        "Why? Pure Euclidean distance treats both finalists symmetrically—ignoring a crucial psychological asymmetry.",
        "Voters don’t just measure policy distance; they also react to who holds executive power."
    ], accent_color=ORANGE)

    record(13, "Model 1 Performance: Spatial Baseline", """
Pure spatial geometry achieved 91.58% county-winner accuracy—correctly calling 348 out of 380 counties—with an MAE of 2.20 percentage points.

Not bad for a zero-tuning geometric model! However, when we inspected the residuals, we noticed a systematic pattern: the model underestimated transfers toward the opposition candidate in counties with a strong anti-establishment vote.

Why? Because pure geometry is symmetric. It ignores a fundamental principle of voter psychology.
""")

    # =========================================================================
    # SLIDE 14: PSYCHOLOGY & INSTITUTIONAL ASYMMETRY
    # =========================================================================
    s14 = prs.slides.add_slide(blank)
    add_header(s14, "06 | Psychology & Institutions", "The Missing Piece: Anti-Incumbent Asymmetry", 14)

    add_card(s14, 0.6, 1.65, 5.9, 5.1, "Political Psychology (Meguid 2005; Hobolt & de Vries 2016)", [
        "Anti-establishment voters (Mentzen, Braun, Maciak) do not evaluate finalists on policy alone.",
        "Because Rafał Trzaskowski represents the governing coalition, protest voters apply an institutional penalty.",
        "This creates an asymmetric outflow away from the incumbent camp toward the opposition challenger (Karol Nawrocki)."
    ], accent_color=ORANGE)

    add_card(s14, 6.83, 1.65, 5.9, 5.1, "Ecological Micro-Conditioning (BDL GUS)", [
        "Even within the same candidate’s electorate, transfers depend on local socio-economic context.",
        "A Mentzen voter in a high-unemployment rural county behaves differently from one in a booming metropolitan suburb.",
        "We condition transfer probabilities on local household size, urbanization, unemployment, and entrepreneurship."
    ], accent_color=NAVY)

    record(14, "The Missing Piece: Anti-Incumbent Asymmetry", """
In political science—specifically work by Meguid and by Hobolt & de Vries—voters who back anti-establishment candidates evaluate runoffs through an institutional lens. They don’t just ask “who is closer to my policy?”; they ask “who represents the current government?”

Because Rafał Trzaskowski represented the governing coalition, anti-system voters applied an institutional penalty, creating an asymmetric flow toward Karol Nawrocki.

At the same time, local economics matter: a protest voter in a high-unemployment county behaves differently from one in a wealthy suburb. That led us to build Model 2.
""")

    # =========================================================================
    # SLIDE 15: MODEL 2 - SPATIAL-INSTITUTIONAL MODEL
    # =========================================================================
    s15 = prs.slides.add_slide(blank)
    add_header(s15, "06 | Round 2 — Model 2", "Model 2: Spatial-Institutional Framework", 15)

    add_card(s15, 0.6, 1.7, 3.8, 4.9, "1. 3D Ideological Distance", [
        "Retains the Downsian geometric foundation across economic, cultural (GAL-TAN), and anti-system axes."
    ], accent_color=NAVY)

    add_card(s15, 4.76, 1.7, 3.8, 4.9, "2. Institutional Asymmetry", [
        "Introduces an objective incumbent-penalty parameter for anti-establishment electorates.",
        "Captures protest-voter mobilization against the governing camp."
    ], accent_color=ORANGE)

    add_card(s15, 8.92, 1.7, 3.8, 4.9, "3. BDL Micro-Conditioning", [
        "Adjusts county-level transfer rates using local economic & demographic indicators (Delta Regression).",
        "Models abstention explicitly as a 3rd choice."
    ], accent_color=TEAL)

    record(15, "Model 2: Spatial-Institutional Framework", """
Model 2—our Spatial-Institutional Model—combines all three ingredients into a single framework.
First, it keeps the 3D ideological geometry from Model 1.
Second, it adds an objective institutional asymmetry parameter that models the anti-incumbent penalty among protest voters.
Third, it uses Statistics Poland indicators to micro-condition how each county’s electorate splits between Nawrocki, Trzaskowski, and staying home.

Let’s look at the actual voter transfer matrix that this model uncovered.
""")

    # =========================================================================
    # SLIDE 16: VOTE TRANSFER MATRIX (CLEAN ENGLISH CHART)
    # =========================================================================
    s16 = prs.slides.add_slide(blank)
    add_header(s16, "06 | Round 2 — Model 2", "Voter Transfers: Round 1 → Round 2", 16)

    s16.shapes.add_picture('_dss_charts/en_vote_transfer_round2.png', Inches(0.55), Inches(1.45), width=Inches(12.2))

    record(16, "Voter Transfers: Round 1 → Round 2", """
This chart shows the model’s estimated vote transfers from all 11 eliminated candidates into Round 2.
Look at Sławomir Mentzen’s voters, who made up 15% of Round 1: 64.8% moved to Karol Nawrocki, only 13.8% to Rafał Trzaskowski, and 21.4% stayed home. Grzegorz Braun’s voters broke 78.8% for Nawrocki.

On the other side, Szymon Hołownia’s electorate transferred 58.8% to Trzaskowski and 27.4% to Nawrocki, while left-wing voters behind Adrian Zandberg and Magdalena Biejat went 65% to 71% to Trzaskowski—with roughly 20% abstaining.

Now let’s see what this institutional and psychological upgrade did to our accuracy.
""")

    # =========================================================================
    # SLIDE 17: MODEL COMPARISON (SPATIAL VS SPATIAL-INSTITUTIONAL)
    # =========================================================================
    s17 = prs.slides.add_slide(blank)
    add_header(s17, "06 | Round 2 Evaluation", "Model Comparison: Geometry vs. Psychology + Data", 17)

    add_styled_table(
        s17, 0.6, 1.65, 12.13, 2.9,
        ["Metric", "Model 1: Spatial", "Model 2: Spatial-Institutional", "Improvement"],
        [
            ["MAE (County Error)", "2.20 pp", "0.74 pp", "-66% error reduction"],
            ["RMSE (County Error)", "2.85 pp", "0.91 pp", "-68% error reduction"],
            ["County Winner Accuracy", "91.58% (348/380)", "95.00% (361/380)", "+13 counties"],
            ["R² Score (Delta Growth)", "—", "0.6404", "Strong local fit without overfitting"],
            ["National Winner", "Correct", "Correct (100%)", "Karol Nawrocki"],
        ],
        col_widths=[3.2, 2.7, 3.3, 2.93]
    )

    add_card(s17, 0.6, 4.9, 12.13, 1.85, "Why R² = 0.6404 on Delta Growth Matters", [
        "We evaluate R² on the change (Delta) between Round 1 and Round 2—eliminating artificial inflation from baseline support.",
        "Achieving 0.64 R² on pure local swing with 0.74 pp MAE proves the model captures genuine socio-psychological dynamics."
    ], accent_color=TEAL, bg_color=SOFT_BLUE)

    record(17, "Model Comparison: Geometry vs. Psychology + Data", """
The jump in performance is dramatic.
Adding institutional psychology and local economic conditioning cut our county-level MAE by two-thirds—from 2.20 percentage points down to 0.74 percentage points—and dropped RMSE from 2.85 down to 0.91.

County-winner accuracy rose from 91.58% to 95.00%, correctly calling 361 out of 380 counties and predicting the national winner, Karol Nawrocki. Even more importantly, our R-squared on the Round 1-to-Round 2 swing—stripping out the Round 1 baseline—is 0.6404, which shows strong explanatory power without overfitting.

Let’s look at which specific variables mattered most in Round 2.
""")

    # =========================================================================
    # SLIDE 18: ROUND 2 FEATURE IMPORTANCE (PIE CHART)
    # =========================================================================
    s18 = prs.slides.add_slide(blank)
    add_header(s18, "06 | Round 2 Explainability", "What Drove Round 2? (33 Model Features)", 18)

    s18.shapes.add_picture('_dss_charts/en_pie_round2.png', Inches(0.55), Inches(1.42), width=Inches(12.2))

    record(18, "What Drove Round 2? (33 Model Features)", """
Here is the feature importance breakdown across all 33 variables in Round 2.
Round 1 candidate support—led by Karol Nawrocki’s base at 15.0% and Rafał Trzaskowski’s at 6.6%—accounts for 34.9% of total Gain.

But look at the remaining 65%: socio-demographic variables like average household size and urbanization make up 31.6%, economic indicators like unemployment structure and entrepreneurship make up 27.0%, and housing and migration add 6.6%.

In other words, even in a two-person runoff, two-thirds of the local swing is explained by the underlying socio-economic fabric of each county.
""")

    # =========================================================================
    # SLIDE 19: KEY TAKEAWAYS & FUTURE WORK
    # =========================================================================
    s19 = prs.slides.add_slide(blank)
    add_header(s19, "07 | Conclusions", "Key Takeaways for Data Scientists & Next Steps", 19)

    add_card(s19, 0.6, 1.65, 5.9, 5.1, "3 Lessons from This Project", [
        "1. Domain Theory Beats Pure Black-Box: Combining LightGBM and Spatial Voting with institutional psychology cut error by 66%.",
        "2. Anchor with Delta Modeling: Predicting local deviations around a macro baseline keeps multi-candidate forecasts coherent.",
        "3. Economy + Demographics = 60%+ of Signal: Local socio-economic structure drives how national narratives land."
    ], accent_color=NAVY)

    add_card(s19, 6.83, 1.65, 5.9, 5.1, "Future Research Directions", [
        "Social Media Sentiment: real-time NLP signals from candidate campaigns and voter communities.",
        "Diaspora Modeling: incorporating political-regime effects in foreign voting districts.",
        "Dynamic Turnout Modeling: explicitly forecasting county-level turnout shocks between rounds."
    ], accent_color=ORANGE)

    record(19, "Key Takeaways for Data Scientists & Next Steps", """
To wrap up, I’d like to leave you with three practical takeaways you can apply beyond elections—whether you’re modeling customer churn, regional sales, or market share.

First, domain theory beats pure black-box ML: bringing political psychology into our spatial model cut error by 66%.
Second, Delta Modeling is a powerful pattern whenever you have reliable macro totals but noisy local segments.
Third, local socio-economic context matters: over 60% of our explanatory power came from demographic and economic indicators, not just polls.

Looking ahead, we’re exploring social media sentiment, diaspora voting patterns, and dynamic turnout modeling.
""")

    # =========================================================================
    # SLIDE 20: THANK YOU & Q&A
    # =========================================================================
    s20 = prs.slides.add_slide(blank)
    set_slide_bg(s20, DARK_NAVY)

    bar20 = s20.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(2.1), Inches(1.4), Inches(0.10))
    bar20.fill.solid()
    bar20.fill.fore_color.rgb = ORANGE
    bar20.line.fill.background()

    tb20 = s20.shapes.add_textbox(Inches(0.8), Inches(2.4), Inches(11.5), Inches(1.4))
    p20 = tb20.text_frame.paragraphs[0]
    p20.text = "Thank You! Questions & Discussion"
    p20.font.name = FONT_MAIN
    p20.font.size = Pt(42)
    p20.font.bold = True
    p20.font.color.rgb = WHITE

    sub20 = s20.shapes.add_textbox(Inches(0.8), Inches(3.85), Inches(10.5), Inches(0.9))
    p_s20 = sub20.text_frame.paragraphs[0]
    p_s20.text = "Psychology, the economy and data in predicting the 2025 presidential election"
    p_s20.font.name = FONT_MAIN
    p_s20.font.size = Pt(18)
    p_s20.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    c20 = s20.shapes.add_textbox(Inches(0.8), Inches(5.3), Inches(8.0), Inches(1.1))
    tf_c20 = c20.text_frame
    p_c1 = tf_c20.paragraphs[0]
    p_c1.text = "Mateusz Grencel"
    p_c1.font.name = FONT_MAIN
    p_c1.font.size = Pt(20)
    p_c1.font.bold = True
    p_c1.font.color.rgb = WHITE
    p_c2 = tf_c20.add_paragraph()
    p_c2.text = "mgrencel@cdv.edu.pl  |  cdv.pl"
    p_c2.font.name = FONT_MAIN
    p_c2.font.size = Pt(15)
    p_c2.font.color.rgb = ORANGE

    record(20, "Thank You & Q&A", """
Thank you very much for your attention. I’d be happy to take your questions—whether about the feature engineering, the spatial-institutional math, or how these ideas transfer to other forecasting problems.
""")

    out_pptx = "DSS_2025_Presidential_Election_Prediction.pptx"
    prs.save(out_pptx)
    print(f"Saved presentation: {out_pptx} ({len(prs.slides)} slides)")

    # Write standalone Markdown transcript
    md_lines = [
        "# Speaker Transcript — Data Science Summit",
        "**Title:** Psychology, the economy and data in predicting the 2025 presidential election",
        "**Speaker:** Mateusz Grencel (`mgrencel@cdv.edu.pl`)",
        f"**Slides:** {len(prs.slides)} (approx. 18–22 minutes)",
        "",
        "---",
        ""
    ]
    for num, title, note in transcripts:
        md_lines.append(f"## Slide {num}: {title}")
        md_lines.append("")
        md_lines.append(note)
        md_lines.append("")
        md_lines.append("---")
        md_lines.append("")

    with open("DSS_Transcript_EN.md", "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines))
    print("Saved transcript: DSS_Transcript_EN.md")


if __name__ == "__main__":
    build_deck()
