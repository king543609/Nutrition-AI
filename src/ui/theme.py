import os
import json
import logging
import streamlit as st
from streamlit_lottie import st_lottie

logger = logging.getLogger(__name__)

# ── The Modern Archivist CSS ── PROFESSIONAL OVERHAUL ────────────────────────
FULL_CSS = """
    <style>
    /* ===== Google Fonts: Newsreader (editorial) + Inter (body) ===== */
    @import url('https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,300..700;1,6..72,300..700&family=Inter:wght@300;400;500;600;700&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@24,400,0,0&display=swap');

    .material-symbols-outlined {
        font-family: 'Material Symbols Outlined' !important;
        font-weight: normal;
        font-style: normal;
        font-size: 24px;
        line-height: 1;
        letter-spacing: normal;
        text-transform: none;
        display: inline-block;
        white-space: nowrap;
        word-wrap: normal;
        direction: ltr;
        -webkit-font-feature-settings: 'liga';
        -webkit-font-smoothing: antialiased;
    }
    
    /* ===== Design Tokens ===== */
    :root {
        --primary:                 #031F41;
        --primary-container:       #1D3557;
        --primary-hover:           #243f6a;
        --on-primary:              #FFFFFF;
        --on-primary-container:    #8198BC;

        --secondary:               #4C616C;
        --secondary-container:     #CFE6F2;

        --tertiary:                #735C00;
        --tertiary-container:      #CBA72F;
        --tertiary-dim:            #E9C349;

        --background:              #F2F3F5;
        --surface:                 #F8F9FA;
        --surface-low:             #EDEEF0;
        --surface-lowest:          #FFFFFF;
        --surface-highest:         #E1E3E4;

        --on-surface:              #191C1D;
        --on-surface-variant:      #44474E;
        --outline-variant:         rgba(116, 119, 127, 0.18);
        --outline:                 #74777F;

        --font-headline:           'Newsreader', Georgia, serif;
        --font-body:               'Inter', system-ui, sans-serif;

        --radius-sm:               6px;
        --radius-md:               10px;
        --radius-lg:               14px;
        --radius-xl:               20px;
        --radius-full:             9999px;

        --shadow-xs:               0 1px 3px rgba(25,28,29,0.04);
        --shadow-sm:               0 4px 12px rgba(25,28,29,0.05);
        --shadow-md:               0 8px 24px rgba(25,28,29,0.07);
        --shadow-lg:               0 16px 40px rgba(29,53,87,0.10);
        --shadow-gold:             0 8px 24px rgba(203,167,47,0.20);

        --transition-fast:         all 0.15s ease;
        --transition:              all 0.30s cubic-bezier(0.4, 0, 0.2, 1);
        --transition-slow:         all 0.55s cubic-bezier(0.4, 0, 0.2, 1);

        --sidebar-width:           260px;
        --topbar-height:           64px;
    }

    /* ===== Base Resets ===== */
    *, *::before, *::after { box-sizing: border-box; }

    html, body, .stApp {
        background-color: var(--background) !important;
        color: var(--on-surface) !important;
        font-family: var(--font-body);
        -webkit-font-smoothing: antialiased;
        -moz-osx-font-smoothing: grayscale;
    }

    /* Hide Streamlit chrome */
    #MainMenu, footer, header, .stDeployButton { display: none !important; }
    [data-testid="stToolbar"] { display: none !important; }

    /* ===== Typography ===== */
    h1, h2, h3, h4, h5, h6, .font-headline {
        font-family: var(--font-headline) !important;
        color: var(--primary-container) !important;
        letter-spacing: -0.02em;
        line-height: 1.2;
    }
    p, li, label, .font-body {
        font-family: var(--font-body);
    }

    /* ===== Scrollbar Styling ===== */
    ::-webkit-scrollbar { width: 5px; height: 5px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb {
        background: var(--outline-variant);
        border-radius: var(--radius-full);
    }
    ::-webkit-scrollbar-thumb:hover { background: var(--outline); }

    /* ═══════════════════════════════════════════════════════════════════
       SIDEBAR — The Archivist Navigation
    ═══════════════════════════════════════════════════════════════════ */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #F6F7F9 0%, #EDEEF1 100%) !important;
        border-right: none !important;
        box-shadow: 4px 0 32px rgba(25,28,29,0.05) !important;
        width: var(--sidebar-width) !important;
    }
    [data-testid="stSidebar"] > div:first-child {
        padding: 1.25rem 0.75rem !important;
    }
    [data-testid="stSidebarNav"] { display: none !important; }

    /* Brand Block */
    .brand-block {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 0.5rem 0.75rem 1.75rem;
        border-bottom: 1px solid var(--outline-variant);
        margin-bottom: 1.25rem;
    }
    .brand-icon {
        width: 40px;
        height: 40px;
        border-radius: 50%;
        background: linear-gradient(145deg, #243f6a 0%, #031F41 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
        box-shadow: 0 4px 12px rgba(3,31,65,0.30);
    }
    .brand-icon .material-symbols-outlined {
        font-size: 20px !important;
        color: #CBA72F !important;
        font-variation-settings: 'FILL' 1, 'wght' 400, 'GRAD' 0, 'opsz' 24;
    }
    .brand-name {
        font-family: var(--font-headline) !important;
        font-size: 1.3rem !important;
        font-weight: 700 !important;
        color: var(--primary-container) !important;
        letter-spacing: -0.02em;
        line-height: 1.1;
    }
    .brand-tagline {
        font-family: var(--font-body) !important;
        font-size: 0.685rem !important;
        font-weight: 400;
        color: var(--on-surface-variant);
        letter-spacing: 0.02em;
        opacity: 0.8;
    }

    /* Section Labels */
    .sidebar-label {
        font-size: 0.62rem !important;
        font-weight: 700 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.12em !important;
        color: var(--on-surface-variant) !important;
        opacity: 0.6;
        margin: 1.4rem 0 0.5rem 0.25rem !important;
        display: block;
    }

    /* Nav Items */
    .nav-item {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 0.6rem 0.85rem;
        border-radius: var(--radius-md);
        font-size: 0.875rem;
        font-weight: 500;
        color: var(--on-surface-variant);
        cursor: pointer;
        transition: var(--transition-fast);
        margin-bottom: 2px;
    }
    .nav-item:hover {
        background: rgba(29,53,87,0.06);
        color: var(--primary-container);
    }
    .nav-item.active {
        background: var(--primary-container);
        color: #FFFFFF;
        box-shadow: var(--shadow-sm);
    }
    .nav-item.active .nav-icon { color: #CBA72F !important; }
    .nav-icon {
        font-size: 18px !important;
        font-variation-settings: 'FILL' 0, 'wght' 400, 'GRAD' 0, 'opsz' 24;
    }
    .nav-sub {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 0.45rem 0.85rem 0.45rem 2.5rem;
        border-radius: var(--radius-md);
        font-size: 0.78rem;
        color: var(--on-surface-variant);
        cursor: pointer;
        opacity: 0.85;
        transition: var(--transition-fast);
        margin-bottom: 1px;
        position: relative;
    }
    .nav-sub::before {
        content: '';
        position: absolute;
        left: 1.15rem;
        width: 5px;
        height: 5px;
        border-radius: 50%;
        background: var(--tertiary-container);
    }
    .nav-sub:hover { background: rgba(29,53,87,0.04); }

    /* Sidebar Library Items */
    .library-item {
        display: flex;
        align-items: flex-start;
        gap: 8px;
        padding: 0.55rem 0.85rem;
        border-radius: var(--radius-md);
        transition: var(--transition-fast);
        margin-bottom: 1px;
    }
    .library-item:hover { background: rgba(29,53,87,0.05); }
    .library-dot {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: var(--tertiary-container);
        margin-top: 0.45rem;
        flex-shrink: 0;
    }
    .library-text {
        font-size: 0.8rem;
        color: var(--on-surface-variant);
        line-height: 1.4;
    }

    /* Status Badge */
    .status-badge {
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 0.6rem 0.85rem;
        border-radius: var(--radius-md);
        background: rgba(203,167,47,0.08);
        border: 1px solid rgba(203,167,47,0.20);
        margin: 0 0 0.5rem;
    }
    .status-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #33A854;
        flex-shrink: 0;
        box-shadow: 0 0 0 3px rgba(51,168,84,0.2);
    }
    .status-dot.offline { background: #9AA0A6; box-shadow: none; }
    .status-text {
        font-size: 0.75rem;
        color: var(--on-surface-variant);
        font-weight: 500;
    }

    /* Sidebar Buttons */
        box-shadow: none !important;
    }

    [data-testid="stSidebar"] .stCaption {
        font-size: 0.72rem !important;
        color: var(--on-surface-variant) !important;
        opacity: 0.75;
    }
    [data-testid="stSidebar"] hr {
        border-color: var(--outline-variant) !important;
        margin: 0.75rem 0 !important;
    }
    [data-testid="stSidebar"] ul, [data-testid="stSidebar"] li {
        list-style: none !important;
        padding: 0 !important;
        margin: 0 !important;
        font-size: 0.82rem !important;
        color: var(--on-surface-variant) !important;
        line-height: 2.0 !important;
    }

    /* ═══════════════════════════════════════════════════════════════════
       TOP APP BAR — Glassmorphism
    ═══════════════════════════════════════════════════════════════════ */
    .top-bar {
        position: fixed;
        top: 0;
        left: var(--sidebar-width);
        right: 0;
        height: var(--topbar-height);
        background: rgba(242, 243, 245, 0.82);
        backdrop-filter: blur(24px) saturate(1.6);
        -webkit-backdrop-filter: blur(24px) saturate(1.6);
        z-index: 999;
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0 2rem;
        border-bottom: 1px solid var(--outline-variant);
        box-shadow: 0 2px 16px rgba(25,28,29,0.04);
    }
    .top-bar-title {
        font-family: var(--font-headline) !important;
        font-size: 1.05rem !important;
        font-weight: 500 !important;
        color: var(--on-surface) !important;
        letter-spacing: -0.01em;
    }
    .status-chip {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        padding: 5px 13px;
        border-radius: var(--radius-full);
        font-size: 0.72rem;
        font-weight: 500;
        font-family: var(--font-body);
        background: var(--surface-lowest);
        border: 1px solid var(--outline-variant);
        box-shadow: var(--shadow-xs);
        color: var(--on-surface-variant);
        letter-spacing: 0.01em;
    }
    .chip-dot {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        flex-shrink: 0;
    }
    .dot-ready    { background: #CBA72F; box-shadow: 0 0 0 3px rgba(203,167,47,0.18); }
    .dot-thinking {
        background: #E9C349;
        animation: pulse-dot 1.2s ease-in-out infinite;
        box-shadow: 0 0 0 3px rgba(233,195,73,0.22);
    }
    .dot-speaking { background: #4C616C; box-shadow: 0 0 0 3px rgba(76,97,108,0.18); }

    /* ═══════════════════════════════════════════════════════════════════
       MAIN CONTENT LAYOUT
    ═══════════════════════════════════════════════════════════════════ */
    .block-container {
        padding: 5.5rem 2.5rem 3rem !important;
        max-width: 820px !important;
    }

    /* ═══════════════════════════════════════════════════════════════════
       AFFIDAVIT HERO SECTION
    ═══════════════════════════════════════════════════════════════════ */
    .affidavit-wrap {
        text-align: center;
        padding: 1rem 0 2rem;
        animation: fade-up 0.6s cubic-bezier(0.4,0,0.2,1) both;
    }
    .affidavit-eyebrow {
        display: inline-block;
        font-family: var(--font-body);
        font-size: 0.65rem;
        font-weight: 700;
        letter-spacing: 0.18em;
        text-transform: uppercase;
        color: var(--tertiary);
        background: rgba(203,167,47,0.10);
        border: 1px solid rgba(203,167,47,0.25);
        padding: 4px 14px;
        border-radius: var(--radius-full);
        margin-bottom: 1.25rem;
    }
    .affidavit-title {
        font-family: var(--font-headline) !important;
        font-size: clamp(2rem, 5vw, 3.2rem);
        font-weight: 600;
        color: var(--primary-container) !important;
        line-height: 1.15;
        letter-spacing: -0.025em;
        margin: 0 0 0.75rem;
    }
    .affidavit-rule {
        width: 40px;
        height: 3px;
        border-radius: 2px;
        background: linear-gradient(90deg, var(--tertiary-container), var(--tertiary));
        margin: 1rem auto;
    }
    .affidavit-subtitle {
        font-family: var(--font-body);
        color: var(--on-surface-variant);
        font-size: 1.05rem;
        font-weight: 400;
        max-width: 520px;
        margin: 0 auto;
        line-height: 1.65;
        opacity: 0.85;
    }

    /* Prompt Suggestion Cards */
    .suggestion-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 12px;
        max-width: 640px;
        margin: 2rem auto 0;
    }
    .suggestion-card {
        background: var(--surface-lowest);
        border: 1px solid var(--outline-variant);
        border-radius: var(--radius-lg);
        padding: 1rem 1.1rem;
        display: flex;
        align-items: flex-start;
        gap: 10px;
        cursor: pointer;
        transition: var(--transition);
        box-shadow: var(--shadow-xs);
        text-align: left;
    }
    .suggestion-card:hover {
        box-shadow: var(--shadow-md);
        transform: translateY(-2px);
        border-color: rgba(29,53,87,0.25);
    }
    .suggestion-icon {
        font-size: 18px !important;
        color: var(--tertiary-container) !important;
        flex-shrink: 0;
        margin-top: 2px;
        font-variation-settings: 'FILL' 0, 'wght' 400, 'GRAD' 0, 'opsz' 24;
    }
    .suggestion-title {
        font-weight: 600;
        font-size: 0.84rem;
        color: var(--on-surface);
        display: block;
        margin-bottom: 3px;
    }
    .suggestion-body {
        font-size: 0.75rem;
        color: var(--on-surface-variant);
        line-height: 1.5;
        opacity: 0.85;
    }

    /* Waveform Decoration */
    .waveform-decoration {
        display: flex;
        align-items: flex-end;
        justify-content: center;
        gap: 3px;
        height: 24px;
        margin: 0.5rem 0;
    }
    .waveform-bar {
        width: 4px;
        border-radius: 3px;
        background: var(--tertiary-container);
        opacity: 0.7;
    }
    .wb-1 { height: 8px; opacity: 0.45; }
    .wb-2 { height: 14px; opacity: 0.65; }
    .wb-3 { height: 20px; opacity: 0.85; background: var(--tertiary); }
    .wb-4 { height: 18px; opacity: 0.80; }
    .wb-5 { height: 12px; opacity: 0.60; }
    .wb-6 { height: 6px; opacity: 0.40; }

    /* ═══════════════════════════════════════════════════════════════════
       MASCOT CONTAINER
    ═══════════════════════════════════════════════════════════════════ */
    .mascot-focus {
        position: relative;
        display: flex;
        justify-content: center;
        align-items: center;
        margin-bottom: 0.5rem;
    }
    .mascot-glow {
        position: absolute;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        width: 200px;
        height: 200px;
        background: radial-gradient(circle, rgba(203,167,47,0.12) 0%, rgba(203,167,47,0.02) 70%);
        border-radius: 50%;
        filter: blur(30px);
        z-index: 0;
        transition: var(--transition-slow);
    }
    .glow-active {
        background: radial-gradient(circle, rgba(203,167,47,0.22) 0%, rgba(29,53,87,0.06) 70%);
        width: 240px;
        height: 240px;
        filter: blur(40px);
    }

    /* ═══════════════════════════════════════════════════════════════════
       CHAT MESSAGES — Editorial Card Style
    ═══════════════════════════════════════════════════════════════════ */
    [data-testid="stChatMessage"] {
        background-color: var(--surface-lowest) !important;
        border: 1px solid var(--outline-variant) !important;
        border-radius: var(--radius-lg) !important;
        padding: 1.1rem 1.4rem !important;
        margin-bottom: 0.85rem !important;
        box-shadow: var(--shadow-xs) !important;
        transition: var(--transition) !important;
        animation: fade-up 0.35s ease both;
    }
    [data-testid="stChatMessage"]:hover {
        box-shadow: var(--shadow-sm) !important;
        transform: translateY(-1px);
    }
    /* User messages — tonal shift */
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
        background-color: #EBF1F7 !important;
        border-color: rgba(29,53,87,0.12) !important;
        box-shadow: none !important;
    }
    /* Avatar bubbles */
    [data-testid="chatAvatarIcon-user"],
    [data-testid="chatAvatarIcon-assistant"] {
        border-radius: 50% !important;
        overflow: hidden;
    }
    [data-testid="chatAvatarIcon-assistant"] svg {
        color: var(--tertiary-container) !important;
    }
    /* Message content typography */
    [data-testid="stChatMessage"] p {
        font-size: 0.925rem !important;
        line-height: 1.75 !important;
        color: var(--on-surface) !important;
    }
    [data-testid="stChatMessage"] strong {
        color: var(--primary-container) !important;
        font-weight: 600 !important;
    }
    [data-testid="stChatMessage"] code {
        background: var(--surface-low) !important;
        border-radius: 4px !important;
        padding: 2px 6px !important;
        font-size: 0.85em !important;
        color: var(--primary-container) !important;
    }

    /* ═══════════════════════════════════════════════════════════════════
       CHAT INPUT — Premium Input Bar
    ═══════════════════════════════════════════════════════════════════ */
    [data-testid="stChatInput"] {
        padding-bottom: 0.5rem !important;
    }
    [data-testid="stChatInput"] > div {
        background: var(--surface-lowest) !important;
        border: 1.5px solid var(--outline-variant) !important;
        border-radius: var(--radius-xl) !important;
        box-shadow: var(--shadow-lg) !important;
        transition: var(--transition) !important;
    }
    [data-testid="stChatInput"] > div:focus-within {
        border-color: rgba(29,53,87,0.45) !important;
        box-shadow: 0 16px 40px rgba(29,53,87,0.12), 0 0 0 3px rgba(29,53,87,0.06) !important;
    }
    [data-testid="stChatInput"] textarea {
        font-family: var(--font-body) !important;
        font-size: 0.95rem !important;
        color: var(--on-surface) !important;
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: var(--on-surface-variant) !important;
        opacity: 0.55 !important;
    }
    /* Send button */
    [data-testid="stChatInput"] button {
        background: linear-gradient(135deg, #243f6a 0%, var(--primary) 100%) !important;
        border-radius: var(--radius-md) !important;
        color: #FFFFFF !important;
        box-shadow: 0 4px 12px rgba(3,31,65,0.30) !important;
        transition: var(--transition) !important;
    }
    [data-testid="stChatInput"] button:hover {
        opacity: 0.88 !important;
        transform: scale(1.05) !important;
        box-shadow: 0 6px 18px rgba(3,31,65,0.40) !important;
    }

    /* ═══════════════════════════════════════════════════════════════════
       AUDIO RECORDER OVERRIDES
    ═══════════════════════════════════════════════════════════════════ */
    .stAudio, [data-testid="stAudio"] {
        display: none !important; /* hide raw audio widget */
    }
    .audio-recorder-wrapper {
        display: flex;
        align-items: center;
        justify-content: center;
        padding-top: 0.55rem;
    }

    /* ═══════════════════════════════════════════════════════════════════
       STREAMLIT ALERTS & WARNINGS
    ═══════════════════════════════════════════════════════════════════ */
    [data-testid="stAlert"] {
        border-radius: var(--radius-lg) !important;
        border-left-width: 4px !important;
        font-family: var(--font-body) !important;
        font-size: 0.9rem !important;
    }

    /* ═══════════════════════════════════════════════════════════════════
       SPINNER
    ═══════════════════════════════════════════════════════════════════ */
    [data-testid="stSpinner"] {
        font-family: var(--font-body) !important;
        font-size: 0.875rem !important;
        color: var(--on-surface-variant) !important;
    }

    /* ═══════════════════════════════════════════════════════════════════
       FOOTER — Understated Legal Disclaimer
    ═══════════════════════════════════════════════════════════════════ */
    .legal-footer {
        text-align: center;
        padding: 2.5rem 0 1rem;
        font-family: var(--font-body);
        font-size: 0.62rem;
        color: var(--on-surface-variant);
        opacity: 0.55;
        letter-spacing: 0.06em;
        line-height: 2.0;
        text-transform: uppercase;
    }
    .legal-footer .divider {
        width: 32px;
        height: 1px;
        background: var(--outline-variant);
        margin: 0.75rem auto;
    }

    /* ═══════════════════════════════════════════════════════════════════
       STREAMLIT COLUMNS for mic button layout
    ═══════════════════════════════════════════════════════════════════ */
    [data-testid="column"] {
        padding: 0 !important;
    }

    /* ═══════════════════════════════════════════════════════════════════
       ANIMATIONS
    ═══════════════════════════════════════════════════════════════════ */
    @keyframes fade-up {
        from { opacity: 0; transform: translateY(12px); }
        to   { opacity: 1; transform: translateY(0); }
    }
    @keyframes pulse-dot {
        0%, 100% { opacity: 1; transform: scale(1); }
        50%       { opacity: 0.4; transform: scale(0.75); }
    }
    @keyframes glow-pulse {
        0%, 100% { box-shadow: 0 0 0 0 rgba(203,167,47,0.3); }
        50%       { box-shadow: 0 0 0 12px rgba(203,167,47,0); }
    }
    @keyframes shimmer {
        0%   { background-position: -200% center; }
        100% { background-position:  200% center; }
    }

    /* ═══════════════════════════════════════════════════════════════════
       STREAMLIT MISC OVERRIDES
    ═══════════════════════════════════════════════════════════════════ */
    [data-testid="stMarkdownContainer"] p {
        font-family: var(--font-body) !important;
        font-size: 0.9rem !important;
        line-height: 1.7 !important;
    }
    .stDivider {
        border-color: var(--outline-variant) !important;
    }
    /* Lottie container centering */
    .element-container:has(iframe) {
        display: flex;
        justify-content: center;
    }
    </style>
"""

