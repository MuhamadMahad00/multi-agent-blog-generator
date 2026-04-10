from __future__ import annotations

import json
import os
import re
import zipfile
import time
from datetime import date
from io import BytesIO
from pathlib import Path
from typing import Any, Dict, Optional, List, Iterator, Tuple

import pandas as pd
import streamlit as st

# -----------------------------
# Import your compiled LangGraph app
# -----------------------------
from bwa_backend import app


# ═══════════════════════════════════════════════════════════════
#  ADVANCED CSS — Dark glassmorphism + particles + animations
# ═══════════════════════════════════════════════════════════════
CUSTOM_CSS = """
<style>
/* ---------- Google Fonts ---------- */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600&family=Space+Grotesk:wght@400;500;600;700&display=swap');

/* ---------- Root variables ---------- */
:root {
    --bg-primary: #06060e;
    --bg-secondary: #0c0c18;
    --bg-tertiary: #111125;
    --bg-card: rgba(255,255,255,0.025);
    --bg-card-hover: rgba(255,255,255,0.055);
    --glass: rgba(255,255,255,0.03);
    --glass-border: rgba(255,255,255,0.07);
    --glass-border-hover: rgba(255,255,255,0.14);
    --text-primary: #eaeaf0;
    --text-secondary: #9898ab;
    --text-muted: #55556e;
    --accent-violet: #7c3aed;
    --accent-purple: #a855f7;
    --accent-cyan: #06b6d4;
    --accent-pink: #ec4899;
    --accent-emerald: #10b981;
    --accent-amber: #f59e0b;
    --gradient-main: linear-gradient(135deg, #7c3aed 0%, #a855f7 40%, #06b6d4 100%);
    --gradient-warm: linear-gradient(135deg, #ec4899 0%, #f59e0b 100%);
    --gradient-cool: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%);
    --gradient-card: linear-gradient(145deg, rgba(124,58,237,0.06) 0%, rgba(6,182,212,0.03) 100%);
    --gradient-glow: 0 0 40px rgba(124,58,237,0.15), 0 0 80px rgba(6,182,212,0.08);
    --radius: 20px;
    --radius-sm: 14px;
    --radius-xs: 10px;
    --shadow-sm: 0 2px 8px rgba(0,0,0,0.3);
    --shadow-md: 0 8px 32px rgba(0,0,0,0.4);
    --shadow-lg: 0 16px 64px rgba(0,0,0,0.5);
    --transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1);
    --transition-fast: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
    --transition-spring: all 0.5s cubic-bezier(0.34, 1.56, 0.64, 1);
}

/* ---------- Global ---------- */
html, body, .stApp, [data-testid="stAppViewContainer"] {
    background: var(--bg-primary) !important;
    color: var(--text-primary) !important;
    font-family: 'Inter', -apple-system, sans-serif !important;
}
.stApp { overflow-x: hidden; }

/* Hide hamburger + footer */
#MainMenu, footer, header {visibility: hidden;}

/* ---------- Scrollbar ---------- */
::-webkit-scrollbar {width:5px; height:5px;}
::-webkit-scrollbar-track {background: transparent;}
::-webkit-scrollbar-thumb {background: rgba(124,58,237,0.4); border-radius: 8px;}
::-webkit-scrollbar-thumb:hover {background: rgba(124,58,237,0.7);}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {
    background: var(--bg-secondary) !important;
    border-right: 1px solid var(--glass-border) !important;
    backdrop-filter: blur(20px) !important;
}
[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    padding-top: 1rem !important;
}

/* ---------- Typography ---------- */
h1, h2, h3, h4 {
    font-family: 'Space Grotesk', 'Inter', sans-serif !important;
    font-weight: 700 !important;
    letter-spacing: -0.02em !important;
}

/* ========== HERO SECTION ========== */
.hero-container {
    position: relative;
    padding: 32px 0 20px;
    margin-bottom: 8px;
}
.hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(124,58,237,0.12);
    border: 1px solid rgba(124,58,237,0.25);
    border-radius: 100px;
    padding: 5px 16px 5px 10px;
    font-size: 0.72rem;
    font-weight: 600;
    color: var(--accent-purple);
    letter-spacing: 0.5px;
    margin-bottom: 16px;
    text-transform: uppercase;
    animation: fadeSlideIn 0.8s ease-out;
}
.hero-badge .dot {
    width: 7px; height: 7px;
    background: var(--accent-emerald);
    border-radius: 50%;
    animation: pulse-dot 2s infinite;
}
@keyframes pulse-dot {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.5; transform: scale(0.8); }
}
.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 3rem;
    font-weight: 900;
    background: var(--gradient-main);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 8px;
    letter-spacing: -2px;
    line-height: 1.1;
    animation: fadeSlideIn 0.8s ease-out 0.1s both;
}
.hero-sub {
    color: var(--text-secondary);
    font-size: 1.05rem;
    font-weight: 400;
    line-height: 1.6;
    max-width: 600px;
    animation: fadeSlideIn 0.8s ease-out 0.2s both;
}
.hero-sub strong {
    color: var(--text-primary);
    font-weight: 600;
}

@keyframes fadeSlideIn {
    from { opacity: 0; transform: translateY(14px); }
    to { opacity: 1; transform: translateY(0); }
}

/* ========== GLASS CARD (base) ========== */
.glass-card {
    background: var(--bg-card);
    border: 1px solid var(--glass-border);
    border-radius: var(--radius);
    padding: 28px 32px;
    margin-bottom: 18px;
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    transition: var(--transition);
    position: relative;
    overflow: hidden;
}
.glass-card::before {
    content: '';
    position: absolute;
    inset: 0;
    border-radius: inherit;
    background: var(--gradient-card);
    opacity: 0;
    transition: var(--transition);
    pointer-events: none;
}
.glass-card:hover {
    border-color: var(--glass-border-hover);
    transform: translateY(-2px);
    box-shadow: var(--gradient-glow);
}
.glass-card:hover::before { opacity: 1; }

/* ========== METRIC CARDS ========== */
.metric-row {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(155px, 1fr));
    gap: 14px;
    margin-bottom: 20px;
}
.metric-card {
    background: var(--bg-card);
    border: 1px solid var(--glass-border);
    border-radius: var(--radius-sm);
    padding: 20px 22px;
    backdrop-filter: blur(16px);
    transition: var(--transition-spring);
    position: relative;
    overflow: hidden;
}
.metric-card::after {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 100%; height: 3px;
    background: var(--gradient-main);
    opacity: 0;
    transition: var(--transition);
}
.metric-card:hover {
    background: var(--bg-card-hover);
    border-color: rgba(124,58,237,0.3);
    transform: translateY(-4px) scale(1.02);
    box-shadow: 0 12px 40px rgba(124,58,237,0.12);
}
.metric-card:hover::after { opacity: 1; }
.metric-card .label {
    font-size: 0.68rem;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: var(--text-muted);
    margin-bottom: 8px;
    font-weight: 700;
}
.metric-card .value {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.5rem;
    font-weight: 700;
    background: var(--gradient-main);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1.2;
}
.metric-card .value-sm {
    font-family: 'Inter', sans-serif;
    font-size: 0.92rem;
    font-weight: 600;
    color: var(--text-primary);
    line-height: 1.3;
}

/* ========== TASK CARD ========== */
.task-card {
    background: var(--bg-card);
    border: 1px solid var(--glass-border);
    border-radius: var(--radius-sm);
    padding: 22px 26px;
    margin-bottom: 12px;
    transition: var(--transition);
    position: relative;
    overflow: hidden;
}
.task-card::before {
    content: '';
    position: absolute;
    left: 0; top: 0;
    width: 4px;
    height: 100%;
    background: var(--gradient-main);
    border-radius: 4px 0 0 4px;
    opacity: 0.6;
    transition: var(--transition);
}
.task-card:hover {
    border-color: rgba(168,85,247,0.3);
    transform: translateX(6px);
    box-shadow: 0 6px 24px rgba(124,58,237,0.1);
}
.task-card:hover::before { opacity: 1; width: 5px; }
.task-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 10px;
}
.task-id-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-width: 32px;
    height: 32px;
    background: var(--gradient-main);
    color: #fff;
    font-size: 0.72rem;
    font-weight: 800;
    padding: 0 10px;
    border-radius: 10px;
    letter-spacing: 0.5px;
    flex-shrink: 0;
}
.task-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.05rem;
    font-weight: 600;
    color: var(--text-primary);
}
.task-goal {
    font-size: 0.85rem;
    color: var(--text-secondary);
    margin-bottom: 12px;
    line-height: 1.5;
    padding-left: 44px;
}
.task-meta {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    padding-left: 44px;
}
.badge {
    font-size: 0.67rem;
    padding: 4px 12px;
    border-radius: 100px;
    font-weight: 600;
    border: 1px solid var(--glass-border);
    color: var(--text-secondary);
    background: var(--bg-card);
    letter-spacing: 0.3px;
    transition: var(--transition-fast);
}
.badge:hover { border-color: var(--glass-border-hover); }
.badge.active {
    background: rgba(124,58,237,0.1);
    color: var(--accent-purple);
    border-color: rgba(124,58,237,0.3);
}
.badge.code-badge {
    background: rgba(6,182,212,0.1);
    color: var(--accent-cyan);
    border-color: rgba(6,182,212,0.3);
}
.badge.cite-badge {
    background: rgba(245,158,11,0.1);
    color: var(--accent-amber);
    border-color: rgba(245,158,11,0.3);
}

/* ========== EVIDENCE CARD ========== */
.evidence-card {
    background: var(--bg-card);
    border: 1px solid var(--glass-border);
    border-radius: var(--radius-sm);
    padding: 18px 22px;
    margin-bottom: 10px;
    transition: var(--transition);
    display: flex;
    gap: 16px;
    align-items: flex-start;
}
.evidence-card:hover {
    background: var(--bg-card-hover);
    border-color: rgba(6,182,212,0.3);
    transform: translateX(4px);
}
.ev-icon {
    width: 40px;
    height: 40px;
    border-radius: 12px;
    background: rgba(6,182,212,0.1);
    border: 1px solid rgba(6,182,212,0.2);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1rem;
    flex-shrink: 0;
}
.ev-content { flex: 1; min-width: 0; }
.ev-title {
    font-weight: 600;
    font-size: 0.92rem;
    color: var(--text-primary);
    margin-bottom: 4px;
    line-height: 1.4;
}
.ev-url {
    font-size: 0.75rem;
    font-family: 'JetBrains Mono', monospace;
    color: var(--accent-cyan);
    word-break: break-all;
    opacity: 0.8;
}
.ev-url a { color: inherit; text-decoration: none; }
.ev-url a:hover { text-decoration: underline; }
.ev-meta {
    font-size: 0.72rem;
    color: var(--text-muted);
    margin-top: 6px;
    display: flex;
    gap: 12px;
}
.ev-meta-item {
    display: flex; align-items: center; gap: 4px;
}

/* ========== TABS ========== */
[data-testid="stTabs"] button[role="tab"] {
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    color: var(--text-muted) !important;
    border-bottom: 2px solid transparent !important;
    padding: 12px 20px !important;
    transition: var(--transition) !important;
    letter-spacing: 0.01em !important;
}
[data-testid="stTabs"] button[role="tab"]:hover {
    color: var(--text-primary) !important;
    background: rgba(124,58,237,0.05) !important;
}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
    color: var(--accent-purple) !important;
    border-bottom-color: var(--accent-purple) !important;
    background: rgba(124,58,237,0.06) !important;
}

/* ========== BUTTONS ========== */
.stButton > button {
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    border-radius: 12px !important;
    transition: var(--transition-spring) !important;
    border: 1px solid var(--glass-border) !important;
    letter-spacing: 0.01em !important;
}
.stButton > button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"] {
    background: var(--gradient-main) !important;
    border: none !important;
    color: #fff !important;
    padding: 0.65rem 2rem !important;
    font-size: 0.95rem !important;
    box-shadow: 0 6px 24px rgba(124,58,237,0.3) !important;
    position: relative !important;
    overflow: hidden !important;
}
.stButton > button[kind="primary"]::after,
.stButton > button[data-testid="stBaseButton-primary"]::after {
    content: '';
    position: absolute;
    inset: 0;
    background: linear-gradient(135deg, rgba(255,255,255,0.1) 0%, transparent 50%);
    pointer-events: none;
}
.stButton > button[kind="primary"]:hover,
.stButton > button[data-testid="stBaseButton-primary"]:hover {
    transform: translateY(-3px) scale(1.02) !important;
    box-shadow: 0 12px 40px rgba(124,58,237,0.45) !important;
}
.stButton > button[kind="primary"]:active,
.stButton > button[data-testid="stBaseButton-primary"]:active {
    transform: translateY(0) scale(0.98) !important;
}

/* ========== DOWNLOAD BUTTONS ========== */
.stDownloadButton > button {
    background: var(--bg-card) !important;
    border: 1px solid var(--glass-border) !important;
    color: var(--text-primary) !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
    transition: var(--transition-spring) !important;
    backdrop-filter: blur(10px) !important;
}
.stDownloadButton > button:hover {
    background: var(--bg-card-hover) !important;
    border-color: var(--accent-purple) !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 24px rgba(124,58,237,0.15) !important;
}

/* ========== INPUTS ========== */
textarea, .stTextArea textarea {
    background: rgba(255,255,255,0.02) !important;
    border: 1px solid var(--glass-border) !important;
    border-radius: var(--radius-xs) !important;
    color: var(--text-primary) !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.9rem !important;
    transition: var(--transition) !important;
    line-height: 1.6 !important;
}
textarea:focus, .stTextArea textarea:focus {
    border-color: var(--accent-violet) !important;
    box-shadow: 0 0 0 3px rgba(124,58,237,0.15), 0 4px 16px rgba(124,58,237,0.1) !important;
}

[data-testid="stDateInput"] input {
    background: rgba(255,255,255,0.02) !important;
    border: 1px solid var(--glass-border) !important;
    border-radius: var(--radius-xs) !important;
    color: var(--text-primary) !important;
}

/* ========== EXPANDER ========== */
[data-testid="stExpander"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--glass-border) !important;
    border-radius: var(--radius-sm) !important;
    overflow: hidden !important;
}
[data-testid="stExpander"]:hover {
    border-color: var(--glass-border-hover) !important;
}

/* ========== STATUS / ALERTS ========== */
.stAlert, [data-testid="stAlert"] {
    border-radius: var(--radius-sm) !important;
    border: 1px solid var(--glass-border) !important;
}

/* ========== PIPELINE PROGRESS ========== */
@keyframes pulseGlow {
    0%, 100% { box-shadow: 0 0 12px rgba(124,58,237,0.15); }
    50% { box-shadow: 0 0 36px rgba(124,58,237,0.35), 0 0 60px rgba(6,182,212,0.15); }
}
.pulse-border {
    animation: pulseGlow 2.5s ease-in-out infinite;
    border: 1px solid rgba(124,58,237,0.3) !important;
}

/* Node timeline */
.pipeline-timeline {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0;
    padding: 20px 16px;
    margin: 12px 0;
    background: var(--bg-card);
    border: 1px solid var(--glass-border);
    border-radius: var(--radius);
}
.pipe-node {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
    position: relative;
}
.pipe-dot {
    width: 40px;
    height: 40px;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1rem;
    font-weight: 700;
    background: var(--bg-secondary);
    border: 2px solid var(--glass-border);
    color: var(--text-muted);
    transition: var(--transition-spring);
    position: relative;
    z-index: 1;
}
.pipe-dot.active {
    background: var(--accent-violet);
    border-color: var(--accent-violet);
    color: #fff;
    box-shadow: 0 0 20px rgba(124,58,237,0.5), 0 0 40px rgba(124,58,237,0.2);
    animation: activePulse 1.5s ease-in-out infinite;
}
@keyframes activePulse {
    0%, 100% { box-shadow: 0 0 20px rgba(124,58,237,0.5); }
    50% { box-shadow: 0 0 30px rgba(124,58,237,0.7), 0 0 50px rgba(124,58,237,0.3); }
}
.pipe-dot.done {
    background: rgba(16,185,129,0.12);
    border-color: var(--accent-emerald);
    color: var(--accent-emerald);
}
.pipe-label {
    font-size: 0.65rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: var(--text-muted);
    transition: var(--transition);
}
.pipe-label.active { color: var(--accent-purple); }
.pipe-label.done { color: var(--accent-emerald); }
.pipe-connector {
    width: 48px;
    height: 2px;
    background: var(--glass-border);
    margin: 0 4px;
    margin-bottom: 24px;
    transition: var(--transition);
    border-radius: 2px;
}
.pipe-connector.done {
    background: linear-gradient(90deg, var(--accent-emerald), var(--accent-violet));
    height: 3px;
    box-shadow: 0 0 8px rgba(16,185,129,0.3);
}
.pipe-connector.active {
    background: linear-gradient(90deg, var(--accent-emerald), var(--accent-violet));
    animation: connectorPulse 1.5s infinite;
}
@keyframes connectorPulse {
    0%, 100% { opacity: 0.5; }
    50% { opacity: 1; }
}

/* ========== EMPTY STATE ========== */
.empty-state {
    text-align: center;
    padding: 70px 40px;
    position: relative;
}
.empty-state-icon {
    font-size: 4rem;
    margin-bottom: 20px;
    display: inline-block;
    animation: float 3s ease-in-out infinite;
}
@keyframes float {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-12px); }
}
.empty-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.6rem;
    font-weight: 700;
    background: var(--gradient-main);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 10px;
}
.empty-desc {
    color: var(--text-secondary);
    font-size: 1rem;
    max-width: 520px;
    margin: 0 auto;
    line-height: 1.65;
}

/* Step cards in empty state */
.steps-grid {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 12px;
    margin-top: 32px;
    max-width: 700px;
    margin-left: auto;
    margin-right: auto;
}
.step-card {
    background: var(--bg-card);
    border: 1px solid var(--glass-border);
    border-radius: var(--radius-sm);
    padding: 18px 12px;
    text-align: center;
    transition: var(--transition-spring);
    cursor: default;
}
.step-card:hover {
    border-color: var(--accent-violet);
    transform: translateY(-6px);
    box-shadow: 0 12px 32px rgba(124,58,237,0.12);
}
.step-card .step-num {
    font-size: 0.6rem;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: var(--text-muted);
    font-weight: 700;
    margin-bottom: 8px;
}
.step-card .step-icon {
    font-size: 1.4rem;
    margin-bottom: 6px;
    display: block;
}
.step-card .step-name {
    font-size: 0.78rem;
    font-weight: 600;
    color: var(--text-primary);
}

/* ========== SECTION HEADERS ========== */
.section-header {
    display: flex;
    align-items: center;
    gap: 10px;
    margin: 24px 0 16px;
}
.section-header .sh-icon {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1rem;
    flex-shrink: 0;
}
.section-header .sh-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.15rem;
    font-weight: 700;
    color: var(--text-primary);
}
.section-header .sh-count {
    margin-left: auto;
    font-size: 0.72rem;
    font-weight: 600;
    color: var(--text-muted);
    background: var(--bg-card);
    border: 1px solid var(--glass-border);
    padding: 4px 12px;
    border-radius: 100px;
}

/* ========== BLOG TITLE CARD ========== */
.title-card {
    background: var(--bg-card);
    border: 1px solid var(--glass-border);
    border-radius: var(--radius);
    padding: 32px 36px;
    margin-bottom: 20px;
    position: relative;
    overflow: hidden;
}
.title-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 100%; height: 4px;
    background: var(--gradient-main);
}
.title-card .tc-label {
    font-size: 0.68rem;
    text-transform: uppercase;
    letter-spacing: 2px;
    color: var(--text-muted);
    font-weight: 700;
    margin-bottom: 10px;
}
.title-card .tc-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.7rem;
    font-weight: 700;
    background: var(--gradient-main);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1.3;
}

/* ========== SIDEBAR FOOTER ========== */
.sidebar-footer {
    text-align: center;
    padding: 16px 0;
    border-top: 1px solid var(--glass-border);
    margin-top: 12px;
}
.sidebar-footer .tech-badges {
    display: flex;
    gap: 8px;
    justify-content: center;
    margin-top: 8px;
}
.sidebar-footer .tech-badge {
    font-size: 0.62rem;
    font-weight: 600;
    padding: 3px 10px;
    border-radius: 100px;
    border: 1px solid var(--glass-border);
    color: var(--text-muted);
    background: var(--bg-card);
}

/* ========== GENERATION STATUS ========== */
.gen-status {
    background: var(--bg-card);
    border: 1px solid rgba(124,58,237,0.25);
    border-radius: var(--radius);
    padding: 28px 32px;
    text-align: center;
    position: relative;
    overflow: hidden;
    animation: pulseGlow 2.5s ease-in-out infinite;
}
.gen-status::before {
    content: '';
    position: absolute;
    inset: 0;
    background: radial-gradient(ellipse at center, rgba(124,58,237,0.06) 0%, transparent 70%);
    pointer-events: none;
}
.gen-spinner {
    display: inline-block;
    width: 28px; height: 28px;
    border: 3px solid var(--glass-border);
    border-top: 3px solid var(--accent-violet);
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
    margin-bottom: 14px;
}
@keyframes spin {
    to { transform: rotate(360deg); }
}
.gen-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.3rem;
    font-weight: 700;
    color: var(--text-primary);
    margin-bottom: 6px;
}
.gen-desc {
    color: var(--text-secondary);
    font-size: 0.88rem;
}

/* ========== PARTICLE BG ========== */
.particles-bg {
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: -1;
    overflow: hidden;
}
.particle {
    position: absolute;
    width: 3px; height: 3px;
    background: rgba(124,58,237,0.3);
    border-radius: 50%;
    animation: drift linear infinite;
}
@keyframes drift {
    0% { transform: translateY(100vh) translateX(0); opacity: 0; }
    10% { opacity: 1; }
    90% { opacity: 1; }
    100% { transform: translateY(-10vh) translateX(40px); opacity: 0; }
}

/* ========== AMBIENT GLOW ========== */
.ambient-glow {
    position: fixed;
    pointer-events: none;
    z-index: -1;
}
.glow-orb-1 {
    width: 500px; height: 500px;
    background: radial-gradient(circle, rgba(124,58,237,0.05) 0%, transparent 70%);
    top: -150px; right: -100px;
    border-radius: 50%;
    animation: orbFloat 8s ease-in-out infinite;
}
.glow-orb-2 {
    width: 400px; height: 400px;
    background: radial-gradient(circle, rgba(6,182,212,0.04) 0%, transparent 70%);
    bottom: -100px; left: -100px;
    border-radius: 50%;
    animation: orbFloat 10s ease-in-out infinite reverse;
}
.glow-orb-3 {
    width: 300px; height: 300px;
    background: radial-gradient(circle, rgba(236,72,153,0.03) 0%, transparent 70%);
    top: 40%; left: 50%;
    border-radius: 50%;
    animation: orbFloat 12s ease-in-out infinite 2s;
}
@keyframes orbFloat {
    0%, 100% { transform: translate(0, 0); }
    33% { transform: translate(30px, -20px); }
    66% { transform: translate(-20px, 15px); }
}

/* ========== CODE BLOCK ========== */
.stCodeBlock, [data-testid="stCode"] {
    border-radius: var(--radius-sm) !important;
    border: 1px solid var(--glass-border) !important;
}

/* MARKDOWN preview specific */
.md-preview-container {
    background: var(--bg-card);
    border: 1px solid var(--glass-border);
    border-radius: var(--radius);
    padding: 36px 40px;
    line-height: 1.8;
}

/* Radio buttons */
[data-testid="stSidebar"] .stRadio > div { gap: 2px !important; }
[data-testid="stSidebar"] .stRadio label {
    font-size: 0.82rem !important;
    padding: 6px 12px !important;
    border-radius: var(--radius-xs) !important;
    transition: var(--transition-fast) !important;
}
[data-testid="stSidebar"] .stRadio label:hover {
    background: var(--bg-card-hover) !important;
}

/* Divider in sidebar */
[data-testid="stSidebar"] hr {
    border: none;
    height: 1px;
    background: var(--glass-border);
    margin: 1.2rem 0;
}
</style>
"""

