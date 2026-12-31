"""Colours, page style and number cards of the dashboard."""
import math

import streamlit as st

# Main colours
GREEN = "#107c0f"
DARK_GREEN = "#083f06"
SEA_GREEN = "#529d76"
PALE_GREEN = "#c5e1b0"
GOLD = "#aa893c"
TEXT = "#1d3a1d"
GREY = "#5f6f62"
LINE_GREY = "#e3ebe4"

# Gold is used for risk: declined loans and reasons that raise the risk
DECISION_COLOURS = {"Approve": GREEN, "Review": PALE_GREEN, "Decline": GOLD}

# The plant at the bottom of the side menu: stems and leaves
PLANT_PICTURE = (
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 190 230'>"
    "<g fill='none' stroke='%23419a40' stroke-width='4' stroke-linecap='round'>"
    "<path d='M82 230 C84 170 66 120 30 96'/><path d='M82 200 C84 140 96 90 74 44 C66 26 44 26 42 44 C41 54 52 57 56 49'/>"
    "<path d='M83 190 C98 150 128 140 146 118 C156 104 144 92 134 101'/><path d='M84 226 C104 200 140 188 188 206'/>"
    "<path d='M80 216 C62 188 34 178 12 186'/></g><g fill='%23419a40'>"
    "<path d='M30 96 C8 98 4 80 8 66 C26 70 34 80 30 96Z'/><path d='M50 112 C40 128 22 126 12 118 C24 104 38 102 50 112Z'/>"
    "<path d='M90 108 C108 104 112 88 108 74 C92 80 86 92 90 108Z'/><path d='M84 78 C68 82 56 74 52 62 C68 58 80 64 84 78Z'/>"
    "<path d='M74 44 C70 26 80 14 94 10 C98 26 90 40 74 44Z'/><path d='M120 142 C120 122 134 116 148 118 C148 134 138 144 120 142Z'/>"
    "<path d='M118 146 C134 146 142 156 142 168 C126 170 118 160 118 146Z'/><path d='M12 186 C2 176 2 164 8 156 C20 162 20 176 12 186Z'/>"
    "<path d='M48 182 C40 168 46 156 58 152 C64 166 60 178 48 182Z'/><path d='M44 184 C36 198 24 200 14 198 C20 184 32 180 44 184Z'/>"
    "<path d='M150 194 C146 178 156 168 168 166 C172 180 164 192 150 194Z'/><path d='M96 172 C94 158 102 150 112 148 C116 160 108 170 96 172Z'/>"
    "</g></svg>"
)

