#!/usr/bin/env python3
"""
Generates the interactive GitHub Pages HTML viewer (`docs/index.html`)
directly from the verified `data/cec_tables/*.csv` files, with per-column
search and dropdown filtering on every table (except the 10x10 matrix).
"""

import csv
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CSV_DIR = REPO_ROOT / "data" / "cec_tables"


def load_csv(filename):
    path = CSV_DIR / filename
    with open(path, mode="r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def clean_mod_name(name):
    if not name:
        return "Vanilla / Community"
    if "Pacific 2027" in name:
        return "Modern Pack"
    return name


def clean_str(val):
    if not val:
        return ""
    return val.replace(" (P2027)", "")


def build_data():
    matrix_rows = load_csv("02_Datalink_Compatibility_Matrix.csv")
    core_tiers = []
    for r in load_csv("01_Core_CEC_matrix.csv"):
        if r.get("Tier") == "Tier 0":
            continue
        core_tiers.append({
            "tier": r.get("Tier", ""),
            "name": r.get("Tier Name", ""),
            "lor": r.get("Remote Launch? (LaunchOnRemote)", ""),
            "rescue": r.get("Mid-Course Handoff? (DatalinkRescue)", ""),
            "minRadar": r.get("Minimum Radar Required", ""),
            "typicalWeapon": r.get("Typical Seeker / Weapon", ""),
        })

    glossary = []
    for r in load_csv("00_Glossary.csv"):
        if r.get("Acronym") == "P2027":
            continue
        glossary.append({
            "acronym": r.get("Acronym", ""),
            "fullTerm": r.get("Full Term", ""),
            "definition": r.get("Definition / Context in Mod", ""),
        })

    ships = []
    for r in load_csv("03_Ships.csv"):
        ships.append({
            "name": clean_str(r.get("DisplayName", "")),
            "variants": r.get("VariantsOrCarriersList", ""),
            "id": r.get("EntityId", ""),
            "classType": r.get("Category", ""),
            "nation": r.get("Nations", ""),
            "tier": r.get("CecTier", "Tier 3"),
            "datalink": r.get("DataLinkType", ""),
            "arch": r.get("ArchitectureGroup", ""),
            "sarh": r.get("GuidanceFamily", "") or "—",
            "sensors": clean_str(r.get("LinkedSensors", "")),
            "weapons": clean_str(r.get("LinkedWeapons", "")),
            "mod": clean_mod_name(r.get("SourceModName", "")),
        })

    aircraft = []
    for r in load_csv("04_Aircraft.csv"):
        aircraft.append({
            "name": clean_str(r.get("DisplayName", "")),
            "variants": r.get("VariantsOrCarriersList", ""),
            "id": r.get("EntityId", ""),
            "roleType": r.get("Role", ""),
            "nation": r.get("Nations", ""),
            "tier": r.get("CecTier", "Tier 3"),
            "datalink": r.get("DataLinkType", ""),
            "arch": r.get("ArchitectureGroup", ""),
            "sensors": clean_str(r.get("LinkedSensors", "")),
            "weapons": clean_str(r.get("LinkedWeapons", "")),
            "mod": clean_mod_name(r.get("SourceModName", "")),
        })

    radars = []
    for r in load_csv("05_Radars.csv"):
        radars.append({
            "name": clean_str(r.get("DisplayName", "")),
            "id": clean_str(r.get("EntityId", "")),
            "band": r.get("SecondaryName", ""),
            "role": f"{r.get('Category', '')} ({r.get('Role', '')})",
            "tier": r.get("CecTier", "Tier 3"),
            "datalink": r.get("DataLinkType", ""),
            "sarh": r.get("GuidanceFamily", "") or "—",
            "specs": r.get("CecRoleOrCapability", ""),
            "arch": r.get("ArchitectureGroup", ""),
            "mod": clean_mod_name(r.get("SourceModName", "")),
        })

    missiles = []
    for r in load_csv("06_Missiles.csv"):
        missiles.append({
            "name": clean_str(r.get("DisplayName", "")),
            "id": r.get("EntityId", ""),
            "cat": r.get("Category", ""),
            "seeker": r.get("GuidanceFamily", ""),
            "tier": r.get("CecTier", "Tier 3"),
            "datalink": r.get("DataLinkType", ""),
            "cap": r.get("CecRoleOrCapability", ""),
            "sensors": clean_str(r.get("LinkedSensors", "")),
            "carriers": clean_str(r.get("VariantsOrCarriersList", "")),
            "mod": clean_mod_name(r.get("SourceModName", "")),
        })

    return {
        "coreTiers": core_tiers,
        "matrix": matrix_rows,
        "ships": ships,
        "aircraft": aircraft,
        "radars": radars,
        "missiles": missiles,
        "glossary": glossary,
    }


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Sea Power CEC (v0.9.9) — Interactive Datalink Matrix & Unit Database</title>
  <style>
    :root {
      --bg-main: #070d17;
      --bg-panel: #0d1726;
      --bg-card: #122036;
      --bg-hover: #182b47;
      --border: #203758;
      --text-main: #e6f0ff;
      --text-muted: #8fa6c9;
      --accent-cyan: #4fc3f7;
      --accent-green: #81c784;
      --accent-yellow: #fff176;
      --accent-orange: #ffb74d;
      --accent-red: #e57373;
      --accent-purple: #ba68c8;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif;
      background: var(--bg-main);
      color: var(--text-main);
      line-height: 1.5;
      padding-bottom: 48px;
    }
    header {
      background: linear-gradient(180deg, #0f203c 0%, #070d17 100%);
      border-bottom: 2px solid var(--border);
      padding: 28px 24px 20px;
      text-align: center;
    }
    header h1 {
      font-size: 1.9rem;
      letter-spacing: 1.2px;
      color: var(--accent-cyan);
      text-transform: uppercase;
      margin-bottom: 6px;
    }
    header p {
      color: var(--text-muted);
      font-size: 0.96rem;
      max-width: 880px;
      margin: 0 auto 16px;
    }
    .stats-bar {
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      gap: 12px;
      margin-top: 10px;
    }
    .stat-pill {
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 6px 14px;
      font-size: 0.85rem;
      color: var(--text-muted);
    }
    .stat-pill strong {
      color: var(--accent-cyan);
      font-size: 0.98rem;
      margin-right: 4px;
    }
    .container {
      max-width: 1560px;
      margin: 0 auto;
      padding: 20px;
    }
    .nav-tabs {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 20px;
      border-bottom: 1px solid var(--border);
      padding-bottom: 12px;
    }
    .tab-btn {
      background: var(--bg-panel);
      color: var(--text-muted);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 10px 18px;
      font-size: 0.92rem;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .tab-btn:hover {
      background: var(--bg-hover);
      color: var(--text-main);
    }
    .tab-btn.active {
      background: #143357;
      color: var(--accent-cyan);
      border-color: var(--accent-cyan);
      box-shadow: 0 0 10px rgba(79, 195, 247, 0.2);
    }
    .filter-bar {
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      background: var(--bg-panel);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 12px 14px;
      margin-bottom: 14px;
      align-items: center;
    }
    .filter-bar input {
      background: var(--bg-main);
      color: var(--text-main);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 8px 12px;
      font-size: 0.9rem;
      flex: 1 1 280px;
    }
    .filter-bar input:focus, .col-filter:focus {
      outline: none;
      border-color: var(--accent-cyan);
    }
    .reset-btn {
      background: #172a45;
      color: var(--accent-cyan);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 8px 14px;
      font-size: 0.85rem;
      font-weight: 600;
      cursor: pointer;
    }
    .reset-btn:hover {
      background: #1e375a;
      border-color: var(--accent-cyan);
    }
    .count-label {
      font-size: 0.86rem;
      color: var(--text-muted);
      margin-left: auto;
    }
    .table-wrap {
      overflow-x: auto;
      background: var(--bg-panel);
      border: 1px solid var(--border);
      border-radius: 8px;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.85rem;
      text-align: left;
    }
    th {
      background: #102138;
      color: var(--accent-cyan);
      padding: 10px 10px;
      font-weight: 600;
      border-bottom: 1px solid var(--border);
      white-space: nowrap;
    }
    tr.filter-row th {
      background: #0b1829;
      padding: 6px 8px 9px;
      border-bottom: 2px solid var(--border);
    }
    .col-filter {
      width: 100%;
      min-width: 85px;
      background: var(--bg-main);
      color: var(--text-main);
      border: 1px solid #264269;
      border-radius: 4px;
      padding: 5px 7px;
      font-size: 0.78rem;
      font-family: inherit;
    }
    td {
      padding: 9px 10px;
      border-bottom: 1px solid #162842;
      vertical-align: top;
    }
    tbody tr:hover td {
      background: var(--bg-hover);
    }
    code {
      font-family: Consolas, 'Courier New', monospace;
      background: rgba(79, 195, 247, 0.08);
      color: #9be2ff;
      padding: 2px 5px;
      border-radius: 4px;
      font-size: 0.8rem;
    }
    .badge {
      display: inline-block;
      padding: 2px 8px;
      border-radius: 4px;
      font-weight: 600;
      font-size: 0.78rem;
      white-space: nowrap;
    }
    .tier-1 { background: rgba(79, 195, 247, 0.16); color: var(--accent-cyan); border: 1px solid rgba(79, 195, 247, 0.45); }
    .tier-2 { background: rgba(129, 199, 132, 0.16); color: var(--accent-green); border: 1px solid rgba(129, 199, 132, 0.45); }
    .tier-3 { background: rgba(255, 241, 118, 0.14); color: var(--accent-yellow); border: 1px solid rgba(255, 241, 118, 0.4); }
    .tier-0 { background: rgba(143, 166, 201, 0.14); color: var(--text-muted); border: 1px solid rgba(143, 166, 201, 0.3); }
    .gw-req { background: rgba(186, 104, 200, 0.18); color: #e1bee7; border: 1px solid rgba(186, 104, 200, 0.45); }
    .intra-fl { background: rgba(79, 195, 247, 0.12); color: #80deea; border: 1px dashed rgba(79, 195, 247, 0.5); }
    .na-cell { color: #4a607f; font-size: 0.78rem; }
    .section-title {
      font-size: 1.15rem;
      color: var(--accent-cyan);
      margin: 18px 0 10px;
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .sub-note {
      font-size: 0.85rem;
      color: var(--text-muted);
      margin-bottom: 14px;
    }
    .hidden { display: none !important; }
    .truncate {
      max-width: 260px;
      font-size: 0.79rem;
      color: var(--text-muted);
    }
    .modder-hero {
      background: var(--bg-panel);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 20px 24px;
      margin-bottom: 20px;
    }
    .modder-hero h2 {
      color: var(--accent-cyan);
      font-size: 1.25rem;
      margin-bottom: 8px;
    }
    .modder-hero p {
      color: var(--text-muted);
      font-size: 0.93rem;
      margin-bottom: 14px;
    }
    .step-cards {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
      gap: 12px;
      margin-bottom: 16px;
    }
    .step-card {
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 14px;
      font-size: 0.88rem;
    }
    .step-card .step-title {
      display: block;
      color: var(--accent-green);
      font-weight: 700;
      margin-bottom: 6px;
      font-size: 0.94rem;
    }
    .step-card strong {
      color: var(--text-main);
    }
    .btn-row {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
    }
    .btn-primary, .btn-secondary {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 9px 16px;
      border-radius: 6px;
      font-size: 0.88rem;
      font-weight: 600;
      cursor: pointer;
      text-decoration: none;
      border: 1px solid var(--border);
      transition: all 0.15s ease;
    }
    .btn-primary {
      background: rgba(79, 195, 247, 0.16);
      border-color: var(--accent-cyan);
      color: var(--accent-cyan);
    }
    .btn-primary:hover {
      background: rgba(79, 195, 247, 0.28);
      color: #fff;
    }
    .btn-secondary {
      background: var(--bg-card);
      color: var(--text-main);
    }
    .btn-secondary:hover {
      background: var(--bg-hover);
      border-color: var(--accent-cyan);
    }
    .modder-grid {
      display: grid;
      grid-template-columns: minmax(340px, 1.1fr) minmax(340px, 1fr);
      gap: 18px;
      margin-bottom: 20px;
    }
    @media (max-width: 980px) {
      .modder-grid { grid-template-columns: 1fr; }
    }
    .modder-card {
      background: var(--bg-panel);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 18px 20px;
    }
    .modder-card h3 {
      color: var(--accent-cyan);
      font-size: 1.05rem;
      margin-bottom: 12px;
      border-bottom: 1px solid var(--border);
      padding-bottom: 8px;
    }
    .form-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      align-items: end;
      gap: 14px 16px;
      margin-bottom: 16px;
    }
    @media (max-width: 580px) {
      .form-grid { grid-template-columns: 1fr; }
    }
    .field {
      display: flex;
      flex-direction: column;
      min-width: 0;
    }
    .field.span-2 {
      grid-column: 1 / -1;
    }
    .field label {
      display: block;
      font-size: 0.8rem;
      color: var(--text-muted);
      margin-bottom: 5px;
      font-weight: 600;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .field input[type="text"], .field select {
      width: 100%;
      height: 38px;
      background: var(--bg-card);
      color: var(--text-main);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 0 10px;
      font-size: 0.88rem;
    }
    .field input[type="text"]:focus, .field select:focus {
      outline: none;
      border-color: var(--accent-cyan);
    }
    .dl-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(145px, 1fr));
      gap: 6px 10px;
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 10px;
      margin-bottom: 14px;
      font-size: 0.83rem;
    }
    .dl-grid label {
      display: flex;
      align-items: center;
      gap: 6px;
      cursor: pointer;
      color: var(--text-main);
    }
    .flag-row {
      display: flex;
      flex-wrap: wrap;
      gap: 14px;
      margin-bottom: 12px;
      font-size: 0.86rem;
    }
    .flag-row label {
      display: flex;
      align-items: center;
      gap: 6px;
      cursor: pointer;
    }
    .code-preview {
      width: 100%;
      min-height: 210px;
      background: #050a12;
      color: #cfe8ff;
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 12px;
      font-family: Consolas, 'Cascadia Code', monospace;
      font-size: 0.83rem;
      line-height: 1.45;
      white-space: pre;
      overflow-x: auto;
      resize: vertical;
    }
    .warn-box {
      background: rgba(255, 183, 77, 0.12);
      border: 1px solid var(--accent-orange);
      color: var(--accent-orange);
      border-radius: 6px;
      padding: 10px 12px;
      font-size: 0.84rem;
      margin-bottom: 12px;
    }
    .toast-status {
      font-size: 0.83rem;
      color: var(--accent-green);
      font-weight: 600;
    }
    details.template-details {
      background: var(--bg-panel);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px 18px;
    }
    details.template-details summary {
      cursor: pointer;
      color: var(--accent-cyan);
      font-weight: 600;
      font-size: 0.96rem;
    }
  </style>
</head>
<body>
  <header>
    <h1>Cooperative Engagement Capability (CEC) — v0.9.9</h1>
    <p>Interactive Datalink Compatibility Matrix & Verified Platform / Radar / Missile Capability Database for <em>Sea Power: Naval Combat in the Missile Age</em></p>
    <div class="stats-bar">
      <div class="stat-pill"><strong>10×10</strong> Pairwise Datalink Matrix</div>
      <div class="stat-pill"><strong>__COUNT_SHIPS__</strong> Ships &amp; SAMs</div>
      <div class="stat-pill"><strong>__COUNT_AIRCRAFT__</strong> Aircraft</div>
      <div class="stat-pill"><strong>__COUNT_RADARS__</strong> Radars</div>
      <div class="stat-pill"><strong>__COUNT_MISSILES__</strong> Missiles</div>
    </div>
  </header>

  <div class="container">
    <div class="nav-tabs">
      <button class="tab-btn active" data-tab="matrix" onclick="switchTab('matrix')">10×10 Datalink Matrix & Tiers</button>
      <button class="tab-btn" data-tab="ships" onclick="switchTab('ships')">Ships (__COUNT_SHIPS__)</button>
      <button class="tab-btn" data-tab="aircraft" onclick="switchTab('aircraft')">Aircraft (__COUNT_AIRCRAFT__)</button>
      <button class="tab-btn" data-tab="radars" onclick="switchTab('radars')">Radars (__COUNT_RADARS__)</button>
      <button class="tab-btn" data-tab="missiles" onclick="switchTab('missiles')">Missiles (__COUNT_MISSILES__)</button>
      <button class="tab-btn" data-tab="glossary" onclick="switchTab('glossary')">Glossary</button>
      <button class="tab-btn" data-tab="modders" onclick="switchTab('modders')">For Modders (cec_profiles.ini)</button>
    </div>

    <!-- TAB 1: MATRIX -->
    <div id="tab-matrix" class="tab-pane">
      <h2 class="section-title">3-Tier CEC Capability Rules</h2>
      <div class="table-wrap" style="margin-bottom: 24px;">
        <table id="core-tier-table">
          <thead id="core-tier-thead"></thead>
          <tbody id="core-tier-tbody"></tbody>
        </table>
      </div>

      <h2 class="section-title">10×10 Pairwise Datalink Standard Compatibility Matrix</h2>
      <p class="sub-note">
        When two units carry multiple datalink standards, <code>CecMod</code> evaluates all pairwise standard combinations and selects the highest interaction tier.
        <strong>Gateway Required</strong> pairs upgrade to <strong>Tier 1 - Full CEC</strong> when an active airborne Gateway (e.g. <em>E-2D Hawkeye, F/A-18E/F Block III</em>) is in radio-horizon reach of both units.
      </p>
      <div class="table-wrap">
        <table id="matrix-table"></table>
      </div>
    </div>

    <!-- TAB 2..6: FILTERABLE TABLES WITH PER-COLUMN SEARCH/FILTER -->
    <div id="tab-entities" class="tab-pane hidden">
      <div class="filter-bar">
        <input type="text" id="global-search" placeholder="Global search across all columns in this table..." oninput="renderTableBody(currentTab)" />
        <button class="reset-btn" onclick="resetColumnFilters(currentTab)">Clear All Filters</button>
        <span class="count-label" id="row-count"></span>
      </div>
      <div class="table-wrap">
        <table id="entity-table">
          <thead id="entity-thead"></thead>
          <tbody id="entity-tbody"></tbody>
        </table>
      </div>
    </div>

    <!-- TAB 7: FOR MODDERS (EXTERNAL PROFILE BUILDER & TEMPLATE) -->
    <div id="tab-modders" class="tab-pane hidden">
      <div class="modder-hero">
        <h2>Add Native CEC Support to Your Sea Power Mod (Zero Coding Required)</h2>
        <p>
          Any Workshop mod can register custom ships, aircraft, SAM batteries, radars, and missiles with <code>Sea Power CEC</code> by dropping a plain-text <code>cec_profiles.ini</code> file in the mod root (or multiple files in <code>&lt;YourModRoot&gt;/cec/*.ini</code>) — no C# DLL dependency and no game INI overrides required.
        </p>
        <div class="step-cards">
          <div class="step-card">
            <div class="step-title">1. Drop Template in Your Mod</div>
            Download the starter template below (or copy <code>cec_profiles.template.ini</code> from the Sea Power CEC mod folder) and save it as <code>&lt;YourModRoot&gt;/cec_profiles.ini</code>.
          </div>
          <div class="step-card">
            <div class="step-title">2. Inherit or Define Profiles</div>
            Use <code>CopyFrom = &lt;built_in_id&gt;</code> for 2-line setup (search all 1,717 built-in IDs below or in the database tabs), or customize Tier, Datalinks, SARH family, and missile flags.
          </div>
          <div class="step-card">
            <div class="step-title">3. Live-Verify in Alt+F10 / Ctrl+F10</div>
            Open the F10 Developer Menu &rarr; <strong>CEC</strong> to confirm <code>Profile Source: External: &lt;YourMod&gt;</code>, inspect warnings, and click <strong>Reload External Profiles</strong> without restarting.
          </div>
        </div>
        <div class="btn-row">
          <button class="btn-primary" onclick="downloadStarterTemplate()">Download Blank cec_profiles.ini Template</button>
          <button class="btn-secondary" onclick="copyStarterTemplate()">Copy Blank Template</button>
          <a class="btn-secondary" href="https://github.com/lynhan4530/CEC_mod/blob/main/docs/MODDER_GUIDE.md" target="_blank" rel="noopener">Full Modder Guide (GitHub)</a>
          <a class="btn-secondary" href="https://github.com/lynhan4530/CEC_mod/blob/main/docs/cec_profiles.example.ini" target="_blank" rel="noopener">Worked Examples (GitHub)</a>
          <span class="toast-status" id="template-toast"></span>
        </div>
      </div>

      <div class="modder-grid">
        <div class="modder-card">
          <h3>Interactive Profile Builder</h3>
          <div class="form-grid">
            <div class="field">
              <label for="b-kind">Section Type</label>
              <select id="b-kind" onchange="onBuilderKindChange()">
                <option value="Platform">Platform (Ship / Aircraft / SAM)</option>
                <option value="Radar">Radar (Sensor System)</option>
                <option value="Missile">Missile (Ammunition)</option>
              </select>
            </div>
            <div class="field">
              <label for="b-id">Entity ID (INI / Radar Name)</label>
              <input type="text" id="b-id" placeholder="e.g. my_mod_ddg_01" value="my_mod_ddg_01" oninput="updateBuilderPreview()" />
            </div>
            <div class="field">
              <label for="b-display">DisplayName (optional)</label>
              <input type="text" id="b-display" placeholder="e.g. My Custom DDG" oninput="updateBuilderPreview()" />
            </div>
            <div class="field">
              <label for="b-copyfrom">CopyFrom (optional)</label>
              <input type="text" id="b-copyfrom" list="copyfrom-datalist" placeholder="Search 1,717 built-in IDs..." oninput="updateBuilderPreview()" />
              <datalist id="copyfrom-datalist"></datalist>
            </div>
            <div class="field">
              <label for="b-tier">CecTier</label>
              <select id="b-tier" onchange="updateBuilderPreview()">
                <option value="">(Inherit from CopyFrom / Omit)</option>
                <option value="Tier1" selected>Tier1 — Full CEC / Blind OTH LOR</option>
                <option value="Tier2">Tier2 — Link 16 / Mid-Course Handoff</option>
                <option value="Tier3">Tier3 — Cold War Local Only</option>
                <option value="Tier0">Tier0 — Autonomous / Non-Networked</option>
              </select>
            </div>
            <div class="field hidden" id="wrap-guidance">
              <label for="b-guidance">GuidanceFamily (Missiles)</label>
              <select id="b-guidance" onchange="updateBuilderPreview()">
                <option value="">(Inherit / Omit)</option>
                <option value="ARH">ARH (Active Radar Homing)</option>
                <option value="SARH">SARH (Semi-Active Radar Homing)</option>
                <option value="TVM">TVM (Track-Via-Missile)</option>
                <option value="IR">IR (Infrared)</option>
                <option value="Command">Command</option>
                <option value="ARM">ARM (Anti-Radiation / Passive Radar)</option>
                <option value="Other">Other</option>
              </select>
            </div>
            <div class="field" id="wrap-sarh">
              <label for="b-sarh" id="lbl-sarh">SarhIllumFamily</label>
              <select id="b-sarh" onchange="updateBuilderPreview()">
                <option value="">(Inherit / None)</option>
                <option value="None">None</option>
                <option value="UsNatoXBandCw">UsNatoXBandCw (AEGIS SPG-62 / APAR / STIR / SM-2 / ESSM)</option>
                <option value="RuFortTvm">RuFortTvm (S-300F/FM / Fort / 48N6)</option>
                <option value="RuShtilCw">RuShtilCw (Buk / Shtil / Orekh / 9M38)</option>
                <option value="PlanHhq9">PlanHhq9 (HHQ-9 / HQ-9 TVM)</option>
                <option value="PlanHhq16">PlanHhq16 (HHQ-16 / HQ-16 CW)</option>
                <option value="RuZaslonPesa">RuZaslonPesa (MiG-31 Zaslon / R-33)</option>
              </select>
            </div>
          </div>

          <div id="wrap-datalinks">
            <label style="display:block;font-size:0.8rem;color:var(--text-muted);margin-bottom:4px;font-weight:600;">Datalinks (check all supported standards)</label>
            <div class="dl-grid" id="b-datalinks">
              <label><input type="checkbox" value="Usg2Cec" checked onchange="updateBuilderPreview()" /> Usg2Cec</label>
              <label><input type="checkbox" value="Ttnt" onchange="updateBuilderPreview()" /> Ttnt</label>
              <label><input type="checkbox" value="Madl" onchange="updateBuilderPreview()" /> Madl</label>
              <label><input type="checkbox" value="Ifdl" onchange="updateBuilderPreview()" /> Ifdl</label>
              <label><input type="checkbox" value="Link16" checked onchange="updateBuilderPreview()" /> Link16</label>
              <label><input type="checkbox" value="Link11" onchange="updateBuilderPreview()" /> Link11</label>
              <label><input type="checkbox" value="Jsidls" onchange="updateBuilderPreview()" /> Jsidls</label>
              <label><input type="checkbox" value="Hn900" onchange="updateBuilderPreview()" /> Hn900</label>
              <label><input type="checkbox" value="RuFortTvm" onchange="updateBuilderPreview()" /> RuFortTvm</label>
              <label><input type="checkbox" value="Tks2Apd518" onchange="updateBuilderPreview()" /> Tks2Apd518</label>
              <label><input type="checkbox" value="RuNavalTactical" onchange="updateBuilderPreview()" /> RuNavalTactical</label>
              <label><input type="checkbox" value="SatcomUplink" onchange="updateBuilderPreview()" /> SatcomUplink</label>
            </div>
          </div>

          <div class="flag-row" id="flags-platform">
            <label><input type="checkbox" id="f-gateway" onchange="updateBuilderPreview()" /> IsGateway (Airborne MADL/IFDL &harr; CEC/Link 16 gateway)</label>
          </div>
          <div class="flag-row hidden" id="flags-radar">
            <label><input type="checkbox" id="f-mfr" onchange="updateBuilderPreview()" /> IsMfr (Multi-Function Radar)</label>
            <label><input type="checkbox" id="f-cw" onchange="updateBuilderPreview()" /> IsPureCwIlluminator (CW Dish)</label>
            <label><input type="checkbox" id="f-awacs" onchange="updateBuilderPreview()" /> IsAwacs (AWACS / AEW&amp;C)</label>
            <label><input type="checkbox" id="f-synth" onchange="updateBuilderPreview()" /> IsSyntheticDatalink</label>
          </div>
          <div class="flag-row hidden" id="flags-missile">
            <label><input type="checkbox" id="f-lor" onchange="updateBuilderPreview()" /> AllowLaunchOnRemote (Tier 1 ARH blind LOR)</label>
            <label><input type="checkbox" id="f-handoff" checked onchange="updateBuilderPreview()" /> AllowMidCourseHandoff</label>
          </div>

          <div id="builder-warnings" class="warn-box hidden"></div>
        </div>

        <div class="modder-card">
          <h3>Generated INI Snippet &amp; File Builder</h3>
          <textarea id="builder-output" class="code-preview" readonly></textarea>
          <div class="btn-row" style="margin-top:10px;margin-bottom:14px;">
            <button class="btn-primary" onclick="copyBuilderSnippet()">Copy Snippet</button>
            <button class="btn-secondary" onclick="appendToBundle()">+ Add to My cec_profiles.ini</button>
            <span class="toast-status" id="builder-toast"></span>
          </div>

          <label style="display:block;font-size:0.8rem;color:var(--text-muted);margin-bottom:4px;font-weight:600;">My Assembled <code>cec_profiles.ini</code> (<span id="bundle-count">0</span> section(s))</label>
          <textarea id="bundle-output" class="code-preview" style="min-height:130px;" placeholder="Click '+ Add to My cec_profiles.ini' to accumulate multiple platforms, radars, and missiles, then download your ready-to-use file."></textarea>
          <div class="btn-row" style="margin-top:10px;">
            <button class="btn-primary" onclick="downloadBundle()">Download My cec_profiles.ini</button>
            <button class="btn-secondary" onclick="copyBundle()">Copy File</button>
            <button class="btn-secondary" onclick="clearBundle()">Clear</button>
          </div>
        </div>
      </div>

      <details class="template-details">
        <summary>Preview Full Blank Starter Template (cec_profiles.template.ini)</summary>
        <pre id="template-preview" class="code-preview" style="margin-top:12px;max-height:420px;"></pre>
      </details>
    </div>
  </div>

  <script>
    const DB = __JSON_PAYLOAD__;
    const TEMPLATE_INI = __TEMPLATE_INI_JSON__;
    let currentTab = 'matrix';

    // Column schemas for every table (with per-column 'text' or 'select' filter)
    const SCHEMAS = {
      coreTiers: [
        { key: 'tier', label: 'Tier', type: 'select', render: r => tierBadge(r.tier) },
        { key: 'name', label: 'Classification', type: 'text', placeholder: 'Filter class...', render: r => `<strong>${esc(r.name)}</strong>` },
        { key: 'lor', label: 'Launch-on-Remote (OTH / EMCON)', type: 'text', placeholder: 'Filter LOR...', render: r => esc(r.lor) },
        { key: 'rescue', label: 'Mid-Course Handoff / Rescue', type: 'text', placeholder: 'Filter handoff...', render: r => esc(r.rescue) },
        { key: 'minRadar', label: 'Minimum Radar Required', type: 'text', placeholder: 'Filter radar...', render: r => esc(r.minRadar) },
        { key: 'typicalWeapon', label: 'Typical Munitions', type: 'text', placeholder: 'Filter munition...', render: r => esc(r.typicalWeapon) }
      ],
      ships: [
        { key: 'name', label: 'Class / Display Name & Hulls', type: 'text', placeholder: 'Search class or hull...', matchKeys: ['name', 'variants'], render: r => `<strong>${esc(r.name)}</strong><div class="truncate">${esc(r.variants)}</div>` },
        { key: 'id', label: 'INI ID', type: 'text', placeholder: 'Search INI ID...', render: r => `<code>${esc(r.id)}</code>` },
        { key: 'classType', label: 'Type', type: 'select', render: r => esc(r.classType) },
        { key: 'nation', label: 'Nation', type: 'select', render: r => esc(r.nation) },
        { key: 'tier', label: 'CEC Tier', type: 'select', render: r => tierBadge(r.tier) },
        { key: 'datalink', label: 'Datalink Standard', type: 'select', render: r => esc(r.datalink) },
        { key: 'arch', label: 'Doctrinal Group', type: 'select', render: r => esc(r.arch) },
        { key: 'sarh', label: 'SARH Family', type: 'select', render: r => `<code>${esc(r.sarh)}</code>` },
        { key: 'sensors', label: 'Radars & FCR', type: 'text', placeholder: 'Search radar/FCR...', render: r => `<div class="truncate">${esc(r.sensors)}</div>` },
        { key: 'weapons', label: 'CEC Missiles', type: 'text', placeholder: 'Search missile...', render: r => `<div class="truncate">${esc(r.weapons)}</div>` },
        { key: 'mod', label: 'Source Mod', type: 'select', render: r => esc(r.mod) }
      ],
      aircraft: [
        { key: 'name', label: 'Aircraft Name & Squadrons', type: 'text', placeholder: 'Search aircraft...', matchKeys: ['name', 'variants'], render: r => `<strong>${esc(r.name)}</strong><div class="truncate">${esc(r.variants)}</div>` },
        { key: 'id', label: 'INI ID', type: 'text', placeholder: 'Search INI ID...', render: r => `<code>${esc(r.id)}</code>` },
        { key: 'roleType', label: 'Role', type: 'select', render: r => esc(r.roleType) },
        { key: 'nation', label: 'Nation', type: 'select', render: r => esc(r.nation) },
        { key: 'tier', label: 'CEC Tier', type: 'select', render: r => tierBadge(r.tier) },
        { key: 'datalink', label: 'Datalink Standard', type: 'select', render: r => esc(r.datalink) },
        { key: 'arch', label: 'Doctrinal Group', type: 'select', render: r => esc(r.arch) },
        { key: 'sensors', label: 'Radars', type: 'text', placeholder: 'Search radar...', render: r => `<div class="truncate">${esc(r.sensors)}</div>` },
        { key: 'weapons', label: 'Networked Weapons', type: 'text', placeholder: 'Search weapon...', render: r => `<div class="truncate">${esc(r.weapons)}</div>` },
        { key: 'mod', label: 'Source Mod', type: 'select', render: r => esc(r.mod) }
      ],
      radars: [
        { key: 'name', label: 'Radar Name', type: 'text', placeholder: 'Search radar name...', render: r => `<strong>${esc(r.name)}</strong>` },
        { key: 'id', label: 'INI ID', type: 'text', placeholder: 'Search INI ID...', render: r => `<code>${esc(r.id)}</code>` },
        { key: 'band', label: 'Band / Mode', type: 'select', render: r => esc(r.band) },
        { key: 'role', label: 'Role', type: 'select', render: r => esc(r.role) },
        { key: 'tier', label: 'CEC Tier', type: 'select', render: r => tierBadge(r.tier) },
        { key: 'datalink', label: 'Datalink Role', type: 'select', render: r => esc(r.datalink) },
        { key: 'sarh', label: 'SARH Family', type: 'select', render: r => `<code>${esc(r.sarh)}</code>` },
        { key: 'specs', label: 'Specs (Range / Ch / MFR / AWACS)', type: 'text', placeholder: 'e.g. AWACS: True...', render: r => `<div class="truncate">${esc(r.specs)}</div>` },
        { key: 'arch', label: 'Doctrinal Group', type: 'select', render: r => esc(r.arch) },
        { key: 'mod', label: 'Source Mod', type: 'select', render: r => esc(r.mod) }
      ],
      missiles: [
        { key: 'name', label: 'Missile Name', type: 'text', placeholder: 'Search missile...', render: r => `<strong>${esc(r.name)}</strong>` },
        { key: 'id', label: 'INI ID', type: 'text', placeholder: 'Search INI ID...', render: r => `<code>${esc(r.id)}</code>` },
        { key: 'cat', label: 'Category', type: 'select', render: r => esc(r.cat) },
        { key: 'seeker', label: 'Seeker / Family', type: 'select', render: r => `<code>${esc(r.seeker)}</code>` },
        { key: 'tier', label: 'CEC Tier', type: 'select', render: r => tierBadge(r.tier) },
        { key: 'datalink', label: 'Mid-Course Link', type: 'select', render: r => esc(r.datalink) },
        { key: 'cap', label: 'CEC Capability', type: 'select', render: r => esc(r.cap) },
        { key: 'sensors', label: 'Compatible Radars / Illuminators', type: 'text', placeholder: 'Search radar...', render: r => `<div class="truncate">${esc(r.sensors)}</div>` },
        { key: 'carriers', label: 'Carriers (Ships / Aircraft)', type: 'text', placeholder: 'Search carrier...', render: r => `<div class="truncate">${esc(r.carriers)}</div>` },
        { key: 'mod', label: 'Source Mod', type: 'select', render: r => esc(r.mod) }
      ],
      glossary: [
        { key: 'acronym', label: 'Acronym', type: 'text', placeholder: 'Filter acronym...', render: r => `<strong><code>${esc(r.acronym)}</code></strong>` },
        { key: 'fullTerm', label: 'Full Term', type: 'text', placeholder: 'Filter term...', render: r => `<strong>${esc(r.fullTerm)}</strong>` },
        { key: 'definition', label: 'Definition & Context in CecMod', type: 'text', placeholder: 'Filter definition...', render: r => esc(r.definition) }
      ]
    };

    // Store active column filter values per tab
    const colFilterState = {
      coreTiers: {},
      ships: {},
      aircraft: {},
      radars: {},
      missiles: {},
      glossary: {}
    };

    function tierBadge(val) {
      if (!val) return '<span class="na-cell">—</span>';
      if (val.includes('Tier 1') && val.includes('Intra-Flight')) return `<span class="badge intra-fl">${val}</span>`;
      if (val.includes('Tier 1')) return `<span class="badge tier-1">${val}</span>`;
      if (val.includes('Tier 2')) return `<span class="badge tier-2">${val}</span>`;
      if (val.includes('Tier 3')) return `<span class="badge tier-3">${val}</span>`;
      if (val.includes('Gateway')) return `<span class="badge gw-req">${val}</span>`;
      if (val === 'N/A') return `<span class="na-cell">N/A</span>`;
      return `<span class="badge tier-0">${val}</span>`;
    }

    function esc(s) {
      if (!s) return '';
      return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    }

    function buildTableHeader(tabKey, theadId) {
      const schema = SCHEMAS[tabKey];
      const rows = DB[tabKey] || [];
      const state = colFilterState[tabKey];

      let h1 = '<tr>';
      let h2 = '<tr class="filter-row">';

      schema.forEach(col => {
        h1 += `<th>${esc(col.label)}</th>`;
        const curVal = state[col.key] || '';
        if (col.type === 'select') {
          const uniq = Array.from(new Set(rows.map(r => r[col.key]).filter(Boolean))).sort();
          let opts = `<option value="">All</option>`;
          uniq.forEach(u => {
            const sel = (u === curVal) ? ' selected' : '';
            opts += `<option value="${esc(u)}"${sel}>${esc(u)}</option>`;
          });
          h2 += `<th><select class="col-filter" data-tab="${tabKey}" data-key="${col.key}" onchange="onColFilterChange(this)">${opts}</select></th>`;
        } else {
          h2 += `<th><input type="text" class="col-filter" data-tab="${tabKey}" data-key="${col.key}" value="${esc(curVal)}" placeholder="${esc(col.placeholder || 'Filter...')}" oninput="onColFilterChange(this)" /></th>`;
        }
      });

      h1 += '</tr>';
      h2 += '</tr>';
      document.getElementById(theadId).innerHTML = h1 + h2;
    }

    function onColFilterChange(el) {
      const tabKey = el.getAttribute('data-tab');
      const colKey = el.getAttribute('data-key');
      colFilterState[tabKey][colKey] = el.value;
      renderTableBody(tabKey);
    }

    function resetColumnFilters(tabKey) {
      colFilterState[tabKey] = {};
      const gSearch = document.getElementById('global-search');
      if (gSearch) gSearch.value = '';
      const theadId = (tabKey === 'coreTiers') ? 'core-tier-thead' : 'entity-thead';
      buildTableHeader(tabKey, theadId);
      renderTableBody(tabKey);
    }

    function renderTableBody(tabKey) {
      const schema = SCHEMAS[tabKey];
      const rows = DB[tabKey] || [];
      const state = colFilterState[tabKey];
      const isEntityPane = (tabKey !== 'coreTiers');
      const globalQ = isEntityPane ? (document.getElementById('global-search').value || '').toLowerCase().trim() : '';

      const filtered = rows.filter(r => {
        if (globalQ && !Object.values(r).some(v => String(v).toLowerCase().includes(globalQ))) {
          return false;
        }
        for (const col of schema) {
          const fVal = (state[col.key] || '').trim();
          if (!fVal) continue;
          if (col.type === 'select') {
            if (String(r[col.key] || '') !== fVal) return false;
          } else {
            const qLow = fVal.toLowerCase();
            const keys = col.matchKeys || [col.key];
            const matched = keys.some(k => String(r[k] || '').toLowerCase().includes(qLow));
            if (!matched) return false;
          }
        }
        return true;
      });

      if (isEntityPane) {
        document.getElementById('row-count').textContent = `Showing ${filtered.length} of ${rows.length}`;
      }

      const tbodyId = (tabKey === 'coreTiers') ? 'core-tier-tbody' : 'entity-tbody';
      let html = '';
      filtered.forEach(r => {
        html += '<tr>';
        schema.forEach(col => {
          html += `<td>${col.render(r)}</td>`;
        });
        html += '</tr>';
      });
      document.getElementById(tbodyId).innerHTML = html;
    }

    function initMatrix() {
      // 3-Tier table with per-column filters
      buildTableHeader('coreTiers', 'core-tier-thead');
      renderTableBody('coreTiers');

      // 10x10 Matrix (static lookup matrix, no column filters per user request)
      const cols = Object.keys(DB.matrix[0]);
      let mt = '<thead><tr>';
      cols.forEach(c => { mt += `<th>${esc(c)}</th>`; });
      mt += '</tr></thead><tbody>';
      DB.matrix.forEach(r => {
        mt += '<tr>';
        cols.forEach((c, idx) => {
          if (idx === 0) {
            mt += `<td><strong>${esc(r[c])}</strong></td>`;
          } else {
            mt += `<td>${tierBadge(r[c])}</td>`;
          }
        });
        mt += '</tr>';
      });
      mt += '</tbody>';
      document.getElementById('matrix-table').innerHTML = mt;
    }

    function switchTab(tab) {
      currentTab = tab;
      document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.toggle('active', btn.getAttribute('data-tab') === tab);
      });
      const isMatrix = (tab === 'matrix');
      const isModders = (tab === 'modders');
      document.getElementById('tab-matrix').classList.toggle('hidden', !isMatrix);
      document.getElementById('tab-modders').classList.toggle('hidden', !isModders);
      document.getElementById('tab-entities').classList.toggle('hidden', isMatrix || isModders);

      if (!isMatrix && !isModders) {
        document.getElementById('global-search').value = '';
        buildTableHeader(tab, 'entity-thead');
        renderTableBody(tab);
      }
      if (window.location.hash !== '#' + tab) {
        history.replaceState(null, '', '#' + tab);
      }
    }

    // ---- MODDER TAB & INTERACTIVE PROFILE BUILDER ----
    const assembledSections = [];

    function downloadTextFile(filename, text) {
      const blob = new Blob([text], { type: 'text/plain;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    }

    function flashToast(elId, msg) {
      const el = document.getElementById(elId);
      if (!el) return;
      el.textContent = msg;
      setTimeout(() => { if (el.textContent === msg) el.textContent = ''; }, 2400);
    }

    function downloadStarterTemplate() {
      downloadTextFile('cec_profiles.ini', TEMPLATE_INI);
      flashToast('template-toast', 'Downloaded cec_profiles.ini template!');
    }

    function copyStarterTemplate() {
      copyTextSafe(TEMPLATE_INI, 'template-toast', 'Copied blank template to clipboard!');
    }

    function populateCopyFromDatalist(kind) {
      const dl = document.getElementById('copyfrom-datalist');
      let items = [];
      if (kind === 'Platform') {
        items = (DB.ships || []).concat(DB.aircraft || []);
      } else if (kind === 'Radar') {
        items = DB.radars || [];
      } else {
        items = DB.missiles || [];
      }
      const seen = new Set();
      let html = '';
      items.forEach(item => {
        if (!item.id || seen.has(item.id)) return;
        seen.add(item.id);
        html += `<option value="${esc(item.id)}">${esc(item.name)} (${esc(item.tier || '')})</option>`;
      });
      dl.innerHTML = html;
    }

    function onBuilderKindChange() {
      const kind = document.getElementById('b-kind').value;
      const isPlatform = (kind === 'Platform');
      const isRadar = (kind === 'Radar');
      const isMissile = (kind === 'Missile');

      document.getElementById('wrap-datalinks').classList.toggle('hidden', isMissile);
      document.getElementById('wrap-guidance').classList.toggle('hidden', !isMissile);
      document.getElementById('wrap-sarh').classList.toggle('span-2', isMissile);
      document.getElementById('flags-platform').classList.toggle('hidden', !isPlatform);
      document.getElementById('flags-radar').classList.toggle('hidden', !isRadar);
      document.getElementById('flags-missile').classList.toggle('hidden', !isMissile);
      document.getElementById('lbl-sarh').textContent = isMissile ? 'RequiredSarhFamily (SARH/TVM)' : 'SarhIllumFamily';

      const idEl = document.getElementById('b-id');
      if (idEl.value === 'my_mod_ddg_01' || idEl.value === 'MY_CUSTOM_RADAR' || idEl.value === 'my_mod_sam_01') {
        idEl.value = isPlatform ? 'my_mod_ddg_01' : (isRadar ? 'MY_CUSTOM_RADAR' : 'my_mod_sam_01');
      }
      document.getElementById('b-copyfrom').value = '';
      populateCopyFromDatalist(kind);
      updateBuilderPreview();
    }

    function updateBuilderPreview() {
      const kind = document.getElementById('b-kind').value;
      const id = (document.getElementById('b-id').value || '').trim() || 'your_entity_id';
      const display = (document.getElementById('b-display').value || '').trim();
      const copyFrom = (document.getElementById('b-copyfrom').value || '').trim();
      const tier = document.getElementById('b-tier').value;
      const sarh = document.getElementById('b-sarh').value;
      const guidance = document.getElementById('b-guidance').value;

      const lines = [`[${kind}:${id}]`];
      if (copyFrom) lines.push(`CopyFrom = ${copyFrom}`);
      if (display) {
        const quoted = /[;#"]/.test(display) ? `"${display.replace(/"/g, '\\\\"')}"` : display;
        lines.push(`DisplayName = ${quoted}`);
      }
      if (tier) lines.push(`CecTier = ${tier}`);

      const warnings = [];
      if (kind === 'Platform' || kind === 'Radar') {
        const dls = Array.from(document.querySelectorAll('#b-datalinks input:checked')).map(c => c.value);
        if (dls.length > 0) {
          lines.push(`Datalinks = ${dls.join(', ')}`);
        } else if (!copyFrom) {
          lines.push('Datalinks = None');
        }
        if (tier === 'Tier0' && dls.length > 0) {
          warnings.push('Tier0 platforms/radars cannot carry cooperative datalinks — CecMod will clamp Datalinks=None.');
        }
      }

      if (kind === 'Platform') {
        if (sarh) lines.push(`SarhIllumFamily = ${sarh}`);
        if (document.getElementById('f-gateway').checked) {
          lines.push('IsGateway = true');
          if (tier === 'Tier0' || tier === 'Tier3') {
            warnings.push(`${tier} platforms cannot act as stealth gateways — CecMod will clamp IsGateway=false.`);
          }
        }
      } else if (kind === 'Radar') {
        const isMfr = document.getElementById('f-mfr').checked;
        const isCw = document.getElementById('f-cw').checked;
        const isAwacs = document.getElementById('f-awacs').checked;
        const isSynth = document.getElementById('f-synth').checked;
        if (sarh) lines.push(`SarhIllumFamily = ${sarh}`);
        if (isMfr) lines.push('IsMfr = true');
        if (isCw) lines.push('IsPureCwIlluminator = true');
        if (isAwacs) lines.push('IsAwacs = true');
        if (isSynth) lines.push('IsSyntheticDatalink = true');
        if (isAwacs && (isCw || (sarh && sarh !== 'None'))) {
          warnings.push('AWACS radars have no CW SARH illuminators — CecMod will clamp IsPureCwIlluminator=false and SarhIllumFamily=None.');
        }
        if (isCw && isMfr) {
          warnings.push('Dedicated pure CW dish illuminators cannot also be MFRs — CecMod will clamp IsMfr=false.');
        }
      } else if (kind === 'Missile') {
        const allowLor = document.getElementById('f-lor').checked;
        const allowHandoff = document.getElementById('f-handoff').checked;
        if (guidance) lines.push(`GuidanceFamily = ${guidance}`);
        if (allowLor || !copyFrom) lines.push(`AllowLaunchOnRemote = ${allowLor ? 'true' : 'false'}`);
        if (allowHandoff || !copyFrom) lines.push(`AllowMidCourseHandoff = ${allowHandoff ? 'true' : 'false'}`);
        if (sarh) lines.push(`RequiredSarhFamily = ${sarh}`);
        if (allowLor && tier && tier !== 'Tier1') {
          warnings.push(`${tier} missiles cannot blind Launch-on-Remote — CecMod will clamp AllowLaunchOnRemote=false.`);
        }
        if (allowLor && (guidance === 'SARH' || guidance === 'TVM')) {
          warnings.push('SARH/TVM missiles cannot blind LOR directly — leave AllowLaunchOnRemote=false and set RequiredSarhFamily for Forward Pass / Own-Ship Terminal LOR.');
        }
        if (sarh && sarh !== 'None' && guidance && guidance !== 'SARH' && guidance !== 'TVM') {
          warnings.push(`Non-SARH/TVM (${guidance}) missiles do not use RequiredSarhFamily — CecMod will clamp RequiredSarhFamily=None.`);
        }
      }

      document.getElementById('builder-output').value = lines.join('\\n');
      const warnEl = document.getElementById('builder-warnings');
      if (warnings.length > 0) {
        warnEl.innerHTML = '<strong>Doctrinal Guardrail Notice:</strong><br>' + warnings.map(w => '&bull; ' + esc(w)).join('<br>');
        warnEl.classList.remove('hidden');
      } else {
        warnEl.classList.add('hidden');
      }
    }

    function copyTextSafe(text, toastId, msg) {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(() => flashToast(toastId, msg)).catch(() => fallbackCopy(text, toastId, msg));
      } else {
        fallbackCopy(text, toastId, msg);
      }
    }

    function fallbackCopy(text, toastId, msg) {
      const ta = document.createElement('textarea');
      ta.value = text;
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand('copy'); flashToast(toastId, msg); } catch (_) {}
      document.body.removeChild(ta);
    }

    function copyBuilderSnippet() {
      const txt = document.getElementById('builder-output').value;
      copyTextSafe(txt, 'builder-toast', 'Snippet copied!');
    }

    function renderBundle() {
      document.getElementById('bundle-count').textContent = String(assembledSections.length);
      if (assembledSections.length === 0) {
        document.getElementById('bundle-output').value = '';
        return;
      }
      const header = '; Generated with Sea Power CEC Profile Builder (https://lynhan4530.github.io/CEC_mod/#modders)\\n; Save as <YourModRoot>/cec_profiles.ini\\n\\n';
      document.getElementById('bundle-output').value = header + assembledSections.join('\\n\\n') + '\\n';
    }

    function appendToBundle() {
      const txt = document.getElementById('builder-output').value.trim();
      if (!txt) return;
      assembledSections.push(txt);
      renderBundle();
      flashToast('builder-toast', `Added section #${assembledSections.length}!`);
    }

    function copyBundle() {
      const txt = document.getElementById('bundle-output').value.trim();
      if (!txt) return;
      copyTextSafe(txt, 'builder-toast', 'Copied cec_profiles.ini!');
    }

    function downloadBundle() {
      const txt = document.getElementById('bundle-output').value.trim() || document.getElementById('builder-output').value.trim();
      if (!txt) return;
      downloadTextFile('cec_profiles.ini', txt + '\\n');
      flashToast('builder-toast', 'Downloaded cec_profiles.ini!');
    }

    function clearBundle() {
      assembledSections.length = 0;
      renderBundle();
    }

    function initModdersTab() {
      document.getElementById('template-preview').textContent = TEMPLATE_INI;
      populateCopyFromDatalist('Platform');
      updateBuilderPreview();
    }

    initMatrix();
    initModdersTab();

    // Support direct deep links like #modders, #ships, #radars, #missiles
    function syncTabFromHash() {
      const h = (window.location.hash || '').replace('#', '').toLowerCase();
      if (['matrix', 'ships', 'aircraft', 'radars', 'missiles', 'glossary', 'modders'].includes(h)) {
        switchTab(h);
      }
    }
    syncTabFromHash();
    window.addEventListener('hashchange', syncTabFromHash);
  </script>
</body>
</html>
"""


def main():
    data = build_data()
    payload = json.dumps(data, ensure_ascii=False)
    template_path = REPO_ROOT / "docs" / "cec_profiles.template.ini"
    template_text = template_path.read_text(encoding="utf-8") if template_path.exists() else ""
    template_json = json.dumps(template_text, ensure_ascii=False)

    html = HTML_TEMPLATE.replace("__JSON_PAYLOAD__", payload)
    html = html.replace("__TEMPLATE_INI_JSON__", template_json)
    html = html.replace("__COUNT_SHIPS__", str(len(data["ships"])))
    html = html.replace("__COUNT_AIRCRAFT__", str(len(data["aircraft"])))
    html = html.replace("__COUNT_RADARS__", str(len(data["radars"])))
    html = html.replace("__COUNT_MISSILES__", str(len(data["missiles"])))

    out_docs = REPO_ROOT / "docs" / "index.html"
    out_docs.write_text(html, encoding="utf-8")
    print(f"Wrote GitHub Pages viewer: {out_docs} ({out_docs.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