# ═══════════════════════════════════════════════════════════════
#  PARTICLE BACKGROUND HTML
# ═══════════════════════════════════════════════════════════════
PARTICLES_HTML = """
<div class="particles-bg">""" + "".join([
    f'<div class="particle" style="left:{i*7 % 97}%; animation-duration:{8 + i*1.3 % 7:.1f}s; animation-delay:{i*0.4 % 5:.1f}s; width:{2 + i%3}px; height:{2 + i%3}px; opacity:{0.15 + (i%4)*0.08:.2f};"></div>'
    for i in range(18)
]) + """</div>
<div class="ambient-glow glow-orb-1"></div>
<div class="ambient-glow glow-orb-2"></div>
<div class="ambient-glow glow-orb-3"></div>
"""


# ═══════════════════════════════════════════════════════════════
#  Helpers
# ═══════════════════════════════════════════════════════════════
def safe_slug(title: str) -> str:
    s = title.strip().lower()
    s = re.sub(r"[^a-z0-9 _-]+", "", s)
    s = re.sub(r"\s+", "_", s).strip("_")
    return s or "blog"


def bundle_zip(md_text: str, md_filename: str, images_dir: Path) -> bytes:
    buf = BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr(md_filename, md_text.encode("utf-8"))
        if images_dir.exists() and images_dir.is_dir():
            for p in images_dir.rglob("*"):
                if p.is_file():
                    z.write(p, arcname=str(p))
    return buf.getvalue()


