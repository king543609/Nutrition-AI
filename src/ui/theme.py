import os
import json
import logging
import streamlit as st
from streamlit_lottie import st_lottie

logger = logging.getLogger(__name__)

# ── Antigravity Theme ── Futuristic Health & Vitality ────────────────────────
FULL_CSS = """
    <style>
    /* ===== Google Fonts: Montserrat (headline) + Inter (body) ===== */
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700&family=Inter:wght@300;400;500;600;700&display=swap');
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
        --primary:                 #00F5D4;
        --primary-container:       #00F5D4;
        --primary-hover:           #00D4B6;
        --on-primary:              #0A192F;
        --on-primary-container:    #00F5D4;

        --secondary:               #4C616C;
        --secondary-container:     #1E2A3A;

        --tertiary:                #00F5D4;
        --tertiary-container:      #00F5D4;
        --tertiary-dim:            #00D4B6;

        --background:              #0A192F;
        --surface:                 #0A192F;
        --surface-low:             rgba(255, 255, 255, 0.05);
        --surface-lowest:          rgba(255, 255, 255, 0.02);
        --surface-highest:         rgba(255, 255, 255, 0.1);

        --on-surface:              #E0E0E0;
        --on-surface-variant:      #A0AAB2;
        --outline-variant:         rgba(0, 245, 212, 0.18);
        --outline:                 rgba(0, 245, 212, 0.4);

        --font-headline:           'Montserrat', sans-serif;
        --font-body:               'Inter', system-ui, sans-serif;

        --radius-sm:               8px;
        --radius-md:               12px;
        --radius-lg:               16px;
        --radius-xl:               20px;
        --radius-full:             9999px;

        --shadow-xs:               0 2px 4px rgba(0,245,212,0.05);
        --shadow-sm:               0 4px 12px rgba(0,245,212,0.1);
        --shadow-md:               0 8px 24px rgba(0,245,212,0.15);
        --shadow-lg:               0 16px 40px rgba(0,245,212,0.2);
        --shadow-glow:             0 0 20px rgba(0,245,212,0.3);

        --transition-fast:         all 0.15s ease;
        --transition:              all 0.30s cubic-bezier(0.4, 0, 0.2, 1);
        --transition-slow:         all 0.55s cubic-bezier(0.4, 0, 0.2, 1);

        --sidebar-width:           280px;
        --topbar-height:           70px;
    }

    /* ===== Base Resets ===== */
    *, *::before, *::after { box-sizing: border-box; }

    html, body, .stApp {
        background-color: var(--background) !important;
        background-image: 
            radial-gradient(circle at 15% 50%, rgba(0, 245, 212, 0.08), transparent 25%),
            radial-gradient(circle at 85% 30%, rgba(0, 245, 212, 0.05), transparent 25%);
        color: var(--on-surface) !important;
        font-family: var(--font-body);
        -webkit-font-smoothing: antialiased;
        -moz-osx-font-smoothing: grayscale;
    }

    /* Floating Particles Background Animation */
    .stApp::before {
        content: '';
        position: fixed;
        top: 0; left: 0; right: 0; bottom: 0;
        background: url('data:image/svg+xml;utf8,<svg viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg"><circle cx="40" cy="40" r="1.5" fill="%2300F5D4" opacity="0.3"/><circle cx="160" cy="80" r="1" fill="%2300F5D4" opacity="0.5"/><circle cx="100" cy="160" r="2" fill="%2300F5D4" opacity="0.2"/></svg>') repeat;
        background-size: 200px 200px;
        animation: floatParticles 40s linear infinite;
        pointer-events: none;
        z-index: 0;
        opacity: 0.8;
    }
    @keyframes floatParticles {
        0% { transform: translateY(0px) rotate(0deg); }
        100% { transform: translateY(-200px) rotate(5deg); }
    }

    /* Streamlit Chrome — Restoration for navigation */
    [data-testid="stHeader"] {
        background-color: transparent !important;
        background: transparent !important;
        z-index: 101 !important; /* Above everything for toggle/settings */
    }
    footer, .stDeployButton { display: none !important; }
    [data-testid="stToolbar"] { display: none !important; }

    /* ===== Typography ===== */
    h1, h2, h3, h4, h5, h6, .font-headline {
        font-family: var(--font-headline) !important;
        color: var(--on-surface) !important;
        letter-spacing: 0.02em;
        line-height: 1.2;
    }
    p, li, label, .font-body {
        font-family: var(--font-body);
    }

    /* Glow Effect for Title */
    .neon-title {
        color: #fff;
        text-shadow: 0 0 5px rgba(0, 245, 212, 0.5), 0 0 10px rgba(0, 245, 212, 0.8), 0 0 20px rgba(0, 245, 212, 1);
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
       SIDEBAR — Glassmorphism
    ═══════════════════════════════════════════════════════════════════ */
    [data-testid="stSidebar"], section[data-testid="stSidebar"] {
        background: rgba(10, 25, 47, 0.6) !important;
        backdrop-filter: blur(16px) saturate(1.8) !important;
        -webkit-backdrop-filter: blur(16px) saturate(1.8) !important;
        border-right: 1px solid rgba(0, 245, 212, 0.1) !important;
        box-shadow: 4px 0 32px rgba(0,0,0,0.5) !important;
        z-index: 102 !important;
        visibility: visible !important;
    }
    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
        padding: 1.5rem 1rem !important;
        visibility: visible !important;
    }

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
        width: 44px;
        height: 44px;
        border-radius: 50%;
        background: rgba(0, 245, 212, 0.1);
        border: 1px solid rgba(0, 245, 212, 0.4);
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
        box-shadow: var(--shadow-glow);
    }
    .brand-icon .material-symbols-outlined {
        font-size: 24px !important;
        color: var(--primary) !important;
        font-variation-settings: 'FILL' 0, 'wght' 300, 'GRAD' 0, 'opsz' 24;
    }
    .brand-name {
        font-family: var(--font-headline) !important;
        font-size: 1.3rem !important;
        font-weight: 700 !important;
        color: var(--on-surface) !important;
        text-shadow: 0 0 8px rgba(0, 245, 212, 0.4);
        letter-spacing: 0.05em;
        line-height: 1.1;
    }
    .brand-tagline {
        font-family: var(--font-body) !important;
        font-size: 0.7rem !important;
        font-weight: 300;
        color: var(--primary);
        letter-spacing: 0.08em;
        text-transform: uppercase;
        opacity: 0.9;
    }

    /* Section Labels */
    .sidebar-label {
        font-size: 0.65rem !important;
        font-weight: 600 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.15em !important;
        color: var(--on-surface-variant) !important;
        opacity: 0.8;
        margin: 1.4rem 0 0.5rem 0.25rem !important;
        display: block;
    }

    /* Sidebar Library Items */
    .library-item {
        display: flex;
        align-items: flex-start;
        gap: 10px;
        padding: 0.65rem 0.85rem;
        border-radius: var(--radius-md);
        transition: var(--transition-fast);
        margin-bottom: 2px;
        border: 1px solid transparent;
    }
    .library-item:hover { 
        background: rgba(0, 245, 212, 0.05); 
        border: 1px solid rgba(0, 245, 212, 0.2);
    }
    .library-dot {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: var(--primary);
        margin-top: 0.45rem;
        flex-shrink: 0;
        box-shadow: 0 0 8px var(--primary);
    }
    .library-text {
        font-size: 0.85rem;
        color: var(--on-surface);
        line-height: 1.4;
        font-weight: 400;
    }

    /* Status Badge */
    .status-badge {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 0.7rem 0.85rem;
        border-radius: var(--radius-md);
        background: rgba(0, 245, 212, 0.05);
        border: 1px solid rgba(0, 245, 212, 0.2);
        margin: 0 0 0.5rem;
        backdrop-filter: blur(4px);
    }
    .status-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: var(--primary);
        flex-shrink: 0;
        box-shadow: 0 0 5px var(--primary), 0 0 0 3px rgba(0, 245, 212, 0.2);
    }
    .status-dot.offline { background: #FF4B4B; box-shadow: 0 0 5px #FF4B4B, 0 0 0 3px rgba(255, 75, 75, 0.2); }
    .status-text {
        font-size: 0.8rem;
        color: var(--on-surface);
        font-weight: 500;
    }

    /* Sidebar Buttons - Lift Effect */
    [data-testid="stSidebar"] button {
        border-radius: var(--radius-xl) !important;
        border: 1px solid rgba(0, 245, 212, 0.3) !important;
        background: rgba(0, 245, 212, 0.05) !important;
        color: var(--primary) !important;
        font-weight: 600 !important;
        letter-spacing: 0.02em !important;
        transition: var(--transition) !important;
        backdrop-filter: blur(8px);
    }
    [data-testid="stSidebar"] button:hover {
        background: rgba(0, 245, 212, 0.15) !important;
        border-color: var(--primary) !important;
        color: #fff !important;
        transform: translateY(-4px) !important;
        box-shadow: var(--shadow-glow) !important;
    }
    [data-testid="stSidebar"] .stCaption {
        font-size: 0.72rem !important;
        color: var(--on-surface-variant) !important;
        opacity: 0.6;
    }
    [data-testid="stSidebar"] hr {
        border-color: var(--outline-variant) !important;
        margin: 1rem 0 !important;
    }

    /* ═══════════════════════════════════════════════════════════════════
       TOP APP BAR — Glassmorphism
    ═══════════════════════════════════════════════════════════════════ */
    .top-bar {
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        height: var(--topbar-height);
        background: rgba(10, 25, 47, 0.5);
        backdrop-filter: blur(20px) saturate(1.8);
        -webkit-backdrop-filter: blur(20px) saturate(1.8);
        z-index: 99; 
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0 4rem 0 calc(var(--sidebar-width) + 2rem);
        border-bottom: 1px solid rgba(0, 245, 212, 0.1);
        box-shadow: 0 4px 24px rgba(0,0,0,0.4);
        transition: padding 0.3s ease;
    }

    @media (max-width: 768px) {
        .top-bar {
            padding: 0 1rem 0 4rem; 
        }
        .suggestion-grid {
            grid-template-columns: 1fr !important;
        }
        .affidavit-title {
            font-size: 2.2rem !important;
        }
        .block-container {
            padding: 5rem 1rem 2rem !important;
        }
    }
    .top-bar-title {
        font-family: var(--font-headline) !important;
        font-size: 1.1rem !important;
        font-weight: 600 !important;
        color: var(--on-surface) !important;
        letter-spacing: 0.05em;
        text-transform: uppercase;
    }
    .status-chip {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 6px 16px;
        border-radius: var(--radius-full);
        font-size: 0.75rem;
        font-weight: 600;
        font-family: var(--font-body);
        background: rgba(0, 245, 212, 0.05);
        border: 1px solid rgba(0, 245, 212, 0.2);
        box-shadow: var(--shadow-glow);
        color: var(--primary);
        letter-spacing: 0.05em;
        text-transform: uppercase;
        backdrop-filter: blur(8px);
    }
    .chip-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        flex-shrink: 0;
    }
    .dot-ready    { background: var(--primary); box-shadow: 0 0 8px var(--primary); }
    .dot-thinking {
        background: #00D4B6;
        animation: pulse-dot 1.2s ease-in-out infinite;
        box-shadow: 0 0 12px #00D4B6;
    }
    .dot-speaking { background: #fff; box-shadow: 0 0 8px #fff; }

    /* ═══════════════════════════════════════════════════════════════════
       MAIN CONTENT LAYOUT
    ═══════════════════════════════════════════════════════════════════ */
    .block-container {
        padding: 6.5rem 2.5rem 4rem !important;
        max-width: 860px !important;
        position: relative;
        z-index: 10;
    }

    /* ═══════════════════════════════════════════════════════════════════
       HERO SECTION - Health & Vitality
    ═══════════════════════════════════════════════════════════════════ */
    .affidavit-wrap {
        text-align: center;
        padding: 1rem 0 3rem;
        animation: fade-up 0.8s cubic-bezier(0.16, 1, 0.3, 1) both;
    }
    .affidavit-eyebrow {
        display: inline-block;
        font-family: var(--font-body);
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.2em;
        text-transform: uppercase;
        color: var(--primary);
        background: rgba(0, 245, 212, 0.08);
        border: 1px solid rgba(0, 245, 212, 0.3);
        padding: 6px 18px;
        border-radius: var(--radius-full);
        margin-bottom: 1.5rem;
        box-shadow: 0 0 15px rgba(0, 245, 212, 0.1);
    }
    .affidavit-title {
        font-family: var(--font-headline) !important;
        font-size: clamp(2.5rem, 6vw, 3.8rem);
        font-weight: 700;
        color: #fff !important;
        line-height: 1.1;
        letter-spacing: -0.02em;
        margin: 0 0 1rem;
        text-shadow: 0 0 30px rgba(0, 245, 212, 0.3);
    }
    .affidavit-rule {
        width: 60px;
        height: 4px;
        border-radius: 2px;
        background: linear-gradient(90deg, transparent, var(--primary), transparent);
        margin: 1.5rem auto;
    }
    .affidavit-subtitle {
        font-family: var(--font-body);
        color: var(--on-surface-variant);
        font-size: 1.15rem;
        font-weight: 300;
        max-width: 600px;
        margin: 0 auto;
        line-height: 1.7;
    }

    /* Prompt Suggestion Cards */
    .suggestion-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 16px;
        max-width: 680px;
        margin: 2.5rem auto 0;
    }
    .suggestion-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(0, 245, 212, 0.15);
        border-radius: var(--radius-xl);
        padding: 1.25rem 1.5rem;
        display: flex;
        align-items: flex-start;
        gap: 14px;
        cursor: pointer;
        transition: var(--transition);
        text-align: left;
        position: relative;
        overflow: hidden;
        backdrop-filter: blur(12px);
    }
    .suggestion-card::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0; bottom: 0;
        background: linear-gradient(135deg, rgba(0, 245, 212, 0.1), transparent);
        opacity: 0;
        transition: var(--transition);
    }
    .suggestion-card:hover {
        transform: translateY(-5px);
        border-color: rgba(0, 245, 212, 0.5);
        box-shadow: 0 10px 30px rgba(0, 245, 212, 0.15);
        background: rgba(255, 255, 255, 0.05);
    }
    .suggestion-card:hover::before {
        opacity: 1;
    }
    .suggestion-icon {
        font-size: 24px !important;
        color: var(--primary) !important;
        flex-shrink: 0;
        font-variation-settings: 'FILL' 0, 'wght' 300, 'GRAD' 0, 'opsz' 24;
        filter: drop-shadow(0 0 8px rgba(0, 245, 212, 0.5));
    }
    .suggestion-title {
        font-family: var(--font-headline);
        font-weight: 600;
        font-size: 0.95rem;
        color: #fff;
        display: block;
        margin-bottom: 5px;
        letter-spacing: 0.02em;
    }
    .suggestion-body {
        font-size: 0.8rem;
        color: var(--on-surface-variant);
        line-height: 1.5;
        font-weight: 300;
    }

    /* Waveform Decoration */
    .waveform-decoration {
        display: flex;
        align-items: flex-end;
        justify-content: center;
        gap: 4px;
        height: 30px;
        margin: 1rem 0;
    }
    .waveform-bar {
        width: 6px;
        border-radius: 3px;
        background: var(--primary);
        opacity: 0.7;
        box-shadow: 0 0 10px rgba(0, 245, 212, 0.5);
        animation: pulse-wave 1.5s ease-in-out infinite alternate;
    }
    .wb-1 { height: 10px; animation-delay: 0.1s; }
    .wb-2 { height: 18px; animation-delay: 0.3s; }
    .wb-3 { height: 28px; animation-delay: 0.5s; opacity: 1; }
    .wb-4 { height: 22px; animation-delay: 0.7s; }
    .wb-5 { height: 14px; animation-delay: 0.2s; }
    .wb-6 { height: 8px;  animation-delay: 0.4s; }

    @keyframes pulse-wave {
        0% { transform: scaleY(0.8); opacity: 0.5; }
        100% { transform: scaleY(1.2); opacity: 1; }
    }

    /* ═══════════════════════════════════════════════════════════════════
       MASCOT CONTAINER
    ═══════════════════════════════════════════════════════════════════ */
    .mascot-focus {
        position: relative;
        display: flex;
        justify-content: center;
        align-items: center;
        margin-bottom: 1rem;
    }
    .mascot-glow {
        position: absolute;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        width: 250px;
        height: 250px;
        background: radial-gradient(circle, rgba(0, 245, 212, 0.15) 0%, transparent 70%);
        border-radius: 50%;
        filter: blur(20px);
        z-index: 0;
        transition: var(--transition-slow);
        animation: pulse-glow 4s infinite alternate;
    }
    .glow-active {
        background: radial-gradient(circle, rgba(0, 245, 212, 0.3) 0%, rgba(0, 245, 212, 0.05) 70%);
        width: 300px;
        height: 300px;
        filter: blur(30px);
        animation: pulse-glow-active 2s infinite alternate;
    }
    @keyframes pulse-glow {
        0% { transform: translate(-50%, -50%) scale(0.9); opacity: 0.7; }
        100% { transform: translate(-50%, -50%) scale(1.1); opacity: 1; }
    }
    @keyframes pulse-glow-active {
        0% { transform: translate(-50%, -50%) scale(0.95); opacity: 0.8; }
        100% { transform: translate(-50%, -50%) scale(1.05); opacity: 1; }
    }

    /* ═══════════════════════════════════════════════════════════════════
       CHAT MESSAGES — Floating Glass Cards
    ═══════════════════════════════════════════════════════════════════ */
    [data-testid="stChatMessage"] {
        background: rgba(255, 255, 255, 0.03) !important;
        backdrop-filter: blur(12px) !important;
        border: 1px solid rgba(0, 245, 212, 0.1) !important;
        border-radius: var(--radius-xl) !important;
        padding: 1.25rem 1.75rem !important;
        margin-bottom: 1.25rem !important;
        box-shadow: 0 8px 32px rgba(0,0,0,0.2) !important;
        transition: var(--transition) !important;
        animation: fade-up 0.4s ease both;
    }
    [data-testid="stChatMessage"]:hover {
        border-color: rgba(0, 245, 212, 0.3) !important;
        transform: translateY(-2px);
        box-shadow: 0 12px 40px rgba(0,0,0,0.3), 0 0 20px rgba(0,245,212,0.1) !important;
    }
    /* User messages */
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
        background: rgba(0, 245, 212, 0.05) !important;
        border-color: rgba(0, 245, 212, 0.2) !important;
    }
    /* Avatar bubbles */
    [data-testid="chatAvatarIcon-user"],
    [data-testid="chatAvatarIcon-assistant"] {
        border-radius: 50% !important;
        background: var(--background) !important;
        border: 1px solid var(--primary) !important;
        box-shadow: 0 0 10px rgba(0,245,212,0.3);
    }
    [data-testid="chatAvatarIcon-assistant"] svg {
        color: var(--primary) !important;
    }
    [data-testid="stChatMessage"] p {
        font-size: 0.95rem !important;
        line-height: 1.8 !important;
        color: #E0E0E0 !important;
        font-weight: 300 !important;
    }
    [data-testid="stChatMessage"] strong {
        color: var(--primary) !important;
        font-weight: 600 !important;
    }
    [data-testid="stChatMessage"] code {
        background: rgba(0, 245, 212, 0.1) !important;
        border-radius: 6px !important;
        padding: 3px 8px !important;
        font-size: 0.85em !important;
        color: var(--primary) !important;
        border: 1px solid rgba(0, 245, 212, 0.2);
    }

    /* ═══════════════════════════════════════════════════════════════════
       CHAT INPUT — Hover Lifting Effects
    ═══════════════════════════════════════════════════════════════════ */
    [data-testid="stChatInput"] {
        padding-bottom: 1rem !important;
        background: transparent !important;
    }
    [data-testid="stChatInput"] > div {
        background: rgba(10, 25, 47, 0.8) !important;
        backdrop-filter: blur(20px) !important;
        border: 1px solid rgba(0, 245, 212, 0.3) !important;
        border-radius: var(--radius-xl) !important;
        box-shadow: 0 10px 40px rgba(0,0,0,0.5) !important;
        transition: var(--transition) !important;
    }
    [data-testid="stChatInput"] > div:focus-within {
        border-color: var(--primary) !important;
        box-shadow: 0 15px 50px rgba(0,0,0,0.6), 0 0 20px rgba(0,245,212,0.2) !important;
        transform: translateY(-3px);
    }
    [data-testid="stChatInput"] textarea {
        font-family: var(--font-body) !important;
        font-size: 1rem !important;
        color: #fff !important;
        font-weight: 300 !important;
        background: transparent !important;
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: var(--on-surface-variant) !important;
        opacity: 0.6 !important;
    }
    [data-testid="stChatInput"] button {
        background: rgba(0, 245, 212, 0.1) !important;
        border: 1px solid var(--primary) !important;
        border-radius: var(--radius-xl) !important;
        color: var(--primary) !important;
        box-shadow: var(--shadow-glow) !important;
        transition: var(--transition) !important;
    }
    [data-testid="stChatInput"] button:hover {
        background: var(--primary) !important;
        color: var(--background) !important;
        transform: translateY(-4px) scale(1.05) !important;
        box-shadow: 0 10px 30px rgba(0,245,212,0.4) !important;
    }

    /* ═══════════════════════════════════════════════════════════════════
       AUDIO RECORDER
    ═══════════════════════════════════════════════════════════════════ */
    .stAudio, [data-testid="stAudio"] { display: none !important; }
    .audio-recorder-wrapper {
        display: flex;
        align-items: center;
        justify-content: center;
        padding-top: 0.75rem;
    }

    /* ═══════════════════════════════════════════════════════════════════
       ALERTS & WARNINGS
    ═══════════════════════════════════════════════════════════════════ */
    [data-testid="stAlert"] {
        background: rgba(255, 255, 255, 0.05) !important;
        border-radius: var(--radius-xl) !important;
        border: 1px solid rgba(0, 245, 212, 0.2) !important;
        border-left: 4px solid var(--primary) !important;
        backdrop-filter: blur(10px) !important;
        font-family: var(--font-body) !important;
        color: #fff !important;
    }

    /* ═══════════════════════════════════════════════════════════════════
       FOOTER
    ═══════════════════════════════════════════════════════════════════ */
    .legal-footer {
        text-align: center;
        padding: 3rem 0 2rem;
        font-family: var(--font-body);
        font-size: 0.65rem;
        color: var(--on-surface-variant);
        opacity: 0.6;
        letter-spacing: 0.1em;
        line-height: 2.0;
        text-transform: uppercase;
    }
    .legal-footer .divider {
        width: 40px;
        height: 1px;
        background: rgba(0, 245, 212, 0.3);
        margin: 1rem auto;
    }

    [data-testid="column"] { padding: 0 !important; }

    @keyframes fade-up {
        from { opacity: 0; transform: translateY(20px); }
        to   { opacity: 1; transform: translateY(0); }
    }
    @keyframes pulse-dot {
        0%, 100% { opacity: 1; transform: scale(1); }
        50%       { opacity: 0.5; transform: scale(0.8); }
    }

    [data-testid="stMarkdownContainer"] p {
        font-family: var(--font-body) !important;
        font-size: 0.95rem !important;
        line-height: 1.8 !important;
    }
    .stDivider {
        border-color: rgba(0, 245, 212, 0.1) !important;
    }
    .element-container:has(iframe) {
        display: flex;
        justify-content: center;
    }

    /* Primary buttons */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #00F5D4 0%, #00D4B6 100%) !important;
        color: #0A192F !important;
        border: none !important;
        border-radius: var(--radius-xl) !important;
        font-family: var(--font-headline) !important;
        font-weight: 700 !important;
        letter-spacing: 0.05em !important;
        box-shadow: 0 5px 15px rgba(0, 245, 212, 0.3) !important;
        transition: var(--transition) !important;
    }
    .stButton > button[kind="primary"]:hover {
        transform: translateY(-4px) !important;
        box-shadow: 0 10px 25px rgba(0, 245, 212, 0.5) !important;
        opacity: 0.95 !important;
    }
    </style>
"""

