import random
import time
import streamlit as st

st.set_page_config(
    page_title="Cantors zweites Diagonalargument",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# =========================
# Konfiguration
# =========================
SEED = 7
DIGITS = [str(i) for i in range(10)]

ACCENT = "#7dd3fc"   # cyan
ACCENT2 = "#fbbf24"  # amber
BG = "#06111f"
TEXT = "#e5eef8"
MUTED = "#94a3b8"
GOOD = "#86efac"
BAD = "#f87171"
VIOLET = "#c084fc"
ROSE = "#fb7185"

# =========================
# Hilfsfunktionen
# =========================
def make_rows(n: int, seed: int | None = None):
    rng = random.Random(seed)
    rows = []
    for _ in range(n):
        rows.append([str(rng.randint(0, 9)) for _ in range(n)])
    return rows

def preset_rule_map(name: str):
    if name == "immer 7, außer 7→3":
        return {d: ("7" if d != "7" else "3") for d in DIGITS}
    elif name == "+1 mod 10":
        return {d: str((int(d) + 1) % 10) for d in DIGITS}
    elif name == "0→1, sonst 0":
        return {d: ("1" if d == "0" else "0") for d in DIGITS}
    else:
        return {d: ("7" if d != "7" else "3") for d in DIGITS}

def random_valid_rule_map():
    rng = random.Random()
    new_map = {}
    for d in DIGITS:
        choices = [x for x in DIGITS if x != d]
        new_map[d] = rng.choice(choices)
    return new_map

def rule_is_valid(rule_map):
    return all(rule_map[d] != d for d in DIGITS)

def anti_digit(d: str) -> str:
    return st.session_state.rule_map[d]

def extend_rows_by_one_digit(rows, seed=None):
    rng = random.Random(seed)
    extended = []
    for row in rows:
        new_row = row.copy()
        new_row.append(str(rng.randint(0, 9)))
        extended.append(new_row)
    return extended

def reset_all():
    n = st.session_state.n_value
    st.session_state.rows = make_rows(n, seed=SEED + st.session_state.reset_counter)
    st.session_state.step = 0
    st.session_state.constructed = []
    st.session_state.autoplay = False
    st.session_state.finished = False

    st.session_state.added_to_list = False
    st.session_state.round = 1

    st.session_state.rows_round2 = []
    st.session_state.rows_round2_extended = []
    st.session_state.step_round2 = 0
    st.session_state.constructed_round2 = []
    st.session_state.autoplay_round2 = False
    st.session_state.finished_round2 = False
    st.session_state.added_round2_to_list = False
    st.session_state.rows_after_round2 = []

def round1_target_len():
    return st.session_state.n_value

def round2_target_len():
    return st.session_state.n_value + 1

def get_active_rows_for_round(round_number: int):
    if round_number == 1:
        return st.session_state.rows
    else:
        return st.session_state.rows_round2_extended

def advance_one_round1():
    n = round1_target_len()
    if not rule_is_valid(st.session_state.rule_map):
        return
    if st.session_state.step < n:
        i = st.session_state.step
        d = st.session_state.rows[i][i]
        st.session_state.constructed.append(anti_digit(d))
        st.session_state.step += 1
        if st.session_state.step == n:
            st.session_state.finished = True
            st.session_state.autoplay = False

def add_constructed_to_list():
    if not st.session_state.finished or st.session_state.added_to_list:
        return
    new_row = st.session_state.constructed.copy()
    st.session_state.rows_round2 = st.session_state.rows + [new_row]
    st.session_state.added_to_list = True

def start_round2():
    if not st.session_state.added_to_list:
        return

    seed = SEED + st.session_state.reset_counter + 1000
    st.session_state.rows_round2_extended = extend_rows_by_one_digit(
        st.session_state.rows_round2,
        seed=seed
    )

    st.session_state.round = 2
    st.session_state.step_round2 = 0
    st.session_state.constructed_round2 = []
    st.session_state.autoplay = False
    st.session_state.autoplay_round2 = False
    st.session_state.finished_round2 = False
    st.session_state.added_round2_to_list = False
    st.session_state.rows_after_round2 = []

def advance_one_round2():
    target_len = round2_target_len()
    if not rule_is_valid(st.session_state.rule_map):
        return
    if st.session_state.step_round2 < target_len:
        rows_for_diag = get_active_rows_for_round(2)
        i = st.session_state.step_round2
        d = rows_for_diag[i][i]
        st.session_state.constructed_round2.append(anti_digit(d))
        st.session_state.step_round2 += 1
        if st.session_state.step_round2 == target_len:
            st.session_state.finished_round2 = True
            st.session_state.autoplay_round2 = False

def add_constructed_round2_to_list():
    if not st.session_state.finished_round2 or st.session_state.added_round2_to_list:
        return
    new_row = st.session_state.constructed_round2.copy()
    st.session_state.rows_after_round2 = st.session_state.rows_round2_extended + [new_row]
    st.session_state.added_round2_to_list = True

# =========================
# State initialisieren
# =========================
if "reset_counter" not in st.session_state:
    st.session_state.reset_counter = 0

if "n_value" not in st.session_state:
    st.session_state.n_value = 8

if "rows" not in st.session_state:
    st.session_state.rows = make_rows(st.session_state.n_value, seed=SEED)

if "step" not in st.session_state:
    st.session_state.step = 0

if "constructed" not in st.session_state:
    st.session_state.constructed = []

if "autoplay" not in st.session_state:
    st.session_state.autoplay = False

if "finished" not in st.session_state:
    st.session_state.finished = False

if "added_to_list" not in st.session_state:
    st.session_state.added_to_list = False

if "round" not in st.session_state:
    st.session_state.round = 1

if "rows_round2" not in st.session_state:
    st.session_state.rows_round2 = []

if "rows_round2_extended" not in st.session_state:
    st.session_state.rows_round2_extended = []

if "step_round2" not in st.session_state:
    st.session_state.step_round2 = 0

if "constructed_round2" not in st.session_state:
    st.session_state.constructed_round2 = []

if "autoplay_round2" not in st.session_state:
    st.session_state.autoplay_round2 = False

if "finished_round2" not in st.session_state:
    st.session_state.finished_round2 = False

if "added_round2_to_list" not in st.session_state:
    st.session_state.added_round2_to_list = False

if "rows_after_round2" not in st.session_state:
    st.session_state.rows_after_round2 = []

if "rule_mode" not in st.session_state:
    st.session_state.rule_mode = "Vordefiniert"

if "preset_rule" not in st.session_state:
    st.session_state.preset_rule = "immer 7, außer 7→3"

if "rule_map" not in st.session_state:
    st.session_state.rule_map = preset_rule_map(st.session_state.preset_rule)

for d in DIGITS:
    key = f"map_{d}"
    if key not in st.session_state:
        st.session_state[key] = st.session_state.rule_map[d]

# =========================
# Styling
# =========================
st.markdown(f"""
<style>
    .stApp {{
        background:
            radial-gradient(circle at top, #0a1b30 0%, {BG} 38%, #030814 100%);
        color: {TEXT};
    }}
    .block-container {{
        padding-top: 1.8rem;
        padding-bottom: 2rem;
        max-width: 1450px;
    }}
    .hero {{
        padding: 1.2rem 1.35rem 1.1rem 1.35rem;
        border-radius: 24px;
        background: linear-gradient(180deg, rgba(125,211,252,0.08), rgba(255,255,255,0.03));
        border: 1px solid rgba(255,255,255,0.08);
        box-shadow: 0 24px 60px rgba(0,0,0,0.25);
        margin-bottom: 1rem;
    }}
    .hero-title {{
        font-size: 2.1rem;
        font-weight: 700;
        margin-bottom: .35rem;
    }}
    .hero-sub {{
        color: {MUTED};
        font-size: 1.02rem;
        line-height: 1.5;
    }}
    .card {{
        background: linear-gradient(180deg, rgba(255,255,255,0.02), rgba(255,255,255,0.015));
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 24px;
        padding: 1.05rem 1.15rem;
        box-shadow: 0 22px 55px rgba(0,0,0,0.22);
        height: 100%;
    }}
    .section-title {{
        font-size: 1.15rem;
        font-weight: 700;
        margin-bottom: .8rem;
    }}
    .matrix-row {{
        display: flex;
        align-items: center;
        gap: .35rem;
        margin: .38rem 0;
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 1.45rem;
        color: {TEXT};
        white-space: nowrap;
    }}
    .row-label {{
        width: 2.8rem;
        color: {MUTED};
        text-align: right;
        margin-right: .25rem;
    }}
    .row-label.added1 {{
        color: {ACCENT};
        font-weight: 700;
    }}
    .row-label.added2 {{
        color: {ROSE};
        font-weight: 700;
    }}
    .digit {{
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 1.6rem;
        height: 2rem;
        border-radius: 10px;
        transition: all .25s ease;
    }}
    .digit.normal {{
        color: rgba(229,238,248,0.92);
        background: rgba(255,255,255,0.02);
    }}
    .digit.diag-past {{
        color: #001018;
        background: {ACCENT2};
        font-weight: 700;
        box-shadow: 0 0 0 1px rgba(255,255,255,0.06), 0 0 22px rgba(251,191,36,0.3);
    }}
    .digit.diag-now {{
        color: white;
        background: {BAD};
        font-weight: 800;
        transform: scale(1.08);
        box-shadow: 0 0 0 1px rgba(255,255,255,0.08), 0 0 26px rgba(248,113,113,0.38);
        animation: pulse 0.9s ease-in-out infinite;
    }}
    .digit.added {{
        color: white;
        background: rgba(125,211,252,0.18);
        border: 1px solid rgba(125,211,252,0.18);
        box-shadow: 0 0 18px rgba(125,211,252,0.14);
    }}
    .digit.extended {{
        color: white;
        background: rgba(192,132,252,0.18);
        border: 1px solid rgba(192,132,252,0.20);
        box-shadow: 0 0 18px rgba(192,132,252,0.12);
    }}
    .digit.added2 {{
        color: white;
        background: rgba(251,113,133,0.18);
        border: 1px solid rgba(251,113,133,0.22);
        box-shadow: 0 0 18px rgba(251,113,133,0.12);
    }}
    .constructed-box {{
        padding: 1rem 1.1rem;
        border-radius: 22px;
        background: linear-gradient(180deg, rgba(125,211,252,0.08), rgba(125,211,252,0.03));
        border: 1px solid rgba(125,211,252,0.18);
        margin-bottom: 1rem;
    }}
    .constructed-box.round2 {{
        background: linear-gradient(180deg, rgba(192,132,252,0.10), rgba(192,132,252,0.03));
        border: 1px solid rgba(192,132,252,0.22);
    }}
    .constructed-label {{
        color: {MUTED};
        font-size: .95rem;
        margin-bottom: .4rem;
    }}
    .constructed-number {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 2.1rem;
        line-height: 1.35;
        color: {ACCENT};
        letter-spacing: .02em;
        word-break: break-all;
    }}
    .constructed-number.violet {{
        color: {VIOLET};
    }}
    .constructed-number .placeholder {{
        color: rgba(148,163,184,0.38);
    }}
    .logic-box {{
        padding: 1rem 1.1rem;
        border-radius: 22px;
        background: rgba(255,255,255,0.02);
        border: 1px solid rgba(255,255,255,0.07);
    }}
    .logic-line {{
        font-size: 1rem;
        margin: .48rem 0;
        color: {TEXT};
    }}
    .logic-line strong {{
        color: {GOOD};
    }}
    .big-end {{
        margin-top: .9rem;
        padding: 1rem 1.1rem;
        border-radius: 22px;
        background: linear-gradient(180deg, rgba(134,239,172,0.08), rgba(134,239,172,0.03));
        border: 1px solid rgba(134,239,172,0.16);
        font-size: 1.05rem;
        line-height: 1.5;
    }}
    .tiny {{
        color: {MUTED};
        font-size: .92rem;
    }}
    .rule-preview {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 1rem;
        line-height: 1.7;
        color: {TEXT};
        background: rgba(255,255,255,0.025);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 18px;
        padding: .9rem 1rem;
        margin-top: .6rem;
    }}
    .round-badge {{
        display: inline-block;
        padding: .2rem .6rem;
        border-radius: 999px;
        background: rgba(255,255,255,0.06);
        color: {TEXT};
        font-size: .9rem;
        margin-bottom: .6rem;
    }}
    @keyframes pulse {{
        0% {{ transform: scale(1.03); }}
        50% {{ transform: scale(1.12); }}
        100% {{ transform: scale(1.03); }}
    }}
    div[data-testid="stButton"] > button {{
        border-radius: 999px;
        border: 1px solid rgba(255,255,255,0.12);
        background: rgba(255,255,255,0.04);
        color: {TEXT};
        min-height: 2.8rem;
    }}
    div[data-testid="stButton"] > button:hover {{
        border-color: rgba(255,255,255,0.22);
        background: rgba(255,255,255,0.07);
    }}
    div[data-testid="stSelectbox"] label,
    div[data-testid="stRadio"] label,
    div[data-testid="stSlider"] label {{
        color: {TEXT} !important;
    }}
</style>
""", unsafe_allow_html=True)

# =========================
# Kopf
# =========================
if st.session_state.round == 1:
    title = "Nicht vollständige Liste" if st.session_state.finished else "Angenommene vollständige Liste"

else:
    title = "Auch die erweiterte Liste bleibt unvollständig"


st.markdown(
    f"""
    <div class="hero">
        <div class="hero-title">{title}</div>
    """,
    unsafe_allow_html=True,
)

# =========================
# Anzahl Zeilen / Stellen
# =========================
st.subheader("Darstellung")
new_n = st.slider(
    "Anzahl der Zeilen und sichtbaren Dezimalstellen",
    min_value=4,
    max_value=12,
    value=st.session_state.n_value,
    step=1,
)

if new_n != st.session_state.n_value:
    st.session_state.n_value = new_n
    st.session_state.reset_counter += 1
    reset_all()
    st.rerun()

# =========================
# Regeldefinition
# =========================
rule_col, info_col = st.columns([1.2, 1], gap="large")

with rule_col:
    st.subheader("Regel für die Ersetzung")

    mode = st.radio(
        "Modus",
        ["Vordefiniert", "Eigene Zuordnung"],
        horizontal=True,
        key="rule_mode"
    )

    if mode == "Vordefiniert":
        selected = st.selectbox(
            "Wähle eine Regel",
            [
                "immer 7, außer 7→3",
                "+1 mod 10",
                "0→1, sonst 0",
            ],
            key="preset_rule"
        )
        st.session_state.rule_map = preset_rule_map(selected)
        for d in DIGITS:
            st.session_state[f"map_{d}"] = st.session_state.rule_map[d]

    else:
        st.caption("Lege für jede Ziffer fest, in welche andere Ziffer sie umgewandelt wird.")

        random_col, _ = st.columns([1, 3])
        with random_col:
            if st.button("Zufällige Regel", use_container_width=True):
                new_random_map = random_valid_rule_map()
                st.session_state.rule_map = new_random_map
                for d in DIGITS:
                    st.session_state[f"map_{d}"] = new_random_map[d]
                st.session_state.autoplay = False
                st.session_state.autoplay_round2 = False
                st.session_state.step = 0
                st.session_state.constructed = []
                st.session_state.finished = False
                st.session_state.added_to_list = False
                st.session_state.round = 1
                st.session_state.rows_round2 = []
                st.session_state.rows_round2_extended = []
                st.session_state.step_round2 = 0
                st.session_state.constructed_round2 = []
                st.session_state.finished_round2 = False
                st.session_state.added_round2_to_list = False
                st.session_state.rows_after_round2 = []
                st.rerun()

        with st.form("custom_rule_form"):
            cols = st.columns(5)
            new_map = {}

            for i, d in enumerate(DIGITS):
                with cols[i % 5]:
                    new_map[d] = st.selectbox(
                        f"{d} →",
                        DIGITS,
                        key=f"map_{d}"
                    )

            submitted = st.form_submit_button("Regel übernehmen", use_container_width=True)
            if submitted:
                st.session_state.rule_map = new_map
                st.session_state.autoplay = False
                st.session_state.autoplay_round2 = False
                st.session_state.step = 0
                st.session_state.constructed = []
                st.session_state.finished = False
                st.session_state.added_to_list = False
                st.session_state.round = 1
                st.session_state.rows_round2 = []
                st.session_state.rows_round2_extended = []
                st.session_state.step_round2 = 0
                st.session_state.constructed_round2 = []
                st.session_state.finished_round2 = False
                st.session_state.added_round2_to_list = False
                st.session_state.rows_after_round2 = []
                st.rerun()

with info_col:
    st.subheader("Die konkrete Regel ist **frei wählbar**.")
    st.markdown("""
Wichtig ist nur:

- Die neue Ziffer muss **von der Diagonalziffer verschieden** sein.
- Dann unterscheidet sich die neue Zahl von **jeder Zeile** mindestens an **einer Stelle**.
- Genau deshalb kann sie **nicht in der Liste stehen**.
""")

    valid_rule = rule_is_valid(st.session_state.rule_map)

    if valid_rule:
        st.success("Gültige Regel: Jede Ziffer wird in eine andere Ziffer überführt.")
    else:
        st.error("Ungültige Regel: Mindestens eine Ziffer bleibt gleich. Dann funktioniert das Argument nicht.")

    preview_lines = [f"{d} → {st.session_state.rule_map[d]}" for d in DIGITS]
    preview = " ".join(preview_lines[:5]) + "<br>" + " ".join(preview_lines[5:])

    st.markdown(
        f"""
        <div class="rule-preview">
            <strong>Aktive Regel</strong><br><br>
            {preview}
        </div>
        """,
        unsafe_allow_html=True,
    )

# =========================
# Steuerung
# =========================
st.markdown("<br>", unsafe_allow_html=True)

n = st.session_state.n_value
progress_target = round1_target_len() if st.session_state.round == 1 else round2_target_len()

c1, c2, c3, c4 = st.columns([1, 1, 1, 2])

with c1:
    if st.button("Neue Liste", use_container_width=True):
        st.session_state.reset_counter += 1
        reset_all()
        st.rerun()

with c2:
    if st.session_state.round == 1:
        step_disabled = st.session_state.finished or (not rule_is_valid(st.session_state.rule_map))
        if st.button("Nächster Schritt", use_container_width=True, disabled=step_disabled):
            advance_one_round1()
            st.rerun()
    else:
        step_disabled = st.session_state.finished_round2 or (not rule_is_valid(st.session_state.rule_map))
        if st.button("Nächster Schritt", use_container_width=True, disabled=step_disabled):
            advance_one_round2()
            st.rerun()

with c3:
    if st.session_state.round == 1:
        autoplay_label = "Stoppen" if st.session_state.autoplay else "Alles abspielen"
        autoplay_disabled = (st.session_state.finished and not st.session_state.autoplay) or (not rule_is_valid(st.session_state.rule_map))
        if st.button(autoplay_label, use_container_width=True, disabled=autoplay_disabled):
            st.session_state.autoplay = not st.session_state.autoplay
            st.rerun()
    else:
        autoplay_label = "Stoppen" if st.session_state.autoplay_round2 else "Alles abspielen"
        autoplay_disabled = (st.session_state.finished_round2 and not st.session_state.autoplay_round2) or (not rule_is_valid(st.session_state.rule_map))
        if st.button(autoplay_label, use_container_width=True, disabled=autoplay_disabled):
            st.session_state.autoplay_round2 = not st.session_state.autoplay_round2
            st.rerun()

with c4:
    progress = st.session_state.step if st.session_state.round == 1 else st.session_state.step_round2
    st.markdown(
        f"""
        <div class="tiny">
            Fortschritt: <strong>{progress}/{progress_target}</strong> Schritte
        </div>
        """,
        unsafe_allow_html=True,
    )

extra1, extra2, extra3 = st.columns([1, 1, 2])

with extra1:
    if st.session_state.finished and not st.session_state.added_to_list:
        if st.button("Zur Liste hinzufügen", use_container_width=True):
            add_constructed_to_list()
            st.rerun()

with extra2:
    if st.session_state.added_to_list and st.session_state.round == 1:
        if st.button("Noch eine Diagonalrunde", use_container_width=True):
            start_round2()
            st.rerun()

with extra3:
    if st.session_state.round == 2 and st.session_state.finished_round2 and not st.session_state.added_round2_to_list:
        if st.button("Auch diese zur Liste hinzufügen", use_container_width=True):
            add_constructed_round2_to_list()
            st.rerun()

# =========================
# Inhalt
# =========================
left, right = st.columns([1.55, 1], gap="large")

with left:
    font_size = {
        4: "2.0rem",
        5: "1.9rem",
        6: "1.75rem",
        7: "1.6rem",
        8: "1.45rem",
        9: "1.34rem",
        10: "1.24rem",
        11: "1.15rem",
        12: "1.08rem",
    }.get(n, "1.35rem")

    html = f'<div class="card">'
    html += f'<div class="round-badge">Runde {st.session_state.round}</div>'
    html += f'<div class="section-title">Liste von Dezimalzahlen</div>'

    if st.session_state.round == 1:
        if st.session_state.added_to_list:
            rows_to_render = st.session_state.rows_round2
        else:
            rows_to_render = st.session_state.rows
        step_to_render = st.session_state.step
        finished_to_render = st.session_state.finished
        visible_len = n
    else:
        if st.session_state.added_round2_to_list:
            rows_to_render = st.session_state.rows_after_round2
        else:
            rows_to_render = st.session_state.rows_round2_extended
        step_to_render = st.session_state.step_round2
        finished_to_render = st.session_state.finished_round2
        visible_len = n + 1

    for i, row in enumerate(rows_to_render):
        if st.session_state.round == 1:
            if st.session_state.added_to_list and i == n:
                label_html = '<span class="row-label added1">neu₁:</span>'
            else:
                label_html = f'<span class="row-label">{i+1}:</span>'
        else:
            if i == n:
                label_html = '<span class="row-label added1">neu₁:</span>'
            elif st.session_state.added_round2_to_list and i == n + 1:
                label_html = '<span class="row-label added2">neu₂:</span>'
            else:
                label_html = f'<span class="row-label">{i+1}:</span>'

        html += f'<div class="matrix-row" style="font-size:{font_size};">{label_html}<span>0.</span>'

        for j, d in enumerate(row[:visible_len]):
            cls = "normal"

            if st.session_state.round == 1:
                if i < n and i == j and i < step_to_render:
                    cls = "diag-past"
                elif i < n and i == j and i == step_to_render and not finished_to_render:
                    cls = "diag-now"
                elif i >= n:
                    cls = "added"
            else:
                if i < (n + 1) and i == j and i < step_to_render:
                    cls = "diag-past"
                elif i < (n + 1) and i == j and i == step_to_render and not finished_to_render:
                    cls = "diag-now"
                elif i == n + 1:
                    cls = "added2"
                elif j == n:
                    cls = "extended"

            html += f'<span class="digit {cls}">{d}</span>'
        html += "</div>"

    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)

