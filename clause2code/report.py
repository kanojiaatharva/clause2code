"""Self-contained static HTML report generator for Clause2Code readiness audits."""

from __future__ import annotations

import html
import json
import math
from pathlib import Path
from typing import Any

from .models import PROVENANCE_DISCLAIMER, AuditOutput


def _esc(val: object) -> str:
    return html.escape(str(val or ""), quote=True)


CSS_STYLES = """
  :root {
    color-scheme: light dark;
    --cb-font-sans: 'Urbanist', 'Avenir Next', 'Avenir', 'Segoe UI Variable Display', 'Segoe UI', ui-sans-serif, system-ui, -apple-system, sans-serif;
    --cb-font-mono: 'JetBrains Mono', 'Cascadia Code', ui-monospace, SFMono-Regular, Consolas, monospace;
    --cb-expo: cubic-bezier(0.16, 1, 0.3, 1);
    --cb-inout: cubic-bezier(0.65, 0, 0.35, 1);
    --cb-settle: cubic-bezier(0.22, 1, 0.36, 1);
  }
  :root[data-theme="light"] { color-scheme: light; }
  :root[data-theme="dark"] { color-scheme: dark; }

  /* ==================== CORBEL PALETTES & THEMES ==================== */
  /* 1. MONO (Default — matches Corbel reference) */
  .cb,
  .cb[data-palette="mono"][data-theme="light"] {
    --cb-bg: #efefed;
    --cb-float: #fcfcfb;
    --cb-glass: rgba(255, 255, 255, .64);
    --cb-glass-2: rgba(255, 255, 255, .78);
    --cb-glass-3: rgba(255, 255, 255, .94);
    --cb-rim: rgba(255, 255, 255, .92);
    --cb-well: rgba(17, 17, 17, .06);
    --cb-line: rgba(17, 17, 17, .09);
    --cb-line-2: rgba(17, 17, 17, .17);
    --cb-text: #121212;
    --cb-muted: #4f4f4c;
    --cb-faint: #636360;
    --cb-primary: #121212;
    --cb-primary-2: #a3a39e;
    --cb-pill: #121212;
    --cb-on-pill: #f6f6f4;
    --cb-ocean: #121212;
    --cb-on-ocean: #f6f6f4;
    --cb-dock: #141414;
    --cb-on-dock: #f5f5f3;
    --cb-sky: #121212;
    --cb-on-sky: #f6f6f4;
    --cb-mint: #ffffff;
    --cb-on-mint: #121212;
    --cb-lemon: #e2e2de;
    --cb-on-lemon: #121212;
    --cb-coral: #d2d2cd;
    --cb-on-coral: #121212;
    --cb-blob-1: rgba(208, 208, 200, .62);
    --cb-blob-2: rgba(255, 255, 255, .85);
    --cb-blob-3: rgba(188, 188, 180, .46);
    --cb-shadow: 0 12px 34px -12px rgba(17, 17, 17, .08), 0 2px 6px rgba(17, 17, 17, .03);
    --cb-shadow-sm: 0 4px 14px -4px rgba(17, 17, 17, .07), 0 1px 3px rgba(17, 17, 17, .03);
    --cb-shadow-lg: 0 22px 48px -16px rgba(17, 17, 17, .22), 0 4px 12px rgba(17, 17, 17, .08);
  }

  .cb[data-palette="mono"][data-theme="dark"] {
    --cb-bg: #0b0b0b;
    --cb-float: #1a1a1a;
    --cb-glass: rgba(255, 255, 255, .045);
    --cb-glass-2: rgba(255, 255, 255, .08);
    --cb-glass-3: #202020;
    --cb-rim: rgba(255, 255, 255, .075);
    --cb-well: rgba(255, 255, 255, .065);
    --cb-line: rgba(255, 255, 255, .085);
    --cb-line-2: rgba(255, 255, 255, .16);
    --cb-text: #ededeb;
    --cb-muted: #a9a9a5;
    --cb-faint: #8e8e8a;
    --cb-primary: #ededeb;
    --cb-primary-2: #6c6c68;
    --cb-pill: #ededeb;
    --cb-on-pill: #111111;
    --cb-ocean: #181818;
    --cb-on-ocean: #ededeb;
    --cb-dock: #1d1d1d;
    --cb-on-dock: #ededeb;
    --cb-sky: #242422;
    --cb-on-sky: #f5f5f3;
    --cb-mint: #161616;
    --cb-on-mint: #ededeb;
    --cb-lemon: #1d1d1b;
    --cb-on-lemon: #ededeb;
    --cb-coral: #262623;
    --cb-on-coral: #ededeb;
    --cb-blob-1: rgba(255, 255, 255, .045);
    --cb-blob-2: rgba(180, 180, 172, .035);
    --cb-blob-3: rgba(120, 120, 114, .045);
    --cb-shadow: 0 16px 38px -12px rgba(0, 0, 0, .55), 0 2px 8px rgba(0, 0, 0, .35);
    --cb-shadow-sm: 0 6px 18px -6px rgba(0, 0, 0, .5);
    --cb-shadow-lg: 0 24px 54px -16px rgba(0, 0, 0, .72);
  }

  /* 2. PASTEL */
  .cb[data-palette="pastel"][data-theme="light"] {
    --cb-bg: #f3efe9;
    --cb-float: #fffdfa;
    --cb-glass: rgba(255, 253, 250, .68);
    --cb-glass-2: rgba(255, 253, 250, .82);
    --cb-glass-3: rgba(255, 253, 250, .95);
    --cb-rim: rgba(255, 255, 255, .92);
    --cb-well: rgba(34, 28, 24, .055);
    --cb-line: rgba(34, 28, 24, .09);
    --cb-line-2: rgba(34, 28, 24, .17);
    --cb-text: #1c1917;
    --cb-muted: #57524d;
    --cb-faint: #6e6761;
    --cb-primary: #26212e;
    --cb-primary-2: #9b92a8;
    --cb-pill: #211d24;
    --cb-on-pill: #fbf9f6;
    --cb-ocean: #1e1b24;
    --cb-on-ocean: #f7f5fa;
    --cb-dock: #211d26;
    --cb-on-dock: #f7f5fa;
    --cb-sky: #dbeaf8;
    --cb-on-sky: #132536;
    --cb-mint: #dcf1e6;
    --cb-on-mint: #122c20;
    --cb-lemon: #f6ebd1;
    --cb-on-lemon: #30240b;
    --cb-coral: #f5ded7;
    --cb-on-coral: #361913;
    --cb-blob-1: rgba(212, 232, 250, .68);
    --cb-blob-2: rgba(248, 219, 210, .56);
    --cb-blob-3: rgba(216, 242, 228, .58);
  }

  .cb[data-palette="pastel"][data-theme="dark"] {
    --cb-bg: #100f14;
    --cb-float: #1a1821;
    --cb-glass: rgba(245, 240, 255, .05);
    --cb-glass-2: rgba(245, 240, 255, .085);
    --cb-glass-3: #221f2b;
    --cb-rim: rgba(255, 255, 255, .08);
    --cb-well: rgba(255, 255, 255, .065);
    --cb-line: rgba(255, 255, 255, .09);
    --cb-line-2: rgba(255, 255, 255, .17);
    --cb-text: #f2eff8;
    --cb-muted: #b3adc0;
    --cb-faint: #8e879c;
    --cb-primary: #dfd6f7;
    --cb-primary-2: #726887;
    --cb-pill: #f2eff8;
    --cb-on-pill: #15131c;
    --cb-ocean: #181622;
    --cb-on-ocean: #f2eff8;
    --cb-dock: #1e1b29;
    --cb-on-dock: #f2eff8;
    --cb-sky: #1b2938;
    --cb-on-sky: #e3effb;
    --cb-mint: #172b24;
    --cb-on-mint: #def5ea;
    --cb-lemon: #2c2618;
    --cb-on-lemon: #f8eed5;
    --cb-coral: #311f1d;
    --cb-on-coral: #fae2dc;
    --cb-blob-1: rgba(132, 168, 220, .09);
    --cb-blob-2: rgba(214, 142, 158, .07);
    --cb-blob-3: rgba(126, 198, 168, .07);
  }

  /* 3. OCEAN */
  .cb[data-palette="ocean"][data-theme="light"] {
    --cb-bg: #e9f0f4;
    --cb-float: #f9fbfd;
    --cb-glass: rgba(249, 252, 255, .66);
    --cb-glass-2: rgba(249, 252, 255, .82);
    --cb-glass-3: rgba(250, 253, 255, .95);
    --cb-rim: rgba(255, 255, 255, .92);
    --cb-well: rgba(14, 34, 51, .06);
    --cb-line: rgba(14, 34, 51, .095);
    --cb-line-2: rgba(14, 34, 51, .18);
    --cb-text: #0f1f2c;
    --cb-muted: #425869;
    --cb-faint: #597082;
    --cb-primary: #0f314a;
    --cb-primary-2: #7b9eb6;
    --cb-pill: #0f273a;
    --cb-on-pill: #f4f8fb;
    --cb-ocean: #0d2233;
    --cb-on-ocean: #f2f7fb;
    --cb-dock: #0e2436;
    --cb-on-dock: #f2f7fb;
    --cb-sky: #0f273a;
    --cb-on-sky: #f3f8fc;
    --cb-mint: #ffffff;
    --cb-on-mint: #0f1f2c;
    --cb-lemon: #dae7f0;
    --cb-on-lemon: #0f2434;
    --cb-coral: #cadbe7;
    --cb-on-coral: #0f2434;
    --cb-blob-1: rgba(176, 210, 232, .58);
    --cb-blob-2: rgba(255, 255, 255, .82);
    --cb-blob-3: rgba(158, 198, 216, .48);
  }

  .cb[data-palette="ocean"][data-theme="dark"] {
    --cb-bg: #081018;
    --cb-float: #101c28;
    --cb-glass: rgba(200, 228, 248, .05);
    --cb-glass-2: rgba(200, 228, 248, .085);
    --cb-glass-3: #152433;
    --cb-rim: rgba(200, 230, 255, .085);
    --cb-well: rgba(200, 230, 255, .065);
    --cb-line: rgba(200, 230, 255, .095);
    --cb-line-2: rgba(200, 230, 255, .175);
    --cb-text: #e6f0f7;
    --cb-muted: #9ab2c4;
    --cb-faint: #7792a6;
    --cb-primary: #8ccbf0;
    --cb-primary-2: #466980;
    --cb-pill: #e6f0f7;
    --cb-on-pill: #091520;
    --cb-ocean: #0d1a26;
    --cb-on-ocean: #e6f0f7;
    --cb-dock: #132332;
    --cb-on-dock: #e6f0f7;
    --cb-sky: #162b3d;
    --cb-on-sky: #e8f3fb;
    --cb-mint: #101e2b;
    --cb-on-mint: #e6f0f7;
    --cb-lemon: #152736;
    --cb-on-lemon: #e6f0f7;
    --cb-coral: #1b3042;
    --cb-on-coral: #e6f0f7;
    --cb-blob-1: rgba(56, 138, 196, .11);
    --cb-blob-2: rgba(38, 112, 146, .08);
    --cb-blob-3: rgba(94, 168, 214, .07);
  }

  /* 4. SAGE */
  .cb[data-palette="sage"][data-theme="light"] {
    --cb-bg: #ecefe8;
    --cb-float: #fbfcfa;
    --cb-glass: rgba(251, 253, 250, .66);
    --cb-glass-2: rgba(251, 253, 250, .82);
    --cb-glass-3: rgba(252, 254, 251, .95);
    --cb-rim: rgba(255, 255, 255, .92);
    --cb-well: rgba(20, 34, 24, .06);
    --cb-line: rgba(20, 34, 24, .095);
    --cb-line-2: rgba(20, 34, 24, .175);
    --cb-text: #152018;
    --cb-muted: #49594d;
    --cb-faint: #607164;
    --cb-primary: #1c3322;
    --cb-primary-2: #89a18e;
    --cb-pill: #182b1d;
    --cb-on-pill: #f4f7f4;
    --cb-ocean: #142419;
    --cb-on-ocean: #f2f7f3;
    --cb-dock: #17291c;
    --cb-on-dock: #f2f7f3;
    --cb-sky: #182b1d;
    --cb-on-sky: #f4f7f4;
    --cb-mint: #ffffff;
    --cb-on-mint: #152018;
    --cb-lemon: #dee6db;
    --cb-on-lemon: #162319;
    --cb-coral: #ced9ca;
    --cb-on-coral: #162319;
    --cb-blob-1: rgba(188, 208, 186, .58);
    --cb-blob-2: rgba(255, 255, 255, .82);
    --cb-blob-3: rgba(170, 194, 172, .46);
  }

  .cb[data-palette="sage"][data-theme="dark"] {
    --cb-bg: #0a100c;
    --cb-float: #131c16;
    --cb-glass: rgba(215, 240, 220, .05);
    --cb-glass-2: rgba(215, 240, 220, .085);
    --cb-glass-3: #19251d;
    --cb-rim: rgba(215, 245, 220, .08);
    --cb-well: rgba(215, 245, 220, .065);
    --cb-line: rgba(215, 245, 220, .09);
    --cb-line-2: rgba(215, 245, 220, .17);
    --cb-text: #e8efe9;
    --cb-muted: #9fb1a3;
    --cb-faint: #7d9182;
    --cb-primary: #9ad1a7;
    --cb-primary-2: #4e6954;
    --cb-pill: #e8efe9;
    --cb-on-pill: #0c140e;
    --cb-ocean: #111a14;
    --cb-on-ocean: #e8efe9;
    --cb-dock: #17231b;
    --cb-on-dock: #e8efe9;
    --cb-sky: #1a2a1f;
    --cb-on-sky: #eaf3ec;
    --cb-mint: #121c15;
    --cb-on-mint: #e8efe9;
    --cb-lemon: #18251c;
    --cb-on-lemon: #e8efe9;
    --cb-coral: #1f2f23;
    --cb-on-coral: #e8efe9;
    --cb-blob-1: rgba(88, 156, 108, .1);
    --cb-blob-2: rgba(64, 124, 88, .07);
    --cb-blob-3: rgba(124, 184, 138, .07);
  }

  /* Semantic Audit Status Tokens (All Palettes) */
  .cb,
  .cb[data-theme="light"] {
    --cb-up: #22735c;
    --cb-up-soft: #d5eee4;
    --cb-down: #b1412a;
    --cb-down-soft: #f8e1da;
    --cb-warn: #85580a;
    --cb-warn-soft: #f5ead2;
    --cb-sea: #1b6e78;
    --cb-sea-soft: #d3ecee;
  }

  .cb[data-theme="dark"] {
    --cb-up: #6fd3b0;
    --cb-up-soft: rgba(111, 211, 176, .14);
    --cb-down: #f2937c;
    --cb-down-soft: rgba(242, 147, 124, .14);
    --cb-warn: #e8bd62;
    --cb-warn-soft: rgba(232, 189, 98, .14);
    --cb-sea: #6ccbd3;
    --cb-sea-soft: rgba(108, 203, 211, .14);
  }

  /* ==================== RESET & BASE ==================== */
  *, *::before, *::after { box-sizing: border-box; }
  html { scroll-behavior: smooth; }
  body {
    margin: 0;
    padding: 0;
    font-family: var(--cb-font-sans);
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
  }
  .cb {
    position: relative;
    min-height: 100vh;
    background: var(--cb-bg);
    color: var(--cb-text);
    font-family: var(--cb-font-sans);
    font-variant-numeric: tabular-nums;
    line-height: 1.5;
    overflow-x: clip;
    transition: background-color 220ms ease, color 220ms ease;
  }
  code, pre {
    font-family: var(--cb-font-mono);
  }
  code {
    font-size: 0.9em;
  }
  :focus-visible {
    outline: 2px solid var(--cb-primary);
    outline-offset: 2px;
  }

  /* View Transition Circular Wipe */
  ::view-transition-old(root),
  ::view-transition-new(root) {
    animation: none;
    mix-blend-mode: normal;
  }
  ::view-transition-old(root) { z-index: 1; }
  ::view-transition-new(root) { z-index: 9999; }

  /* ==================== AMBIENT 3-BLOB MESH ==================== */
  .cb-mesh {
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;
    overflow: hidden;
  }
  .cb-blob {
    position: absolute;
    border-radius: 999px;
    filter: blur(78px);
    opacity: 0.82;
    will-change: transform;
  }
  .cb-blob-1 {
    width: 540px;
    height: 540px;
    top: -140px;
    left: -100px;
    background: var(--cb-blob-1);
  }
  .cb-blob-2 {
    width: 620px;
    height: 620px;
    top: 12%;
    right: -160px;
    background: var(--cb-blob-2);
  }
  .cb-blob-3 {
    width: 500px;
    height: 500px;
    bottom: -140px;
    left: 28%;
    background: var(--cb-blob-3);
  }
  @media (prefers-reduced-motion: no-preference) {
    .cb-blob-1 { animation: cbDriftA 26s var(--cb-inout) infinite alternate; }
    .cb-blob-2 { animation: cbDriftB 32s var(--cb-inout) infinite alternate; }
    .cb-blob-3 { animation: cbDriftC 29s var(--cb-inout) infinite alternate; }
  }
  @keyframes cbDriftA {
    0% { transform: translate3d(0, 0, 0) scale(1); }
    100% { transform: translate3d(70px, 48px, 0) scale(1.08); }
  }
  @keyframes cbDriftB {
    0% { transform: translate3d(0, 0, 0) scale(1); }
    100% { transform: translate3d(-64px, 56px, 0) scale(1.06); }
  }
  @keyframes cbDriftC {
    0% { transform: translate3d(0, 0, 0) scale(1); }
    100% { transform: translate3d(52px, -44px, 0) scale(1.09); }
  }

  /* ==================== SHELL & TOP BAR ==================== */
  .cb-shell {
    position: relative;
    z-index: 1;
    max-width: 1240px;
    margin: 0 auto;
    padding: 18px 28px 80px 88px;
  }
  @media (max-width: 1023px) {
    .cb-shell {
      padding: 16px 16px 104px 16px;
    }
  }

  .cb-topbar {
    position: sticky;
    top: 12px;
    z-index: 40;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
    margin-bottom: 24px;
    padding: 8px 12px;
    border-radius: 22px;
    background: color-mix(in srgb, var(--cb-bg) 82%, transparent);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid var(--cb-line);
    box-shadow: var(--cb-shadow-sm);
  }

  .cb-brand {
    display: inline-flex;
    align-items: center;
    gap: 11px;
    text-decoration: none;
    color: var(--cb-text);
  }
  .cb-logo-mark {
    width: 38px;
    height: 38px;
    border-radius: 11px;
    background: var(--cb-pill);
    color: var(--cb-on-pill);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    box-shadow: var(--cb-shadow-sm);
    flex-shrink: 0;
  }
  .cb-brand-text {
    display: flex;
    align-items: baseline;
    gap: 8px;
    flex-wrap: wrap;
  }
  .cb-brand-name {
    font-size: 17px;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--cb-text);
  }
  .cb-brand-tag {
    font-size: 12px;
    font-weight: 600;
    color: var(--cb-muted);
    padding: 2px 8px;
    border-radius: 999px;
    background: var(--cb-well);
    border: 1px solid var(--cb-line);
  }

  .cb-topnav-wrap {
    display: flex;
    align-items: center;
    justify-content: center;
    max-width: 100%;
    overflow-x: auto;
    scrollbar-width: none;
  }
  .cb-topnav-wrap::-webkit-scrollbar { display: none; }

  .cb-topbar-controls {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }

  /* Palette Pill Selector */
  .cb-palette-bar {
    display: inline-flex;
    align-items: center;
    gap: 2px;
    padding: 4px;
    border-radius: 999px;
    background: var(--cb-glass-3);
    box-shadow: inset 0 0 0 1px var(--cb-line), var(--cb-shadow-sm);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
  }
  .cb-pal-btn {
    appearance: none;
    border: 0;
    background: transparent;
    color: var(--cb-muted);
    font-family: inherit;
    font-size: 12px;
    font-weight: 600;
    padding: 5px 10px;
    border-radius: 999px;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 5px;
    transition: transform 150ms var(--cb-expo), background-color 180ms ease, color 180ms ease;
  }
  .cb-pal-btn:active { transform: scale(0.96); }
  .cb-pal-btn.is-active,
  .cb-pal-btn[aria-pressed="true"] {
    background: var(--cb-pill);
    color: var(--cb-on-pill);
  }
  .cb-pal-dot {
    width: 8px;
    height: 8px;
    border-radius: 999px;
    flex-shrink: 0;
    box-shadow: inset 0 0 0 1px rgba(0, 0, 0, .18);
  }
  .cb-pal-dot-mono { background: linear-gradient(135deg, #181818 50%, #dcdcd6 50%); }
  .cb-pal-dot-pastel { background: linear-gradient(135deg, #8ec5fc 50%, #f7c6b8 50%); }
  .cb-pal-dot-ocean { background: linear-gradient(135deg, #0f3550 50%, #8ccbf0 50%); }
  .cb-pal-dot-sage { background: linear-gradient(135deg, #1d3825 50%, #a5cfa8 50%); }

  @media (max-width: 720px) {
    .cb-pal-label { display: none; }
    .cb-pal-btn { padding: 6px 8px; }
    .cb-pal-dot { width: 10px; height: 10px; }
  }

  /* Theme Toggle Capsule (Corbel Sun / Moon Pill) */
  .cb-theme-btn {
    appearance: none;
    border: 0;
    background: var(--cb-glass-3);
    color: var(--cb-text);
    box-shadow: inset 0 0 0 1px var(--cb-line), var(--cb-shadow-sm);
    border-radius: 999px;
    padding: 4px;
    display: inline-flex;
    align-items: center;
    gap: 2px;
    cursor: pointer;
    transition: transform 160ms var(--cb-expo), background-color 180ms ease;
  }
  .cb-theme-btn:active { transform: scale(0.96); }
  .cb-theme-icon {
    width: 26px;
    height: 26px;
    border-radius: 999px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    color: var(--cb-muted);
    transition: background-color 200ms var(--cb-expo), color 200ms ease;
  }
  .cb[data-theme="light"] .cb-theme-icon-sun,
  .cb[data-theme="dark"] .cb-theme-icon-moon {
    background: var(--cb-pill);
    color: var(--cb-on-pill);
  }

  /* ==================== FLOATING LEFT DOCK ==================== */
  .cb-dock {
    position: fixed;
    left: 18px;
    top: 50%;
    transform: translateY(-50%);
    z-index: 50;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
    padding: 10px 8px;
    border-radius: 999px;
    background: var(--cb-dock);
    color: var(--cb-on-dock);
    box-shadow: 0 20px 44px -12px rgba(0, 0, 0, .34), inset 0 0 0 1px rgba(255, 255, 255, .09);
  }
  .cb-dock-sep {
    width: 20px;
    height: 1px;
    background: rgba(255, 255, 255, .14);
    margin: 2px 0;
  }
  .cb-dock-btn {
    position: relative;
    appearance: none;
    border: 0;
    width: 38px;
    height: 38px;
    border-radius: 999px;
    background: transparent;
    color: rgba(245, 245, 243, .72);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    text-decoration: none;
    cursor: pointer;
    transition: transform 160ms var(--cb-expo), background-color 180ms ease, color 180ms ease;
  }
  @media (hover: hover) and (pointer: fine) {
    .cb-dock-btn:hover {
      background: rgba(255, 255, 255, .11);
      color: #ffffff;
    }
  }
  .cb-dock-btn:active { transform: scale(0.94); }
  .cb-dock-btn.is-active {
    background: rgba(255, 255, 255, .18);
    color: #ffffff;
  }
  .cb-dock-dot {
    position: absolute;
    top: 8px;
    right: 8px;
    width: 6px;
    height: 6px;
    border-radius: 999px;
    background: #f2937c;
  }
  .cb-tipr {
    position: absolute;
    left: calc(100% + 12px);
    top: 50%;
    transform: translateY(-50%) scale(0.95);
    transform-origin: left center;
    background: var(--cb-dock);
    color: #ffffff;
    font-size: 12px;
    font-weight: 600;
    white-space: nowrap;
    padding: 5px 11px;
    border-radius: 999px;
    box-shadow: 0 8px 20px rgba(0, 0, 0, .26), inset 0 0 0 1px rgba(255, 255, 255, .1);
    opacity: 0;
    pointer-events: none;
    transition: opacity 140ms var(--cb-expo) 90ms, transform 140ms var(--cb-expo) 90ms;
  }
  .cb-dock[data-warm="1"] .cb-tipr {
    transition-delay: 0ms;
    transition-duration: 80ms;
  }
  @media (hover: hover) and (pointer: fine) {
    .cb-dock-btn:hover .cb-tipr {
      opacity: 1;
      transform: translateY(-50%) scale(1);
    }
  }
  .cb-dock-btn:focus-visible .cb-tipr {
    opacity: 1;
    transform: translateY(-50%) scale(1);
  }

  @media (max-width: 1023px) {
    .cb-dock {
      left: 50%;
      top: auto;
      bottom: 14px;
      transform: translateX(-50%);
      flex-direction: row;
      padding: 7px 10px;
    }
    .cb-dock-sep {
      width: 1px;
      height: 20px;
      margin: 0 2px;
    }
    .cb-tipr {
      left: 50%;
      top: auto;
      bottom: calc(100% + 10px);
      transform: translateX(-50%) scale(0.95);
      transform-origin: bottom center;
    }
    @media (hover: hover) and (pointer: fine) {
      .cb-dock-btn:hover .cb-tipr {
        transform: translateX(-50%) scale(1);
      }
    }
    .cb-dock-btn:focus-visible .cb-tipr {
      transform: translateX(-50%) scale(1);
    }
  }

  /* ==================== SEGMENTED PILL CONTROLS ==================== */
  .cb-segmented {
    position: relative;
    display: inline-flex;
    align-items: center;
    gap: 2px;
    padding: 4px;
    border-radius: 999px;
    background: var(--cb-well);
    border: 1px solid var(--cb-line);
    isolation: isolate;
  }
  .cb-segmented.is-nav {
    background: var(--cb-glass-3);
    border: 0;
    box-shadow: inset 0 0 0 1px var(--cb-line), var(--cb-shadow-sm);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
  }
  .cb-segmented.is-float {
    background: var(--cb-well);
  }
  .cb-seg-pill {
    position: absolute;
    top: 4px;
    bottom: 4px;
    left: 0;
    width: 0;
    border-radius: 999px;
    background: var(--cb-pill);
    box-shadow: 0 2px 8px rgba(0, 0, 0, .14);
    z-index: 0;
    pointer-events: none;
    opacity: 0;
    transition: transform 320ms var(--cb-expo), width 320ms var(--cb-expo), opacity 160ms ease;
  }
  .cb-seg-pill.is-ready { opacity: 1; }
  .cb-segmented.is-float .cb-seg-pill {
    background: var(--cb-float);
    box-shadow: 0 2px 8px rgba(0, 0, 0, .08), inset 0 0 0 1px var(--cb-line);
  }
  .cb-seg-btn {
    position: relative;
    z-index: 1;
    appearance: none;
    border: 0;
    background: transparent;
    color: var(--cb-muted);
    font-family: inherit;
    font-size: 13px;
    font-weight: 600;
    line-height: 1.2;
    padding: 7px 14px;
    border-radius: 999px;
    text-decoration: none;
    white-space: nowrap;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    transition: color 180ms ease, transform 150ms var(--cb-expo);
  }
  .cb-seg-btn:active { transform: scale(0.97); }
  .cb-seg-btn.is-active,
  .cb-seg-btn[aria-pressed="true"] {
    color: var(--cb-on-pill);
  }
  .cb-segmented:not([data-pill-ready="1"]) .cb-seg-btn.is-active,
  .cb-segmented:not([data-pill-ready="1"]) .cb-seg-btn[aria-pressed="true"] {
    background: var(--cb-pill);
  }
  .cb-segmented.is-float .cb-seg-btn.is-active,
  .cb-segmented.is-float .cb-seg-btn[aria-pressed="true"] {
    color: var(--cb-text);
  }
  .cb-segmented.is-float:not([data-pill-ready="1"]) .cb-seg-btn.is-active,
  .cb-segmented.is-float:not([data-pill-ready="1"]) .cb-seg-btn[aria-pressed="true"] {
    background: var(--cb-float);
  }
  .cb-nav-count {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-width: 19px;
    height: 18px;
    padding: 0 6px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 700;
    background: var(--cb-well);
    color: currentColor;
  }
  .cb-seg-btn.is-active .cb-nav-count,
  .cb-seg-btn[aria-pressed="true"] .cb-nav-count {
    background: rgba(255, 255, 255, .18);
  }
  .cb[data-theme="dark"] .cb-seg-btn.is-active .cb-nav-count,
  .cb[data-theme="dark"] .cb-seg-btn[aria-pressed="true"] .cb-nav-count {
    background: rgba(0, 0, 0, .16);
  }

  /* ==================== OVERVIEW HEADER STRIP ==================== */
  .cb-hero {
    margin-bottom: 18px;
  }
  .cb-eyebrow {
    font-size: 11.5px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--cb-muted);
    margin-bottom: 6px;
  }
  .cb-hero-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    flex-wrap: wrap;
    margin-bottom: 14px;
  }
  .cb-title {
    margin: 0;
    font-size: clamp(23px, 2.6vw, 32px);
    font-weight: 700;
    letter-spacing: -0.025em;
    line-height: 1.18;
    color: var(--cb-text);
  }
  .cb-word {
    display: inline-block;
  }
  @media (prefers-reduced-motion: no-preference) {
    .cb-word {
      opacity: 0;
      transform: translateY(12px);
      animation: cbWordRise 680ms var(--cb-expo) forwards;
      animation-delay: calc(var(--w, 0) * 38ms);
    }
  }
  @keyframes cbWordRise {
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }

  .cb-live-pill {
    display: inline-flex;
    align-items: center;
    gap: 9px;
    padding: 7px 15px;
    border-radius: 999px;
    background: var(--cb-float);
    border: 1px solid var(--cb-line);
    box-shadow: var(--cb-shadow-sm);
    font-size: 12.5px;
    font-weight: 600;
    color: var(--cb-text);
    white-space: nowrap;
  }
  .cb-live-dot {
    position: relative;
    width: 8px;
    height: 8px;
    border-radius: 999px;
    background: var(--cb-up);
    flex-shrink: 0;
  }
  .cb-live-dot.is-warn {
    background: var(--cb-warn);
  }
  @media (prefers-reduced-motion: no-preference) {
    .cb-live-dot::after {
      content: "";
      position: absolute;
      inset: -4px;
      border-radius: 999px;
      background: inherit;
      opacity: 0.32;
      animation: cbPulse 2.4s var(--cb-inout) infinite;
    }
  }
  @keyframes cbPulse {
    0%, 100% { transform: scale(0.85); opacity: 0.36; }
    50% { transform: scale(1.45); opacity: 0; }
  }

  .cb-subbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
  }
  .cb-telemetry {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }
  .cb-chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 12px;
    border-radius: 999px;
    background: var(--cb-glass-2);
    border: 1px solid var(--cb-line);
    font-size: 12.5px;
    color: var(--cb-muted);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
  }
  .cb-chip strong,
  .cb-chip code {
    color: var(--cb-text);
    font-weight: 600;
  }
  .cb-actions {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }

  /* ==================== BUTTONS & INPUTS ==================== */
  .cb-btn {
    appearance: none;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 7px;
    padding: 9px 16px;
    border-radius: 999px;
    border: 1px solid var(--cb-line-2);
    background: var(--cb-float);
    color: var(--cb-text);
    font-family: inherit;
    font-size: 13px;
    font-weight: 600;
    line-height: 1.2;
    text-decoration: none;
    cursor: pointer;
    box-shadow: var(--cb-shadow-sm);
    transition: transform 150ms var(--cb-expo), background-color 180ms ease, color 180ms ease, border-color 180ms ease, box-shadow 180ms ease;
  }
  .cb-btn:active { transform: scale(0.97); }
  .cb-btn-ink {
    background: var(--cb-pill);
    color: var(--cb-on-pill);
    border-color: transparent;
  }
  @media (hover: hover) and (pointer: fine) {
    .cb-btn-ink:hover { opacity: 0.92; }
    .cb-btn-ghost:hover { background: var(--cb-glass-3); border-color: var(--cb-line-2); }
  }
  .cb-btn-ghost {
    background: var(--cb-float);
    color: var(--cb-text);
    border-color: var(--cb-line);
  }
  .cb-btn-sm {
    padding: 5px 11px;
    font-size: 12px;
  }

  .cb-input {
    appearance: none;
    border: 1px solid var(--cb-line-2);
    background: var(--cb-float);
    color: var(--cb-text);
    font-family: inherit;
    font-size: 13px;
    padding: 8px 15px;
    border-radius: 999px;
    min-width: 220px;
    transition: border-color 180ms ease, box-shadow 180ms ease;
  }
  .cb-input::placeholder { color: var(--cb-faint); }
  .cb-input:focus {
    outline: none;
    border-color: var(--cb-primary);
    box-shadow: 0 0 0 3px var(--cb-well);
  }

  /* ==================== DISCLAIMER BANNER ==================== */
  .cb-disclaimer {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    padding: 13px 18px;
    margin-bottom: 20px;
    border-radius: 18px;
    background: var(--cb-warn-soft);
    border: 1px solid rgba(133, 88, 10, .24);
    color: var(--cb-text);
    font-size: 13px;
    line-height: 1.5;
  }
  .cb[data-theme="dark"] .cb-disclaimer {
    border-color: rgba(232, 189, 98, .26);
  }
  .cb-disclaimer-icon {
    color: var(--cb-warn);
    flex-shrink: 0;
    margin-top: 2px;
  }
  .cb-disclaimer strong {
    color: var(--cb-warn);
  }

  /* ==================== CORBEL SURFACES, TILES & DATA-VIS ==================== */
  .cb-pane,
  .card {
    background: var(--cb-glass);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border-radius: 22px;
    box-shadow: inset 0 0 0 1px var(--cb-rim), var(--cb-shadow);
    padding: 24px 26px;
    margin-bottom: 20px;
  }
  .cb-float {
    background: var(--cb-float);
    border: 1px solid var(--cb-line);
    border-radius: 18px;
    box-shadow: var(--cb-shadow-sm);
  }
  .cb-well {
    background: var(--cb-well);
    border: 1px solid var(--cb-line);
    border-radius: 14px;
  }
  .cb-ocean {
    background: var(--cb-ocean);
    color: var(--cb-on-ocean);
    border-radius: 24px;
    padding: 26px 30px;
    margin-bottom: 20px;
    box-shadow: var(--cb-shadow-lg), inset 0 0 0 1px rgba(255, 255, 255, .07);
  }

  /* 4-Tone KPI Bento Grid & Tiles */
  .cb-kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 14px;
    margin-bottom: 16px;
  }
  @media (max-width: 960px) {
    .cb-kpi-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
  }
  @media (max-width: 520px) {
    .cb-kpi-grid {
      grid-template-columns: minmax(0, 1fr);
    }
  }

  .cb-tile {
    --tile-fg: var(--cb-text);
    --tile-muted: var(--cb-muted);
    --tile-line: var(--cb-line-2);
    --tile-chip: var(--cb-well);
    position: relative;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 12px;
    padding: 20px 22px;
    border-radius: 22px;
    background: var(--cb-float);
    color: var(--tile-fg);
    box-shadow: inset 0 0 0 1px var(--cb-line), var(--cb-shadow-sm);
    transition: transform 240ms var(--cb-settle), box-shadow 240ms var(--cb-settle);
  }
  @media (hover: hover) and (pointer: fine) {
    .cb-tile:hover {
      transform: translateY(-2px);
      box-shadow: inset 0 0 0 1px var(--cb-line-2), var(--cb-shadow);
    }
  }
  .cb-tile.cb-sky {
    background: var(--cb-sky);
    --tile-fg: var(--cb-on-sky);
    --tile-muted: color-mix(in srgb, var(--cb-on-sky) 70%, transparent);
    --tile-line: color-mix(in srgb, var(--cb-on-sky) 22%, transparent);
    --tile-chip: color-mix(in srgb, var(--cb-on-sky) 12%, transparent);
  }
  .cb-tile.cb-mint {
    background: var(--cb-mint);
    --tile-fg: var(--cb-on-mint);
    --tile-muted: color-mix(in srgb, var(--cb-on-mint) 68%, transparent);
    --tile-line: color-mix(in srgb, var(--cb-on-mint) 18%, transparent);
    --tile-chip: color-mix(in srgb, var(--cb-on-mint) 8%, transparent);
  }
  .cb-tile.cb-lemon {
    background: var(--cb-lemon);
    --tile-fg: var(--cb-on-lemon);
    --tile-muted: color-mix(in srgb, var(--cb-on-lemon) 68%, transparent);
    --tile-line: color-mix(in srgb, var(--cb-on-lemon) 18%, transparent);
    --tile-chip: color-mix(in srgb, var(--cb-on-lemon) 9%, transparent);
  }
  .cb-tile.cb-coral {
    background: var(--cb-coral);
    --tile-fg: var(--cb-on-coral);
    --tile-muted: color-mix(in srgb, var(--cb-on-coral) 68%, transparent);
    --tile-line: color-mix(in srgb, var(--cb-on-coral) 18%, transparent);
    --tile-chip: color-mix(in srgb, var(--cb-on-coral) 9%, transparent);
  }
  .cb-tile-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    font-size: 13px;
    font-weight: 600;
    color: var(--tile-muted);
  }
  .cb-tile-value {
    font-size: 34px;
    font-weight: 700;
    letter-spacing: -0.03em;
    line-height: 1.08;
    color: var(--tile-fg);
  }
  .cb-tile-foot {
    padding-top: 10px;
    border-top: 1px dashed var(--tile-line);
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 12.5px;
    font-weight: 600;
  }
  .cb-tile-link {
    appearance: none;
    border: 0;
    padding: 0;
    background: none;
    color: var(--tile-fg);
    font: inherit;
    font-weight: 600;
    text-decoration: underline;
    text-decoration-color: var(--tile-line);
    text-underline-offset: 3px;
    cursor: pointer;
  }
  .cb-info-dot {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 16px;
    height: 16px;
    border-radius: 999px;
    border: 1px solid var(--tile-line);
    font-size: 10px;
    font-weight: 700;
    color: var(--tile-muted);
    cursor: help;
    flex-shrink: 0;
  }

  /* Corbel Hatched & Gradient Lens Fills */
  .cb-hatch {
    background-color: var(--cb-well);
    background-image: repeating-linear-gradient(
      -45deg,
      var(--cb-line-2) 0px,
      var(--cb-line-2) 2.5px,
      transparent 2.5px,
      transparent 7.5px
    );
  }
  .cb-hatch-fc {
    background-color: var(--cb-glass);
    background-image: repeating-linear-gradient(
      -45deg,
      var(--cb-line) 0px,
      var(--cb-line) 2px,
      transparent 2px,
      transparent 9px
    );
    border: 1px dashed var(--cb-line-2);
    border-radius: 16px;
    padding: 18px 20px;
  }
  .cb-lens {
    background: linear-gradient(90deg, var(--cb-primary-2) 0%, var(--cb-primary) 100%);
  }

  /* ==================== BADGES & DELTAS ==================== */
  .cb-badge,
  .badge {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    height: 22px;
    padding: 0 9px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.02em;
    white-space: nowrap;
    box-shadow: inset 0 0 0 1px rgba(127, 127, 127, .14);
  }
  .cb-badge-up,
  .badge-pass {
    background: var(--cb-up-soft);
    color: var(--cb-up);
  }
  .cb-badge-down,
  .badge-fail,
  .badge-danger,
  .sev-high {
    background: var(--cb-down-soft);
    color: var(--cb-down);
  }
  .cb-badge-warn,
  .badge-warn,
  .sev-medium {
    background: var(--cb-warn-soft);
    color: var(--cb-warn);
  }
  .cb-badge-sea,
  .badge-info {
    background: var(--cb-sea-soft);
    color: var(--cb-sea);
  }
  .cb-badge-ink,
  .sev-critical {
    background: var(--cb-pill);
    color: var(--cb-on-pill);
  }
  .cb-badge-neutral,
  .sev-low {
    background: var(--cb-well);
    color: var(--cb-muted);
  }

  .cb-delta {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 2px 9px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 700;
    background: var(--cb-up-soft);
    color: var(--cb-up);
  }
  .cb-delta.is-down {
    background: var(--cb-down-soft);
    color: var(--cb-down);
  }

  /* ==================== SECTION HEADERS & TABLES ==================== */
  .cb-section-head,
  .section-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    margin-bottom: 16px;
  }
  .cb-pane h2,
  .card h2 {
    margin: 0;
    font-size: 19px;
    font-weight: 700;
    letter-spacing: -0.015em;
    color: var(--cb-text);
  }
  .cb-sub,
  .sub {
    color: var(--cb-muted);
    font-size: 13.5px;
    margin: 0;
  }
  .cb-footnote,
  .footnote {
    font-size: 12.5px;
    color: var(--cb-muted);
    margin: 12px 0 0;
  }

  .cb-table-wrap,
  .table-wrap {
    overflow-x: auto;
    border-radius: 16px;
    background: var(--cb-float);
    border: 1px solid var(--cb-line);
  }
  .cb-table-wrap table,
  .table-wrap table {
    width: 100%;
    border-collapse: collapse;
    font-size: 13.5px;
  }
  .cb-table-wrap th,
  .cb-table-wrap td,
  .table-wrap th,
  .table-wrap td {
    text-align: left;
    padding: 11px 14px;
    border-bottom: 1px solid var(--cb-line);
    vertical-align: top;
  }
  .cb-table-wrap tbody tr:last-child td,
  .table-wrap tbody tr:last-child td {
    border-bottom: 0;
  }
  .cb-table-wrap th,
  .table-wrap th {
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--cb-muted);
    background: var(--cb-well);
  }
  @media (hover: hover) and (pointer: fine) {
    .cb-row:hover,
    .cb-table-wrap tbody tr:hover,
    .table-wrap tbody tr:hover {
      background: var(--cb-well);
    }
  }

  /* ==================== GAP & LOOK-ALIKE CARDS ==================== */
  .filter-bar {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
  }
  .filter-btn {
    appearance: none;
    border: 1px solid var(--cb-line);
    background: var(--cb-float);
    color: var(--cb-muted);
    padding: 6px 13px;
    border-radius: 999px;
    cursor: pointer;
    font-family: inherit;
    font-size: 12.5px;
    font-weight: 600;
    transition: transform 150ms var(--cb-expo), background-color 180ms ease, color 180ms ease;
  }
  .filter-btn:active { transform: scale(0.97); }
  .filter-btn.active {
    background: var(--cb-pill);
    color: var(--cb-on-pill);
    border-color: transparent;
  }

  .cb-gap-card,
  .gap-card,
  .cb-ok-card,
  .ok-card {
    background: var(--cb-float);
    border: 1px solid var(--cb-line);
    border-radius: 18px;
    padding: 20px 22px;
    margin-bottom: 14px;
    box-shadow: var(--cb-shadow-sm);
    transition: transform 220ms var(--cb-settle), box-shadow 220ms var(--cb-settle);
  }
  @media (hover: hover) and (pointer: fine) {
    .cb-gap-card:hover,
    .gap-card:hover,
    .cb-ok-card:hover,
    .ok-card:hover {
      transform: translateY(-2px);
      box-shadow: var(--cb-shadow);
    }
  }
  .gap-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 12px;
    flex-wrap: wrap;
  }
  .gap-header h3 {
    margin: 4px 0 0;
    font-size: 16.5px;
    font-weight: 700;
    color: var(--cb-text);
  }
  .gap-id,
  .ok-id {
    display: inline-flex;
    align-items: center;
    padding: 2px 9px;
    border-radius: 999px;
    font-size: 11.5px;
    font-weight: 700;
    font-family: var(--cb-font-mono);
    background: var(--cb-pill);
    color: var(--cb-on-pill);
  }
  .ok-id {
    background: var(--cb-up-soft);
    color: var(--cb-up);
  }
  .badge-row {
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
    align-items: center;
  }
  .meta-line {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    font-size: 12.5px;
    color: var(--cb-muted);
    margin: 12px 0;
  }
  .meta-line > span {
    padding: 4px 11px;
    border-radius: 999px;
    background: var(--cb-well);
    border: 1px solid var(--cb-line);
  }
  blockquote.quote {
    margin: 10px 0;
    padding: 12px 15px;
    border-radius: 14px;
    background: var(--cb-well);
    border: 1px solid var(--cb-line);
    font-size: 13.5px;
    color: var(--cb-text);
  }
  pre.code {
    color-scheme: dark;
    margin: 10px 0;
    padding: 14px 16px;
    background: #111317;
    color: #e6edf3;
    border-radius: 14px;
    border: 1px solid rgba(255, 255, 255, .08);
    overflow-x: auto;
    font-size: 12.5px;
    line-height: 1.5;
  }
  .details-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
    gap: 12px;
    margin-top: 12px;
  }
  .details-grid > div {
    padding: 12px 14px;
    border-radius: 14px;
    background: var(--cb-well);
    border: 1px solid var(--cb-line);
  }
  .details-grid h4,
  .remediation h4 {
    margin: 0 0 4px;
    font-size: 11.5px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--cb-muted);
  }
  .details-grid p,
  .remediation p {
    margin: 0;
    font-size: 13.5px;
    color: var(--cb-text);
  }
  .remediation {
    margin-top: 12px;
    padding: 12px 15px;
    border-radius: 14px;
    background: var(--cb-glass-2);
    border: 1px solid var(--cb-line-2);
  }

  /* ==================== SECTION REVEAL ([data-land]) ==================== */
  @media (prefers-reduced-motion: no-preference) {
    html.cb-js [data-land] {
      opacity: 0;
      transform: translateY(24px) scale(0.985);
      transition: opacity 850ms var(--cb-expo), transform 850ms var(--cb-expo);
    }
    html.cb-js [data-land].is-landed {
      opacity: 1;
      transform: translateY(0) scale(1);
    }
    html.cb-js [data-land][data-land-delay="1"] { transition-delay: 55ms; }
    html.cb-js [data-land][data-land-delay="2"] { transition-delay: 110ms; }
    html.cb-js [data-land][data-land-delay="3"] { transition-delay: 165ms; }
    html.cb-js [data-land][data-land-delay="4"] { transition-delay: 220ms; }
    html.cb-js [data-land][data-land-delay="5"] { transition-delay: 275ms; }
    html.cb-js [data-land][data-land-delay="6"] { transition-delay: 330ms; }
  }

  /* ==================== REDUCED MOTION & PRINT ==================== */
  @media (prefers-reduced-motion: reduce) {
    html { scroll-behavior: auto; }
    ::view-transition-group(*),
    ::view-transition-old(*),
    ::view-transition-new(*) {
      animation: none !important;
    }
    .cb-blob,
    .cb-word,
    .cb-live-dot::after {
      animation: none !important;
      transform: none !important;
      opacity: 1 !important;
    }
    .cb-seg-pill,
    .cb-tile,
    .cb-gap-card,
    .gap-card,
    .cb-ok-card,
    .ok-card {
      transition-duration: 0ms !important;
    }
  }

  @media print {
    :root, .cb {
      --cb-bg: #ffffff !important;
      --cb-float: #ffffff !important;
      --cb-glass: #ffffff !important;
      --cb-text: #111111 !important;
      --cb-muted: #444444 !important;
      --cb-line: #d4d4d4 !important;
      background: #ffffff !important;
      color: #111111 !important;
    }
    .cb-mesh,
    .cb-dock,
    .cb-topbar-controls,
    .cb-topnav-wrap,
    .cb-actions,
    .cb-no-print {
      display: none !important;
    }
    .cb-shell {
      max-width: 100% !important;
      padding: 0 !important;
    }
    .cb-topbar {
      position: static !important;
      margin-bottom: 12px !important;
    }
    [data-land] {
      opacity: 1 !important;
      transform: none !important;
    }
    .cb-pane,
    .card,
    .cb-tile,
    .cb-ocean,
    .cb-gap-card,
    .gap-card,
    .cb-ok-card,
    .ok-card {
      box-shadow: none !important;
      border: 1px solid #d4d4d4 !important;
      backdrop-filter: none !important;
      break-inside: avoid;
    }
  }

  /* ==================== WORKER 2: KPI MICRO-SVGS & 31-TICK GAUGE ==================== */
  .cb-tile-main {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    gap: 12px;
  }
  .cb-tile-left {
    display: grid;
    gap: 8px;
    min-width: 0;
  }
  .cb-tile-chip {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    width: fit-content;
    padding: 3px 9px;
    border-radius: 999px;
    background: var(--tile-chip);
    color: var(--tile-fg);
    font-size: 11.5px;
    font-weight: 600;
    white-space: nowrap;
  }
  .cb-tile-svg {
    display: flex;
    align-items: flex-end;
    justify-content: flex-end;
    width: 78px;
    height: 46px;
    flex: none;
  }
  .cb-tile-link:hover {
    text-decoration-color: var(--tile-fg);
  }
  .cb-ocean-grid {
    display: grid;
    grid-template-columns: minmax(250px, 310px) minmax(0, 1fr);
    align-items: center;
    gap: 28px;
  }
  @media (max-width: 780px) {
    .cb-ocean-grid {
      grid-template-columns: minmax(0, 1fr);
      gap: 18px;
    }
  }
  .cb-gauge-wrap {
    position: relative;
    width: 100%;
    max-width: 300px;
    margin: 0 auto;
  }
  .cb-gauge-svg {
    display: block;
    width: 100%;
    height: auto;
    overflow: visible;
  }
  .cb-gauge-arc {
    transition: stroke-dashoffset 1200ms var(--cb-inout);
  }
  .cb-gauge-center {
    position: absolute;
    inset-inline: 0;
    bottom: 4px;
    display: grid;
    justify-items: center;
    gap: 3px;
    text-align: center;
  }
  .cb-gauge-pct {
    font-size: 36px;
    font-weight: 700;
    letter-spacing: -0.04em;
    line-height: 1;
    color: var(--cb-on-ocean);
  }
  .cb-gauge-sub {
    font-size: 12px;
    color: color-mix(in srgb, var(--cb-on-ocean) 72%, transparent);
    font-weight: 500;
  }
  .cb-ocean-body {
    display: grid;
    gap: 12px;
  }
  .cb-ocean-title {
    margin: 0;
    font-size: 20px;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--cb-on-ocean);
  }
  .cb-ocean-desc {
    margin: 0;
    font-size: 13.5px;
    line-height: 1.55;
    color: color-mix(in srgb, var(--cb-on-ocean) 78%, transparent);
  }
  .cb-ocean-pills {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }
  .cb-ocean-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 12px;
    border-radius: 999px;
    background: color-mix(in srgb, var(--cb-on-ocean) 10%, transparent);
    border: 1px solid color-mix(in srgb, var(--cb-on-ocean) 16%, transparent);
    color: var(--cb-on-ocean);
    font-size: 12.5px;
    font-weight: 600;
  }
  .cb-ocean-cta {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    width: fit-content;
    color: var(--cb-on-ocean);
    font-size: 13px;
    font-weight: 600;
    text-decoration: underline;
    text-decoration-color: color-mix(in srgb, var(--cb-on-ocean) 35%, transparent);
    text-underline-offset: 4px;
  }
  .cb-ocean-cta:hover {
    text-decoration-color: var(--cb-on-ocean);
  }

  /* ==================== WORKER 3: BENCHMARK VISUALS ==================== */
  .cb-bench-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 12px;
    margin-bottom: 18px;
  }
  @media (max-width: 860px) {
    .cb-bench-grid {
      grid-template-columns: minmax(0, 1fr);
    }
  }
  .cb-bench-card {
    display: flex;
    flex-direction: column;
    gap: 10px;
    padding: 16px 18px;
    border-radius: 18px;
    background: var(--cb-float);
    border: 1px solid var(--cb-line);
    box-shadow: var(--cb-shadow-sm);
  }
  .cb-bench-card.is-ours {
    border-color: var(--cb-line-2);
    box-shadow: inset 0 0 0 1px var(--cb-line-2), var(--cb-shadow);
  }
  .cb-bench-card-top {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 8px;
  }
  .cb-bench-name {
    margin: 0;
    font-size: 13.5px;
    font-weight: 700;
    color: var(--cb-text);
    line-height: 1.3;
  }
  .cb-bench-metric-row {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 8px;
  }
  .cb-bench-big {
    font-size: 24px;
    font-weight: 700;
    letter-spacing: -0.03em;
    color: var(--cb-text);
  }
  .cb-bench-sub {
    font-size: 12px;
    color: var(--cb-muted);
    font-weight: 600;
  }
  .cb-bar-track {
    position: relative;
    height: 14px;
    border-radius: 999px;
    background: var(--cb-well);
    overflow: hidden;
  }
  .cb-bar-fill {
    height: 100%;
    border-radius: 999px;
    transform-origin: left center;
    transition: transform 900ms var(--cb-expo);
  }
  .cb-bench-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }
  .cb-row-ours {
    background: var(--cb-well);
  }
  .cb-handoff-banner {
    display: grid;
    grid-template-columns: minmax(240px, 1fr) minmax(0, 1.35fr);
    gap: 18px;
    align-items: center;
    padding: 18px 20px;
    margin-bottom: 18px;
    border-radius: 18px;
    background: var(--cb-float);
    border: 1px solid var(--cb-line);
    box-shadow: var(--cb-shadow-sm);
  }
  @media (max-width: 820px) {
    .cb-handoff-banner {
      grid-template-columns: minmax(0, 1fr);
    }
  }
  .cb-handoff-stats {
    display: flex;
    flex-wrap: wrap;
    gap: 18px;
    align-items: baseline;
  }
  .cb-handoff-stat {
    display: grid;
    gap: 2px;
  }
  .cb-handoff-pct {
    font-size: 32px;
    font-weight: 700;
    letter-spacing: -0.035em;
    line-height: 1.05;
    color: var(--cb-up);
  }
  .cb-handoff-label {
    font-size: 12px;
    font-weight: 600;
    color: var(--cb-muted);
  }
  .cb-handoff-bars {
    display: grid;
    gap: 12px;
  }
  .cb-hbar-item {
    display: grid;
    gap: 5px;
  }
  .cb-hbar-meta {
    display: flex;
    justify-content: space-between;
    gap: 10px;
    font-size: 12.5px;
    color: var(--cb-text);
  }

  /* ==================== WORKER 4: GAPS TOOLBAR, CARDS & CODE WINDOW ==================== */
  .cb-gaps-toolbar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 16px;
  }
  .cb-search-wrap {
    position: relative;
    display: inline-flex;
    align-items: center;
    flex: 1 1 230px;
    max-width: 340px;
  }
  .cb-search-icon {
    position: absolute;
    left: 13px;
    color: var(--cb-faint);
    pointer-events: none;
  }
  .cb-search-wrap .cb-input {
    width: 100%;
    padding-left: 36px;
  }
  .cb-gaps-count {
    font-size: 12.5px;
    font-weight: 600;
    color: var(--cb-muted);
    white-space: nowrap;
  }
  .cb-gap-card,
  .gap-card,
  .cb-ok-card,
  .ok-card {
    background: var(--cb-float);
    border: 1px solid var(--cb-line);
    border-radius: 18px;
    padding: 18px 20px;
    margin-bottom: 14px;
    box-shadow: var(--cb-shadow-sm);
    transition: transform 220ms var(--cb-settle), box-shadow 220ms var(--cb-settle), border-color 220ms ease;
  }
  .cb-gap-card[data-severity="critical"] { border-left: 4px solid var(--cb-pill); }
  .cb-gap-card[data-severity="high"] { border-left: 4px solid var(--cb-down); }
  .cb-gap-card[data-severity="medium"] { border-left: 4px solid var(--cb-warn); }
  .cb-gap-card[data-severity="low"] { border-left: 4px solid var(--cb-faint); }
  .cb-ok-card { border-left: 4px solid var(--cb-up); }
  @media (hover: hover) and (pointer: fine) {
    .cb-gap-card:hover,
    .cb-ok-card:hover {
      transform: translateY(-2px);
      border-color: var(--cb-line-2);
      box-shadow: var(--cb-shadow);
    }
  }
  .cb-meta-pills {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    font-size: 12.5px;
    color: var(--cb-muted);
    margin: 12px 0;
  }
  .cb-meta-pills > span {
    padding: 4px 11px;
    border-radius: 999px;
    background: var(--cb-well);
    border: 1px solid var(--cb-line);
  }
  .cb-quote-box {
    position: relative;
    margin: 10px 0;
    padding: 12px 16px 12px 34px;
    border-radius: 14px;
    background: var(--cb-well);
    border: 1px solid var(--cb-line);
    font-size: 13.5px;
    color: var(--cb-text);
  }
  .cb-quote-box::before {
    content: "\\201C";
    position: absolute;
    left: 12px;
    top: 6px;
    font-size: 26px;
    line-height: 1;
    font-family: Georgia, serif;
    color: var(--cb-faint);
  }
  .cb-code-win {
    color-scheme: dark;
    margin: 10px 0;
    border-radius: 14px;
    overflow: hidden;
    background: #111317;
    border: 1px solid rgba(255, 255, 255, .09);
  }
  .cb-code-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    padding: 8px 12px;
    background: rgba(255, 255, 255, .04);
    border-bottom: 1px solid rgba(255, 255, 255, .08);
    font-size: 12px;
    color: #9da7b3;
    font-family: var(--cb-font-mono);
  }
  .cb-copy-btn {
    appearance: none;
    border: 1px solid rgba(255, 255, 255, .16);
    background: rgba(255, 255, 255, .06);
    color: #e6edf3;
    font-family: var(--cb-font-sans);
    font-size: 11px;
    font-weight: 600;
    padding: 3px 10px;
    border-radius: 999px;
    cursor: pointer;
    transition: background-color 150ms ease, color 150ms ease;
  }
  .cb-copy-btn:hover { background: rgba(255, 255, 255, .14); }
  .cb-code-win pre.code {
    margin: 0;
    border: 0;
    border-radius: 0;
    background: transparent;
    padding: 13px 15px;
  }
  .cb-analysis-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
    gap: 12px;
    margin-top: 12px;
  }
  .cb-analysis-grid > div {
    padding: 12px 14px;
    border-radius: 14px;
    background: var(--cb-well);
    border: 1px solid var(--cb-line);
  }
  .cb-analysis-grid h4,
  .cb-remediation-box h4 {
    margin: 0 0 4px;
    font-size: 11.5px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--cb-muted);
  }
  .cb-analysis-grid p,
  .cb-remediation-box p {
    margin: 0;
    font-size: 13.5px;
    color: var(--cb-text);
  }
  .cb-remediation-box {
    margin-top: 12px;
    padding: 12px 15px;
    border-radius: 14px;
    background: var(--cb-glass-2);
    border: 1px solid var(--cb-line-2);
  }
  .cb-empty-filter {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 10px;
    padding: 28px 18px;
    border-radius: 16px;
    text-align: center;
    color: var(--cb-muted);
  }

  /* ==================== WORKER 5: READINESS TIMELINE & COVERAGE MATRIX ==================== */
  .cb-timeline-track {
    position: relative;
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 12px;
    margin-bottom: 18px;
  }
  @media (max-width: 900px) {
    .cb-timeline-track {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
  }
  @media (max-width: 520px) {
    .cb-timeline-track {
      grid-template-columns: minmax(0, 1fr);
    }
  }
  .cb-tl-node {
    position: relative;
    display: flex;
    flex-direction: column;
    gap: 6px;
    padding: 14px 16px;
    border-radius: 16px;
    background: var(--cb-float);
    border: 1px solid var(--cb-line);
    box-shadow: var(--cb-shadow-sm);
  }
  .cb-tl-node.is-target {
    border-style: dashed;
    border-color: var(--cb-line-2);
    background: var(--cb-well);
  }
  .cb-tl-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .cb-tl-dot {
    width: 10px;
    height: 10px;
    border-radius: 999px;
    flex: none;
    background: var(--cb-warn);
  }
  .cb-tl-dot.is-contract { background: var(--cb-down); }
  .cb-tl-dot.is-target { background: var(--cb-sea); }
  .cb-tl-date {
    font-family: var(--cb-font-mono);
    font-size: 12px;
    font-weight: 700;
    color: var(--cb-text);
  }
  .cb-tl-title {
    font-size: 13.5px;
    font-weight: 700;
    color: var(--cb-text);
    line-height: 1.3;
  }
  .cb-tl-meta {
    font-size: 12px;
    color: var(--cb-muted);
  }
  .cb-cov-toolbar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 12px;
  }
  .cb-cov-bar {
    display: flex;
    width: 100%;
    height: 12px;
    border-radius: 999px;
    overflow: hidden;
    gap: 2px;
    background: var(--cb-well);
    margin-bottom: 14px;
  }
  .cb-cov-seg {
    height: 100%;
    transition: width 700ms var(--cb-expo);
  }
  .cb-cov-seg.is-violated { background: var(--cb-down); }
  .cb-cov-seg.is-exempt { background: var(--cb-up); }
  .cb-cov-seg.is-compliant { background: color-mix(in srgb, var(--cb-up) 68%, var(--cb-sea)); }
  .cb-cov-seg.is-na { background: var(--cb-faint); }
  .cb-ob-pill {
    display: inline-flex;
    align-items: center;
    padding: 2px 9px;
    border-radius: 999px;
    background: var(--cb-well);
    border: 1px solid var(--cb-line);
    font-family: var(--cb-font-mono);
    font-size: 11.5px;
    font-weight: 700;
    white-space: nowrap;
    color: var(--cb-text);
  }
  @media (prefers-reduced-motion: reduce) {
    .cb-gauge-arc,
    .cb-bar-fill,
    .cb-cov-seg {
      transition-duration: 0ms !important;
    }
  }
"""