PAGE_STYLE = """
<style>
/* ---------- Page ---------- */
[data-testid="stHeader"] { background: transparent; height: 2.2rem; }
[data-testid="stToolbarActions"] { display: none; }
[data-testid="stMainBlockContainer"] { padding: 0.8rem 1.2rem 0.6rem 1.4rem; max-width: 100%; }
[data-testid="stMain"] [data-testid="stVerticalBlock"] { gap: 0.75rem; }
[data-testid="stMain"] [data-testid="stHorizontalBlock"] { gap: 0.8rem; }
[data-testid="stMain"] [data-testid="stMarkdownContainer"] { margin-bottom: 0; }
.page-title { font-size: 27px; font-weight: 700; color: #107c0f; line-height: 1.15; letter-spacing: 0.8px; }
.page-note { font-size: 13.5px; color: #2c3a2e; }

/* ---------- Side menu ---------- */
[data-testid="stSidebar"] { width: 206px !important; min-width: 206px !important; background: #ecf5f0; border: 0; }
[data-testid="stSidebar"] > div:first-child { margin: 6px 0 6px 6px; width: 200px !important; height: calc(100% - 12px); border-radius: 26px; background: #107c0f PLANT no-repeat left 0 bottom 6px / 185px auto; overflow: hidden; }
[data-testid="stSidebarContent"] { overflow: hidden !important; padding: 0; scrollbar-gutter: auto !important; }
[data-testid="stSidebarUserContent"] { padding: 0 !important; margin: 0 !important; width: 200px !important; }
[data-testid="stSidebarResizeHandle"], [data-testid="stSidebar"] > div:nth-child(2) { display: none; }
[data-testid="stSidebarHeader"] { height: 1.7rem; padding: 0.3rem 0.8rem; }
[data-testid="stSidebarHeader"] * { color: white; }
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: 0.4rem; }
.logo { width: 58px; height: 58px; border-radius: 50%; background: white; margin: 0 auto 9px auto; display: flex; align-items: center; justify-content: center; box-shadow: 0 4px 8px #0006; }
.logo .icon { font-size: 34px; color: #107c0f; }
.app-name { color: white; font-weight: 700; font-size: 15px; letter-spacing: 0.4px; text-align: center; line-height: 1.25; }
.author { color: #d6ecd5; font-size: 11px; text-align: center; margin: 3px 0 12px 0; }

/* The chosen page looks cut out of the green menu */
[data-testid="stSidebar"] .stRadio, [data-testid="stSidebar"] .stRadio > div, [data-testid="stSidebar"] .st-key-page, [data-testid="stSidebar"] [data-testid="stVerticalBlock"] { width: 100% !important; }
[data-testid="stSidebar"] [role="radiogroup"] { gap: 1px; padding-left: 10px; width: 100%; }
[data-testid="stSidebar"] [role="radiogroup"] > div { width: 100%; }
[data-testid="stSidebar"] [role="radiogroup"] label { position: relative; width: 100%; margin: 0; padding: 9px 6px 9px 20px; border: 0; border-radius: 21px 0 0 21px; cursor: pointer; white-space: nowrap; overflow: visible; }
[data-testid="stSidebar"] [role="radiogroup"] label > div > div:first-child { display: none; }
[data-testid="stSidebar"] [role="radiogroup"] label p { color: white; font-size: 14px; letter-spacing: 0.3px; }
[data-testid="stSidebar"] [role="radiogroup"] label:not(:has(input:checked)):hover { background: #ffffff22; }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) { background: #ecf5f0; z-index: 1; }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p { color: #107c0f; font-weight: 700; }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked)::before,
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked)::after { content: ""; position: absolute; right: 0; width: 20px; height: 20px; pointer-events: none; }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked)::before { top: -20px; background: radial-gradient(circle at 0 0, transparent 19.5px, #ecf5f0 20px); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked)::after { bottom: -20px; background: radial-gradient(circle at 0 100%, transparent 19.5px, #ecf5f0 20px); }
[data-testid="stSidebar"] [role="radiogroup"] label:not(:has(input:checked)):has(input:focus-visible) p { text-decoration: underline; }

/* ---------- Number cards ---------- */
.icon { font-family: "Material Symbols Rounded"; font-weight: normal; line-height: 1; font-feature-settings: "liga"; }
.card { position: relative; border-radius: 11px; background: white; padding: 11px 15px; min-height: 96px; box-shadow: 0 4px 7px #0b2e0b40; }
.card .name { font-size: 13px; font-weight: 700; color: #1d3a1d; letter-spacing: 0.7px; padding-right: 40px; line-height: 1.25; }
.card .value { font-size: 23px; font-weight: 400; color: #107c0f; line-height: 1.35; white-space: nowrap; }
.card .note { font-size: 11px; color: #66736a; line-height: 1.3; }
.card .badge { position: absolute; top: 10px; right: 11px; width: 35px; height: 35px; border-radius: 50%; background: #107c0f; display: flex; align-items: center; justify-content: center; box-shadow: 0 4px 6px #0005; }
.card .badge .icon { font-size: 21px; color: white; }
.card.dark { background: linear-gradient(180deg, #0c790a 0%, #083f06 100%); box-shadow: 0 4px 8px #0b2e0b66; }
.card.dark .name, .card.dark .value { color: white; }
.card.dark .value { font-size: 28px; }
.card.dark .note { color: #cfe6cd; }
.card.dark .badge { background: white; }
.card.dark .badge .icon { color: #107c0f; }
.card.tall { height: calc((CHART_HEIGHT - 0.75rem) / 2); min-height: 109px; display: flex; flex-direction: column; justify-content: center; }

/* ---------- White boxes with a chart ---------- */
[class*="st-key-box_"] { background: white; border-radius: 11px; box-shadow: 0 4px 7px #0b2e0b40; padding: 9px 12px 5px 12px; gap: 0.1rem !important; }
/* Two rows of charts fill the rest of the screen height */
[class*="st-key-box_"]:not([class*="st-key-box_text"]) { flex: none !important; height: CHART_HEIGHT !important; min-height: 230px !important; overflow: hidden; }
[class*="st-key-box_"]:not([class*="st-key-box_text"]) > [data-testid="stElementContainer"]:last-child { flex: 1 1 0 !important; min-height: 0; }
[class*="st-key-box_"]:not([class*="st-key-box_text"]) [data-testid="stFullScreenFrame"], [class*="st-key-box_"]:not([class*="st-key-box_text"]) [data-testid="stPlotlyChart"] { height: 100%; }
.box-title { font-size: 13px; font-weight: 700; color: #1d3a1d; letter-spacing: 0.5px; line-height: 1.3; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.box-title span { font-weight: 400; color: #66736a; font-size: 11px; letter-spacing: 0; margin-left: 6px; }
[class*="st-key-box_text"] p, [class*="st-key-box_text"] li { font-size: 13px; line-height: 1.45; }
[class*="st-key-box_text"] ul { margin-bottom: 0; }
[class*="st-key-box_text"] { gap: 0.4rem !important; }

/* The ring is a picture that we draw ourselves */
.ring-box { position: relative; height: calc(CHART_HEIGHT - 40px); min-height: 190px; }
.ring-box svg { position: absolute; left: 0; top: 2px; height: calc(100% - 4px); max-width: 74%; }
.ring-legend { position: absolute; right: 0; top: 0; font-size: 10.5px; color: #2c3a2e; text-align: right; line-height: 2; }
.ring-legend i { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-left: 7px; }
.ring-top { position: absolute; right: 0; bottom: 4px; text-align: right; font-size: 11px; color: #66736a; line-height: 1.25; }
.ring-top b { display: block; font-size: 17px; font-weight: 400; color: #107c0f; }

[data-testid="stAlertContainer"] { background: #e2f1dc; color: #1d3a1d; }

/* ---------- Right panel ---------- */
[class*="st-key-panel_"] { border: 1.3px solid #3f8f3f; border-radius: 17px; padding: 12px 13px; gap: 0.3rem !important; background: transparent; }
[class*="st-key-panel_"]:has(.pill) { margin-top: 13px; padding-top: 0; }
[class*="st-key-panel_"] [data-testid="stHorizontalBlock"] { gap: 0.4rem; align-items: center; flex-wrap: nowrap; }
[class*="st-key-panel_"] [data-testid="stColumn"] { min-width: 0; }
.pill { background: #137a10; color: white; font-weight: 500; font-size: 13.5px; letter-spacing: 0.2px; text-align: center; border-radius: 17px; padding: 6px 10px; width: 66%; margin: -16px auto 4px auto; box-shadow: 0 4px 7px #0b2e0b55; }
.filter-name { font-size: 12px; color: #1d3a1d; line-height: 1.15; }
[class*="st-key-panel_"] label p { font-size: 12px; }
[class*="st-key-panel_"] [role="group"] { border-radius: 2px !important; background: white; }
[class*="st-key-panel_measure"] [data-testid="stSelectbox"] [role="group"], [class*="st-key-panel_filters"] [data-testid="stMultiSelect"] [role="group"] { min-height: 27px; padding-top: 0; padding-bottom: 0; border: 0; border-left: 1.5px solid #51604f; border-top: 1.5px solid #51604f; box-shadow: inset 0 0 0 0.5px #d5ddd5; }
[class*="st-key-panel_measure"] input { color: #107c0f; font-weight: 700; }
[class*="st-key-panel_filters"] [data-testid="stMultiSelect"] [role="group"] * { font-size: 12px; }
[class*="st-key-panel_filters"] [data-testid="stMultiSelectTagsContainer"] { padding-top: 1px; padding-bottom: 1px; min-height: 25px; }
[class*="st-key-panel_filters"] [data-testid="stMultiSelect"] input { min-height: 21px; height: 21px; padding-top: 0; padding-bottom: 0; }
[class*="st-key-panel_"] [data-testid="stCaptionContainer"] p { font-size: 11px; }
[class*="st-key-panel_"] button { min-height: 30px; }
[data-testid="stMain"] button[kind^="primary"] { border-radius: 16px; }
.list-row { display: flex; gap: 8px; font-size: 12px; border-bottom: 1.2px solid #8fbd8f; padding: 3px 1px; line-height: 1.25; }
.list-row b { font-weight: 400; min-width: 42px; }
.list-row .right { margin-left: auto; white-space: nowrap; color: #66736a; }

/* When the menu is closed, its button needs space */
[data-testid="stExpandSidebarButton"] * { color: #107c0f; }
.stApp:has([data-testid="stExpandSidebarButton"]) [data-testid="stMainBlockContainer"] { padding-left: 3.2rem; }
@media (max-width: 767px) { .stApp [data-testid="stMainBlockContainer"], .stApp:has([data-testid="stExpandSidebarButton"]) [data-testid="stMainBlockContainer"] { padding: 2.4rem 1.2rem 1rem 1.2rem; } }
@media (max-width: 640px) {
    [class*="st-key-box_"]:not([class*="st-key-box_text"]) { height: 290px !important; }
    .ring-box { height: 250px; }
    .card.tall { height: auto; min-height: 96px; }
    .st-key-box_loan_reason_grade .bartext { font-size: 7.5px !important; }
}

@media (max-width: 1500px) and (min-width: 641px) { .card .value { font-size: 21px; } .card.dark .value { font-size: 25px; } }
</style>
"""

