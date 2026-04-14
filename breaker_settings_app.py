"""
╔══════════════════════════════════════════════════════════════════════════════╗
║     BREAKER SETTINGS SKELETON GENERATOR + NETWORK TOPOLOGY VIEWER           ║
║     Production-Ready Streamlit Application                                  ║
║     Author: AI-Assisted Engineering Tool                                    ║
╚══════════════════════════════════════════════════════════════════════════════╝

Usage:
    pip install streamlit pandas openpyxl xlsxwriter networkx matplotlib
    streamlit run breaker_settings_app.py
"""

import re
import io
import warnings
from datetime import datetime

import pandas as pd
import networkx as nx
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend for Streamlit
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import streamlit as st

warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────────────────────────────────────
# PAGE CONFIG  (must be first Streamlit call)
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Breaker Settings Skeleton Generator",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
# CUSTOM CSS  — Industrial / Dark Engineering Theme
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Google Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Barlow:wght@300;400;600;700&family=Barlow+Condensed:wght@700;900&display=swap');

/* ── Root palette ── */
:root {
    --bg:        #0d1117;
    --surface:   #161b22;
    --border:    #30363d;
    --accent:    #f0a500;
    --accent2:   #58a6ff;
    --green:     #3fb950;
    --orange:    #d29922;
    --red:       #f85149;
    --text:      #c9d1d9;
    --muted:     #8b949e;
    --mono:      'Share Tech Mono', monospace;
    --sans:      'Barlow', sans-serif;
    --cond:      'Barlow Condensed', sans-serif;
}

/* ── Global ── */
html, body, [class*="css"] {
    font-family: var(--sans);
    background-color: var(--bg);
    color: var(--text);
}

/* ── Header banner ── */
.hero-banner {
    background: linear-gradient(135deg, #0d1117 0%, #161b22 40%, #1c2128 100%);
    border: 1px solid var(--accent);
    border-left: 6px solid var(--accent);
    border-radius: 4px;
    padding: 24px 32px;
    margin-bottom: 28px;
    position: relative;
    overflow: hidden;
}
.hero-banner::before {
    content: "⚡";
    position: absolute;
    right: 24px;
    top: 50%;
    transform: translateY(-50%);
    font-size: 72px;
    opacity: 0.06;
}
.hero-title {
    font-family: var(--cond);
    font-size: 2.4rem;
    font-weight: 900;
    color: var(--accent);
    letter-spacing: 2px;
    text-transform: uppercase;
    margin: 0 0 4px 0;
}
.hero-sub {
    font-family: var(--mono);
    font-size: 0.82rem;
    color: var(--muted);
    letter-spacing: 1px;
}

/* ── Section headers ── */
.section-header {
    font-family: var(--cond);
    font-size: 1.1rem;
    font-weight: 700;
    letter-spacing: 3px;
    text-transform: uppercase;
    color: var(--accent2);
    border-bottom: 1px solid var(--border);
    padding-bottom: 6px;
    margin: 24px 0 16px 0;
}

/* ── Metric cards ── */
.metric-row {
    display: flex;
    gap: 14px;
    margin: 16px 0;
    flex-wrap: wrap;
}
.metric-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-top: 3px solid var(--accent);
    border-radius: 4px;
    padding: 14px 20px;
    min-width: 130px;
    flex: 1;
    text-align: center;
}
.metric-val {
    font-family: var(--mono);
    font-size: 2rem;
    font-weight: 700;
    color: var(--accent);
    line-height: 1;
}
.metric-lbl {
    font-size: 0.7rem;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: var(--muted);
    margin-top: 4px;
}

