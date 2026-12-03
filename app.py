import streamlit as st
import pandas as pd
import tempfile
import os
import re
import math
import html
from io import BytesIO
from collections import Counter

from resume_parser import parse_resume, extract_text_from_pdf

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="ResumeAI | Candidate Intelligence",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# 2. SESSION STATE
# =====================================================

defaults = {
    "active_page": "Dashboard",
    "candidate_results": [],
    "job_title": "",
    "total_uploaded": 0,
    "job_profile": {}
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =====================================================
# 3. CUSTOM CSS
# =====================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Fraunces:ital,wght@0,500;0,600;0,700;1,400;1,500&display=swap');


/* =====================================================
   DESIGN TOKENS
   ===================================================== */

:root {
    --bg: #f8f3f7;
    --surface: #ffffff;
    --surface-soft: #fbf6fa;

    --ink: #2a1626;
    --ink-soft: #5e4a58;
    --ink-faint: #7d6a76;

    --plum: #823666;
    --plum-deep: #6a2a53;
    --rose: #b54c8e;
    --blush: #f5e4ee;
    --blush-strong: #ebcfdf;
    --gold: #e8c98a;

    --border: #eadbe5;
    --border-strong: #d9c0d0;

    --good: #2b7a58;
    --good-bg: #e1f2e9;
    --warn: #8a5a0b;
    --warn-bg: #fbecd0;
    --bad: #a03550;
    --bad-bg: #f9dfe5;

    --radius-control: 10px;
    --radius-card: 16px;
    --shadow-card: 0 1px 2px rgba(74,30,58,0.05), 0 10px 28px rgba(74,30,58,0.07);
    --focus-ring: 0 0 0 3px rgba(130,54,102,0.20);

    --sans: 'DM Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    --serif: 'Fraunces', Georgia, 'Times New Roman', serif;
}


/* =====================================================
   GLOBAL
   ===================================================== */

html {
    color-scheme: light;
    scrollbar-width: thin;
    scrollbar-color: rgba(130,54,102,0.28) transparent;
}

html, body, .stApp,
[data-testid="stMarkdownContainer"],
.stApp p, .stApp li, .stApp label, .stApp a,
.stApp button, .stApp input, .stApp textarea,
[data-testid="stMetricLabel"],
[data-testid="stCaptionContainer"] {
    font-family: var(--sans) !important;
}

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background: var(--bg) !important;
    color: var(--ink);
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
    text-rendering: optimizeLegibility;
}

::selection {
    background: rgba(130,54,102,0.22);
    color: var(--ink);
}

::-webkit-scrollbar {
    width: 10px;
    height: 10px;
}

::-webkit-scrollbar-track {
    background: transparent;
}

::-webkit-scrollbar-thumb {
    background: rgba(130,54,102,0.22);
    border-radius: 999px;
    border: 2px solid var(--bg);
}

::-webkit-scrollbar-thumb:hover {
    background: rgba(130,54,102,0.38);
}


/* =====================================================
   HEADER AND PAGE CONTAINER
   ===================================================== */

[data-testid="stHeader"] {
    background: transparent !important;
}

[data-testid="stDecoration"],
[data-testid="stMainMenu"],
[data-testid="stToolbarActions"],
[data-testid="stAppDeployButton"],
.stDeployButton,
#MainMenu,
footer {
    display: none !important;
}

[data-testid="stSidebarCollapsedControl"],
[data-testid="stExpandSidebarButton"],
[data-testid="stSidebarCollapseButton"] {
    color: var(--plum) !important;
}

[data-testid="stAppViewBlockContainer"],
.block-container {
    max-width: 1360px !important;
    margin: 0 auto !important;
    padding: 3.25rem 2.75rem 3.5rem 2.75rem !important;
}


/* =====================================================
   TYPOGRAPHY
   ===================================================== */

.stApp h1,
.stApp h2,
.stApp h3,
.stApp h4 {
    font-family: var(--serif) !important;
    color: var(--ink) !important;
}

.stApp h1 {
    font-size: 44px !important;
    font-weight: 600 !important;
    letter-spacing: -0.02em !important;
    line-height: 1.15 !important;
    padding: 0 0 0.25rem 0 !important;
}

.stApp h2 {
    font-size: 32px !important;
    font-weight: 600 !important;
    letter-spacing: -0.02em !important;
    line-height: 1.2 !important;
}

.stApp h3 {
    font-size: 27px !important;
    font-weight: 600 !important;
    letter-spacing: -0.015em !important;
    line-height: 1.25 !important;
    padding: 0.35rem 0 0.5rem 0 !important;
}

[data-testid="stHeaderActionElements"] {
    display: none !important;
}