JS_RUNTIME = """
(function () {
  var VALID_THEMES = { light: 1, dark: 1 };
  var VALID_PALETTES = { mono: 1, pastel: 1, ocean: 1, sage: 1 };
  var reduceMotionQuery = window.matchMedia
    ? window.matchMedia('(prefers-reduced-motion: reduce)')
    : { matches: false };

  function getRoot() {
    return document.querySelector('.cb') || document.documentElement;
  }

  function readStorage(key) {
    try { return window.localStorage.getItem(key); } catch (_) { return null; }
  }

  function writeStorage(key, val) {
    try { window.localStorage.setItem(key, val); } catch (_) {}
  }

  function applyThemeState(theme) {
    var t = VALID_THEMES[theme] ? theme : 'light';
    var root = getRoot();
    root.setAttribute('data-theme', t);
    document.documentElement.setAttribute('data-theme', t);
    var meta = document.querySelector('meta[name="color-scheme"]');
    if (meta) meta.setAttribute('content', t);
    document.querySelectorAll('[data-theme-toggle]').forEach(function (btn) {
      btn.setAttribute('aria-pressed', t === 'dark' ? 'true' : 'false');
      btn.setAttribute(
        'aria-label',
        t === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'
      );
    });
  }

  function applyPaletteState(palette) {
    var p = VALID_PALETTES[palette] ? palette : 'mono';
    var root = getRoot();
    root.setAttribute('data-palette', p);
    document.documentElement.setAttribute('data-palette', p);
    document.querySelectorAll('[data-palette-btn]').forEach(function (btn) {
      var active = btn.getAttribute('data-palette-btn') === p;
      btn.classList.toggle('is-active', active);
      btn.setAttribute('aria-pressed', active ? 'true' : 'false');
    });
  }

  window.c2cSetPalette = function (palette) {
    var p = VALID_PALETTES[palette] ? palette : 'mono';
    applyPaletteState(p);
    writeStorage('c2c-palette', p);
  };

  window.c2cToggleTheme = function (event) {
    var root = getRoot();
    var current = root.getAttribute('data-theme') || 'light';
    var next = current === 'dark' ? 'light' : 'dark';
    writeStorage('c2c-theme', next);

    var canTransition =
      typeof document.startViewTransition === 'function' &&
      !reduceMotionQuery.matches;

    if (!canTransition) {
      applyThemeState(next);
      return;
    }

    var x = window.innerWidth - 40;
    var y = 32;
    if (event && typeof event.clientX === 'number' && (event.clientX || event.clientY)) {
      x = event.clientX;
      y = event.clientY;
    } else if (event && event.currentTarget && event.currentTarget.getBoundingClientRect) {
      var rect = event.currentTarget.getBoundingClientRect();
      x = rect.left + rect.width / 2;
      y = rect.top + rect.height / 2;
    }

    var endRadius = Math.hypot(
      Math.max(x, window.innerWidth - x),
      Math.max(y, window.innerHeight - y)
    );

    var transition = document.startViewTransition(function () {
      applyThemeState(next);
    });

    transition.ready.then(function () {
      document.documentElement.animate(
        {
          clipPath: [
            'circle(0px at ' + x + 'px ' + y + 'px)',
            'circle(' + endRadius + 'px at ' + x + 'px ' + y + 'px)'
          ]
        },
        {
          duration: 520,
          easing: 'cubic-bezier(0.22, 1, 0.36, 1)',
          pseudoElement: '::view-transition-new(root)'
        }
      );
    }).catch(function () {});
  };

  /* Sliding Pill Helper for Segmented Controls */
  window.c2cMovePill = function (trackEl, activeBtn, immediate) {
    if (!trackEl || !activeBtn) return;
    var pill = trackEl.querySelector('.cb-seg-pill');
    if (!pill) {
      pill = document.createElement('span');
      pill.className = 'cb-seg-pill';
      pill.setAttribute('aria-hidden', 'true');
      trackEl.insertBefore(pill, trackEl.firstChild);
    }
    var buttons = trackEl.querySelectorAll('.cb-seg-btn');
    buttons.forEach(function (b) {
      var isTarget = b === activeBtn;
      b.classList.toggle('is-active', isTarget);
      if (b.hasAttribute('aria-pressed')) {
        b.setAttribute('aria-pressed', isTarget ? 'true' : 'false');
      }
    });

    var left = activeBtn.offsetLeft;
    var width = activeBtn.offsetWidth;
    if (!width) return;

    if (immediate || reduceMotionQuery.matches) {
      var prev = pill.style.transition;
      pill.style.transition = 'none';
      pill.style.width = width + 'px';
      pill.style.transform = 'translate3d(' + left + 'px, 0, 0)';
      pill.classList.add('is-ready');
      trackEl.setAttribute('data-pill-ready', '1');
      void pill.offsetWidth;
      pill.style.transition = prev;
    } else {
      pill.style.width = width + 'px';
      pill.style.transform = 'translate3d(' + left + 'px, 0, 0)';
      pill.classList.add('is-ready');
      trackEl.setAttribute('data-pill-ready', '1');
    }
  };

  function syncAllSegmentedPills(immediate) {
    document.querySelectorAll('.cb-segmented').forEach(function (track) {
      var active =
        track.querySelector('.cb-seg-btn.is-active') ||
        track.querySelector('.cb-seg-btn[aria-pressed="true"]') ||
        track.querySelector('.cb-seg-btn');
      if (active) window.c2cMovePill(track, active, immediate);
    });
  }

  /* Enhanced Gap Filter (Status + Live Search + Backwards-Compatible Signature) */
  var currentGapStatus = 'ALL';
  function applyGapFilters() {
    var searchEl = document.getElementById('c2c-gap-search');
    var query = searchEl ? (searchEl.value || '').trim().toLowerCase() : '';
    var cards = document.querySelectorAll('#gaps-container .gap-card, #gaps-container .cb-gap-card');
    var visible = 0;
    cards.forEach(function (card) {
      var statusOk = currentGapStatus === 'ALL' || card.dataset.status === currentGapStatus;
      var textOk = !query || (card.textContent || '').toLowerCase().indexOf(query) !== -1;
      var show = statusOk && textOk;
      card.style.display = show ? '' : 'none';
      if (show) visible += 1;
    });
    var counter = document.getElementById('c2c-gaps-counter');
    if (counter) {
      counter.textContent = 'Showing ' + visible + ' of ' + cards.length + ' gaps';
    }
    var empty = document.getElementById('c2c-gaps-empty');
    if (empty) {
      empty.style.display = (cards.length > 0 && visible === 0) ? 'flex' : 'none';
    }
  }

  window.filterGaps = function (status, btn) {
    currentGapStatus = status || 'ALL';
    var targetBtn = btn;
    if (!targetBtn) {
      targetBtn = document.querySelector('[data-gap-filter="' + currentGapStatus + '"]') || null;
    }
    document.querySelectorAll('.filter-btn').forEach(function (b) {
      var active = b === targetBtn;
      b.classList.toggle('active', active);
      b.classList.toggle('is-active', active);
      b.setAttribute('aria-pressed', active ? 'true' : 'false');
    });
    if (targetBtn) {
      var seg = targetBtn.closest('.cb-segmented');
      if (seg) window.c2cMovePill(seg, targetBtn);
    }
    applyGapFilters();
  };

  window.c2cResetGapFilters = function () {
    var searchEl = document.getElementById('c2c-gap-search');
    if (searchEl) searchEl.value = '';
    window.filterGaps('ALL');
  };

  window.c2cFilterGapsSearch = function () {
    applyGapFilters();
  };

  /* Coverage Matrix Verdict Filter */
  window.filterCoverageVerdict = function (verdict, btn) {
    var target = (verdict || 'ALL').toLowerCase();
    if (btn) {
      var seg = btn.closest('.cb-segmented');
      if (seg) window.c2cMovePill(seg, btn);
    }
    document.querySelectorAll('#coverage tbody tr[data-verdict]').forEach(function (row) {
      var show = target === 'all' || (row.getAttribute('data-verdict') || '').toLowerCase() === target;
      row.style.display = show ? '' : 'none';
    });
  };

  /* Clipboard Copy Helper for Code Locations */
  window.c2cCopyCodeRef = function (btn, text) {
    function done() {
      var prev = btn.textContent;
      btn.textContent = 'Copied';
      setTimeout(function () { btn.textContent = prev || 'Copy'; }, 1400);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done).catch(function () { done(); });
    } else {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand('copy'); } catch (_) {}
      document.body.removeChild(ta);
      done();
    }
  };

  /* Count-Up Numerals ([data-count]) */
  function animateCount(el) {
    if (el.dataset.counted === '1') return;
    el.dataset.counted = '1';
    var finalText = el.dataset.final !== undefined ? el.dataset.final : el.textContent;
    if (reduceMotionQuery.matches) {
      el.textContent = finalText;
      return;
    }
    var target = parseFloat(el.dataset.count);
    if (isNaN(target)) {
      el.textContent = finalText;
      return;
    }
    var decimals = parseInt(el.dataset.decimals || '0', 10);
    var prefix = el.dataset.prefix || '';
    var suffix = el.dataset.suffix || '';
    var duration = 1150;
    var start = performance.now();

    function frame(now) {
      var t = Math.min(1, (now - start) / duration);
      if (t >= 1) {
        el.textContent = finalText;
        return;
      }
      var eased = 1 - Math.pow(1 - t, 3);
      var current = target * eased;
      var formatted = decimals > 0
        ? current.toFixed(decimals)
        : Math.round(current).toLocaleString('en-US');
      el.textContent = prefix + formatted + suffix;
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }

  function initObservers() {
    var landEls = document.querySelectorAll('[data-land]');
    var countEls = document.querySelectorAll('[data-count]');

    if (reduceMotionQuery.matches || typeof IntersectionObserver !== 'function') {
      landEls.forEach(function (el) { el.classList.add('is-landed'); });
      countEls.forEach(function (el) {
        if (el.dataset.final !== undefined) el.textContent = el.dataset.final;
      });
    } else {
      var landObserver = new IntersectionObserver(
        function (entries) {
          entries.forEach(function (entry) {
            if (entry.isIntersecting) {
              entry.target.classList.add('is-landed');
              landObserver.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.08, rootMargin: '0px 0px -32px 0px' }
      );
      landEls.forEach(function (el) { landObserver.observe(el); });

      var countObserver = new IntersectionObserver(
        function (entries) {
          entries.forEach(function (entry) {
            if (entry.isIntersecting) {
              animateCount(entry.target);
              countObserver.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.2 }
      );
      countEls.forEach(function (el) { countObserver.observe(el); });
    }
  }

  /* Scroll-Spy & Top Pill Quick-Jump Nav */
  function initNavAndDock() {
    var topNav = document.querySelector('[data-topnav]');
    var sectionIds = ['overview', 'timeline', 'benchmarks', 'coverage', 'gaps', 'exemptions'];
    var sections = [];
    sectionIds.forEach(function (id) {
      var el = document.getElementById(id);
      if (el) sections.push(el);
    });

    function setActiveSection(id) {
      if (topNav) {
        var navBtn = topNav.querySelector('[data-nav-target="' + id + '"]');
        if (navBtn) window.c2cMovePill(topNav, navBtn);
      }
      document.querySelectorAll('[data-dock-target]').forEach(function (d) {
        d.classList.toggle('is-active', d.getAttribute('data-dock-target') === id);
      });
    }

    if (topNav) {
      topNav.querySelectorAll('[data-nav-target]').forEach(function (btn) {
        btn.addEventListener('click', function () {
          setActiveSection(btn.getAttribute('data-nav-target'));
        });
      });
    }
    document.querySelectorAll('[data-dock-target]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        setActiveSection(btn.getAttribute('data-dock-target'));
      });
    });

    /* Instant dock tooltip warm state */
    var dock = document.querySelector('.cb-dock');
    if (dock) {
      var warmTimer = null;
      dock.addEventListener('pointerenter', function () {
        clearTimeout(warmTimer);
        warmTimer = setTimeout(function () { dock.setAttribute('data-warm', '1'); }, 220);
      });
      dock.addEventListener('pointerleave', function () {
        clearTimeout(warmTimer);
        dock.removeAttribute('data-warm');
      });
    }

    /* Keyboard Left/Right arrow navigation on segmented controls */
    document.querySelectorAll('.cb-segmented').forEach(function (track) {
      track.addEventListener('keydown', function (e) {
        if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
        var items = Array.prototype.slice.call(track.querySelectorAll('.cb-seg-btn'));
        var idx = items.indexOf(document.activeElement);
        if (idx === -1) return;
        e.preventDefault();
        var nextIdx = e.key === 'ArrowRight'
          ? (idx + 1) % items.length
          : (idx - 1 + items.length) % items.length;
        items[nextIdx].focus();
        items[nextIdx].click();
      });
    });

    if (typeof IntersectionObserver === 'function' && sections.length) {
      var visibleMap = {};
      var spy = new IntersectionObserver(
        function (entries) {
          entries.forEach(function (entry) {
            visibleMap[entry.target.id] = entry.isIntersecting ? entry.intersectionRatio : 0;
          });
          for (var i = 0; i < sectionIds.length; i++) {
            var sid = sectionIds[i];
            if (visibleMap[sid] && visibleMap[sid] > 0) {
              setActiveSection(sid);
              break;
            }
          }
        },
        { rootMargin: '-18% 0px -62% 0px', threshold: [0, 0.15, 0.4] }
      );
      sections.forEach(function (sec) { spy.observe(sec); });
    }
  }

  function boot() {
    applyThemeState(readStorage('c2c-theme') || 'light');
    applyPaletteState(readStorage('c2c-palette') || 'mono');
    syncAllSegmentedPills(true);
    initObservers();
    initNavAndDock();
    window.addEventListener('resize', function () {
      syncAllSegmentedPills(true);
    });
    window.addEventListener('storage', function (e) {
      if (e.key === 'c2c-theme') applyThemeState(e.newValue || 'light');
      if (e.key === 'c2c-palette') applyPaletteState(e.newValue || 'mono');
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
"""