with right:
    constructed = "".join(st.session_state.constructed)
    missing = "_" * (n - len(constructed))

    number_font = {
        4: "2.7rem",
        5: "2.6rem",
        6: "2.45rem",
        7: "2.25rem",
        8: "2.1rem",
        9: "1.95rem",
        10: "1.8rem",
        11: "1.65rem",
        12: "1.52rem",
    }.get(n, "2.0rem")

    st.markdown(
        f"""
        <div class="constructed-box">
            <div class="constructed-label">Erste konstruierte Zahl</div>
            <div class="constructed-number" style="font-size:{number_font};">
                0.{constructed}<span class="placeholder">{missing}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.round == 2 or st.session_state.constructed_round2:
        constructed2 = "".join(st.session_state.constructed_round2)
        missing2 = "_" * ((n + 1) - len(constructed2))
        st.markdown(
            f"""
            <div class="constructed-box round2">
                <div class="constructed-label">Zweite konstruierte Zahl</div>
                <div class="constructed-number violet" style="font-size:{number_font};">
                    0.{constructed2}<span class="placeholder">{missing2}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if st.session_state.round == 1:
        lines = ""
        if st.session_state.step == 0:
            lines = '<div class="logic-line" style="color: #94a3b8;">Noch keine Stelle gewählt.</div>'
        else:
            for k in range(st.session_state.step):
                orig = st.session_state.rows[k][k]
                new = st.session_state.constructed[k]
                lines += (
                    f'<div class="logic-line">'
                    f'Zeile {k+1}: an Stelle {k+1} steht in der Liste '
                    f'<strong>{orig}</strong>, in der neuen Zahl aber '
                    f'<strong>{new}</strong> → also verschieden.'
                    f'</div>'
                )

        st.markdown(
            f"""
            <div class="logic-box">
                <div class="section-title">Warum fehlt diese Zahl?</div>
                {lines}
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.session_state.finished:
            msg = """
            <div class="big-end">
                Die neue Zahl ist <strong>nicht</strong> in Zeile 1, nicht in Zeile 2, nicht in Zeile 3, ...
                denn sie unterscheidet sich von jeder Zeile mindestens an ihrer eigenen Diagonalstelle.
                <br><br>
                <strong>Also kann die Liste nicht vollständig sein.</strong>
            </div>
            """
            if st.session_state.added_to_list:
                msg = """
                <div class="big-end">
                    Die erste konstruierte Zahl wurde zur Liste hinzugefügt.
                    <br><br>
                    Beim Start der zweiten Runde werden nun alle Zahlen um eine zufällige Nachkommastelle verlängert.
                    <strong>Auch dann kann die erweiterte Liste wieder durch eine neue Diagonalzahl überschritten werden.</strong>
                </div>
                """
            st.markdown(msg, unsafe_allow_html=True)

    else:
        lines = ""
        if st.session_state.step_round2 == 0:
            lines = '<div class="logic-line" style="color: #94a3b8;">Noch keine Stelle der zweiten Runde gewählt.</div>'
        else:
            rows_for_diag = get_active_rows_for_round(2)
            for k in range(st.session_state.step_round2):
                orig = rows_for_diag[k][k]
                new = st.session_state.constructed_round2[k]
                lines += (
                    f'<div class="logic-line">'
                    f'Runde 2, Zeile {k+1}: an Stelle {k+1} steht '
                    f'<strong>{orig}</strong>, in der neuen Zahl aber '
                    f'<strong>{new}</strong> → also verschieden.'
                    f'</div>'
                )

        st.markdown(
            f"""
            <div class="logic-box">
                <div class="section-title">Warum fehlt auch diese zweite Zahl?</div>
                {lines}
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.session_state.finished_round2 and not st.session_state.added_round2_to_list:
            st.markdown(
                """
                <div class="big-end">
                    Auch nach dem Hinzufügen der ersten konstruierten Zahl entsteht wieder eine neue Zahl,
                    die nicht in der erweiterten Liste steht.
                    <br><br>
                    <strong>Auch diese zweite Zahl kann nun wieder zur Liste hinzugefügt werden.</strong>
                </div>
                """,
                unsafe_allow_html=True,
            )

        if st.session_state.added_round2_to_list:
            st.markdown(
                """
                <div class="big-end">
                    Nun wurden bereits zwei konstruierte Zahlen nachträglich zur Liste hinzugefügt.
                    <br><br>
                    Trotzdem bleibt die philosophische Pointe dieselbe:
                    <strong>Jeder erreichte „Horizont“ kann wieder überschritten werden.</strong>
                </div>
                """,
                unsafe_allow_html=True,
            )

# =========================
# Schlussnotiz
# =========================
st.markdown(
    """
    <div class="tiny" style="margin-top: 1rem;">
        Didaktische Vereinfachung: Die Simulation zeigt einen endlichen Ausschnitt.
        Für die zweite Runde werden alle Zahlen nur visuell um eine zufällige Nachkommastelle verlängert;
        Cantors eigentliches Argument arbeitet mit unendlichen Dezimalentwicklungen.
    </div>
    """,
    unsafe_allow_html=True,
)

# =========================
# Autoplay
# =========================
if st.session_state.round == 1:
    if st.session_state.autoplay and not st.session_state.finished and rule_is_valid(st.session_state.rule_map):
        time.sleep(0.55)
        advance_one_round1()
        st.rerun()
else:
    if st.session_state.autoplay_round2 and not st.session_state.finished_round2 and rule_is_valid(st.session_state.rule_map):
        time.sleep(0.55)
        advance_one_round2()
        st.rerun()