# Height of one chart box: half of the screen without the title and the cards
CHART_HEIGHT = "calc((100vh - 222px) / 2)"


def show_style():
    """Send the style to the page."""
    style = PAGE_STYLE.replace("CHART_HEIGHT", CHART_HEIGHT)
    style = style.replace("PLANT", f'url("data:image/svg+xml,{PLANT_PICTURE}")')
    st.markdown(style, unsafe_allow_html=True)


def show_title(title, note):
    """Show the big page title and one line below it."""
    st.markdown(
        f'<div class="page-title">{title}</div><div class="page-note">{note}</div>',
        unsafe_allow_html=True,
    )


def show_card(card, look=""):
    """Show one number card. A card is a dictionary: name, value, note, icon.

    look: "dark" is the big green card, "tall" is the card next to a chart.
    """
    card_class = "card " + look
    st.markdown(
        f"""<div class="{card_class}">
        <div class="badge"><span class="icon">{card["icon"]}</span></div>
        <div class="name">{card["name"]}</div>
        <div class="value">{card["value"]}</div>
        <div class="note">{card["note"]}</div>
        </div>""",
        unsafe_allow_html=True,
    )


def show_box_title(title, note=""):
    """Show the title of a white box."""
    st.markdown(f'<div class="box-title">{title}<span>{note}</span></div>', unsafe_allow_html=True)