# === REGION: HERO_KPIS ===
def _render_hero_kpis_and_gauge(
    audit: AuditOutput,
    total_gaps: int,
    in_force_count: int,
    upcoming_count: int,
    pass_count: int,
    pass_pct: float,
) -> str:
    lookalike_count = len(audit.compliant_lookalikes)
    obligation_count = len(audit.obligations)
    in_force_share = (in_force_count / total_gaps * 100.0) if total_gaps else 0.0
    upcoming_share = (upcoming_count / total_gaps * 100.0) if total_gaps else 0.0

    # Micro-SVG 1: 2 capsule bars comparing active vs readiness gaps
    bar_max = max(in_force_count, upcoming_count, 1)
    h_act = max(8.0, (in_force_count / bar_max) * 34.0)
    h_up = max(8.0, (upcoming_count / bar_max) * 34.0)
    svg_two_bars = (
        '<svg viewBox="0 0 42 44" width="42" height="44" aria-hidden="true">'
        '<rect x="6" y="4" width="12" height="36" rx="5" fill="var(--tile-chip)"/>'
        f'<rect x="6" y="{40.0 - h_act:.1f}" width="12" height="{h_act:.1f}" rx="5" fill="var(--tile-fg)"/>'
        '<rect x="24" y="4" width="12" height="36" rx="5" fill="var(--tile-chip)"/>'
        f'<rect x="24" y="{40.0 - h_up:.1f}" width="12" height="{h_up:.1f}" rx="5" fill="color-mix(in srgb, var(--tile-fg) 48%, transparent)"/>'
        "</svg>"
    )

    # Micro-SVG 2: 3-bar proportion graphic for in-force share
    m_vals = [max(0.28, in_force_share / 160.0), max(0.38, in_force_share / 120.0), max(0.22, in_force_share / 100.0)]
    svg_three_bars = "".join(
        f'<rect x="{4 + i * 16}" y="{40.0 - min(34.0, v * 34.0):.1f}" width="11" height="{min(34.0, v * 34.0):.1f}" rx="4" '
        f'fill="{"var(--tile-fg)" if i == 2 else "color-mix(in srgb, var(--tile-fg) 32%, transparent)"}"/>'
        for i, v in enumerate(m_vals)
    )
    svg_inforce = f'<svg viewBox="0 0 54 44" width="54" height="44" aria-hidden="true">{svg_three_bars}</svg>'

    # Micro-SVG 3: 46x46 circular ring showing upcoming readiness share
    ring_r = 17.0
    ring_circ = 2.0 * math.pi * ring_r
    ring_offset = ring_circ * (1.0 - max(0.0, min(1.0, upcoming_share / 100.0)))
    svg_ring = (
        '<svg viewBox="0 0 46 46" width="46" height="46" aria-hidden="true">'
        f'<circle cx="23" cy="23" r="{ring_r:.0f}" fill="none" stroke="var(--tile-chip)" stroke-width="5"/>'
        f'<circle cx="23" cy="23" r="{ring_r:.0f}" fill="none" stroke="var(--tile-fg)" stroke-width="5" '
        f'stroke-linecap="round" stroke-dasharray="{ring_circ:.2f}" stroke-dashoffset="{ring_offset:.2f}" '
        'transform="rotate(-90 23 23)"/>'
        f'<text x="23" y="26.5" text-anchor="middle" font-size="10" font-weight="700" fill="var(--tile-fg)">{upcoming_share:.0f}%</text>'
        "</svg>"
    )

    # Micro-SVG 4: 8-bar equaliser silhouette scaled from obligation/verdict counts
    eq_weights = [0.42, 0.58, 0.48, 0.72, 0.64, 0.85, 0.68, 0.96]
    eq_bars = "".join(
        f'<rect x="{2 + i * 9}" y="{40.0 - w * 32.0:.1f}" width="6" height="{w * 32.0:.1f}" rx="3" '
        f'fill="{"var(--tile-fg)" if i == 7 else "color-mix(in srgb, var(--tile-fg) 30%, transparent)"}"/>'
        for i, w in enumerate(eq_weights)
    )
    svg_eq = f'<svg viewBox="0 0 74 44" width="74" height="44" aria-hidden="true">{eq_bars}</svg>'

    # 31-tick Corbel semicircle provenance gauge
    clamped_pct = max(0.0, min(100.0, pass_pct if total_gaps > 0 else 100.0))
    frac = clamped_pct / 100.0
    ticks_total = 31
    lit_ticks = round(frac * (ticks_total - 1))
    tick_lines = []
    for i in range(ticks_total):
        angle = math.pi - (i / (ticks_total - 1)) * math.pi
        r1 = 104.0
        r2 = 113.0 if (i % 5 == 0) else 109.0
        x1 = 120.0 + r1 * math.cos(angle)
        y1 = 125.0 - r1 * math.sin(angle)
        x2 = 120.0 + r2 * math.cos(angle)
        y2 = 125.0 - r2 * math.sin(angle)
        op = "0.9" if i <= lit_ticks else "0.16"
        tick_lines.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="var(--cb-on-ocean)" stroke-width="2" stroke-linecap="round" opacity="{op}"/>'
        )
    arc_len = math.pi * 90.0
    arc_offset = arc_len * (1.0 - frac)
    knob_angle = math.pi - frac * math.pi
    knob_x = 120.0 + 90.0 * math.cos(knob_angle)
    knob_y = 125.0 - 90.0 * math.sin(knob_angle)

    if total_gaps > 0 and pass_count == total_gaps:
        headline = "100% deterministic quote &amp; file:line provenance"
    elif total_gaps == 0:
        headline = "No compliance gaps reported in this run"
    else:
        headline = f"{pass_count} of {total_gaps} findings passed deterministic provenance"

    return f"""
    <section class="cb-hero-kpis" aria-label="Audit summary metrics" data-land>
      <div class="cb-kpi-grid">
        <article class="cb-tile cb-sky">
          <div class="cb-tile-head">
            <span>Total Gaps Reported</span>
            <span class="cb-info-dot" title="Violations detected across statutory and contractual clauses.">i</span>
          </div>
          <div class="cb-tile-main">
            <div class="cb-tile-left">
              <div class="cb-tile-value" data-count="{total_gaps}" data-final="{total_gaps}">{total_gaps}</div>
              <span class="cb-tile-chip">{in_force_count} active · {upcoming_count} readiness</span>
            </div>
            <div class="cb-tile-svg">{svg_two_bars}</div>
          </div>
          <div class="cb-tile-foot">
            <button type="button" class="cb-tile-link" onclick="filterGaps('ALL'); document.getElementById('gaps')?.scrollIntoView({{behavior:'smooth'}})">Inspect all gaps</button>
          </div>
        </article>

        <article class="cb-tile cb-mint">
          <div class="cb-tile-head">
            <span>In-Force (Contract / Active)</span>
            <span class="cb-info-dot" title="Obligations currently enforceable under active DPA or notified DPDP provisions.">i</span>
          </div>
          <div class="cb-tile-main">
            <div class="cb-tile-left">
              <div class="cb-tile-value" data-count="{in_force_count}" data-final="{in_force_count}">{in_force_count}</div>
              <span class="cb-tile-chip">{in_force_share:.0f}% of findings</span>
            </div>
            <div class="cb-tile-svg">{svg_inforce}</div>
          </div>
          <div class="cb-tile-foot">
            <button type="button" class="cb-tile-link" onclick="filterGaps('IN_FORCE_CONTRACT'); document.getElementById('gaps')?.scrollIntoView({{behavior:'smooth'}})">Filter in-force gaps</button>
          </div>
        </article>

        <article class="cb-tile cb-lemon">
          <div class="cb-tile-head">
            <span>DPDP Readiness (2027-05-13)</span>
            <span class="cb-info-dot" title="Substantive Data Fiduciary obligations taking effect 13 May 2027.">i</span>
          </div>
          <div class="cb-tile-main">
            <div class="cb-tile-left">
              <div class="cb-tile-value" data-count="{upcoming_count}" data-final="{upcoming_count}">{upcoming_count}</div>
              <span class="cb-tile-chip">Target · 2027-05-13</span>
            </div>
            <div class="cb-tile-svg">{svg_ring}</div>
          </div>
          <div class="cb-tile-foot">
            <button type="button" class="cb-tile-link" onclick="filterGaps('UPCOMING_STATUTORY_READINESS'); document.getElementById('gaps')?.scrollIntoView({{behavior:'smooth'}})">Filter readiness gaps</button>
          </div>
        </article>

        <article class="cb-tile cb-coral">
          <div class="cb-tile-head">
            <span>Obligations Extracted</span>
            <span class="cb-info-dot" title="Total statutory and contractual obligations extracted in Stage 1.">i</span>
          </div>
          <div class="cb-tile-main">
            <div class="cb-tile-left">
              <div class="cb-tile-value" data-count="{obligation_count}" data-final="{obligation_count}">{obligation_count}</div>
              <span class="cb-tile-chip">{lookalike_count} exempt look-alikes</span>
            </div>
            <div class="cb-tile-svg">{svg_eq}</div>
          </div>
          <div class="cb-tile-foot">
            <a class="cb-tile-link" href="#coverage">See coverage matrix</a>
          </div>
        </article>
      </div>

      <div class="cb-ocean">
        <div class="cb-ocean-grid">
          <div class="cb-gauge-wrap">
            <svg viewBox="0 0 240 136" class="cb-gauge-svg" role="img" aria-label="Zero-LLM provenance pass rate {pass_pct:.0f} percent">
              <defs>
                <linearGradient id="c2c-gauge-grad" x1="0" x2="1" y1="0" y2="0">
                  <stop offset="0%" stop-color="rgba(255,255,255,0.42)"/>
                  <stop offset="60%" stop-color="rgba(255,255,255,0.92)"/>
                  <stop offset="100%" stop-color="#6fd3b0"/>
                </linearGradient>
              </defs>
              <g>{''.join(tick_lines)}</g>
              <path d="M30 125 A90 90 0 0 1 210 125" fill="none" stroke="rgba(255,255,255,0.14)" stroke-width="16" stroke-linecap="round"/>
              <path d="M30 125 A90 90 0 0 1 210 125" class="cb-gauge-arc" fill="none" stroke="url(#c2c-gauge-grad)" stroke-width="16" stroke-linecap="round" stroke-dasharray="{arc_len:.2f}" stroke-dashoffset="{arc_offset:.2f}"/>
              <circle cx="{knob_x:.1f}" cy="{knob_y:.1f}" r="10" fill="var(--cb-ocean)" stroke="#ffffff" stroke-width="3"/>
              <circle cx="{knob_x:.1f}" cy="{knob_y:.1f}" r="4" fill="#6fd3b0"/>
            </svg>
            <div class="cb-gauge-center">
              <span class="cb-gauge-pct" data-count="{pass_pct:.0f}" data-suffix="%" data-final="{pass_pct:.0f}%">{pass_pct:.0f}%</span>
              <span class="cb-gauge-sub">{pass_count}/{total_gaps} ({pass_pct:.0f}%)</span>
            </div>
          </div>
          <div class="cb-ocean-body">
            <h2 class="cb-ocean-title">{headline}</h2>
            <p class="cb-ocean-desc">Every reported policy quote was substring-checked against the policy corpus and every <code>file:line</code> span was verified against source files with <strong>0 LLM calls</strong>. Provenance verification confirms citation existence only, not legal interpretation.</p>
            <div class="cb-ocean-pills">
              <span class="cb-ocean-pill">Zero-LLM Provenance Pass: {pass_count}/{total_gaps} ({pass_pct:.0f}%)</span>
              <span class="cb-ocean-pill">Compliant Look-Alikes: {lookalike_count}</span>
            </div>
            <a class="cb-ocean-cta" href="#exemptions">Review exception look-alikes &rarr;</a>
          </div>
        </div>
      </div>
    </section>
    """