def images_zip(images_dir: Path) -> Optional[bytes]:
    if not images_dir.exists() or not images_dir.is_dir():
        return None
    buf = BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for p in images_dir.rglob("*"):
            if p.is_file():
                z.write(p, arcname=str(p))
    return buf.getvalue()


def try_stream(graph_app, inputs: Dict[str, Any]) -> Iterator[Tuple[str, Any]]:
    """Stream graph progress and yield final state. Runs graph exactly ONCE."""
    accumulated: Dict[str, Any] = {}

    try:
        for step in graph_app.stream(inputs, stream_mode="updates"):
            yield ("updates", step)
            # Merge each node's output into accumulated state
            if isinstance(step, dict):
                for node_name, node_output in step.items():
                    if isinstance(node_output, dict):
                        for k, v in node_output.items():
                            # Handle Annotated[List, operator.add] reducer fields
                            if k == "sections" and isinstance(v, list):
                                accumulated.setdefault(k, []).extend(v)
                            else:
                                accumulated[k] = v
        yield ("final", accumulated)
        return
    except Exception:
        pass

    # Fallback: invoke directly (runs graph once)
    out = graph_app.invoke(inputs)
    yield ("final", out)


def extract_latest_state(current_state: Dict[str, Any], step_payload: Any) -> Dict[str, Any]:
    if isinstance(step_payload, dict):
        if len(step_payload) == 1 and isinstance(next(iter(step_payload.values())), dict):
            inner = next(iter(step_payload.values()))
            current_state.update(inner)
        else:
            current_state.update(step_payload)
    return current_state