[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p {
    color: var(--ink-soft) !important;
    font-size: 16px !important;
    line-height: 1.55 !important;
}

[data-testid="stMarkdownContainer"] p {
    font-size: 1.0625rem;
}

.stApp p,
.stApp li {
    color: var(--ink);
    line-height: 1.65;
}

.stApp strong {
    color: var(--ink);
    font-weight: 600;
}

.stApp label {
    color: var(--ink);
}

.stApp a {
    color: var(--plum);
    text-decoration-color: rgba(130,54,102,0.4);
    text-underline-offset: 3px;
}

.stApp a:hover {
    color: var(--plum-deep);
}

.stApp code {
    background: var(--blush);
    color: var(--plum-deep);
    border-radius: 5px;
    padding: 2px 6px;
    font-size: 0.9em;
}

hr {
    border: 0 !important;
    border-top: 1px solid var(--border) !important;
    height: 0 !important;
    margin: 1.75rem 0 !important;
}


/* =====================================================
   SIDEBAR
   ===================================================== */

section[data-testid="stSidebar"],
[data-testid="stSidebar"],
[data-testid="stSidebar"] > div,
[data-testid="stSidebarContent"],
[data-testid="stSidebarHeader"],
[data-testid="stSidebarUserContent"] {
    background: var(--surface) !important;
}

[data-testid="stSidebar"] {
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] hr {
    margin: 0.8rem 0 !important;
}

[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 0.4rem !important;
}

.brand-row {
    display: flex;
    align-items: center;
    gap: 13px;
}

.stApp .brand-mark {
    width: 42px;
    height: 42px;
    flex: 0 0 42px;
    border-radius: 12px;
    background: var(--plum);
    color: #ffffff;
    font-family: var(--serif) !important;
    font-size: 24px;
    font-weight: 600;
    display: flex;
    align-items: center;
    justify-content: center;
}

.stApp .sidebar-brand {
    color: var(--ink);
    font-family: var(--serif) !important;
    font-size: 27px;
    font-weight: 600;
    letter-spacing: -0.02em;
    line-height: 1.1;
}

.sidebar-subtitle {
    color: var(--ink-faint);
    font-size: 13.5px;
    margin-top: 4px;
}

.sidebar-label {
    color: var(--ink-faint);
    font-size: 13.5px;
    font-weight: 600;
    letter-spacing: 0.02em;
    margin: 14px 0 6px 4px;
}

.side-quote {
    background: var(--surface-soft);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 14px 16px 12px 16px;
}

.stApp .side-quote-text {
    font-family: var(--serif) !important;
    font-style: italic;
    font-size: 16px;
    line-height: 1.45;
    color: var(--ink);
}

.side-quote-author {
    color: var(--ink-faint);
    font-size: 13.5px;
    margin-top: 8px;
}

.side-meta {
    color: var(--ink-soft);
    font-size: 14.5px;
    line-height: 1.65;
    margin-left: 4px;
}

.side-meta b {
    display: block;
    color: var(--ink);
    font-weight: 600;
}

.side-meta b.gap {
    margin-top: 10px;
}


/* =====================================================
   BUTTONS
   ===================================================== */

.stButton > button,
.stDownloadButton > button {
    background: var(--plum) !important;
    color: #ffffff !important;
    border: 1px solid var(--plum) !important;
    border-radius: var(--radius-control) !important;
    padding: 0.7rem 1.4rem !important;
    min-height: 48px;
    font-size: 16px !important;
    font-weight: 600 !important;
    letter-spacing: 0.005em;
    box-shadow: 0 1px 2px rgba(74,30,58,0.18), 0 6px 14px rgba(130,54,102,0.16) !important;
    transition: background-color 0.15s ease, border-color 0.15s ease,
                box-shadow 0.15s ease, transform 0.15s ease;
}

.stButton > button p,
.stDownloadButton > button p {
    color: inherit !important;
    font-size: inherit !important;
    font-weight: inherit !important;
    line-height: inherit !important;
    margin: 0 !important;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: var(--plum-deep) !important;
    border-color: var(--plum-deep) !important;
    color: #ffffff !important;
    transform: translateY(-1px);
}

.stButton > button:active,
.stDownloadButton > button:active {
    transform: translateY(0);
}

.stButton > button:focus:not(:active),
.stDownloadButton > button:focus:not(:active) {
    border-color: var(--plum-deep) !important;
    color: #ffffff !important;
}

.stButton > button:focus-visible,
.stDownloadButton > button:focus-visible {
    box-shadow: var(--focus-ring) !important;
    outline: none !important;
}

.stButton > button:disabled,
.stDownloadButton > button:disabled {
    opacity: 0.5;
    cursor: not-allowed;
    transform: none;
}


/* =====================================================
   SIDEBAR NAVIGATION BUTTONS
   ===================================================== */

[data-testid="stSidebar"] .stButton > button {
    background: transparent !important;
    color: var(--ink-soft) !important;
    border: 1px solid transparent !important;
    border-radius: var(--radius-control) !important;
    justify-content: flex-start !important;
    text-align: left !important;
    padding: 10px 16px !important;
    min-height: 44px;
    font-size: 16px !important;
    font-weight: 500 !important;
    box-shadow: none !important;
    transform: none !important;
}

[data-testid="stSidebar"] .stButton > button div {
    justify-content: flex-start !important;
    text-align: left !important;
    width: 100%;
}

[data-testid="stSidebar"] .stButton > button p {
    text-align: left !important;
}

[data-testid="stSidebar"] .stButton > button:hover,
[data-testid="stSidebar"] .stButton > button:focus:not(:active) {
    background: var(--surface-soft) !important;
    color: var(--plum-deep) !important;
    border-color: transparent !important;
    transform: none !important;
}

[data-testid="stSidebar"] .stButton > button[kind="primary"],
[data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-primary"] {
    background: var(--blush) !important;
    color: var(--plum-deep) !important;
    border: 1px solid var(--blush-strong) !important;
    font-weight: 600 !important;
}

[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover,
[data-testid="stSidebar"] .stButton > button[kind="primary"]:focus:not(:active),
[data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-primary"]:hover,
[data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-primary"]:focus:not(:active) {
    background: var(--blush) !important;
    color: var(--plum-deep) !important;
    border-color: var(--border-strong) !important;
}


[data-testid="stSidebar"] .stButton > button p {
    color: var(--ink-soft) !important;
}

[data-testid="stSidebar"] .stButton > button:hover p,
[data-testid="stSidebar"] .stButton > button:focus:not(:active) p,
[data-testid="stSidebar"] .stButton > button[kind="primary"] p,
[data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-primary"] p {
    color: var(--plum-deep) !important;
}

[data-testid="stSidebar"] .stButton > button[kind="primary"] p,
[data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-primary"] p {
    font-weight: 600 !important;
}


/* =====================================================
   HERO BANNER WITH QUOTE
   ===================================================== */

.hero {
    display: grid;
    grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr);
    gap: 44px;
    align-items: center;
    background: linear-gradient(125deg, #6a2a53 0%, #823666 55%, #a2477f 100%);
    border-radius: 20px;
    padding: 42px 48px;
    margin-bottom: 28px;
    box-shadow: 0 18px 40px rgba(106,42,83,0.22);
}

.stApp .hero-title {
    color: #ffffff !important;
    font-family: var(--serif) !important;
    font-size: 46px;
    font-weight: 600;
    letter-spacing: -0.02em;
    line-height: 1.12;
}

.stApp .hero-caption {
    color: rgba(255,255,255,0.84);
    font-size: 18px;
    line-height: 1.6;
    margin-top: 14px;
    max-width: 44ch;
}

.hero-quote {
    border-left: 1px solid rgba(232,201,138,0.5);
    padding-left: 40px;
}

.stApp .hero-quote-mark {
    color: var(--gold);
    font-family: var(--serif) !important;
    font-size: 72px;
    line-height: 0.7;
    height: 34px;
}

.stApp .hero-quote-text {
    color: #ffffff;
    font-family: var(--serif) !important;
    font-style: italic;
    font-weight: 500;
    font-size: 26px;
    line-height: 1.4;
}

.hero-quote-author {
    color: rgba(255,255,255,0.78);
    font-size: 15.5px;
    margin-top: 16px;
}


/* =====================================================
   METRIC CARDS
   ===================================================== */

[data-testid="stMetric"] {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-card) !important;
    padding: 22px 26px !important;
    min-height: 128px;
    box-shadow: var(--shadow-card);
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p {
    color: var(--ink-soft) !important;
    font-size: 15.5px !important;
    font-weight: 500 !important;
}

.stApp [data-testid="stMetricValue"],
.stApp [data-testid="stMetricValue"] div {
    color: var(--plum) !important;
    font-family: var(--serif) !important;
    font-size: 42px !important;
    font-weight: 600 !important;
    letter-spacing: -0.02em;
    line-height: 1.2 !important;
}


/* =====================================================
   CARDS
   ===================================================== */

.custom-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-card);
    padding: 28px 30px;
    margin-bottom: 18px;
    box-shadow: var(--shadow-card);
}

.stApp .custom-card h3 {
    font-size: 26px !important;
    margin: 0 0 12px 0 !important;
    padding: 0 !important;
}

.stApp .custom-card p {
    color: var(--ink-soft);
    font-size: 16.5px;
    line-height: 1.65;
    margin: 0 0 10px 0;
}

.stApp .custom-card p:last-child {
    margin-bottom: 0;
}

.card-label {
    color: var(--ink-faint);
    font-size: 14px;
    font-weight: 600;
    letter-spacing: 0.02em;
}

.stApp .card-value {
    color: var(--ink);
    font-family: var(--serif) !important;
    font-size: 30px;
    font-weight: 600;
    letter-spacing: -0.015em;
    line-height: 1.25;
    margin: 8px 0 14px 0;
    overflow-wrap: anywhere;
}

.small-note {
    color: var(--ink-faint);
    font-size: 14px;
}

.steps {
    display: grid;
    gap: 20px;
    margin-top: 26px;
    padding-top: 24px;
    border-top: 1px solid var(--border);
}

.step {
    display: flex;
    gap: 16px;
    align-items: flex-start;
}

.stApp .step-num {
    flex: 0 0 38px;
    height: 38px;
    border-radius: 50%;
    background: var(--blush);
    border: 1px solid var(--blush-strong);
    color: var(--plum);
    font-family: var(--serif) !important;
    font-size: 18px;
    font-weight: 600;
    display: flex;
    align-items: center;
    justify-content: center;
}

.step-title {
    color: var(--ink);
    font-size: 18px;
    font-weight: 600;
}

.step-text {
    color: var(--ink-soft);
    font-size: 16px;
    line-height: 1.55;
    margin-top: 3px;
}

.weights {
    display: grid;
    gap: 18px;
    margin-top: 20px;
}

.weight-head,
.score-head {
    display: flex;
    justify-content: space-between;
    gap: 12px;
    color: var(--ink);
    font-size: 16px;
    font-weight: 500;
    margin-bottom: 8px;
}

.weight-head span:last-child,
.score-head span:last-child {
    color: var(--plum);
    font-weight: 600;
}

.bar {
    display: block;
    height: 8px;
    border-radius: 999px;
    background: var(--blush);
    overflow: hidden;
}

.bar-fill {
    display: block;
    height: 100%;
    border-radius: 999px;
    background: var(--plum);
}


/* =====================================================
   KEY-VALUE ROWS, CHIPS AND PILLS
   ===================================================== */

.kv-row {
    display: grid;
    grid-template-columns: 118px minmax(0, 1fr);
    gap: 14px;
    padding: 12px 0;
    border-top: 1px solid var(--border);
    font-size: 16px;
    line-height: 1.55;
}

.kv-key {
    color: var(--ink-faint);
    font-weight: 500;
}

.kv-val {
    color: var(--ink);
    overflow-wrap: anywhere;
}

.chip {
    display: inline-block;
    margin: 0 8px 8px 0;
    padding: 5px 13px;
    border-radius: 999px;
    background: var(--blush);
    border: 1px solid var(--blush-strong);
    color: var(--plum-deep);
    font-size: 14.5px;
    font-weight: 600;
    line-height: 1.4;
}

.chip-empty {
    background: transparent;
    border-color: var(--border-strong);
    color: var(--ink-faint);
    font-weight: 500;
}

.pill {
    display: inline-block;
    padding: 5px 13px;
    border-radius: 999px;
    font-size: 14.5px;
    font-weight: 600;
    line-height: 1.4;
    white-space: nowrap;
}

.pill-high {
    background: var(--good-bg);
    color: var(--good);
}

.pill-mid {
    background: var(--warn-bg);
    color: var(--warn);
}

.pill-low {
    background: var(--bad-bg);
    color: var(--bad);
}


/* =====================================================
   RANKING TABLE
   ===================================================== */

.rank-table {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-card);
    box-shadow: var(--shadow-card);
    overflow: hidden;
}