# === END REGION: HERO_KPIS ===


# === REGION: READINESS_TIMELINE ===
def _render_readiness_framing() -> str:
    return f"""
    <section id="timeline" class="cb-pane" data-land>
      <div class="cb-section-head">
        <h2>In-Force Status &amp; Readiness Framing</h2>
        <span class="cb-sub">Chronological split between active obligations and 2027 statutory readiness</span>
      </div>
      <div class="cb-timeline-track" role="list" aria-label="Enforcement timeline">
        <div class="cb-tl-node" role="listitem">
          <div class="cb-tl-top"><span class="cb-tl-date">2025-11-13</span><span class="cb-tl-dot" aria-hidden="true"></span></div>
          <div class="cb-tl-title">DPDP Enabling &amp; DPBI Rules</div>
          <div class="cb-tl-meta">Sec 1(2); Rules 1, 2, 17–21</div>
        </div>
        <div class="cb-tl-node" role="listitem">
          <div class="cb-tl-top"><span class="cb-tl-date">2026-01-15</span><span class="cb-tl-dot is-contract" aria-hidden="true"></span></div>
          <div class="cb-tl-title">Acme–PaySetu Enterprise DPA</div>
          <div class="cb-tl-meta">Clauses 4.1, 4.3, 5.1, 6.1–6.2, 7.1–7.2</div>
        </div>
        <div class="cb-tl-node" role="listitem">
          <div class="cb-tl-top"><span class="cb-tl-date">2026-11-13</span><span class="cb-tl-dot" aria-hidden="true"></span></div>
          <div class="cb-tl-title">Consent Manager Rules</div>
          <div class="cb-tl-meta">Rule 4 &amp; Sec 6(9)</div>
        </div>
        <div class="cb-tl-node is-target" role="listitem">
          <div class="cb-tl-top"><span class="cb-tl-date">2027-05-13</span><span class="cb-tl-dot is-target" aria-hidden="true"></span></div>
          <div class="cb-tl-title">Substantive Fiduciary Duties</div>
          <div class="cb-tl-meta">Sec 6, 8, 9, 12, 17; Rules 6 &amp; 7</div>
        </div>
      </div>
      <div class="cb-table-wrap">
        <table>
          <thead>
            <tr><th>Instrument</th><th>Provisions</th><th>Effective Date</th><th>Audit Status</th></tr>
          </thead>
          <tbody>
            <tr class="cb-row"><td>DPDP Act, 2023 (Enabling) &amp; DPDP Rules, 2025</td><td>Sec 1(2); Rules 1, 2, 17–21 (DPBI setup)</td><td>2025-11-13</td><td>{_status_badge("IN_FORCE_STATUTORY")}</td></tr>
            <tr class="cb-row"><td>DPDP Rules, 2025 (Consent Managers)</td><td>Rule 4 &amp; Sec 6(9)</td><td>2026-11-13</td><td>{_status_badge("IN_FORCE_STATUTORY")}</td></tr>
            <tr class="cb-row"><td>DPDP Act &amp; Rules (Substantive Fiduciary Duties)</td><td>Sec 6(1)–(6), 8, 9, 12, 17; Rules 6 &amp; 7</td><td>2027-05-13</td><td>{_status_badge("UPCOMING_STATUTORY_READINESS")}</td></tr>
            <tr class="cb-row"><td>Acme–PaySetu Enterprise DPA (Fictional)</td><td>Clauses 4.1, 4.3, 5.1, 6.1–6.2, 7.1–7.2</td><td>2026-01-15</td><td>{_status_badge("IN_FORCE_CONTRACT")}</td></tr>
          </tbody>
        </table>
      </div>
    </section>
    """