def make_arc(start_share, end_share, colour, hover_text):
    """Return one part of the ring. Shares go from 0 to 1.

    A small part has flat ends, because round ends make it look bigger.
    """
    line_end = "round" if end_share - start_share > 0.05 else "butt"
    radius = 84
    start_angle = start_share * 2 * math.pi - math.pi / 2
    end_angle = end_share * 2 * math.pi - math.pi / 2
    start_x = 100 + radius * math.cos(start_angle)
    start_y = 100 + radius * math.sin(start_angle)
    end_x = 100 + radius * math.cos(end_angle)
    end_y = 100 + radius * math.sin(end_angle)
    is_long = 1 if end_share - start_share > 0.5 else 0
    return (
        f'<path d="M{start_x:.2f} {start_y:.2f} A{radius} {radius} 0 {is_long} 1 {end_x:.2f} {end_y:.2f}" '
        f'fill="none" stroke="{colour}" stroke-width="18" stroke-linecap="{line_end}"><title>{hover_text}</title></path>'
    )


def show_ring(names, values, colours, middle_text, corner_name, corner_note):
    """Draw a ring with a big number in the middle, a legend and a name in the corner."""
    total = sum(values)
    arcs = []
    small_bars = ""
    legend = ""
    start = 0
    for position, name in enumerate(names):
        share = values[position] / total
        hover_text = f"{name}: {values[position]:,} ({share * 100:.1f}%)"
        if share > 0:
            # A full circle needs a tiny gap, or the browser draws nothing
            arcs.append(make_arc(start, start + min(share, 0.9999), colours[position], hover_text))
        start += share

        # Small bars below the number
        bar_height = max(share * 26, 1.5)
        small_bars += f'<rect x="{84 + position * 11}" y="{152 - bar_height:.1f}" width="8" height="{bar_height:.1f}" fill="{colours[position]}"/>'
        legend += f'<div title="{hover_text}">{name}<i style="background:{colours[position]}"></i></div>'

    # The first part is the most important, so it is drawn last and stays on top
    arcs.reverse()
    st.markdown(
        f"""<div class="ring-box"><svg viewBox="0 0 200 200" role="img" aria-label="{corner_name} {middle_text}">{"".join(arcs)}
        <text x="100" y="114" text-anchor="middle" font-size="39" fill="{GREEN}">{middle_text}</text>{small_bars}</svg>
        <div class="ring-legend">{legend}</div>
        <div class="ring-top">{corner_note}<b>{corner_name}</b></div></div>""",
        unsafe_allow_html=True,
    )


def show_pill(text):
    """Show a rounded green heading on the border of the right panel."""
    st.markdown(f'<div class="pill">{text}</div>', unsafe_allow_html=True)


def show_list(rows):
    """Show a small list. Each row has a number, a name and a text on the right."""
    lines = ""
    for number, name, right_text in rows:
        lines += f'<div class="list-row"><b>{number}</b><span>{name}</span><span class="right">{right_text}</span></div>'
    st.markdown(lines, unsafe_allow_html=True)