.rank-row {
    display: grid;
    grid-template-columns: 60px minmax(0, 1.2fr) minmax(0, 1.4fr) auto;
    gap: 18px;
    align-items: center;
    padding: 18px 26px;
    border-top: 1px solid var(--border);
    color: var(--ink);
    font-size: 16.5px;
}

.rank-row.rank-head {
    background: var(--surface-soft);
    border-top: none;
    color: var(--ink-soft);
    font-size: 14.5px;
    font-weight: 600;
    padding: 14px 26px;
}

.stApp .rank-num {
    color: var(--plum);
    font-family: var(--serif) !important;
    font-size: 24px;
    font-weight: 600;
}

.rank-name {
    font-weight: 600;
    overflow-wrap: anywhere;
}

.rank-score {
    display: flex;
    align-items: center;
    gap: 14px;
}

.rank-score .bar {
    flex: 1;
}

.rank-score-value {
    min-width: 76px;
    font-weight: 600;
    font-variant-numeric: tabular-nums;
}


/* =====================================================
   CANDIDATE DETAIL PANEL
   ===================================================== */

.detail-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 40px;
}

.stApp .detail-heading {
    color: var(--ink);
    font-family: var(--serif) !important;
    font-size: 21px;
    font-weight: 600;
    letter-spacing: -0.01em;
    margin-bottom: 8px;
}

.score-section {
    margin-top: 30px;
    padding-top: 26px;
    border-top: 1px solid var(--border);
}

.score-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 22px 40px;
    margin-top: 16px;
}

.final-score {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    margin-top: 28px;
    padding: 20px 26px;
    background: var(--blush);
    border: 1px solid var(--blush-strong);
    border-radius: 14px;
}

.final-label {
    color: var(--ink);
    font-size: 18px;
    font-weight: 600;
}