# === END REGION: READINESS_TIMELINE ===


# === REGION: BENCHMARKS ===
def _render_benchmark_section(bench_data: dict[str, Any] | None) -> str:
    if not bench_data:
        return """
        <section id="benchmarks" class="cb-pane" data-land>
          <div class="cb-section-head">
            <h2>Benchmark Comparison (Pending)</h2>
          </div>
          <div class="cb-hatch-fc">
            <p class="cb-sub">Run <code>python -m clause2code benchmark</code> to populate the 3×3 comparison table (Stateless Prompt vs. Simple RAG vs. Clause2Code).</p>
          </div>
        </section>
        """
    summary = bench_data.get("summary", {})
    labels = {
        "stateless_prompt": "Stateless Single Prompt",
        "simple_rag": "Simple RAG (Top-3 Embeddings)",
        "clause2code": "Clause2Code (2-Stage + Blackboard + Verifier)",
    }
    fp_values = [
        summary[k]["avg_false_positives"]
        for k in ("stateless_prompt", "simple_rag", "clause2code")
        if k in summary
    ]
    min_fp = min(fp_values) if fp_values else None
    cards = []
    rows = []
    for key in ("stateless_prompt", "simple_rag", "clause2code"):
        m = summary.get(key)
        if not m:
            continue
        is_ours = key == "clause2code"
        total_planted = max(int(m["total_planted"]), 1)
        recall_pct = min(100.0, (m["avg_caught"] / total_planted) * 100.0)
        bar_cls = "cb-lens" if is_ours else "cb-hatch"
        fp_chip_cls = "cb-badge-up" if m["avg_lookalike_fp"] == 0 else "cb-badge-down"
        lead_chip = (
            '<span class="cb-badge cb-badge-ink">Most precise</span>'
            if (min_fp is not None and m["avg_false_positives"] == min_fp)
            else ""
        )
        cards.append(
            f"""
            <article class="cb-bench-card{' is-ours' if is_ours else ''}">
              <div class="cb-bench-card-top">
                <h3 class="cb-bench-name">{_esc(labels.get(key, key))}</h3>
                {lead_chip}
              </div>
              <div class="cb-bench-metric-row">
                <span class="cb-bench-big">{m['avg_caught']:.2f} / {m['total_planted']}</span>
                <span class="cb-bench-sub">avg caught · {m['avg_verification_pass_rate'] * 100:.1f}% pass</span>
              </div>
              <div class="cb-bar-track" aria-hidden="true">
                <div class="cb-bar-fill {bar_cls}" style="width:{recall_pct:.1f}%"></div>
              </div>
              <div class="cb-bench-chips">
                <span class="cb-badge cb-badge-neutral">FP: {m['avg_false_positives']:.2f}</span>
                <span class="cb-badge {fp_chip_cls}">Look-Alike FP: {m['avg_lookalike_fp']:.2f}</span>
                <span class="cb-badge cb-badge-neutral">{m['avg_total_tokens']:,.0f} tok</span>
              </div>
            </article>
            """
        )
        rows.append(
            f"""
            <tr class="cb-row{' cb-row-ours' if is_ours else ''}">
              <td><strong>{_esc(labels.get(key, key))}</strong></td>
              <td>{m['avg_caught']:.2f} / {m['total_planted']}</td>
              <td>{m['avg_missed']:.2f}</td>
              <td>{m['avg_false_positives']:.2f}</td>
              <td>{m['avg_lookalike_fp']:.2f}</td>
              <td>{m['avg_verification_pass_rate'] * 100:.1f}%</td>
              <td>{m['avg_total_tokens']:,.0f}</td>
              <td>{m['avg_time_seconds']:.1f}s</td>
            </tr>
            """
        )
    return f"""
    <section id="benchmarks" class="cb-pane" data-land>
      <div class="cb-section-head">
        <h2>3×3 Benchmark Results</h2>
        <span class="cb-sub">Model: <code>{_esc(bench_data.get('model', ''))}</code> · Embedding: <code>{_esc(bench_data.get('embedding_model', 'gemini-embedding-001'))}</code> · {bench_data.get('runs_per_method', 3)} runs each</span>
      </div>
      <div class="cb-bench-grid">
        {''.join(cards)}
      </div>
      <div class="cb-table-wrap">
        <table>
          <thead>
            <tr>
              <th>Method</th>
              <th>Avg Caught</th>
              <th>Avg Missed</th>
              <th>Avg False Pos</th>
              <th>Look-Alike FP</th>
              <th>Quote/Line Pass</th>
              <th>Avg Tokens</th>
              <th>Avg Time</th>
            </tr>
          </thead>
          <tbody>
            {''.join(rows)}
          </tbody>
        </table>
      </div>
      <p class="cb-footnote">Manual Irys Web Interface test pack and scoring sheet are available in <code>irys_manual_eval/</code>.</p>
    </section>
    """