# ═══════════════════════════════════════════════════════════════
#  Markdown renderer — supports local images
# ═══════════════════════════════════════════════════════════════
_MD_IMG_RE = re.compile(r"!\[(?P<alt>[^\]]*)\]\((?P<src>[^)]+)\)")
_CAPTION_LINE_RE = re.compile(r"^\*(?P<cap>.+)\*$")


def _resolve_image_path(src: str) -> Path:
    src = src.strip().lstrip("./")
    return Path(src).resolve()


def render_markdown_with_local_images(md: str):
    matches = list(_MD_IMG_RE.finditer(md))
    if not matches:
        st.markdown(md, unsafe_allow_html=False)
        return

    parts: List[Tuple[str, str]] = []
    last = 0
    for m in matches:
        before = md[last : m.start()]
        if before:
            parts.append(("md", before))
        alt = (m.group("alt") or "").strip()
        src = (m.group("src") or "").strip()
        parts.append(("img", f"{alt}|||{src}"))
        last = m.end()

    tail = md[last:]
    if tail:
        parts.append(("md", tail))

    i = 0
    while i < len(parts):
        kind, payload = parts[i]

        if kind == "md":
            st.markdown(payload, unsafe_allow_html=False)
            i += 1
            continue

        alt, src = payload.split("|||", 1)

        caption = None
        if i + 1 < len(parts) and parts[i + 1][0] == "md":
            nxt = parts[i + 1][1].lstrip()
            if nxt.strip():
                first_line = nxt.splitlines()[0].strip()
                mcap = _CAPTION_LINE_RE.match(first_line)
                if mcap:
                    caption = mcap.group("cap").strip()
                    rest = "\n".join(nxt.splitlines()[1:])
                    parts[i + 1] = ("md", rest)

        if src.startswith("http://") or src.startswith("https://"):
            st.image(src, caption=caption or (alt or None), use_container_width=True)
        else:
            img_path = _resolve_image_path(src)
            if img_path.exists():
                st.image(str(img_path), caption=caption or (alt or None), use_container_width=True)
            else:
                st.warning(f"Image not found: `{src}` (looked for `{img_path}`)")
        i += 1