# ── Dynamic HTML Components ──────────────────────────────────────────────────

def render_sidebar_header():
    st.markdown(f"""
        <div class="brand-block">
            <div class="brand-icon">
                <span class="material-symbols-outlined">vital_signs</span>
            </div>
            <div>
                <div class="brand-name neon-title">Nutrition-AI</div>
                <div class="brand-tagline">Performance & Vitality</div>
            </div>
        </div>
    """, unsafe_allow_html=True)


def render_top_bar(status_label: str, dot_class: str):
    st.markdown(f"""
        <div class="top-bar">
            <span class="top-bar-title">Health Dashboard</span>
            <div class="status-chip">
                <div class="chip-dot {dot_class}"></div>
                <span>{status_label}</span>
            </div>
        </div>
    """, unsafe_allow_html=True)


def render_affidavit_hero():
    st.markdown("""
        <div class="affidavit-wrap">
            <span class="affidavit-eyebrow">🧬 Personalized Health & Nutrition</span>
            <h2 class="affidavit-title neon-title">How can we optimize<br>your health today?</h2>
            <div class="affidavit-rule"></div>
            <p class="affidavit-subtitle">
                Speak or type your vital signs, dietary goals, or fitness logs. I process your data for recovery optimization, longevity protocols, and intelligent meal planning.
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
                    <span class="material-symbols-outlined suggestion-icon">monitor_heart</span>
                    <div>
                        <span class="suggestion-title">Analyze Biometrics</span>
                        <span class="suggestion-body">Review trends in your resting heart rate and HRV.</span>
                    </div>
                </div>
                <div class="suggestion-card">
                    <span class="material-symbols-outlined suggestion-icon">energy_savings_leaf</span>
                    <div>
                        <span class="suggestion-title">Dietary Macros</span>
                        <span class="suggestion-body">Optimize carbohydrate timing for endurance phases.</span>
                    </div>
                </div>
                <div class="suggestion-card">
                    <span class="material-symbols-outlined suggestion-icon">directions_run</span>
                    <div>
                        <span class="suggestion-title">Workout Load</span>
                        <span class="suggestion-body">Calculate safe weekly intensity ramp up routines.</span>
                    </div>
                </div>
                <div class="suggestion-card">
                    <span class="material-symbols-outlined suggestion-icon">local_drink</span>
                    <div>
                        <span class="suggestion-title">Hydration Strategy</span>
                        <span class="suggestion-body">Electrolyte replenishment rules for intense activity.</span>
                    </div>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)


def render_footer():
    st.markdown("""
        <div class="legal-footer">
            <div class="divider"></div>
            Nutrition-AI is an intelligent health assistant. Always consult with a registered dietitian or physician for medical advice.<br>
            Biometrics &nbsp;·&nbsp; Diet Tracking &nbsp;·&nbsp; Workouts &nbsp;·&nbsp; Recovery &nbsp;·&nbsp; Longevity &nbsp;·&nbsp; Vitality Protocols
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
                st_lottie(lottie_data, height=200, key=f"mascot_{state}", quality="high")
            else:
                st.markdown(
                    "<div style='font-size:6rem;text-align:center;'>🧬</div>",
                    unsafe_allow_html=True,
                )