def _render_handoff_benchmark_section(handoff_data: dict[str, Any] | None) -> str:
    if not handoff_data:
        return ""
    s = handoff_data.get("summary", {})
    st = s.get("stateless_handoff")
    bb = s.get("blackboard_handoff")
    if not st or not bb:
        return ""
    in_pct = s.get("input_token_reduction_pct", 0.0)
    tot_pct = s.get("total_token_reduction_pct", 0.0)
    max_tok = max(st["avg_total_tokens"], bb["avg_total_tokens"], 1.0)
    st_w = (st["avg_total_tokens"] / max_tok) * 100.0
    bb_w = (bb["avg_total_tokens"] / max_tok) * 100.0
    return f"""
    <section class="cb-pane" data-land>
      <div class="cb-section-head">
        <h2>Session-2 Handoff Amortization Benchmark</h2>
        <span class="cb-sub">Reusing Blackboard ID <code>{_esc(handoff_data.get('blackboard_id', ''))}</code> · {handoff_data.get('runs_per_method', 3)} runs each · <strong>{in_pct:.1f}% fewer input tokens</strong> / <strong>{tot_pct:.1f}% fewer total tokens</strong></span>
      </div>
      <div class="cb-handoff-banner">
        <div style="display:grid;gap:12px;">
          <div class="cb-handoff-stats">
            <div class="cb-handoff-stat">
              <span class="cb-handoff-pct" data-count="{in_pct:.1f}" data-decimals="1" data-suffix="%" data-final="{in_pct:.1f}%">{in_pct:.1f}%</span>
              <span class="cb-handoff-label">fewer input tokens</span>
            </div>
            <div class="cb-handoff-stat">
              <span class="cb-handoff-pct" data-count="{tot_pct:.1f}" data-decimals="1" data-suffix="%" data-final="{tot_pct:.1f}%">{tot_pct:.1f}%</span>
              <span class="cb-handoff-label">fewer total tokens</span>
            </div>
          </div>
          <div class="cb-bench-chips">
            <span class="cb-badge cb-badge-up">{bb['policy_files_read']} policy files read (vs {st['policy_files_read']})</span>
            <span class="cb-badge cb-badge-sea">{bb['code_files_read']} code files read (vs {st['code_files_read']})</span>
          </div>
        </div>
        <div class="cb-handoff-bars">
          <div class="cb-hbar-item">
            <div class="cb-hbar-meta">
              <span>Stateless Handoff</span>
              <strong>{st['avg_total_tokens']:,.0f} tok · {st['avg_time_seconds']:.1f}s</strong>
            </div>
            <div class="cb-bar-track" aria-hidden="true">
              <div class="cb-bar-fill cb-hatch" style="width:{st_w:.1f}%"></div>
            </div>
          </div>
          <div class="cb-hbar-item">
            <div class="cb-hbar-meta">
              <strong>Blackboard MCP Handoff (Session 2)</strong>
              <strong>{bb['avg_total_tokens']:,.0f} tok · {bb['avg_time_seconds']:.1f}s</strong>
            </div>
            <div class="cb-bar-track" aria-hidden="true">
              <div class="cb-bar-fill cb-lens" style="width:{bb_w:.1f}%"></div>
            </div>
          </div>
        </div>
      </div>
      <div class="cb-table-wrap">
        <table>
          <thead>
            <tr>
              <th>Remediation Mode</th>
              <th>Policy Files Read</th>
              <th>Code Files Read</th>
              <th>Avg Input Tok</th>
              <th>Avg Output Tok</th>
              <th>Avg Total Tok</th>
              <th>Avg Time</th>
            </tr>
          </thead>
          <tbody>
            <tr class="cb-row">
              <td>Stateless Handoff (re-reads everything)</td>
              <td>{st['policy_files_read']}</td>
              <td>{st['code_files_read']}</td>
              <td>{st['avg_input_tokens']:,.0f}</td>
              <td>{st['avg_output_tokens']:,.0f}</td>
              <td>{st['avg_total_tokens']:,.0f}</td>
              <td>{st['avg_time_seconds']:.1f}s</td>
            </tr>
            <tr class="cb-row cb-row-ours">
              <td><strong>Blackboard MCP Handoff (Session 2)</strong></td>
              <td><strong>{bb['policy_files_read']}</strong></td>
              <td><strong>{bb['code_files_read']}</strong></td>
              <td><strong>{bb['avg_input_tokens']:,.0f}</strong></td>
              <td><strong>{bb['avg_output_tokens']:,.0f}</strong></td>
              <td><strong>{bb['avg_total_tokens']:,.0f}</strong></td>
              <td><strong>{bb['avg_time_seconds']:.1f}s</strong></td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
    """