# ═══════════════════════════════════════════════════════════════
#  Past blogs helpers
# ═══════════════════════════════════════════════════════════════
def list_past_blogs() -> List[Path]:
    cwd = Path(".")
    files = [p for p in cwd.glob("*.md") if p.is_file()]
    files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return files


def read_md_file(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace")


def extract_title_from_md(md: str, fallback: str) -> str:
    for line in md.splitlines():
        if line.startswith("# "):
            t = line[2:].strip()
            return t or fallback
    return fallback


# ═══════════════════════════════════════════════════════════════
#  HTML component renderers
# ═══════════════════════════════════════════════════════════════
def render_metric_cards(metrics: List[Tuple[str, str]], small_values: bool = False):
    """Render a grid of glassmorphic metric cards."""
    cards_html = '<div class="metric-row">'
    for label, value in metrics:
        val_class = "value-sm" if small_values else "value"
        cards_html += f'''
        <div class="metric-card">
            <div class="label">{label}</div>
            <div class="{val_class}">{value}</div>
        </div>'''
    cards_html += '</div>'
    st.markdown(cards_html, unsafe_allow_html=True)


def render_section_header(icon: str, title: str, count: Optional[int] = None, bg_color: str = "rgba(124,58,237,0.1)"):
    """Render a styled section header with icon and optional count badge."""
    count_html = f'<span class="sh-count">{count} items</span>' if count is not None else ""
    html = f'''
    <div class="section-header">
        <div class="sh-icon" style="background: {bg_color};">{icon}</div>
        <div class="sh-title">{title}</div>
        {count_html}
    </div>'''
    st.markdown(html, unsafe_allow_html=True)


def render_task_card(task: dict):
    """Render a single task as a rich card."""
    tid = task.get("id", "?")
    title = task.get("title", "Untitled")
    goal = task.get("goal", "")
    words = task.get("target_words", "")
    tags = task.get("tags", [])
    research = task.get("requires_research", False)
    citations = task.get("requires_citations", False)
    code = task.get("requires_code", False)

    badges_html = f'<span class="badge">🎯 {words} words</span>'
    if research:
        badges_html += '<span class="badge active">🔬 Research</span>'
    if citations:
        badges_html += '<span class="badge cite-badge">📎 Citations</span>'
    if code:
        badges_html += '<span class="badge code-badge">⌨️ Code</span>'
    for tag in tags[:3]:
        badges_html += f'<span class="badge">#{tag}</span>'

    html = f'''
    <div class="task-card">
        <div class="task-header">
            <span class="task-id-badge">{tid}</span>
            <div class="task-title">{title}</div>
        </div>
        <div class="task-goal">{goal}</div>
        <div class="task-meta">{badges_html}</div>
    </div>'''
    st.markdown(html, unsafe_allow_html=True)


def render_evidence_card(ev: dict):
    """Render a single evidence item as a rich card."""
    title = ev.get("title", "Untitled")
    url = ev.get("url", "")
    pub = ev.get("published_at", "")
    source = ev.get("source", "")

    meta_items = ""
    if pub:
        meta_items += f'<span class="ev-meta-item">📅 {pub}</span>'
    if source:
        meta_items += f'<span class="ev-meta-item">🏢 {source}</span>'

    html = f'''
    <div class="evidence-card">
        <div class="ev-icon">📰</div>
        <div class="ev-content">
            <div class="ev-title">{title}</div>
            <div class="ev-url"><a href="{url}" target="_blank">{url[:90]}{"..." if len(url) > 90 else ""}</a></div>
            <div class="ev-meta">{meta_items}</div>
        </div>
    </div>'''
    st.markdown(html, unsafe_allow_html=True)


def render_pipeline_timeline(nodes_done: List[str], current_node: Optional[str] = None):
    """Render a visual pipeline progress timeline."""
    pipeline = [
        ("router", "🧭", "Route"),
        ("research", "🔬", "Research"),
        ("orchestrator", "📋", "Plan"),
        ("worker", "✏️", "Write"),
        ("reducer", "🖼️", "Reduce"),
    ]

    html = '<div class="pipeline-timeline">'
    for idx, (node, icon, label) in enumerate(pipeline):
        is_done = node in nodes_done
        is_active = node == current_node

        dot_class = "pipe-dot"
        label_class = "pipe-label"
        if is_done:
            dot_class += " done"
            label_class += " done"
        elif is_active:
            dot_class += " active"
            label_class += " active"

        display_icon = "✓" if is_done else ("⟳" if is_active else icon)

        html += f'''
        <div class="pipe-node">
            <div class="{dot_class}">{display_icon}</div>
            <div class="{label_class}">{label}</div>
        </div>'''

        if idx < len(pipeline) - 1:
            conn_class = "pipe-connector"
            if is_done:
                conn_class += " done"
            elif is_active:
                conn_class += " active"
            html += f'<div class="{conn_class}"></div>'

    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════
#  STREAMLIT APP SETUP
# ═══════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="Blog Writing Agent — AI Blog Generator",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Inject CSS + particles
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
st.markdown(PARTICLES_HTML, unsafe_allow_html=True)

# ── Hero Section ──
st.markdown("""
<div class="hero-container">
    <div class="hero-badge"><span class="dot"></span> AI Agent Active</div>
    <div class="hero-title">Blog Writing Agent</div>
    <div class="hero-sub">
        Generate <strong>production-ready</strong> blog posts with automated research,
        intelligent planning, parallel writing &amp; AI image synthesis.
    </div>
</div>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════
#  Sidebar
# ═══════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; margin-bottom: 20px; padding: 16px 0;">
        <div style="font-size: 2.2rem; margin-bottom: 6px;">✨</div>
        <div style="font-family: 'Space Grotesk', sans-serif; font-size: 1.15rem; font-weight: 700; color: var(--text-primary);">Create New Blog</div>
        <div style="font-size: 0.76rem; color: var(--text-muted); margin-top: 4px;">Describe your topic below</div>
    </div>
    """, unsafe_allow_html=True)

    topic = st.text_area(
        "Topic",
        height=110,
        placeholder="e.g. 'Self-Attention in Transformers'\nor 'This Week in AI — April 2026'",
    )
    as_of = st.date_input("📅 As-of date", value=date.today())

    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
    run_btn = st.button("✨ Generate Blog", type="primary", use_container_width=True)

    # ── Past Blogs ──
    st.markdown("---")
    st.markdown("""
    <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 12px;">
        <div style="font-size: 1.1rem;">📚</div>
        <div style="font-size: 0.9rem; font-weight: 700; color: var(--text-primary);">Past Blogs</div>
    </div>
    """, unsafe_allow_html=True)

    past_files = list_past_blogs()
    if not past_files:
        st.caption("No saved blogs found (*.md in current folder).")
        selected_md_file = None
    else:
        options: List[str] = []
        file_by_label: Dict[str, Path] = {}
        for p in past_files[:50]:
            try:
                md_text = read_md_file(p)
                title = extract_title_from_md(md_text, p.stem)
            except Exception:
                title = p.stem
            label = f"{title}  ·  {p.name}"
            options.append(label)
            file_by_label[label] = p

        selected_label = st.radio(
            "Select a blog to load",
            options=options,
            index=0,
            label_visibility="collapsed",
        )
        selected_md_file = file_by_label.get(selected_label)

        st.markdown("<div style='height: 4px;'></div>", unsafe_allow_html=True)
        if st.button("📂 Load Selected Blog", use_container_width=True):
            if selected_md_file:
                md_text = read_md_file(selected_md_file)
                st.session_state["last_out"] = {
                    "plan": None,
                    "evidence": [],
                    "image_specs": [],
                    "final": md_text,
                }
                st.session_state["topic_prefill"] = extract_title_from_md(md_text, selected_md_file.stem)

    # Sidebar footer
    st.markdown("---")
    st.markdown("""
    <div class="sidebar-footer">
        <div style="font-size: 0.7rem; color: var(--text-muted); margin-bottom: 6px;">Powered by</div>
        <div class="tech-badges">
            <span class="tech-badge">🦜 LangGraph</span>
            <span class="tech-badge">♊ Gemini</span>
            <span class="tech-badge">🎯 Tavily</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


# Prefill hint
if "topic_prefill" in st.session_state and isinstance(st.session_state["topic_prefill"], str):
    pass

# Session storage
if "last_out" not in st.session_state:
    st.session_state["last_out"] = None


# ═══════════════════════════════════════════════════════════════
#  Tabs
# ═══════════════════════════════════════════════════════════════
tab_plan, tab_evidence, tab_preview, tab_images, tab_logs = st.tabs(
    ["🧩 Plan", "🔎 Evidence", "📝 Preview", "🖼️ Images", "📋 Logs"]
)

logs: List[str] = []


def log(msg: str):
    logs.append(msg)


# ═══════════════════════════════════════════════════════════════
#  Run Pipeline
# ═══════════════════════════════════════════════════════════════
if run_btn:
    if not topic.strip():
        st.warning("⚠️ Please enter a topic to generate a blog.")
        st.stop()

    inputs: Dict[str, Any] = {
        "topic": topic.strip(),
        "mode": "",
        "needs_research": False,
        "queries": [],
        "evidence": [],
        "plan": None,
        "as_of": as_of.isoformat(),
        "recency_days": 7,
        "sections": [],
        "merged_md": "",
        "md_with_placeholders": "",
        "image_specs": [],
        "final": "",
    }

    # Generation status
    st.markdown("""
    <div class="gen-status">
        <div class="gen-spinner"></div>
        <div class="gen-title">Generating your blog post</div>
        <div class="gen-desc">The agent is routing → researching → planning → writing → creating images</div>
    </div>
    """, unsafe_allow_html=True)

    status = st.status("🚀 Running pipeline…", expanded=True)
    timeline_area = st.empty()
    progress_area = st.empty()

    current_state: Dict[str, Any] = {}
    last_node = None
    nodes_done: List[str] = []

    for kind, payload in try_stream(app, inputs):
        if kind in ("updates", "values"):
            node_name = None
            if isinstance(payload, dict) and len(payload) == 1 and isinstance(next(iter(payload.values())), dict):
                node_name = next(iter(payload.keys()))
            if node_name and node_name != last_node:
                if last_node:
                    nodes_done.append(last_node)
                status.write(f"⚡ **{node_name.replace('_', ' ').title()}** running...")
                last_node = node_name

                with timeline_area:
                    render_pipeline_timeline(nodes_done, node_name)

            current_state = extract_latest_state(current_state, payload)

            summary = {
                "mode": current_state.get("mode"),
                "needs_research": current_state.get("needs_research"),
                "queries": current_state.get("queries", [])[:5] if isinstance(current_state.get("queries"), list) else [],
                "evidence_count": len(current_state.get("evidence", []) or []),
                "tasks": len((current_state.get("plan") or {}).get("tasks", [])) if isinstance(current_state.get("plan"), dict) else None,
                "images": len(current_state.get("image_specs", []) or []),
                "sections_done": len(current_state.get("sections", []) or []),
            }
            progress_area.json(summary)
            log(f"[{kind}] {json.dumps(payload, default=str)[:1200]}")

        elif kind == "final":
            if last_node:
                nodes_done.append(last_node)
            out = payload
            st.session_state["last_out"] = out
            status.update(label="✅ Blog generated successfully!", state="complete", expanded=False)

            with timeline_area:
                render_pipeline_timeline(nodes_done)

            log("[final] received final state")


# ═══════════════════════════════════════════════════════════════
#  Render Output
# ═══════════════════════════════════════════════════════════════
out = st.session_state.get("last_out")
if out:
    # ══════════ Plan Tab ══════════
    with tab_plan:
        plan_obj = out.get("plan")
        if not plan_obj:
            st.markdown("""
            <div class="glass-card empty-state" style="padding: 50px;">
                <div class="empty-state-icon">📋</div>
                <div style="color: var(--text-muted); font-size: 0.95rem;">
                    No plan data available. Generate a blog or load one with plan info.
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            if hasattr(plan_obj, "model_dump"):
                plan_dict = plan_obj.model_dump()
            elif isinstance(plan_obj, dict):
                plan_dict = plan_obj
            else:
                plan_dict = json.loads(json.dumps(plan_obj, default=str))

            # Title card
            blog_title = plan_dict.get("blog_title", "Untitled")
            st.markdown(f"""
            <div class="title-card">
                <div class="tc-label">Blog Title</div>
                <div class="tc-title">{blog_title}</div>
            </div>
            """, unsafe_allow_html=True)

            # Metric cards
            tasks = plan_dict.get("tasks", [])
            total_words = sum(t.get("target_words", 0) for t in tasks)
            render_metric_cards([
                ("Sections", str(len(tasks))),
                ("Target Words", f"{total_words:,}"),
            ])
            render_metric_cards([
                ("Audience", plan_dict.get("audience", "—")),
                ("Tone", plan_dict.get("tone", "—")),
                ("Blog Kind", plan_dict.get("blog_kind", "—")),
            ], small_values=True)

            # Constraints
            constraints = plan_dict.get("constraints", [])
            if constraints:
                with st.expander("📐 Constraints & Guidelines"):
                    for c in constraints:
                        st.markdown(f"- {c}")

            # Task cards
            render_section_header("📝", "Section Tasks", count=len(tasks))

            for task in sorted(tasks, key=lambda t: t.get("id", 0)):
                render_task_card(task)

            # Bullets detail
            with st.expander("📌 Detailed Bullet Points"):
                for task in sorted(tasks, key=lambda t: t.get("id", 0)):
                    st.markdown(f"**{task.get('id')}. {task.get('title')}**")
                    for b in task.get("bullets", []):
                        st.markdown(f"  - {b}")
                    st.markdown("")

            # Raw JSON
            with st.expander("🔍 Raw Plan JSON"):
                st.json(plan_dict)

    # ══════════ Evidence Tab ══════════
    with tab_evidence:
        evidence = out.get("evidence") or []
        if not evidence:
            st.markdown("""
            <div class="glass-card empty-state" style="padding: 50px;">
                <div class="empty-state-icon">🔍</div>
                <div style="color: var(--text-muted); font-size: 0.95rem; max-width: 400px; margin: 0 auto;">
                    No evidence collected — this may be a closed-book topic,
                    or the Tavily API key is not configured.
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            # Normalize
            ev_list = []
            for e in evidence:
                if hasattr(e, "model_dump"):
                    ev_list.append(e.model_dump())
                elif isinstance(e, dict):
                    ev_list.append(e)

            dated = sum(1 for e in ev_list if e.get("published_at"))
            render_metric_cards([
                ("Sources Found", str(len(ev_list))),
                ("With Dates", str(dated)),
                ("Unique Domains", str(len(set(
                    re.sub(r'https?://(www\.)?', '', e.get('url', '')).split('/')[0]
                    for e in ev_list if e.get('url')
                )))),
            ])

            render_section_header("📰", "Collected Sources", count=len(ev_list), bg_color="rgba(6,182,212,0.1)")

            for ev in ev_list:
                render_evidence_card(ev)

    # ══════════ Preview Tab ══════════
    with tab_preview:
        final_md = out.get("final") or ""
        if not final_md:
            st.markdown("""
            <div class="glass-card empty-state" style="padding: 50px;">
                <div class="empty-state-icon">📄</div>
                <div style="color: var(--text-muted); font-size: 0.95rem;">
                    No markdown content yet. Generate a blog to see the preview.
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            word_count = len(final_md.split())
            section_count = final_md.count("\n## ")
            char_count = len(final_md)
            read_time = max(1, word_count // 230)

            render_metric_cards([
                ("Words", f"{word_count:,}"),
                ("Sections", str(section_count)),
                ("Read Time", f"~{read_time} min"),
                ("Characters", f"{char_count:,}"),
            ])

            # Rendered preview
            st.markdown('<div class="md-preview-container">', unsafe_allow_html=True)
            render_markdown_with_local_images(final_md)
            st.markdown('</div>', unsafe_allow_html=True)

            # Download buttons
            plan_obj = out.get("plan")
            if hasattr(plan_obj, "blog_title"):
                blog_title = plan_obj.blog_title
            elif isinstance(plan_obj, dict):
                blog_title = plan_obj.get("blog_title", "blog")
            else:
                blog_title = extract_title_from_md(final_md, "blog")

            md_filename = f"{safe_slug(blog_title)}.md"

            st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
            col1, col2, col3 = st.columns([1, 1, 1])
            with col1:
                st.download_button(
                    "⬇️ Markdown",
                    data=final_md.encode("utf-8"),
                    file_name=md_filename,
                    mime="text/markdown",
                    use_container_width=True,
                )
            with col2:
                bundle = bundle_zip(final_md, md_filename, Path("images"))
                st.download_button(
                    "📦 Bundle (MD + Images)",
                    data=bundle,
                    file_name=f"{safe_slug(blog_title)}_bundle.zip",
                    mime="application/zip",
                    use_container_width=True,
                )
            with col3:
                # Copy markdown as raw text
                st.download_button(
                    "📋 Raw Text",
                    data=final_md.encode("utf-8"),
                    file_name=f"{safe_slug(blog_title)}.txt",
                    mime="text/plain",
                    use_container_width=True,
                )

    # ══════════ Images Tab ══════════
    with tab_images:
        specs = out.get("image_specs") or []
        images_dir = Path("images")

        if not specs and not images_dir.exists():
            st.markdown("""
            <div class="glass-card empty-state" style="padding: 50px;">
                <div class="empty-state-icon">🖼️</div>
                <div style="color: var(--text-muted); font-size: 0.95rem;">
                    No images generated for this blog.
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            if specs:
                render_metric_cards([("Images Planned", str(len(specs)))])
                render_section_header("🎨", "Image Specifications", count=len(specs), bg_color="rgba(236,72,153,0.1)")

                for spec in specs:
                    st.markdown(f"""
                    <div class="glass-card" style="padding: 20px 24px;">
                        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 8px;">
                            <span style="background: var(--gradient-warm); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-weight: 700; font-size: 0.9rem;">{spec.get("placeholder", "")}</span>
                            <span style="font-size: 0.75rem; color: var(--text-muted);">→ {spec.get("filename", "")}</span>
                        </div>
                        <div style="font-size: 0.88rem; color: var(--text-primary); margin-bottom: 6px;">{spec.get("caption", "")}</div>
                        <div style="font-size: 0.78rem; color: var(--text-muted); font-family: 'JetBrains Mono', monospace; background: var(--bg-secondary); padding: 8px 12px; border-radius: 8px; margin-top: 8px;">
                            Prompt: {spec.get("prompt", "")[:150]}{"..." if len(spec.get("prompt", "")) > 150 else ""}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

            if images_dir.exists():
                files = [p for p in images_dir.iterdir() if p.is_file()]
                if not files:
                    st.warning("images/ directory exists but is empty.")
                else:
                    render_section_header("🖼️", "Generated Images", count=len(files), bg_color="rgba(16,185,129,0.1)")
                    cols = st.columns(min(3, len(files)))
                    for idx, p in enumerate(sorted(files)):
                        with cols[idx % len(cols)]:
                            st.image(str(p), caption=p.name, use_container_width=True)

                z = images_zip(images_dir)
                if z:
                    st.download_button(
                        "⬇️ Download All Images (ZIP)",
                        data=z,
                        file_name="images.zip",
                        mime="application/zip",
                        use_container_width=True,
                    )

    # ══════════ Logs Tab ══════════
    with tab_logs:
        render_section_header("📋", "Execution Log")

        if "logs" not in st.session_state:
            st.session_state["logs"] = []
        if logs:
            st.session_state["logs"].extend(logs)

        log_text = "\n\n".join(st.session_state["logs"][-80:])
        if log_text:
            st.code(log_text, language="json")
        else:
            st.markdown("""
            <div class="glass-card" style="text-align: center; padding: 40px;">
                <div style="color: var(--text-muted); font-size: 0.9rem;">
                    No logs yet. Generate a blog to see execution logs.
                </div>
            </div>
            """, unsafe_allow_html=True)

else:
    # ══════════ Empty State ══════════
    st.markdown("""
    <div class="glass-card empty-state">
        <div class="empty-state-icon">✍️</div>
        <div class="empty-title">Ready to write something amazing</div>
        <div class="empty-desc">
            Enter a topic in the sidebar and click <strong>Generate Blog</strong> to start.
            The agent will automatically route, research, plan, write &amp; generate images.
        </div>
        <div class="steps-grid">
            <div class="step-card">
                <div class="step-num">Step 1</div>
                <div class="step-icon">🧭</div>
                <div class="step-name">Route</div>
            </div>
            <div class="step-card">
                <div class="step-num">Step 2</div>
                <div class="step-icon">🔬</div>
                <div class="step-name">Research</div>
            </div>
            <div class="step-card">
                <div class="step-num">Step 3</div>
                <div class="step-icon">📋</div>
                <div class="step-name">Plan</div>
            </div>
            <div class="step-card">
                <div class="step-num">Step 4</div>
                <div class="step-icon">✏️</div>
                <div class="step-name">Write</div>
            </div>
            <div class="step-card">
                <div class="step-num">Step 5</div>
                <div class="step-icon">🖼️</div>
                <div class="step-name">Images</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