# ── Dynamic HTML Components ──────────────────────────────────────────────────

def render_sidebar_header():
    """Renders the branded sidebar header with Newsreader font and gold accent icon."""
    st.sidebar.markdown(f"""
        <div class="brand-block">
            <div class="brand-icon">
                <span class="material-symbols-outlined">account_balance</span>
            </div>
            <div>
                <div class="brand-name">Nyaya-Mitra</div>
                <div class="brand-tagline">AI Legal Advisor</div>
            </div>
        </div>
    """, unsafe_allow_html=True)


def render_top_bar(status_label: str, dot_class: str):
    """Renders the fixed glassmorphic top navigation bar."""
    st.markdown(f"""
        <div class="top-bar">
            <span class="top-bar-title">Case Workspace</span>
            <div class="status-chip">
                <div class="chip-dot {dot_class}"></div>
                <span>{status_label}</span>
            </div>
        </div>
    """, unsafe_allow_html=True)


def render_affidavit_hero():
    """Renders the premium 'Affidavit' style welcome hero section."""
    st.markdown("""
        <div class="affidavit-wrap">
            <span class="affidavit-eyebrow">⚖ Indian Legal Corpus · BNS 2023</span>
            <h2 class="affidavit-title">How may I assist<br>your counsel today?</h2>
            <div class="affidavit-rule"></div>
            <p class="affidavit-subtitle">
                Speak or type your legal inquiry. I cross-reference current statutes including the
                Bharatiya Nyaya Sanhita, BNSS, BSA, Motor Vehicles Act, and D.K. Basu Guidelines.
            </p>
            <div class="waveform-decoration" aria-hidden="true">
                <div class="waveform-bar wb-1"></div>
                <div class="waveform-bar wb-2"></div>
                <div class="waveform-bar wb-3"></div>
                <div class="waveform-bar wb-4"></div>
                <div class="waveform-bar wb-5"></div>
                <div class="waveform-bar wb-6"></div>
            </div>
            <div class="suggestion-grid">
                <div class="suggestion-card">
                    <span class="material-symbols-outlined suggestion-icon">search_insights</span>
                    <div>
                        <span class="suggestion-title">Analyze Precedent</span>
                        <span class="suggestion-body">Recent rulings on corporate liability under Section 420 BNS.</span>
                    </div>
                </div>
                <div class="suggestion-card">
                    <span class="material-symbols-outlined suggestion-icon">contract</span>
                    <div>
                        <span class="suggestion-title">Draft Clause</span>
                        <span class="suggestion-body">Standard arbitration clause for a vendor agreement.</span>
                    </div>
                </div>
                <div class="suggestion-card">
                    <span class="material-symbols-outlined suggestion-icon">gavel</span>
                    <div>
                        <span class="suggestion-title">Cite Statute</span>
                        <span class="suggestion-body">Find the exact section for wrongful confinement under BNSS.</span>
                    </div>
                </div>
                <div class="suggestion-card">
                    <span class="material-symbols-outlined suggestion-icon">shield_person</span>
                    <div>
                        <span class="suggestion-title">Know Your Rights</span>
                        <span class="suggestion-body">D.K. Basu guidelines on rights during police custody.</span>
                    </div>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)


def render_footer():
    """Renders the understated legal disclaimer footer."""
    st.markdown("""
        <div class="legal-footer">
            <div class="divider"></div>
            Nyaya-Mitra is an AI legal assistant. Always verify critical information with official documentation.<br>
            BNS 2023 &nbsp;·&nbsp; BNSS 2023 &nbsp;·&nbsp; BSA 2023 &nbsp;·&nbsp; Consumer Protection &nbsp;·&nbsp; Motor Vehicles &nbsp;·&nbsp; D.K. Basu Guidelines
        </div>
    """, unsafe_allow_html=True)


# ── Theme Interface ───────────────────────────────────────────────────────────

def inject_css():
    st.markdown(FULL_CSS, unsafe_allow_html=True)


@st.cache_data
def load_lottiefile(filepath: str):
    if not os.path.exists(filepath):
        return None
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def render_lottie_state(
    container: st.delta_generator.DeltaGenerator,
    state: str,
    lottie_assets: dict,
):
    lottie_path = lottie_assets.get(state, lottie_assets.get("idle"))
    lottie_data = load_lottiefile(lottie_path)
    glow_class = "glow-active" if state != "idle" else ""

    with container:
        st.markdown(f"""
            <div class="mascot-focus">
                <div class="mascot-glow {glow_class}"></div>
            </div>
        """, unsafe_allow_html=True)

        _, col_m, _ = st.columns([1, 1.6, 1])
        with col_m:
            if lottie_data:
                st_lottie(lottie_data, height=200, key=f"owl_{state}", quality="high")
            else:
                st.markdown(
                    "<div style='font-size:5rem;text-align:center;'>🦉</div>",
                    unsafe_allow_html=True,
                )