# === END REGION: BENCHMARKS ===


# === REGION: COVERAGE_MATRIX ===
def _verdict_badge(verdict: str) -> str:
    cls_map = {
        "violated": ("cb-badge-down", "VIOLATED"),
        "exempt": ("cb-badge-up", "EXEMPT"),
        "compliant": ("cb-badge-up", "COMPLIANT"),
        "not_applicable": ("cb-badge-sea", "N/A"),
    }
    cls, label = cls_map.get(verdict.lower(), ("cb-badge-warn", verdict.upper()))
    return f'<span class="cb-badge {cls}">{_esc(label)}</span>'


def _render_coverage_matrix(audit: AuditOutput) -> str:
    if not audit.obligation_verdicts:
        return ""
    ob_map = {ob.obligation_id: ob for ob in audit.obligations}
    counts = {"violated": 0, "exempt": 0, "compliant": 0, "not_applicable": 0}
    rows = []
    for v in audit.obligation_verdicts:
        counts[v.verdict] = counts.get(v.verdict, 0) + 1
        ob = ob_map.get(v.obligation_id)
        section = f"{ob.document} · {ob.section}" if ob else "—"
        status_html = _status_badge(ob.enforcement_status) if ob else "—"
        locs = ", ".join(f"<code>{_esc(loc)}</code>" for loc in v.locations) if v.locations else "—"
        rows.append(
            f"""
            <tr class="cb-row" data-verdict="{_esc(v.verdict)}">
              <td><span class="cb-ob-pill"><code>{_esc(v.obligation_id)}</code></span></td>
              <td>{_esc(section)}</td>
              <td>{status_html}</td>
              <td>{_verdict_badge(v.verdict)}</td>
              <td>{locs}</td>
              <td>{_esc(v.note)}</td>
            </tr>
            """
        )
    total_v = len(audit.obligation_verdicts)
    summary = (
        f"{total_v} obligations evaluated · "
        f"{counts['violated']} violated · {counts['exempt']} exempt · "
        f"{counts['compliant']} compliant · {counts['not_applicable']} N/A"
    )
    segs = []
    for key, cls in (
        ("violated", "is-violated"),
        ("exempt", "is-exempt"),
        ("compliant", "is-compliant"),
        ("not_applicable", "is-na"),
    ):
        if counts.get(key, 0) > 0:
            pct_w = (counts[key] / max(total_v, 1)) * 100.0
            segs.append(f'<span class="cb-cov-seg {cls}" style="width:{pct_w:.2f}%" title="{key}: {counts[key]}"></span>')
    return f"""
    <section id="coverage" class="cb-pane" data-land>
      <div class="cb-section-head">
        <h2>Obligation Coverage Matrix</h2>
        <span class="cb-sub">{_esc(summary)}</span>
      </div>
      <div class="cb-cov-bar" role="img" aria-label="Obligation verdict breakdown: {counts['violated']} violated, {counts['exempt']} exempt, {counts['compliant']} compliant, {counts['not_applicable']} N/A">
        {''.join(segs)}
      </div>
      <div class="cb-cov-toolbar">
        <div class="cb-segmented" role="group" aria-label="Filter obligations by verdict">
          <span class="cb-seg-pill" aria-hidden="true"></span>
          <button type="button" class="cb-seg-btn is-active" aria-pressed="true" onclick="filterCoverageVerdict('ALL', this)">All ({total_v})</button>
          <button type="button" class="cb-seg-btn" aria-pressed="false" onclick="filterCoverageVerdict('violated', this)">Violated ({counts['violated']})</button>
          <button type="button" class="cb-seg-btn" aria-pressed="false" onclick="filterCoverageVerdict('exempt', this)">Exempt ({counts['exempt']})</button>
          <button type="button" class="cb-seg-btn" aria-pressed="false" onclick="filterCoverageVerdict('compliant', this)">Compliant ({counts['compliant']})</button>
          <button type="button" class="cb-seg-btn" aria-pressed="false" onclick="filterCoverageVerdict('not_applicable', this)">N/A ({counts['not_applicable']})</button>
        </div>
      </div>
      <div class="cb-table-wrap">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Policy Section</th>
              <th>Status</th>
              <th>Verdict</th>
              <th>Locations</th>
              <th>Note</th>
            </tr>
          </thead>
          <tbody>
            {''.join(rows)}
          </tbody>
        </table>
      </div>
    </section>
    """
# === END REGION: COVERAGE_MATRIX ===


# === REGION: GAPS_AND_LOOKALIKES ===
def _status_badge(status: str) -> str:
    if status == "IN_FORCE_CONTRACT":
        return '<span class="cb-badge cb-badge-down">IN FORCE · CONTRACT</span>'
    if status == "IN_FORCE_STATUTORY":
        return '<span class="cb-badge cb-badge-warn">IN FORCE · STATUTORY</span>'
    return '<span class="cb-badge cb-badge-sea">READINESS · 2027-05-13</span>'


def _severity_badge(sev: str) -> str:
    cls = {
        "critical": "cb-badge-ink",
        "high": "cb-badge-down",
        "medium": "cb-badge-warn",
        "low": "cb-badge-neutral",
    }.get(sev.lower(), "cb-badge-warn")
    return f'<span class="cb-badge {cls}">{_esc(sev.upper())}</span>'


def _render_gaps_section(
    audit: AuditOutput,
    v_map: dict[str, Any],
    total_gaps: int,
    in_force_count: int,
    upcoming_count: int,
) -> str:
    gap_cards = []
    for g in audit.gaps:
        vi = v_map.get(g.gap_id)
        if vi and vi.passed:
            ver_badge = f'<span class="cb-badge cb-badge-up">PROVENANCE PASS · quote={_esc(vi.quote_match_mode)} · lines={_esc(vi.matched_line_span)}</span>'
        elif vi:
            ver_badge = f'<span class="cb-badge cb-badge-down">PROVENANCE FAIL · {_esc("; ".join(vi.issues))}</span>'
        else:
            ver_badge = '<span class="cb-badge cb-badge-warn">UNVERIFIED</span>'

        eid = audit.blackboard.gap_to_entry_id.get(g.gap_id, "—")
        sid = audit.blackboard.gap_to_signal_id.get(g.gap_id, "—")
        code_ref = f"{g.file_path}:{g.start_line}-{g.end_line}"

        gap_cards.append(
            f"""
            <article class="cb-gap-card gap-card" data-status="{_esc(g.enforcement_status)}" data-severity="{_esc(g.severity)}">
              <div class="gap-header">
                <div>
                  <span class="gap-id">{_esc(g.gap_id)}</span>
                  <h3>{_esc(g.title)}</h3>
                </div>
                <div class="badge-row">
                  {_severity_badge(g.severity)}
                  {_status_badge(g.enforcement_status)}
                  {ver_badge}
                </div>
              </div>
              <div class="cb-meta-pills">
                <span><strong>Policy:</strong> {_esc(g.document)} · {_esc(g.section)}</span>
                <span><strong>Code:</strong> <code>{_esc(code_ref)}</code></span>
                <span><strong>Blackboard:</strong> entry <code>{_esc(eid)}</code> · signal <code>{_esc(sid)}</code></span>
              </div>
              <blockquote class="cb-quote-box">"{_esc(g.verbatim_quote)}"</blockquote>
              <div class="cb-code-win">
                <div class="cb-code-bar">
                  <span>{_esc(code_ref)}</span>
                  <button type="button" class="cb-copy-btn" onclick="c2cCopyCodeRef(this, '{_esc(code_ref)}')">Copy path</button>
                </div>
                <pre class="code"><code>{_esc(g.code_snippet)}</code></pre>
              </div>
              <div class="cb-analysis-grid">
                <div>
                  <h4>Why it violates</h4>
                  <p>{_esc(g.why_violation)}</p>
                </div>
                <div>
                  <h4>Exception check</h4>
                  <p>{_esc(g.exception_analysis)}</p>
                </div>
              </div>
              <div class="cb-remediation-box">
                <h4>Agent-ready remediation</h4>
                <p>{_esc(g.remediation_steps)}</p>
              </div>
            </article>
            """
        )

    return f"""
    <section id="gaps" class="cb-pane" data-land>
      <div class="cb-section-head">
        <h2>Detected Compliance &amp; Readiness Gaps ({total_gaps})</h2>
        <span id="c2c-gaps-counter" class="cb-gaps-count">Showing {total_gaps} of {total_gaps} gaps</span>
      </div>
      <div class="cb-gaps-toolbar">
        <div class="cb-segmented" role="group" aria-label="Filter compliance gaps">
          <span class="cb-seg-pill" aria-hidden="true"></span>
          <button type="button" class="cb-seg-btn filter-btn is-active active" aria-pressed="true" data-gap-filter="ALL" onclick="filterGaps('ALL', this)">All ({total_gaps})</button>
          <button type="button" class="cb-seg-btn filter-btn" aria-pressed="false" data-gap-filter="IN_FORCE_CONTRACT" onclick="filterGaps('IN_FORCE_CONTRACT', this)">In-Force Contract ({in_force_count})</button>
          <button type="button" class="cb-seg-btn filter-btn" aria-pressed="false" data-gap-filter="UPCOMING_STATUTORY_READINESS" onclick="filterGaps('UPCOMING_STATUTORY_READINESS', this)">DPDP Readiness ({upcoming_count})</button>
        </div>
        <div class="cb-search-wrap">
          <svg class="cb-search-icon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>
          </svg>
          <input id="c2c-gap-search" type="search" class="cb-input" placeholder="Filter by gap ID, file:line, clause..." aria-label="Search compliance gaps" oninput="c2cFilterGapsSearch()">
        </div>
      </div>
      <div id="gaps-container">
        {''.join(gap_cards) if gap_cards else '<p class="cb-sub">No compliance gaps reported.</p>'}
      </div>
      <div id="c2c-gaps-empty" class="cb-empty-filter cb-well" style="display:none;">
        <span>No findings match the current filter.</span>
        <button type="button" class="cb-btn cb-btn-sm cb-btn-ink" onclick="c2cResetGapFilters()">Reset filters</button>
      </div>
    </section>
    """