.stApp .final-value {
    color: var(--plum);
    font-family: var(--serif) !important;
    font-size: 40px;
    font-weight: 600;
    letter-spacing: -0.02em;
}


/* =====================================================
   FORM CONTAINERS
   ===================================================== */

[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-card) !important;
    padding: 1.75rem 2rem !important;
    box-shadow: var(--shadow-card);
}


/* =====================================================
   INPUT FIELDS
   ===================================================== */

[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label {
    color: var(--ink) !important;
    font-size: 15.5px !important;
    font-weight: 600 !important;
}

[data-baseweb="input"],
[data-baseweb="textarea"] {
    background: var(--surface) !important;
    border: 1px solid var(--border-strong) !important;
    border-radius: var(--radius-control) !important;
    overflow: hidden;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

[data-baseweb="base-input"] {
    background: transparent !important;
    border: none !important;
}

[data-baseweb="input"]:hover,
[data-baseweb="textarea"]:hover {
    border-color: var(--rose) !important;
}

[data-baseweb="input"]:focus-within,
[data-baseweb="textarea"]:focus-within {
    border-color: var(--plum) !important;
    box-shadow: var(--focus-ring) !important;
}

.stTextInput input,
.stTextArea textarea,
.stNumberInput input {
    background: transparent !important;
    color: var(--ink) !important;
    border: none !important;
    box-shadow: none !important;
    font-size: 16.5px !important;
    caret-color: var(--plum);
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder,
.stNumberInput input::placeholder {
    color: #a893a1 !important;
    opacity: 1 !important;
}

.stTextInput input:-webkit-autofill,
.stTextArea textarea:-webkit-autofill {
    -webkit-box-shadow: 0 0 0 1000px #ffffff inset !important;
    -webkit-text-fill-color: var(--ink) !important;
}

.stNumberInput button {
    background: transparent !important;
    color: var(--ink-soft) !important;
    border: none !important;
    border-left: 1px solid var(--border) !important;
    border-radius: 0 !important;
    box-shadow: none !important;
}

.stNumberInput button:hover {
    background: var(--blush) !important;
    color: var(--plum-deep) !important;
    transform: none !important;
}


/* =====================================================
   FILE UPLOADER
   ===================================================== */

[data-testid="stFileUploaderDropzone"] {
    background: var(--surface-soft) !important;
    border: 1.5px dashed #c99bb9 !important;
    border-radius: var(--radius-card) !important;
    padding: 26px !important;
    transition: border-color 0.15s ease, background-color 0.15s ease;
}

[data-testid="stFileUploaderDropzone"]:hover {
    border-color: var(--plum) !important;
    background: var(--blush) !important;
}

[data-testid="stFileUploaderDropzone"] svg {
    color: var(--plum) !important;
}

[data-testid="stFileUploaderDropzone"] small,
[data-testid="stFileUploaderDropzoneInstructions"] span,
[data-testid="stFileUploaderDropzoneInstructions"] small {
    color: var(--ink-soft) !important;
    font-size: 14.5px !important;
}

[data-testid="stFileUploaderDropzone"] button {
    background: var(--surface) !important;
    color: var(--plum-deep) !important;
    border: 1px solid var(--border-strong) !important;
    border-radius: var(--radius-control) !important;
    font-weight: 600 !important;
    box-shadow: none !important;
}

[data-testid="stFileUploaderDropzone"] button:hover {
    background: var(--blush) !important;
    border-color: var(--plum) !important;
    color: var(--plum-deep) !important;
    transform: none !important;
}

[data-testid="stFileUploaderFileName"] {
    color: var(--ink) !important;
    font-size: 15.5px !important;
}

[data-testid="stFileUploaderFile"] small {
    color: var(--ink-faint) !important;
}


/* =====================================================
   EXPANDERS
   ===================================================== */

[data-testid="stExpander"] {
    background: transparent !important;
    border: none !important;
}

[data-testid="stExpander"] details {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-card) !important;
    box-shadow: var(--shadow-card);
    overflow: hidden;
}

[data-testid="stExpander"] details[open] {
    border-color: var(--border-strong) !important;
}

[data-testid="stExpander"] summary {
    padding: 18px 24px !important;
    transition: background-color 0.15s ease;
}

[data-testid="stExpander"] summary:hover {
    background: var(--surface-soft) !important;
}

[data-testid="stExpander"] summary p {
    color: var(--ink) !important;
    font-size: 17.5px !important;
    font-weight: 600 !important;
    margin: 0 !important;
}

[data-testid="stExpander"] summary svg {
    color: var(--plum) !important;
}

[data-testid="stExpanderDetails"] {
    border-top: 1px solid var(--border);
    padding: 26px 28px 28px 28px !important;
}


/* =====================================================
   PROGRESS BAR
   ===================================================== */

.stProgress > div > div > div > div {
    background: var(--plum) !important;
    border-radius: 999px !important;
}

.stProgress > div > div {
    background: var(--blush) !important;
    border-radius: 999px !important;
}


/* =====================================================
   ALERTS
   ===================================================== */

[data-testid="stAlert"] {
    background: var(--surface) !important;
    border: 1px solid var(--border-strong) !important;
    border-radius: var(--radius-control) !important;
}

[data-testid="stAlert"] [data-baseweb="notification"],
[data-testid="stAlert"] [data-testid="stAlertContainer"] {
    background: transparent !important;
}

[data-testid="stAlert"] p {
    color: var(--ink) !important;
    font-size: 16px;
}


/* =====================================================
   FOOTER
   ===================================================== */

.app-footer {
    text-align: center;
    padding: 24px 12px 6px 12px;
    color: var(--ink-faint);
    font-size: 14.5px;
    line-height: 1.9;
}

.stApp .footer-brand {
    color: var(--ink);
    font-family: var(--serif) !important;
    font-size: 22px;
    font-weight: 600;
    letter-spacing: -0.01em;
}


/* =====================================================
   RESPONSIVE AND ACCESSIBILITY
   ===================================================== */

@media (max-width: 960px) {

    .hero {
        grid-template-columns: minmax(0, 1fr);
        gap: 28px;
        padding: 32px 28px;
    }

    .hero-quote {
        border-left: none;
        border-top: 1px solid rgba(232,201,138,0.5);
        padding-left: 0;
        padding-top: 26px;
    }

    .detail-grid,
    .score-grid {
        grid-template-columns: minmax(0, 1fr);
        gap: 24px;
    }
}

@media (max-width: 768px) {

    [data-testid="stAppViewBlockContainer"],
    .block-container {
        padding: 3.25rem 1rem 3rem 1rem !important;
    }

    .stApp .hero-title {
        font-size: 36px;
    }

    .rank-row.rank-head {
        display: none;
    }

    .rank-row {
        grid-template-columns: 44px minmax(0, 1fr);
        row-gap: 10px;
        padding: 16px 18px;
    }

    .rank-score,
    .rank-row > div:last-child {
        grid-column: 2;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        padding: 1.25rem 1.1rem !important;
    }

    [data-testid="stMetric"] {
        min-height: 0;
        padding: 18px 20px !important;
    }
}

@media (prefers-reduced-motion: reduce) {

    .stApp * {
        transition: none !important;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 3B. UI HELPERS (QUOTES, HERO, CHIPS, BARS)
# =====================================================

QUOTES = {
    "hire": {
        "text": "Hire character. Train skill.",
        "author": "Peter Schutz"
    },
    "right_people": {
        "text": (
            "People are not your most important asset. "
            "The right people are."
        ),
        "author": "Jim Collins"
    },
    "teamwork": {
        "text": (
            "Talent wins games, but teamwork and intelligence "
            "win championships."
        ),
        "author": "Michael Jordan"
    },
    "together": {
        "text": (
            "Alone we can do so little; "
            "together we can do so much."
        ),
        "author": "Helen Keller"
    },
    "great_work": {
        "text": "The only way to do great work is to love what you do.",
        "author": "Steve Jobs"
    }
}

SCORE_WEIGHTS = [
    ("Skills match", 40),
    ("Education", 20),
    ("Experience", 20),
    ("Job description similarity", 20)
]


def esc(value):
    """Make any value safe to place inside an HTML block."""

    text = " ".join(str(value).split())

    return html.escape(text).replace("$", "&#36;")


def render_page_header(title, caption, quote_key):

    quote = QUOTES[quote_key]

    st.markdown(
        '<div class="hero">'
        '<div class="hero-main">'
        f'<div class="hero-title">{esc(title)}</div>'
        f'<div class="hero-caption">{esc(caption)}</div>'
        '</div>'
        '<div class="hero-quote">'
        '<div class="hero-quote-mark">&ldquo;</div>'
        f'<div class="hero-quote-text">{esc(quote["text"])}</div>'
        f'<div class="hero-quote-author">&mdash; {esc(quote["author"])}</div>'
        '</div>'
        '</div>',
        unsafe_allow_html=True
    )


def classification_style(classification):

    if classification == "Highly Suitable":
        return "pill-high"

    if classification == "Moderately Suitable":
        return "pill-mid"

    return "pill-low"


def build_chips(text, empty_text="None matched"):

    items = [
        item.strip()
        for item in str(text).split(",")
        if item.strip()
    ]

    if not items:
        return (
            '<span class="chip chip-empty">'
            + esc(empty_text) +
            '</span>'
        )

    return "".join(
        '<span class="chip">' + esc(item) + '</span>'
        for item in items
    )


def build_info_rows(rows):

    html_rows = []

    for key, value in rows:

        if value is None or not str(value).strip():
            text = "&mdash;"
        else:
            text = esc(value)

        html_rows.append(
            '<div class="kv-row">'
            '<span class="kv-key">' + esc(key) + '</span>'
            '<span class="kv-val">' + text + '</span>'
            '</div>'
        )

    return "".join(html_rows)


def build_score_bar(label, score):

    value = max(0.0, min(float(score), 100.0))

    return (
        '<div>'
        '<div class="score-head">'
        f'<span>{esc(label)}</span>'
        f'<span>{value:.2f}%</span>'
        '</div>'
        f'<div class="bar"><span class="bar-fill" '
        f'style="width:{value:.2f}%"></span></div>'
        '</div>'
    )


def build_weights_card():

    bars = "".join(
        '<div>'
        '<div class="weight-head">'
        f'<span>{esc(label)}</span>'
        f'<span>{weight}%</span>'
        '</div>'
        f'<div class="bar"><span class="bar-fill" '
        f'style="width:{weight}%"></span></div>'
        '</div>'
        for label, weight in SCORE_WEIGHTS
    )

    return (
        '<div class="custom-card">'
        '<div class="card-label">How candidates are scored</div>'
        f'<div class="weights">{bars}</div>'
        '</div>'
    )


# =====================================================
# 4. SCREENING ENGINE
# =====================================================

def calculate_job_similarity(resume_text, job_description):

    documents = [
        resume_text,
        job_description
    ]

    vectorizer = TfidfVectorizer(
        stop_words="english"
    )

    try:
        vectors = vectorizer.fit_transform(documents)

        score = cosine_similarity(
            vectors[0:1],
            vectors[1:2]
        )[0][0] * 100

        return round(float(score), 2)

    except ValueError:
        return 0.0


def calculate_candidate_score(
    candidate,
    resume_text,
    required_skills,
    required_education,
    required_experience,
    job_description
):

    candidate_skills = [
        skill.lower()
        for skill in candidate["skills"]
    ]

    matched_skills = [
        skill for skill in required_skills
        if skill.lower() in candidate_skills
    ]

    # Skills score - 40%

    if required_skills:
        skills_score = (
            len(matched_skills) / len(required_skills)
        ) * 100
    else:
        skills_score = 100

    # Education score - 20%

    candidate_education = [
        item.lower()
        for item in candidate["education"]
    ]

    education_score = (
        100 if any(
            required_education.lower() in item
            for item in candidate_education
        ) else 0
    )

    # Experience score - 20%

    experience_text = str(candidate["experience"]).lower()

    match = re.search(
        r"(\d+(?:\.\d+)?)\s*(?:years?|yrs?)",
        experience_text
    )

    candidate_experience = (
        float(match.group(1)) if match else 0
    )

    if required_experience > 0:
        experience_score = min(
            (candidate_experience / required_experience) * 100,
            100
        )
    else:
        experience_score = 100

    # Job similarity score - 20%

    similarity_score = calculate_job_similarity(
        resume_text,
        job_description
    )

    # Final weighted score

    final_score = (
        skills_score * 0.40 +
        education_score * 0.20 +
        experience_score * 0.20 +
        similarity_score * 0.20
    )

    return {
        "matched_skills": matched_skills,
        "skills_score": round(skills_score, 2),
        "education_score": round(education_score, 2),
        "experience_score": round(experience_score, 2),
        "similarity_score": round(similarity_score, 2),
        "final_score": round(final_score, 2)
    }


def classify_candidate(score):

    if score >= 80:
        return "Highly Suitable"

    elif score >= 60:
        return "Moderately Suitable"

    else:
        return "Less Suitable"


def analyze_resume_file(
    pdf_path,
    required_skills,
    required_education,
    required_experience,
    job_description
):

    candidate = parse_resume(pdf_path)

    resume_text = extract_text_from_pdf(pdf_path)

    results = calculate_candidate_score(
        candidate,
        resume_text,
        required_skills,
        required_education,
        required_experience,
        job_description
    )

    classification = classify_candidate(
        results["final_score"]
    )

    return {
        "Name": candidate["name"],
        "Email": candidate["email"],
        "Skills": ", ".join(candidate["skills"]),
        "Education": ", ".join(candidate["education"]),
        "Experience": candidate["experience"],
        "Matched Skills": ", ".join(results["matched_skills"]),
        "Skills Score": results["skills_score"],
        "Education Score": results["education_score"],
        "Experience Score": results["experience_score"],
        "Similarity Score": results["similarity_score"],
        "Final Score": results["final_score"],
        "Classification": classification
    }


# =====================================================
# 5. STATISTICS
# =====================================================

def display_statistics():

    candidates = st.session_state.candidate_results

    total = len(candidates)

    shortlisted = sum(
        1 for candidate in candidates
        if candidate["Final Score"] >= 60
    )

    top_score = max(
        [candidate["Final Score"] for candidate in candidates],
        default=0
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Resumes Uploaded",
        st.session_state.total_uploaded
    )

    col2.metric(
        "Candidates Analyzed",
        total
    )

    col3.metric(
        "Shortlisted",
        shortlisted
    )

    col4.metric(
        "Top Score",
        f"{top_score:.2f}%"
    )


# =====================================================
# 6. CANDIDATE RESULTS
# =====================================================

def display_candidate_results():

    candidates = st.session_state.candidate_results

    if not candidates:
        st.info("No candidate results available.")
        return

    st.subheader("Candidate Rankings")

    rows = [
        '<div class="rank-row rank-head">'
        '<div>Rank</div>'
        '<div>Candidate</div>'
        '<div>Suitability Score</div>'
        '<div>Classification</div>'
        '</div>'
    ]

    for rank, candidate in enumerate(candidates, start=1):

        score = max(0.0, min(float(candidate["Final Score"]), 100.0))

        rows.append(
            '<div class="rank-row">'
            f'<div class="rank-num">{rank}</div>'
            f'<div class="rank-name">{esc(candidate["Name"])}</div>'
            '<div class="rank-score">'
            f'<span class="rank-score-value">{score:.2f}%</span>'
            '<span class="bar">'
            f'<span class="bar-fill" style="width:{score:.2f}%"></span>'
            '</span>'
            '</div>'
            '<div>'
            f'<span class="pill {classification_style(candidate["Classification"])}">'
            f'{esc(candidate["Classification"])}</span>'
            '</div>'
            '</div>'
        )

    st.markdown(
        '<div class="rank-table">' + "".join(rows) + '</div>',
        unsafe_allow_html=True
    )

    st.subheader("Detailed Candidate Analysis")

    for rank, candidate in enumerate(candidates, start=1):

        with st.expander(
            f'{rank}. {candidate["Name"]}  |  '
            f'{candidate["Final Score"]:.2f}%'
        ):

            information_rows = build_info_rows([
                ("Name", candidate["Name"]),
                ("Email", candidate["Email"]),
                ("Skills", candidate["Skills"]),
                ("Education", candidate["Education"]),
                ("Experience", candidate["Experience"])
            ])

            screening_rows = (
                '<div class="kv-row">'
                '<span class="kv-key">Matched Skills</span>'
                '<span class="kv-val">'
                + build_chips(candidate["Matched Skills"]) +
                '</span>'
                '</div>'
                '<div class="kv-row">'
                '<span class="kv-key">Classification</span>'
                '<span class="kv-val">'
                f'<span class="pill {classification_style(candidate["Classification"])}">'
                f'{esc(candidate["Classification"])}</span>'
                '</span>'
                '</div>'
            )

            score_items = [
                ("Skills Score", candidate["Skills Score"]),
                ("Education Score", candidate["Education Score"]),
                ("Experience Score", candidate["Experience Score"]),
                ("Job Similarity", candidate["Similarity Score"])
            ]

            score_bars = "".join(
                build_score_bar(label, score)
                for label, score in score_items
            )

            st.markdown(
                '<div class="detail-grid">'
                '<div>'
                '<div class="detail-heading">Candidate Information</div>'
                + information_rows +
                '</div>'
                '<div>'
                '<div class="detail-heading">Screening Information</div>'
                + screening_rows +
                '</div>'
                '</div>'
                '<div class="score-section">'
                '<div class="detail-heading">Score Breakdown</div>'
                f'<div class="score-grid">{score_bars}</div>'
                '<div class="final-score">'
                '<span class="final-label">Final Suitability Score</span>'
                f'<span class="final-value">{candidate["Final Score"]:.2f}%</span>'
                '</div>'
                '</div>',
                unsafe_allow_html=True
            )


# =====================================================
# 7. PDF REPORT GENERATOR
# =====================================================

def create_pdf_report(candidates, job_title):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=30,
        leftMargin=30,
        topMargin=35,
        bottomMargin=35
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=23,
        leading=29,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#823666"),
        spaceAfter=18
    )

    normal_style = ParagraphStyle(
        "ReportNormal",
        parent=styles["Normal"],
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#1c0c16")
    )

    heading_style = ParagraphStyle(
        "CandidateHeading",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.HexColor("#823666"),
        spaceBefore=15,
        spaceAfter=8
    )

    story = []

    story.append(
        Paragraph(
            "AI Resume Screening Report",
            title_style
        )
    )

    story.append(
        Paragraph(
            f"<b>Job Position:</b> {html.escape(str(job_title))}",
            normal_style
        )
    )

    story.append(
        Paragraph(
            f"<b>Total Candidates:</b> {len(candidates)}",
            normal_style
        )
    )

    story.append(Spacer(1, 20))

    for rank, candidate in enumerate(candidates, start=1):

        story.append(
            Paragraph(
                f"Rank #{rank} - {html.escape(str(candidate['Name']))}",
                heading_style
            )
        )

        data = [
            ["Candidate Information", "Details"],
            ["Email", candidate["Email"]],
            ["Skills", candidate["Skills"]],
            ["Education", candidate["Education"]],
            ["Experience", str(candidate["Experience"])],
            ["Matched Skills", candidate["Matched Skills"]],
            ["Skills Score", f'{candidate["Skills Score"]:.2f}%'],
            ["Education Score", f'{candidate["Education Score"]:.2f}%'],
            ["Experience Score", f'{candidate["Experience Score"]:.2f}%'],
            ["Similarity Score", f'{candidate["Similarity Score"]:.2f}%'],
            ["Final Score", f'{candidate["Final Score"]:.2f}%'],
            ["Classification", candidate["Classification"]]
        ]

        safe_data = [
            [
                Paragraph(html.escape(str(cell)), normal_style)
                for cell in row
            ]
            for row in data
        ]

        table = Table(
            safe_data,
            colWidths=[190, 510],
            repeatRows=1
        )

        table.setStyle(TableStyle([

            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#823666")),

            ("TEXTCOLOR", (0, 0), (-1, 0),
             colors.white),

            ("GRID", (0, 0), (-1, -1),
             0.5, colors.HexColor("#D9C4D1")),

            ("BACKGROUND", (0, 1), (-1, -1),
             colors.HexColor("#FDF9FC")),

            ("TEXTCOLOR", (0, 0), (-1, -1),
             colors.HexColor("#1c0c16")),

            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

            ("LEFTPADDING", (0, 0), (-1, -1), 8),

            ("RIGHTPADDING", (0, 0), (-1, -1), 8),

            ("TOPPADDING", (0, 0), (-1, -1), 7),

            ("BOTTOMPADDING", (0, 0), (-1, -1), 7)

        ]))

        story.append(table)
        story.append(Spacer(1, 15))

    story.append(Spacer(1, 15))

    story.append(
        Paragraph(
            "<i>Note: Scores are automated screening indicators "
            "based on configured job criteria. They should not "
            "replace human review.</i>",
            normal_style
        )
    )

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# =====================================================
# 8. CSV REPORT GENERATOR
# =====================================================

def create_csv_report(candidates):

    dataframe = pd.DataFrame(candidates)

    return dataframe.to_csv(index=False).encode("utf-8-sig")


# =====================================================
# 9. SIDEBAR NAVIGATION
# =====================================================

with st.sidebar:

    st.markdown(
        '<div style="padding:8px 4px 2px 4px;">'
        '<div class="brand-row">'
        '<div class="brand-mark">R</div>'
        '<div>'
        '<div class="sidebar-brand">ResumeAI</div>'
        '<div class="sidebar-subtitle">Candidate Intelligence Platform</div>'
        '</div>'
        '</div>'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown(
        '<div class="sidebar-label">Main menu</div>',
        unsafe_allow_html=True
    )

    navigation = [
        "Dashboard",
        "Resume Screening",
        "Candidate Results",
        "Reports"
    ]

    for item in navigation:

        if st.button(
            item,
            key="nav_" + item,
            use_container_width=True,
            type=(
                "primary"
                if st.session_state.active_page == item
                else "secondary"
            )
        ):

            st.session_state.active_page = item
            st.rerun()

    side_quote = QUOTES["great_work"]

    st.markdown(
        '<div class="side-quote">'
        f'<div class="side-quote-text">&ldquo;{esc(side_quote["text"])}&rdquo;</div>'
        f'<div class="side-quote-author">&mdash; {esc(side_quote["author"])}</div>'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-label">Project information</div>'
        '<div class="side-meta">'
        '<b>Technology</b>'
        'Python &middot; NLP &middot; TF-IDF<br>'
        'Cosine Similarity &middot; Streamlit'
        '<b class="gap">Version</b>'
        '1.0.0'
        '</div>',
        unsafe_allow_html=True
    )


page = st.session_state.active_page


# =====================================================
# 10. DASHBOARD PAGE
# =====================================================

if page == "Dashboard":

    render_page_header(
        "AI Resume Screening System",
        "Welcome to your AI-powered candidate intelligence platform.",
        "hire"
    )

    display_statistics()

    st.write("")

    col1, col2 = st.columns([1.5, 1], gap="large")

    with col1:

        candidates = st.session_state.candidate_results

        if candidates:

            st.subheader("Screening Overview")

            display_candidate_results()

        else:

            st.subheader("Screening Overview")

            st.markdown(
                '<div class="custom-card">'
                '<h3>Welcome to ResumeAI</h3>'
                '<p>Upload candidate resumes and configure job requirements '
                'to begin your screening process.</p>'
                '<p>Candidate rankings and detailed analysis will '
                'appear here.</p>'
                '<div class="steps">'
                '<div class="step">'
                '<div class="step-num">1</div>'
                '<div>'
                '<div class="step-title">Describe the role</div>'
                '<div class="step-text">Enter the job title, required skills, '
                'education, experience and the job description.</div>'
                '</div>'
                '</div>'
                '<div class="step">'
                '<div class="step-num">2</div>'
                '<div>'
                '<div class="step-title">Upload resumes</div>'
                '<div class="step-text">Add one or more candidate resumes '
                'in PDF format.</div>'
                '</div>'
                '</div>'
                '<div class="step">'
                '<div class="step-num">3</div>'
                '<div>'
                '<div class="step-title">Review the ranking</div>'
                '<div class="step-text">See suitability scores, matched skills '
                'and download the screening report.</div>'
                '</div>'
                '</div>'
                '</div>'
                '</div>',
                unsafe_allow_html=True
            )

            if st.button("Start Resume Screening"):

                st.session_state.active_page = "Resume Screening"
                st.rerun()

    with col2:

        st.subheader("Current Job Profile")

        if st.session_state.job_title:

            profile = st.session_state.job_profile

            experience_years = float(
                profile.get("required_experience", 0.0)
            )

            experience_text = (
                f"{experience_years:g} years"
                if experience_years > 0
                else "No minimum"
            )

            st.markdown(
                '<div class="custom-card">'
                '<div class="card-label">Active job position</div>'
                f'<div class="card-value">{esc(st.session_state.job_title)}</div>'
                + build_info_rows([
                    ("Education", profile.get("required_education", "")),
                    ("Experience", experience_text)
                ]) +
                '<div class="kv-row">'
                '<span class="kv-key">Skills</span>'
                '<span class="kv-val">'
                + build_chips(
                    profile.get("required_skills", ""),
                    "Not specified"
                ) +
                '</span>'
                '</div>'
                '</div>',
                unsafe_allow_html=True
            )

        else:

            st.markdown(
                '<div class="custom-card">'
                '<div class="card-label">Active job position</div>'
                '<p>No job profile selected yet.</p>'
                '</div>',
                unsafe_allow_html=True
            )

        st.markdown(build_weights_card(), unsafe_allow_html=True)


# =====================================================
# 11. RESUME SCREENING PAGE
# =====================================================

elif page == "Resume Screening":

    render_page_header(
        "Resume Screening",
        "Configure job requirements and upload candidate resumes.",
        "right_people"
    )

    previous_profile = st.session_state.job_profile

    with st.container(border=True):

        st.subheader("Job Requirements")

        st.caption("Describe the role you are hiring for.")

        col1, col2 = st.columns(2, gap="large")

        with col1:

            job_title = st.text_input(
                "Job Title",
                value=previous_profile.get("job_title", ""),
                placeholder="Example: Java Developer",
                key="screening_job_title"
            )

            required_skills_text = st.text_input(
                "Required Skills",
                value=previous_profile.get("required_skills", ""),
                placeholder="Java, SQL, Git, Spring Boot",
                key="screening_skills"
            )

        with col2:

            required_education = st.text_input(
                "Required Education",
                value=previous_profile.get(
                    "required_education",
                    "B.Tech"
                ),
                key="screening_education"
            )

            required_experience = st.number_input(
                "Required Experience (Years)",
                min_value=0.0,
                value=float(
                    previous_profile.get("required_experience", 0.0)
                ),
                step=0.5,
                key="screening_experience"
            )

        job_description = st.text_area(
            "Job Description",
            value=previous_profile.get("job_description", ""),
            placeholder="Enter the complete formal job description...",
            height=170,
            key="screening_description"
        )

    with st.container(border=True):

        st.subheader("Upload Candidate Resumes")

        st.caption("Add one or more PDF resumes to screen.")

        uploaded_files = st.file_uploader(
            "Select PDF resumes",
            type=["pdf"],
            accept_multiple_files=True,
            help="You can upload multiple candidate resumes."
        )

        if uploaded_files:

            st.success(
                f"{len(uploaded_files)} resume(s) selected."
            )

            for file in uploaded_files:

                st.write(file.name)

    if st.button(
        "Analyze Candidates",
        use_container_width=True
    ):

        if not job_title.strip():

            st.warning("Please enter a job title.")

        elif not required_skills_text.strip():

            st.warning("Please enter the required skills.")

        elif not job_description.strip():

            st.warning("Please enter the job description.")

        elif not uploaded_files:

            st.warning("Please upload at least one PDF resume.")

        else:

            required_skills = [
                skill.strip()
                for skill in required_skills_text.split(",")
                if skill.strip()
            ]

            st.session_state.job_profile = {
                "job_title": job_title,
                "required_skills": required_skills_text,
                "required_education": required_education,
                "required_experience": required_experience,
                "job_description": job_description
            }

            candidate_results = []

            progress = st.progress(0)

            status = st.empty()

            for index, uploaded_file in enumerate(uploaded_files):

                temp_path = None

                try:

                    status.write(
                        f"Processing: {uploaded_file.name}"
                    )

                    with tempfile.NamedTemporaryFile(
                        delete=False,
                        suffix=".pdf"
                    ) as temp_file:

                        temp_file.write(
                            uploaded_file.getbuffer()
                        )

                        temp_path = temp_file.name

                    result = analyze_resume_file(
                        temp_path,
                        required_skills,
                        required_education,
                        required_experience,
                        job_description
                    )

                    result["File Name"] = uploaded_file.name

                    candidate_results.append(result)

                except Exception as error:

                    st.error(
                        f"Could not process {uploaded_file.name}: {error}"
                    )

                finally:

                    if temp_path and os.path.exists(temp_path):
                        os.remove(temp_path)

                progress.progress(
                    (index + 1) / len(uploaded_files)
                )

            candidate_results.sort(
                key=lambda item: item["Final Score"],
                reverse=True
            )

            st.session_state.candidate_results = candidate_results

            st.session_state.job_title = job_title

            st.session_state.total_uploaded = len(uploaded_files)

            status.empty()

            if candidate_results:

                st.success(
                    f"Successfully analyzed {len(candidate_results)} "
                    f"candidate(s)."
                )

                st.balloons()

                st.markdown(
                    "Go to **Candidate Results** to view the rankings."
                )

            else:

                st.warning(
                    "No resumes were successfully analyzed."
                )


# =====================================================
# 12. CANDIDATE RESULTS PAGE
# =====================================================

elif page == "Candidate Results":

    render_page_header(
        "Candidate Results",
        "Review candidate rankings and detailed suitability analysis.",
        "teamwork"
    )

    display_statistics()

    st.write("")

    display_candidate_results()


# =====================================================
# 13. REPORTS PAGE
# =====================================================

elif page == "Reports":

    render_page_header(
        "Reports and Downloads",
        "Generate downloadable candidate screening reports.",
        "together"
    )

    candidates = st.session_state.candidate_results

    if candidates:

        display_statistics()

        st.write("")

        st.subheader("Download Screening Reports")

        st.write(
            "Download the complete candidate analysis in PDF or CSV format."
        )

        col1, col2 = st.columns(2, gap="large")

        with col1:

            st.markdown("""
            <div class="custom-card">
                <h3>PDF Screening Report</h3>
                <p>
                    A formatted report containing candidate details,
                    rankings and score breakdowns.
                </p>
            </div>
            """, unsafe_allow_html=True)

            pdf_data = create_pdf_report(
                candidates,
                st.session_state.job_title
            )

            st.download_button(
                "Download PDF Report",
                data=pdf_data,
                file_name="candidate_screening_report.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        with col2:

            st.markdown("""
            <div class="custom-card">
                <h3>CSV Screening Report</h3>
                <p>
                    Structured candidate data for Excel and
                    spreadsheet analysis.
                </p>
            </div>
            """, unsafe_allow_html=True)

            csv_data = create_csv_report(candidates)

            st.download_button(
                "Download CSV Report",
                data=csv_data,
                file_name="candidate_screening_report.csv",
                mime="text/csv",
                use_container_width=True
            )

    else:

        st.info(
            "No reports available. Please analyze candidate resumes first."
        )


# =====================================================
# 14. FOOTER
# =====================================================

st.divider()

st.markdown("""
<div class="app-footer">
    <div class="footer-brand">ResumeAI</div>
    <div>AI-Based Resume Screening and Candidate Analysis System</div>
    <div>Python | NLP | TF-IDF | Streamlit</div>
</div>
""", unsafe_allow_html=True)