/* ── Legend pills ── */
.legend-row { display: flex; gap: 10px; margin: 10px 0; flex-wrap: wrap; }
.pill {
    font-family: var(--mono);
    font-size: 0.75rem;
    padding: 4px 12px;
    border-radius: 20px;
    font-weight: 600;
    letter-spacing: 1px;
}
.pill-green  { background: #1a3a2a; color: #3fb950; border: 1px solid #3fb950; }
.pill-blue   { background: #1a2a3a; color: #58a6ff; border: 1px solid #58a6ff; }
.pill-orange { background: #3a2a1a; color: #d29922; border: 1px solid #d29922; }

/* ── Dataframe overrides ── */
[data-testid="stDataFrame"] {
    border: 1px solid var(--border);
    border-radius: 4px;
}

/* ── Buttons ── */
.stDownloadButton > button {
    background: #1c2a1c !important;
    color: var(--green) !important;
    border: 1px solid var(--green) !important;
    font-family: var(--mono) !important;
    font-size: 0.8rem !important;
    letter-spacing: 1px !important;
    border-radius: 3px !important;
    padding: 8px 20px !important;
}
.stDownloadButton > button:hover {
    background: #243424 !important;
    border-color: #5bd75b !important;
}
.stButton > button {
    background: linear-gradient(135deg, #1a2a0a, #243414) !important;
    color: var(--accent) !important;
    border: 1px solid var(--accent) !important;
    font-family: var(--cond) !important;
    font-size: 1rem !important;
    font-weight: 700 !important;
    letter-spacing: 2px !important;
    text-transform: uppercase !important;
    border-radius: 3px !important;
    padding: 10px 28px !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #243414, #2e4218) !important;
    box-shadow: 0 0 12px rgba(240,165,0,0.3) !important;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: var(--surface);
    border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] .stMarkdown h3 {
    font-family: var(--cond);
    color: var(--accent);
    letter-spacing: 2px;
    text-transform: uppercase;
}

/* ── Alerts ── */
.stAlert {
    font-family: var(--mono) !important;
    font-size: 0.82rem !important;
}

/* ── Expander ── */
[data-testid="stExpander"] {
    border: 1px solid var(--border) !important;
    border-radius: 4px !important;
    background: var(--surface) !important;
}

/* ── File uploader ── */
[data-testid="stFileUploader"] {
    border: 2px dashed var(--border);
    border-radius: 6px;
    padding: 8px;
    background: var(--surface);
}

/* ── Info box ── */
.info-box {
    background: #161d2c;
    border: 1px solid var(--accent2);
    border-left: 4px solid var(--accent2);
    border-radius: 4px;
    padding: 12px 16px;
    font-family: var(--mono);
    font-size: 0.8rem;
    color: var(--accent2);
    margin: 10px 0;
}

/* ── Diagram container ── */
.diagram-container {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 16px;
    margin: 12px 0;
}
</style>
""", unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════════════════
# ①  DATA CLEANING
# ═════════════════════════════════════════════════════════════════════════════

def clean_name(name: str) -> str:
    """
    Normalise a single equipment name:
    1. Convert to uppercase
    2. Strip leading / trailing spaces
    3. Remove bracket content  e.g.  "PANEL (DB-1)"  →  "PANEL "
    4. Remove residual special characters except hyphen and underscore
    5. Collapse internal whitespace
    """
    if not isinstance(name, str):
        return ""
    name = name.upper().strip()
    name = re.sub(r"\(.*?\)", "", name)          # remove (…)
    name = re.sub(r"[^\w\s\-]", "", name)         # keep word chars, space, -
    name = re.sub(r"\s+", " ", name).strip()
    return name


def clean_data(df: pd.DataFrame, remove_duplicates: bool = True) -> pd.DataFrame:
    """
    Accept a raw DataFrame and return a cleaned version with only
    valid 'From' and 'To' rows.

    Steps:
    • Normalise column names (case-insensitive match for From / To)
    • Apply clean_name() to both columns
    • Drop rows where either column is empty after cleaning
    • Optionally drop fully duplicate rows
    • Reset index
    """
    # ── column detection ──────────────────────────────────────────────────────
    df.columns = [str(c).strip().title() for c in df.columns]
    col_map = {}
    for col in df.columns:
        lc = col.lower()
        if "from" in lc:
            col_map["From"] = col
        elif "to" in lc:
            col_map["To"] = col

    missing = [k for k in ("From", "To") if k not in col_map]
    if missing:
        raise ValueError(
            f"Could not detect columns: {missing}. "
            f"Found columns: {list(df.columns)}"
        )

    df = df[[col_map["From"], col_map["To"]]].copy()
    df.columns = ["From", "To"]

    # ── clean values ──────────────────────────────────────────────────────────
    df["From"] = df["From"].apply(clean_name)
    df["To"]   = df["To"].apply(clean_name)

    # ── drop invalid rows ─────────────────────────────────────────────────────
    df = df[(df["From"] != "") & (df["To"] != "")]
    df = df[df["From"] != df["To"]]          # self-loops are meaningless

    if remove_duplicates:
        df = df.drop_duplicates()

    df = df.reset_index(drop=True)
    return df


# ═════════════════════════════════════════════════════════════════════════════
# ②  NODE CLASSIFICATION
# ═════════════════════════════════════════════════════════════════════════════

def classify_nodes(df: pd.DataFrame) -> dict:
    """
    Classify every unique node into exactly one category:

    • SOURCE  – appears in 'From' but NEVER in 'To'
                (top of hierarchy; generators, utility incomers, etc.)
    • LOAD    – appears in 'To' but NEVER in 'From'
                (end devices; motors, lighting boards, etc.)
    • PANEL   – appears in BOTH 'From' and 'To'
                (switchboards, distribution boards, MCCs, etc.)

    Returns a dict: { node_name: "SOURCE" | "PANEL" | "LOAD" }
    """
    from_nodes = set(df["From"].unique())
    to_nodes   = set(df["To"].unique())
    all_nodes  = from_nodes | to_nodes

    classification = {}
    for node in all_nodes:
        in_from = node in from_nodes
        in_to   = node in to_nodes
        if in_from and in_to:
            classification[node] = "PANEL"
        elif in_from:
            classification[node] = "SOURCE"
        else:
            classification[node] = "LOAD"

    return classification


# ═════════════════════════════════════════════════════════════════════════════
# ③  CONNECTIVITY MAPPING
# ═════════════════════════════════════════════════════════════════════════════

def build_connectivity(df: pd.DataFrame) -> tuple[dict, dict]:
    """
    Build two adjacency maps:
    • outgoing  { from_node: [to_node, …] }   – "feeds"
    • incoming  { to_node:   [from_node, …] } – "fed by"
    """
    outgoing: dict[str, list] = {}
    incoming: dict[str, list] = {}

    for _, row in df.iterrows():
        src, dst = row["From"], row["To"]
        outgoing.setdefault(src, []).append(dst)
        incoming.setdefault(dst, []).append(src)

    # deduplicate & sort
    outgoing = {k: sorted(set(v)) for k, v in outgoing.items()}
    incoming = {k: sorted(set(v)) for k, v in incoming.items()}
    return outgoing, incoming


# ═════════════════════════════════════════════════════════════════════════════
# ④  GRAPH CONSTRUCTION
# ═════════════════════════════════════════════════════════════════════════════

def build_graph(df: pd.DataFrame, classification: dict) -> nx.DiGraph:
    """
    Build a directed NetworkX graph from the cleaned DataFrame.
    Node attributes: type (SOURCE / PANEL / LOAD)
    Edge attributes: feeder index
    """
    G = nx.DiGraph()

    # Add nodes with type attribute
    for node, ntype in classification.items():
        G.add_node(node, node_type=ntype)

    # Add edges
    for idx, row in df.iterrows():
        G.add_edge(row["From"], row["To"], feeder_id=idx + 1)

    return G


# ═════════════════════════════════════════════════════════════════════════════
# ⑤  EXCEL SHEET GENERATORS
# ═════════════════════════════════════════════════════════════════════════════

def generate_connectivity_sheet(
    df: pd.DataFrame,
    outgoing: dict,
    incoming: dict,
    classification: dict,
) -> pd.DataFrame:
    """
    Sheet 1 – Panel Connectivity Summary.
    One row per unique node with: Type, Fed-From, Feeds-To counts and lists.
    """
    all_nodes = sorted(classification.keys())
    rows = []
    for node in all_nodes:
        ntype   = classification[node]
        fed_by  = ", ".join(incoming.get(node, []))
        feeds   = ", ".join(outgoing.get(node, []))
        rows.append({
            "Equipment / Node": node,
            "Type":             ntype,
            "No. Incoming":     len(incoming.get(node, [])),
            "Fed From":         fed_by if fed_by else "—",
            "No. Outgoing":     len(outgoing.get(node, [])),
            "Feeds To":         feeds if feeds else "—",
        })
    return pd.DataFrame(rows)


def generate_breaker_sheet(df: pd.DataFrame, outgoing: dict) -> pd.DataFrame:
    """
    Sheet 2 – Breaker Settings Skeleton.
    One row per cable / feeder (From → To).
    Calculation columns are intentionally BLANK (skeleton only).
    """
    rows = []
    for idx, row in df.iterrows():
        rows.append({
            "S/N":                    idx + 1,
            "From (Source Panel)":    row["From"],
            "To (Load / Panel)":      row["To"],
            # ── Breaker reference columns (skeleton – no values) ──
            "Breaker Tag":            "",
            "Breaker Type":           "",
            "Rated Current (A)":      "",
            "Cable Size (mm²)":       "",
            "Cable Length (m)":       "",
            # ── Protection settings (blank – to be filled by engineer) ──
            "Overload Setting (In)":  "",
            "Short Circuit Setting":  "",
            "Earth Fault Setting":    "",
            "Time Delay (s)":         "",
            "Notes / Remarks":        "",
        })
    return pd.DataFrame(rows)


def generate_load_sheet(classification: dict, incoming: dict) -> pd.DataFrame:
    """
    Sheet 3 – Load List.
    All LOAD nodes with their supplying panel.
    """
    rows = []
    sn = 1
    for node, ntype in sorted(classification.items()):
        if ntype == "LOAD":
            fed_by = ", ".join(incoming.get(node, ["—"]))
            rows.append({
                "S/N":               sn,
                "Load Description":  node,
                "Fed From Panel":    fed_by,
                "Load Type":         "",       # blank skeleton
                "Rated kW":          "",
                "Rated kVA":         "",
                "Power Factor":      "",
                "Full Load Current": "",
                "Demand Factor":     "",
                "Notes":             "",
            })
            sn += 1
    return pd.DataFrame(rows)


def generate_feeder_sheet(df: pd.DataFrame) -> pd.DataFrame:
    """
    Sheet 4 – Feeder / Cable List.
    One row per raw cable entry with engineering placeholder columns.
    """
    rows = []
    for idx, row in df.iterrows():
        rows.append({
            "S/N":             idx + 1,
            "Feeder From":     row["From"],
            "Feeder To":       row["To"],
            "Cable Reference": "",
            "Cable Type":      "",
            "No. of Cores":    "",
            "Size (mm²)":      "",
            "Insulation (kV)": "",
            "Route Length (m)":"",
            "Installation":    "",
            "Notes":           "",
        })
    return pd.DataFrame(rows)


# ═════════════════════════════════════════════════════════════════════════════
# ⑥  EXCEL EXPORT  (xlsxwriter with formatting)
# ═════════════════════════════════════════════════════════════════════════════

def export_to_excel(
    df_conn:   pd.DataFrame,
    df_breaker:pd.DataFrame,
    df_load:   pd.DataFrame,
    df_feeder: pd.DataFrame,
    df_raw:    pd.DataFrame,
) -> bytes:
    """
    Write all four sheets + a raw-data sheet into an in-memory XLSX buffer.
    Returns the bytes for Streamlit download.
    """
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="xlsxwriter") as writer:
        wb = writer.book

        # ── shared formats ──────────────────────────────────────────────────
        hdr_fmt = wb.add_format({
            "bold": True, "bg_color": "#1a1a2e", "font_color": "#f0a500",
            "border": 1, "align": "center", "valign": "vcenter",
            "font_name": "Consolas", "font_size": 10,
        })
        cell_fmt = wb.add_format({
            "border": 1, "font_name": "Calibri", "font_size": 9,
            "valign": "vcenter", "bg_color": "#0f172a", "font_color": "#e2e8f0",
        })
        title_fmt = wb.add_format({
            "bold": True, "font_size": 14, "font_color": "#f0a500",
            "font_name": "Calibri", "align": "left",
        })
        meta_fmt = wb.add_format({
            "font_size": 9, "font_color": "#94a3b8", "font_name": "Consolas",
        })
        source_fmt = wb.add_format({
            "border": 1, "font_name": "Calibri", "font_size": 9,
            "valign": "vcenter", "bg_color": "#1a2a1a", "font_color": "#4ade80",
        })
        panel_fmt = wb.add_format({
            "border": 1, "font_name": "Calibri", "font_size": 9,
            "valign": "vcenter", "bg_color": "#1a1a2a", "font_color": "#60a5fa",
        })
        load_fmt = wb.add_format({
            "border": 1, "font_name": "Calibri", "font_size": 9,
            "valign": "vcenter", "bg_color": "#2a1a0a", "font_color": "#fbbf24",
        })

        def write_sheet(sheet_name, df, col_widths=None, type_col=None):
            """Helper: write a DataFrame to a sheet with formatting."""
            df.to_excel(writer, sheet_name=sheet_name, index=False, startrow=3)
            ws = writer.sheets[sheet_name]

            # title block
            ws.write(0, 0, f"■  {sheet_name}", title_fmt)
            ws.write(1, 0,
                f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}  |  "
                f"Tool: Breaker Settings Skeleton Generator", meta_fmt)

            # header row (row index 3 in Excel = row 4 visual)
            for ci, col in enumerate(df.columns):
                ws.write(3, ci, col, hdr_fmt)

            # data rows
            for ri, (_, row) in enumerate(df.iterrows()):
                actual_row = ri + 4          # offset by title rows
                for ci, val in enumerate(row.items()):
                    col_name, cell_val = val
                    # choose colour by node type if this is the type column
                    if type_col and col_name == type_col:
                        fmt = (source_fmt if str(cell_val) == "SOURCE"
                               else panel_fmt if str(cell_val) == "PANEL"
                               else load_fmt if str(cell_val) == "LOAD"
                               else cell_fmt)
                    else:
                        fmt = cell_fmt
                    ws.write(actual_row, ci, str(cell_val) if pd.notna(cell_val) else "", fmt)

            ws.set_row(3, 18)   # header row height

            # column widths
            default_widths = [max(len(str(c)), 14) for c in df.columns]
            widths = col_widths if col_widths else default_widths
            for ci, w in enumerate(widths):
                ws.set_column(ci, ci, w)

            ws.freeze_panes(4, 0)  # freeze header

        # ── Sheet 1: Panel Connectivity ──────────────────────────────────────
        write_sheet("Panel Connectivity", df_conn,
                    col_widths=[28, 10, 14, 32, 14, 40], type_col="Type")

        # ── Sheet 2: Breaker Settings Skeleton ───────────────────────────────
        write_sheet("Breaker Settings Skeleton", df_breaker,
                    col_widths=[6, 24, 24, 16, 14, 16, 14, 16, 18, 18, 16, 14, 24])

        # ── Sheet 3: Load List ───────────────────────────────────────────────
        write_sheet("Load List", df_load,
                    col_widths=[6, 28, 24, 14, 10, 10, 12, 16, 14, 24])

        # ── Sheet 4: Feeder List ─────────────────────────────────────────────
        write_sheet("Feeder List", df_feeder,
                    col_widths=[6, 24, 24, 16, 14, 12, 12, 14, 16, 14, 24])

        # ── Sheet 5: Cleaned Raw Data ────────────────────────────────────────
        write_sheet("Cleaned Raw Data", df_raw, col_widths=[32, 32])

    buf.seek(0)
    return buf.read()


# ═════════════════════════════════════════════════════════════════════════════
# ⑦  NETWORK TOPOLOGY DIAGRAM
# ═════════════════════════════════════════════════════════════════════════════

def _hierarchical_layout(G: nx.DiGraph, classification: dict) -> dict:
    """
    Compute a top-down hierarchical layout using BFS levels.
    Sources → level 0, their neighbours → level 1, etc.
    Within each level nodes are spread evenly on the x-axis.
    Falls back to spring_layout if graph is empty.
    """
    if len(G.nodes) == 0:
        return {}

    # ── assign levels via BFS from source nodes ───────────────────────────
    sources = [n for n, t in classification.items() if t == "SOURCE"]
    if not sources:
        # no true source; pick nodes with no in-edges
        sources = [n for n in G.nodes if G.in_degree(n) == 0]
    if not sources:
        sources = list(G.nodes)[:1]

    level_map: dict[str, int] = {}
    queue = list(sources)
    for s in sources:
        level_map[s] = 0

    while queue:
        node = queue.pop(0)
        lvl  = level_map[node]
        for nbr in G.successors(node):
            if nbr not in level_map:
                level_map[nbr] = lvl + 1
                queue.append(nbr)

    # nodes not reached by BFS (disconnected) get max_level + 1
    max_lvl = max(level_map.values(), default=0)
    for n in G.nodes:
        if n not in level_map:
            level_map[n] = max_lvl + 1

    # ── group by level ────────────────────────────────────────────────────
    levels: dict[int, list] = {}
    for node, lvl in level_map.items():
        levels.setdefault(lvl, []).append(node)

    # sort within level by name for reproducibility
    for lvl in levels:
        levels[lvl] = sorted(levels[lvl])

    # ── assign (x, y) positions ───────────────────────────────────────────
    pos: dict[str, tuple] = {}
    max_width = max(len(nodes) for nodes in levels.values())
    x_scale   = max(3.0, max_width * 0.8)

    for lvl, nodes in levels.items():
        n = len(nodes)
        for i, node in enumerate(nodes):
            x = (i - (n - 1) / 2) * (x_scale / max(n, 1)) * 2.5
            y = -lvl * 2.5          # negative so level 0 is at top
            pos[node] = (x, y)

    return pos


def draw_network_graph(
    G: nx.DiGraph,
    classification: dict,
    title: str = "Network Topology Block Diagram",
) -> plt.Figure:
    """
    Draw a styled directed network graph and return the matplotlib Figure.

    Colour scheme:
        SOURCE  → #3fb950 (green)
        PANEL   → #58a6ff (blue)
        LOAD    → #d29922 (gold / orange)
    """
    if len(G.nodes) == 0:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.text(0.5, 0.5, "No nodes to display", ha="center", va="center",
                color="white", fontsize=14)
        ax.set_facecolor("#0d1117")
        fig.patch.set_facecolor("#0d1117")
        return fig

    # ── layout ────────────────────────────────────────────────────────────
    pos = _hierarchical_layout(G, classification)

    # ── figure sizing ─────────────────────────────────────────────────────
    n_nodes  = len(G.nodes)
    fig_w    = max(14, n_nodes * 1.2)
    fig_h    = max(8,  n_nodes * 0.7)
    fig, ax  = plt.subplots(figsize=(fig_w, fig_h))
    ax.set_facecolor("#0d1117")
    fig.patch.set_facecolor("#0d1117")
    ax.axis("off")

    # ── colour maps ───────────────────────────────────────────────────────
    COLOR = {
        "SOURCE": "#3fb950",
        "PANEL":  "#58a6ff",
        "LOAD":   "#d29922",
    }
    NODE_OUTLINE = {
        "SOURCE": "#238636",
        "PANEL":  "#1f6feb",
        "LOAD":   "#9e6a03",
    }
    BG_NODE = {
        "SOURCE": "#1a3a2a",
        "PANEL":  "#1a2a3a",
        "LOAD":   "#3a2a1a",
    }

    node_colors   = [COLOR.get(classification.get(n, "LOAD"), "#888") for n in G.nodes]
    node_edgecolors = [NODE_OUTLINE.get(classification.get(n, "LOAD"), "#555") for n in G.nodes]
    node_facecolors = [BG_NODE.get(classification.get(n, "LOAD"), "#222") for n in G.nodes]

    # ── node sizes (SOURCE > PANEL > LOAD) ───────────────────────────────
    size_map = {"SOURCE": 4800, "PANEL": 3600, "LOAD": 2400}
    node_sizes = [size_map.get(classification.get(n, "LOAD"), 2400) for n in G.nodes]

    # ── draw edges first (behind nodes) ───────────────────────────────────
    nx.draw_networkx_edges(
        G, pos, ax=ax,
        edge_color="#30363d",
        arrows=True,
        arrowstyle="-|>",
        arrowsize=18,
        width=1.8,
        connectionstyle="arc3,rad=0.05",
        node_size=4000,               # used for arrow endpoint offset
        min_source_margin=20,
        min_target_margin=20,
    )

    # ── draw nodes ────────────────────────────────────────────────────────
    nx.draw_networkx_nodes(
        G, pos, ax=ax,
        node_size=node_sizes,
        node_color=node_facecolors,
        edgecolors=node_colors,
        linewidths=2.2,
        node_shape="s",               # square = block diagram feel
    )

    # ── draw labels ───────────────────────────────────────────────────────
    # Wrap long names
    def wrap_label(name: str, width: int = 14) -> str:
        words = name.split()
        lines, cur = [], ""
        for w in words:
            if len(cur) + len(w) + 1 <= width:
                cur = f"{cur} {w}".strip()
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return "\n".join(lines)

    label_dict = {n: wrap_label(n) for n in G.nodes}
    label_colors = {n: COLOR.get(classification.get(n, "LOAD"), "#ccc") for n in G.nodes}

    for node, (x, y) in pos.items():
        ax.text(
            x, y,
            label_dict[node],
            fontsize=7.5,
            ha="center", va="center",
            color=label_colors[node],
            fontfamily="monospace",
            fontweight="bold",
            zorder=5,
            multialignment="center",
        )

    # ── edge labels (feeder index) ────────────────────────────────────────
    edge_labels = {(u, v): f"F{d['feeder_id']}" for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(
        G, pos, edge_labels=edge_labels, ax=ax,
        font_size=6, font_color="#6e7681",
        bbox=dict(boxstyle="round,pad=0.2", fc="#161b22", ec="none", alpha=0.8),
    )

    # ── legend ────────────────────────────────────────────────────────────
    legend_patches = [
        mpatches.Patch(facecolor="#1a3a2a", edgecolor="#3fb950",
                       label="SOURCE (Generator / Utility)"),
        mpatches.Patch(facecolor="#1a2a3a", edgecolor="#58a6ff",
                       label="PANEL (Switchboard / MCC / DB)"),
        mpatches.Patch(facecolor="#3a2a1a", edgecolor="#d29922",
                       label="LOAD (End Device)"),
    ]
    ax.legend(
        handles=legend_patches,
        loc="lower left",
        framealpha=0.85,
        facecolor="#161b22",
        edgecolor="#30363d",
        labelcolor="white",
        fontsize=8,
        title="Node Classification",
        title_fontsize=8,
    )

    # ── title ─────────────────────────────────────────────────────────────
    ax.set_title(
        title,
        color="#f0a500",
        fontsize=13,
        fontweight="bold",
        fontfamily="monospace",
        pad=16,
    )

    plt.tight_layout(pad=1.5)
    return fig


def fig_to_png_bytes(fig: plt.Figure) -> bytes:
    """Export a matplotlib Figure to PNG bytes for download."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=180, bbox_inches="tight",
                facecolor="#0d1117")
    buf.seek(0)
    return buf.read()


# ═════════════════════════════════════════════════════════════════════════════
# ⑧  STREAMLIT UI
# ═════════════════════════════════════════════════════════════════════════════

def main():
    # ── Hero Banner ───────────────────────────────────────────────────────
    st.markdown("""
    <div class="hero-banner">
        <div class="hero-title">⚡ Breaker Settings Skeleton Generator</div>
        <div class="hero-sub">
            CABLE SCHEDULE PROCESSOR  ·  NETWORK TOPOLOGY VIEWER  ·  EXCEL EXPORT
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Sidebar ───────────────────────────────────────────────────────────
    with st.sidebar:
        st.markdown("### ⚙ Processing Options")
        remove_dupes = st.checkbox("Remove duplicate rows", value=True)
        show_raw     = st.checkbox("Show cleaned raw data table", value=True)
        show_conn    = st.checkbox("Show connectivity table", value=True)
        diagram_dpi  = st.slider("Diagram export DPI", 72, 300, 180, step=36)

        st.markdown("---")
        st.markdown("### 📖 How to Use")
        st.info(
            "1. Upload an Excel file with **From** and **To** columns.\n"
            "2. Click **Process File**.\n"
            "3. Review the diagram and tables.\n"
            "4. Download the Excel report and/or diagram PNG."
        )
        st.markdown("---")
        st.markdown("### 🏷 Node Legend")
        st.markdown("""
        <div class="legend-row">
            <span class="pill pill-green">SOURCE</span>
            <span class="pill pill-blue">PANEL</span>
            <span class="pill pill-orange">LOAD</span>
        </div>
        """, unsafe_allow_html=True)
        st.caption("SOURCE = in From only | PANEL = in both | LOAD = in To only")

    # ── File Upload ───────────────────────────────────────────────────────
    st.markdown('<div class="section-header">① Upload Cable Schedule</div>',
                unsafe_allow_html=True)

    uploaded = st.file_uploader(
        "Drop your Excel file here (.xlsx)",
        type=["xlsx"],
        help="The file must contain at minimum a 'From' and a 'To' column.",
    )

    if uploaded is None:
        st.markdown("""
        <div class="info-box">
        ⓘ  No file uploaded yet.  Accepted format: <strong>.xlsx</strong>
        with columns named <strong>From</strong> and <strong>To</strong>
        (case-insensitive, extra columns are ignored).
        </div>
        """, unsafe_allow_html=True)

        # ── Demo sample ───────────────────────────────────────────────────
        with st.expander("📋 Show expected format / generate demo file"):
            demo = pd.DataFrame({
                "From": ["GEN-1", "GEN-1", "MSB-A", "MSB-A", "DB-L1", "DB-L2",
                         "MSB-B", "MSB-B", "MSB-B"],
                "To":   ["MSB-A", "MSB-B", "DB-L1", "DB-L2", "LIGHT-PANEL-1",
                          "UPS-1", "MCC-1", "DB-L3", "EMERG-PANEL"],
            })
            st.dataframe(demo, use_container_width=True)
            # Download demo
            demo_buf = io.BytesIO()
            with pd.ExcelWriter(demo_buf, engine="xlsxwriter") as w:
                demo.to_excel(w, index=False, sheet_name="Cable Schedule")
            demo_buf.seek(0)
            st.download_button(
                "⬇ Download Demo Excel",
                data=demo_buf.read(),
                file_name="demo_cable_schedule.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        return

    # ── Process Button ────────────────────────────────────────────────────
    st.markdown('<div class="section-header">② Process</div>',
                unsafe_allow_html=True)
    process_btn = st.button("⚡  Process File", use_container_width=False)

    if not process_btn:
        st.caption("Click the button above to start processing.")
        return

    # ─────────────────────────────────────────────────────────────────────
    # MAIN PROCESSING PIPELINE
    # ─────────────────────────────────────────────────────────────────────
    with st.spinner("🔄  Reading and cleaning data …"):
        try:
            raw_df = pd.read_excel(uploaded)
        except Exception as exc:
            st.error(f"❌  Could not read Excel file: {exc}")
            return

        try:
            clean_df = clean_data(raw_df, remove_duplicates=remove_dupes)
        except ValueError as exc:
            st.error(f"❌  Column detection failed: {exc}")
            return

    if clean_df.empty:
        st.error("❌  No valid rows remain after cleaning. Check your data.")
        return

    with st.spinner("🔄  Classifying nodes and building graph …"):
        classification = classify_nodes(clean_df)
        outgoing, incoming = build_connectivity(clean_df)
        G = build_graph(clean_df, classification)

    # ── Node count metrics ────────────────────────────────────────────────
    n_source  = sum(1 for t in classification.values() if t == "SOURCE")
    n_panel   = sum(1 for t in classification.values() if t == "PANEL")
    n_load    = sum(1 for t in classification.values() if t == "LOAD")
    n_feeders = len(clean_df)
    n_total   = len(classification)

    st.markdown('<div class="section-header">③ Summary</div>',
                unsafe_allow_html=True)
    st.markdown(f"""
    <div class="metric-row">
        <div class="metric-card">
            <div class="metric-val">{n_total}</div>
            <div class="metric-lbl">Total Nodes</div>
        </div>
        <div class="metric-card">
            <div class="metric-val" style="color:#3fb950">{n_source}</div>
            <div class="metric-lbl">Sources</div>
        </div>
        <div class="metric-card">
            <div class="metric-val" style="color:#58a6ff">{n_panel}</div>
            <div class="metric-lbl">Panels</div>
        </div>
        <div class="metric-card">
            <div class="metric-val" style="color:#d29922">{n_load}</div>
            <div class="metric-lbl">Loads</div>
        </div>
        <div class="metric-card">
            <div class="metric-val" style="color:#f0a500">{n_feeders}</div>
            <div class="metric-lbl">Feeders</div>
        </div>
        <div class="metric-card">
            <div class="metric-val">{len(raw_df)}</div>
            <div class="metric-lbl">Raw Rows</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Data previews ─────────────────────────────────────────────────────
    if show_raw:
        st.markdown('<div class="section-header">④ Cleaned Data Preview</div>',
                    unsafe_allow_html=True)
        st.dataframe(clean_df, use_container_width=True, height=220)

    if show_conn:
        st.markdown('<div class="section-header">⑤ Panel Connectivity Table</div>',
                    unsafe_allow_html=True)
        df_conn = generate_connectivity_sheet(clean_df, outgoing, incoming, classification)
        st.dataframe(df_conn, use_container_width=True, height=280)

    # ── Network Diagram ───────────────────────────────────────────────────
    st.markdown('<div class="section-header">⑥ Network Topology Block Diagram</div>',
                unsafe_allow_html=True)

    st.markdown("""
    <div class="legend-row">
        <span class="pill pill-green">■ SOURCE</span>
        <span class="pill pill-blue">■ PANEL</span>
        <span class="pill pill-orange">■ LOAD</span>
        <span style="color:#6e7681; font-family:monospace; font-size:0.75rem; align-self:center;">
            ← F1, F2 … = feeder index</span>
    </div>
    """, unsafe_allow_html=True)

    with st.spinner("🎨  Rendering topology diagram …"):
        fig = draw_network_graph(G, classification)

    st.markdown('<div class="diagram-container">', unsafe_allow_html=True)
    st.pyplot(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # ── Build Excel output ────────────────────────────────────────────────
    st.markdown('<div class="section-header">⑦ Download Outputs</div>',
                unsafe_allow_html=True)

    with st.spinner("📦  Building Excel workbook …"):
        df_conn    = generate_connectivity_sheet(clean_df, outgoing, incoming, classification)
        df_breaker = generate_breaker_sheet(clean_df, outgoing)
        df_load    = generate_load_sheet(classification, incoming)
        df_feeder  = generate_feeder_sheet(clean_df)
        excel_bytes = export_to_excel(df_conn, df_breaker, df_load, df_feeder, clean_df)

    png_bytes = fig_to_png_bytes(fig)

    col1, col2, col3 = st.columns([2, 2, 3])
    with col1:
        st.download_button(
            label="⬇ Download Excel Report",
            data=excel_bytes,
            file_name=f"breaker_skeleton_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    with col2:
        st.download_button(
            label="⬇ Download Diagram PNG",
            data=png_bytes,
            file_name=f"topology_{datetime.now().strftime('%Y%m%d_%H%M')}.png",
            mime="image/png",
        )
    with col3:
        st.caption(
            f"Excel: {len(excel_bytes)//1024} KB  ·  "
            f"PNG: {len(png_bytes)//1024} KB  ·  "
            f"Generated {datetime.now().strftime('%H:%M:%S')}"
        )

    # ── Per-sheet previews inside expanders ───────────────────────────────
    st.markdown('<div class="section-header">⑧ Sheet Previews</div>',
                unsafe_allow_html=True)

    sheets = {
        "📋 Breaker Settings Skeleton": df_breaker,
        "📦 Load List":                 df_load,
        "🔌 Feeder / Cable List":       df_feeder,
    }
    for label, df in sheets.items():
        with st.expander(label, expanded=False):
            st.dataframe(df, use_container_width=True, height=220)

    # ── Footer ────────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown(
        '<p style="font-family:monospace; font-size:0.72rem; color:#484f58; text-align:center;">'
        "Breaker Settings Skeleton Generator  ·  For structural reference only  ·  "
        "All protection settings must be verified by a qualified engineer."
        "</p>",
        unsafe_allow_html=True,
    )

    plt.close("all")   # free memory


# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    main()