def _render_lookalikes_section(audit: AuditOutput) -> str:
    lookalike_cards = []
    for ok in audit.compliant_lookalikes:
        code_ref = f"{ok.file_path}:{ok.start_line}-{ok.end_line}"
        lookalike_cards.append(
            f"""
            <article class="cb-ok-card ok-card">
              <div class="gap-header">
                <div>
                  <span class="ok-id">{_esc(ok.observation_id)}</span>
                  <h3>{_esc(ok.title)}</h3>
                </div>
                <span class="cb-badge cb-badge-up">EXEMPT / COMPLIANT</span>
              </div>
              <div class="cb-meta-pills">
                <span><strong>Code:</strong> <code>{_esc(code_ref)}</code></span>
                <span><strong>Clause:</strong> {_esc(ok.related_section)}</span>
                <span><strong>Exception:</strong> {_esc(ok.exception_applied)}</span>
              </div>
              <div class="cb-code-win">
                <div class="cb-code-bar">
                  <span>{_esc(code_ref)}</span>
                  <button type="button" class="cb-copy-btn" onclick="c2cCopyCodeRef(this, '{_esc(code_ref)}')">Copy path</button>
                </div>
                <pre class="code"><code>{_esc(ok.code_snippet)}</code></pre>
              </div>
              <p style="margin:10px 0 0;font-size:13.5px;color:var(--cb-text);">{_esc(ok.reasoning)}</p>
            </article>
            """
        )

    return f"""
    <section id="exemptions" class="cb-pane" data-land>
      <div class="cb-section-head">
        <h2>Compliant Look-Alikes &amp; Exception Evaluations ({len(audit.compliant_lookalikes)})</h2>
      </div>
      <p class="cb-sub" style="margin-bottom:14px;">Code patterns intentionally checked against statutory/contractual exception clauses to avoid false positives.</p>
      {''.join(lookalike_cards) if lookalike_cards else '<p class="cb-sub">None recorded.</p>'}
    </section>
    """
# === END REGION: GAPS_AND_LOOKALIKES ===


def generate_html_report(
    audit: AuditOutput,
    output_path: Path,
    benchmark_json_path: Path | None = None,
    handoff_benchmark_json_path: Path | None = None,
) -> Path:
    verification = audit.verification
    v_map = {item.gap_id: item for item in (verification.items if verification else [])}

    in_force_count = sum(1 for g in audit.gaps if g.enforcement_status != "UPCOMING_STATUTORY_READINESS")
    upcoming_count = sum(1 for g in audit.gaps if g.enforcement_status == "UPCOMING_STATUTORY_READINESS")
    pass_count = verification.passed_gaps if verification else 0
    total_gaps = len(audit.gaps)
    pass_pct = (verification.pass_rate * 100) if verification else 0.0

    bench_data: dict[str, Any] | None = None
    if benchmark_json_path and benchmark_json_path.is_file():
        bench_data = json.loads(benchmark_json_path.read_text(encoding="utf-8"))

    handoff_data: dict[str, Any] | None = None
    hb_path = handoff_benchmark_json_path
    if hb_path is None and benchmark_json_path is not None:
        candidate = benchmark_json_path.parent / "handoff_benchmark.json"
        if candidate.is_file():
            hb_path = candidate
    if hb_path and hb_path.is_file():
        handoff_data = json.loads(hb_path.read_text(encoding="utf-8"))

    hero_kpis_html = _render_hero_kpis_and_gauge(
        audit=audit,
        total_gaps=total_gaps,
        in_force_count=in_force_count,
        upcoming_count=upcoming_count,
        pass_count=pass_count,
        pass_pct=pass_pct,
    )
    timeline_html = _render_readiness_framing()
    bench_html = _render_benchmark_section(bench_data)
    handoff_html = _render_handoff_benchmark_section(handoff_data)
    coverage_html = _render_coverage_matrix(audit)
    gaps_html = _render_gaps_section(
        audit=audit,
        v_map=v_map,
        total_gaps=total_gaps,
        in_force_count=in_force_count,
        upcoming_count=upcoming_count,
    )
    lookalikes_html = _render_lookalikes_section(audit)

    has_benchmarks = bool(bench_html.strip() or handoff_html.strip())
    has_coverage = bool(audit.obligation_verdicts)

    graph_name = ""
    graph_btn_html = ""
    graph_dock_html = ""
    if audit.blackboard.graph_export_path:
        graph_name = Path(audit.blackboard.graph_export_path).name
        graph_btn_html = (
            f'<a class="cb-btn cb-btn-ink" href="{_esc(graph_name)}">'
            '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            '<circle cx="6" cy="6" r="3"/><circle cx="18" cy="6" r="3"/><circle cx="12" cy="18" r="3"/>'
            '<path d="M8.6 7.5 10.8 15.3M15.4 7.5l-2.2 7.8M9 6h6"/>'
            "</svg>"
            "<span>Open Blackboard Graph</span></a>"
        )
        graph_dock_html = (
            f'<a class="cb-dock-btn" href="{_esc(graph_name)}" aria-label="Open Blackboard Graph">'
            '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            '<circle cx="6" cy="6" r="2.6"/><circle cx="18" cy="6" r="2.6"/><circle cx="12" cy="18" r="2.6"/>'
            '<path d="M8.3 7.4 10.7 15.5M15.7 7.4l-2.4 8.1M8.6 6h6.8"/>'
            "</svg>"
            '<span class="cb-tipr">Blackboard Graph</span></a>'
        )

    nav_items = [
        '<a class="cb-seg-btn is-active" href="#overview" data-nav-target="overview">Overview</a>',
        '<a class="cb-seg-btn" href="#timeline" data-nav-target="timeline">Timeline</a>',
    ]
    if has_benchmarks:
        nav_items.append('<a class="cb-seg-btn" href="#benchmarks" data-nav-target="benchmarks">Benchmarks</a>')
    if has_coverage:
        nav_items.append(
            f'<a class="cb-seg-btn" href="#coverage" data-nav-target="coverage">Coverage <span class="cb-nav-count">{len(audit.obligation_verdicts)}</span></a>'
        )
    nav_items.append(
        f'<a class="cb-seg-btn" href="#gaps" data-nav-target="gaps">Gaps <span class="cb-nav-count">{total_gaps}</span></a>'
    )
    nav_items.append(
        f'<a class="cb-seg-btn" href="#exemptions" data-nav-target="exemptions">Exemptions <span class="cb-nav-count">{len(audit.compliant_lookalikes)}</span></a>'
    )

    dock_bench_html = ""
    if has_benchmarks:
        dock_bench_html = (
            '<a class="cb-dock-btn" href="#benchmarks" data-dock-target="benchmarks" aria-label="Benchmarks">'
            '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>'
            "</svg>"
            '<span class="cb-tipr">Benchmarks</span></a>'
        )

    dock_cov_html = ""
    if has_coverage:
        dock_cov_html = (
            '<a class="cb-dock-btn" href="#coverage" data-dock-target="coverage" aria-label="Coverage Matrix">'
            '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            '<rect x="3" y="4" width="18" height="16" rx="3"/><path d="M3 10h18M9 4v16"/>'
            "</svg>"
            '<span class="cb-tipr">Coverage Matrix</span></a>'
        )

    dock_gap_dot = '<span class="cb-dock-dot" aria-hidden="true"></span>' if total_gaps > 0 else ""

    disclaimer = verification.disclaimer if verification else PROVENANCE_DISCLAIMER
    bb_id_display = audit.blackboard.blackboard_id or "none"
    live_dot_cls = "cb-live-dot" if (total_gaps == 0 or pass_count == total_gaps) else "cb-live-dot is-warn"

    title_words = [
        "PaySetu",
        "Fintech",
        "API",
        "—",
        "DPDP",
        "&amp;",
        "Enterprise",
        "DPA",
        "Report",
    ]
    rising_title_html = " ".join(
        f'<span class="cb-word" style="--w:{idx}">{w}</span>' for idx, w in enumerate(title_words)
    )

    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="author" content="Atharva Kanojia">
<meta name="description" content="Clause2Code stateful policy-to-code readiness audit report with zero-LLM quote/line provenance verification and @iqidis/blackboard-mcp state.">
<title>Clause2Code Readiness Audit Report</title>
<script>
(function(){{
  document.documentElement.classList.add('cb-js');
  try {{
    var t = localStorage.getItem('c2c-theme');
    var p = localStorage.getItem('c2c-palette');
    var theme = (t === 'dark' || t === 'light') ? t : 'light';
    var pal = (p === 'mono' || p === 'pastel' || p === 'ocean' || p === 'sage') ? p : 'mono';
    document.documentElement.setAttribute('data-theme', theme);
    document.documentElement.setAttribute('data-palette', pal);
    var m = document.querySelector('meta[name="color-scheme"]');
    if (m) m.setAttribute('content', theme);
  }} catch (_) {{}}
}})();
</script>
<style>{CSS_STYLES}</style>
</head>
<body>
<div class="cb" data-palette="mono" data-theme="light">
  <script>
  (function(){{
    var el = document.currentScript.parentElement;
    var t = document.documentElement.getAttribute('data-theme') || 'light';
    var p = document.documentElement.getAttribute('data-palette') || 'mono';
    el.setAttribute('data-theme', t);
    el.setAttribute('data-palette', p);
  }})();
  </script>

  <div class="cb-mesh" aria-hidden="true">
    <span class="cb-blob cb-blob-1"></span>
    <span class="cb-blob cb-blob-2"></span>
    <span class="cb-blob cb-blob-3"></span>
  </div>

  <nav class="cb-dock" aria-label="Audit section dock">
    <a class="cb-dock-btn is-active" href="#overview" data-dock-target="overview" aria-label="Overview">
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <rect x="3" y="3" width="7.5" height="7.5" rx="2"/><rect x="13.5" y="3" width="7.5" height="7.5" rx="2"/>
        <rect x="3" y="13.5" width="7.5" height="7.5" rx="2"/><rect x="13.5" y="13.5" width="7.5" height="7.5" rx="2"/>
      </svg>
      <span class="cb-tipr">Overview</span>
    </a>
    {dock_bench_html}
    {dock_cov_html}
    <a class="cb-dock-btn" href="#gaps" data-dock-target="gaps" aria-label="Compliance Gaps">
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <path d="M12 3 2.8 19a1.5 1.5 0 0 0 1.3 2.2h15.8a1.5 1.5 0 0 0 1.3-2.2L12 3Z"/>
        <path d="M12 9v4.5M12 17h.01"/>
      </svg>
      {dock_gap_dot}
      <span class="cb-tipr">Compliance Gaps</span>
    </a>
    {graph_dock_html}
    <span class="cb-dock-sep" aria-hidden="true"></span>
    <button type="button" class="cb-dock-btn" data-theme-toggle onclick="window.c2cToggleTheme(event)" aria-label="Switch theme" aria-pressed="false">
      <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z"/>
      </svg>
      <span class="cb-tipr">Toggle Theme</span>
    </button>
  </nav>

  <div class="cb-shell">
    <div class="cb-topbar">
      <a class="cb-brand" href="#overview">
        <span class="cb-logo-mark" aria-hidden="true">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
            <path d="M6 5h12v4h-8v3h6v4h-6v3H6V5Z" fill="currentColor"/>
          </svg>
        </span>
        <span class="cb-brand-text">
          <span class="cb-brand-name">Clause2Code</span>
          <span class="cb-brand-tag">Readiness Auditor</span>
        </span>
      </a>

      <div class="cb-topnav-wrap">
        <nav class="cb-segmented is-nav" data-topnav aria-label="Report sections">
          <span class="cb-seg-pill" aria-hidden="true"></span>
          {''.join(nav_items)}
        </nav>
      </div>

      <div class="cb-topbar-controls">
        <div class="cb-palette-bar" role="group" aria-label="Color palette">
          <button type="button" class="cb-pal-btn is-active" data-palette-btn="mono" aria-pressed="true" onclick="window.c2cSetPalette('mono')">
            <span class="cb-pal-dot cb-pal-dot-mono" aria-hidden="true"></span><span class="cb-pal-label">Mono</span>
          </button>
          <button type="button" class="cb-pal-btn" data-palette-btn="pastel" aria-pressed="false" onclick="window.c2cSetPalette('pastel')">
            <span class="cb-pal-dot cb-pal-dot-pastel" aria-hidden="true"></span><span class="cb-pal-label">Pastel</span>
          </button>
          <button type="button" class="cb-pal-btn" data-palette-btn="ocean" aria-pressed="false" onclick="window.c2cSetPalette('ocean')">
            <span class="cb-pal-dot cb-pal-dot-ocean" aria-hidden="true"></span><span class="cb-pal-label">Ocean</span>
          </button>
          <button type="button" class="cb-pal-btn" data-palette-btn="sage" aria-pressed="false" onclick="window.c2cSetPalette('sage')">
            <span class="cb-pal-dot cb-pal-dot-sage" aria-hidden="true"></span><span class="cb-pal-label">Sage</span>
          </button>
        </div>

        <button type="button" class="cb-theme-btn" data-theme-toggle onclick="window.c2cToggleTheme(event)" aria-label="Switch theme" aria-pressed="false">
          <span class="cb-theme-icon cb-theme-icon-sun" aria-hidden="true">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>
            </svg>
          </span>
          <span class="cb-theme-icon cb-theme-icon-moon" aria-hidden="true">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z"/>
            </svg>
          </span>
        </button>
      </div>
    </div>

    <header id="overview" class="cb-hero">
      <div class="cb-eyebrow">Clause2Code · Policy-to-Code Readiness Audit</div>
      <div class="cb-hero-top">
        <h1 class="cb-title">{rising_title_html}</h1>
        <div class="cb-live-pill">
          <span class="{live_dot_cls}" aria-hidden="true"></span>
          <span>Blackboard {_esc(bb_id_display)} · {pass_pct:.0f}% provenance</span>
        </div>
      </div>

      <div class="cb-subbar">
        <div class="cb-telemetry">
          <span class="cb-chip">Model: <code>{_esc(audit.model)}</code></span>
          <span class="cb-chip">Blackboard: <code>{_esc(bb_id_display)}</code></span>
          <span class="cb-chip">Tokens: <strong>{audit.usage.total_tokens:,}</strong></span>
          <span class="cb-chip">Time: <strong>{audit.elapsed_seconds:.1f}s</strong></span>
        </div>
        <div class="cb-actions">
          <button type="button" class="cb-btn cb-btn-ghost" onclick="window.print()">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M6 9V3h12v6"/><rect x="6" y="14" width="12" height="7" rx="1"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/>
            </svg>
            <span>Print / Save PDF</span>
          </button>
          {graph_btn_html}
        </div>
      </div>
    </header>

    <div class="cb-disclaimer" role="note" data-land>
      <svg class="cb-disclaimer-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z"/><path d="M12 8v4M12 16h.01"/>
      </svg>
      <div><strong>Provenance &amp; Legal Disclaimer:</strong> {_esc(disclaimer)}</div>
    </div>

    {hero_kpis_html}

    {timeline_html}

    {bench_html}

    {handoff_html}

    {coverage_html}

    {gaps_html}

    {lookalikes_html}

    <footer style="margin-top:8px;padding:12px 6px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;font-size:12.5px;color:var(--cb-muted);">
      <span>Built by <strong style="color:var(--cb-text);">Atharva Kanojia</strong> · Clause2Code Readiness Auditor</span>
      <span>MIT License · Zero-LLM Provenance Verified</span>
    </footer>
  </div>
</div>
<script>{JS_RUNTIME}</script>
</body>
</html>
"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html_doc, encoding="utf-8")
    return output_path
