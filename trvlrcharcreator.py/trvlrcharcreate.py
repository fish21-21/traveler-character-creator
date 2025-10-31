# traveller_character_creator.py
import streamlit as st
import json, os, datetime
from pathlib import Path

# --- Setup ---
st.set_page_config(page_title="Traveller Character Creator", layout="wide", page_icon="🛸")
SAVE_DIR = Path("characters")
SAVE_DIR.mkdir(exist_ok=True)

# Basic CSS for a slightly modern "card" look
st.markdown(
    """
    <style>
    .card { background: #0f1724; padding: 1rem; border-radius: 8px; box-shadow: 0 4px 16px rgba(2,6,23,.6); color: #e6eef8; }
    .section-title { font-weight:700; font-size:1.05rem; margin-bottom: .25rem; color: #dbeafe;}
    .small-muted { color: #9fb0d1; font-size:0.9rem; }
    .sheet-label { color: #dbeafe; font-weight:600; }
    .mono { font-family: monospace; }
    </style>
    """,
    unsafe_allow_html=True,
)

# Utility helpers
def save_character(data: dict):
    name = data.get("character_info", {}).get("character_name") or "unnamed"
    ts = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    safe_name = "".join(c for c in name if c.isalnum() or c in "-_ ").strip().replace(" ", "_")
    filename = SAVE_DIR / f"{safe_name}_{ts}.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return filename

def list_saved():
    return sorted([p for p in SAVE_DIR.glob("*.json")], key=os.path.getmtime, reverse=True)

def load_character(path: Path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

# Initialize session state containers for dynamic tables
if "skills" not in st.session_state: st.session_state.skills = [{"skill": "", "base_char": "", "level": ""}]
if "background" not in st.session_state: st.session_state.background = [{"term": "", "career": "", "injury":"", "commission":"", "promotion":"", "rank":""}]
if "weapons" not in st.session_state: st.session_state.weapons = [{"name":"", "tech":"", "mass":"", "range":"", "shots":"", "damage":""}]

# --- Header ---
st.title("Traveller — Character Creator")
st.caption("Manual-entry Traveller character sheet. Saves locally as JSON. (No export yet.)")

# Two-column layout: form (left) / saved characters & preview (right)
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown('<div class="card">', unsafe_allow_html=True)

    st.markdown('<div class="section-title">Player & Character Info</div>', unsafe_allow_html=True)
    with st.container():
        c1, c2, c3 = st.columns(3)
        character_info = {}
        character_info["player_name"] = c1.text_input("Player Name")
        character_info["character_name"] = c2.text_input("Character Name")
        character_info["date_preparation"] = c3.date_input("Date of Preparation", value=datetime.date.today()).isoformat()
        c4, c5 = st.columns([2,1])
        character_info["upp_code"] = c4.text_input("UPP Code")
        character_info["home_world"] = c5.text_input("Home World")
        # store temporarily in session state to allow save
        st.session_state["character_info"] = character_info

    st.markdown('---')

    st.markdown('<div class="section-title">Characteristics</div>', unsafe_allow_html=True)
    chars = st.columns(8)
    # labels
    char_labels = ["Strength","Dexterity","Endurance","Intelligence","Education","Social Status","Psionics"]
    char_vals = {}
    for i, label in enumerate(char_labels):
        base = st.number_input(f"{label} (Base)", min_value=0, max_value=20, value=8, key=f"{label}_base", step=1)
        current = st.number_input(f"{label} (Current)", min_value=0, max_value=20, value=base, key=f"{label}_cur", step=1)
        char_vals[label.lower().replace(" ", "_")] = {"base": base, "current": current}
    st.session_state["characteristics"] = char_vals

    st.markdown('---')

    st.markdown('<div class="section-title">Vital Statistics</div>', unsafe_allow_html=True)
    vs_col1, vs_col2, vs_col3 = st.columns([1,1,1])
    vital = {}
    vital["race"] = vs_col1.text_input("Race")
    vital["age"] = vs_col2.number_input("Age", min_value=0, max_value=1000, value=28)
    vital["sex"] = vs_col3.selectbox("Sex", options=["Male","Female","Other","Unspecified"])
    vital["height"] = st.text_input("Height")
    vital["weight"] = st.text_input("Weight")
    vital["current_career"] = st.text_input("Current Career")
    vital["rank_title"] = st.text_input("Rank / Title")
    vital["uwp"] = st.text_input("UWP")
    st.session_state["vital_statistics"] = vital

    st.markdown('---')

    st.markdown('<div class="section-title">Skills & Knowledge</div>', unsafe_allow_html=True)
    st.write("<div class='small-muted'>Add skill rows. Use the + button to append rows, ✖ to remove.</div>", unsafe_allow_html=True)
    # skills dynamic table
    sk_cols = st.columns([4,2,1,1])
    sk_cols[0].markdown("**Skill**")
    sk_cols[1].markdown("**Base Characteristic**")
    sk_cols[2].markdown("**Level**")
    sk_cols[3].markdown("**Action**")
    for i, row in enumerate(st.session_state.skills):
        rcols = st.columns([4,2,1,1])
        row["skill"] = rcols[0].text_input(f"skill_{i}", value=row.get("skill",""), key=f"skill_name_{i}")
        row["base_char"] = rcols[1].text_input(f"base_{i}", value=row.get("base_char",""), key=f"skill_base_{i}")
        row["level"] = rcols[2].text_input(f"level_{i}", value=row.get("level",""), key=f"skill_level_{i}")
        if rcols[3].button("✖", key=f"del_skill_{i}"):
            st.session_state.skills.pop(i)
            st.experimental_rerun()
    if st.button("Add Skill"):
        st.session_state.skills.append({"skill":"", "base_char":"", "level":""})
        st.experimental_rerun()

    st.markdown('---')

    st.markdown('<div class="section-title">Background (Terms / Careers)</div>', unsafe_allow_html=True)
    st.write("<div class='small-muted'>Record up to 10 terms; add/remove rows as needed.</div>", unsafe_allow_html=True)
    for i, row in enumerate(st.session_state.background):
        bcols = st.columns([2,2,1,1,1,1])
        row["term"] = bcols[0].text_input(f"term_{i}", value=row.get("term",""), key=f"bg_term_{i}")
        row["career"] = bcols[1].text_input(f"career_{i}", value=row.get("career",""), key=f"bg_career_{i}")
        row["injury"] = bcols[2].text_input(f"injury_{i}", value=row.get("injury",""), key=f"bg_injury_{i}")
        row["commission"] = bcols[3].text_input(f"comm_{i}", value=row.get("commission",""), key=f"bg_comm_{i}")
        row["promotion"] = bcols[4].text_input(f"prom_{i}", value=row.get("promotion",""), key=f"bg_prom_{i}")
        row["rank"] = bcols[5].text_input(f"rank_{i}", value=row.get("rank",""), key=f"bg_rank_{i}")
        if bcols[5].button("✖", key=f"del_bg_{i}"):
            st.session_state.background.pop(i)
            st.experimental_rerun()
    if st.button("Add Term"):
        st.session_state.background.append({"term":"","career":"","injury":"","commission":"","promotion":"","rank":""})
        st.experimental_rerun()

    st.markdown('---')

    st.markdown('<div class="section-title">Advanced Education</div>', unsafe_allow_html=True)
    adv = {}
    adv["school"] = st.text_input("School / Academy")
    adv["graduate_degree"] = st.text_input("Graduate Degree")
    st.session_state["advanced_education"] = adv

    st.markdown('---')

    st.markdown('<div class="section-title">Equipment / Credits / Valuables</div>', unsafe_allow_html=True)
    st.session_state["equipment"] = st.text_area("List equipment, credits and valuables", height=120)

    st.markdown('---')

    st.markdown('<div class="section-title">Weapons & Armor</div>', unsafe_allow_html=True)
    wcols = st.columns([4,1,1,1,1,1])
    wcols[0].markdown("Weapon / Armor")
    wcols[1].markdown("Tech Lv")
    wcols[2].markdown("Mass")
    wcols[3].markdown("Range")
    wcols[4].markdown("Shots")
    wcols[5].markdown("Damage")
    for i, w in enumerate(st.session_state.weapons):
        wrow = st.columns([4,1,1,1,1,1])
        w["name"] = wrow[0].text_input(f"wname_{i}", value=w.get("name",""), key=f"w_name_{i}")
        w["tech"] = wrow[1].text_input(f"wtech_{i}", value=w.get("tech",""), key=f"w_tech_{i}")
        w["mass"] = wrow[2].text_input(f"wmass_{i}", value=w.get("mass",""), key=f"w_mass_{i}")
        w["range"] = wrow[3].text_input(f"wrange_{i}", value=w.get("range",""), key=f"w_range_{i}")
        w["shots"] = wrow[4].text_input(f"wshots_{i}", value=w.get("shots",""), key=f"w_shots_{i}")
        w["damage"] = wrow[5].text_input(f"wdmg_{i}", value=w.get("damage",""), key=f"w_damage_{i}")
        if wrow[5].button("✖", key=f"del_w_{i}"):
            st.session_state.weapons.pop(i)
            st.experimental_rerun()
    if st.button("Add Weapon / Armor"):
        st.session_state.weapons.append({"name":"","tech":"","mass":"","range":"","shots":"","damage":""})
        st.experimental_rerun()

    st.markdown('---')

    st.markdown('<div class="section-title">Mustering Out</div>', unsafe_allow_html=True)
    st.session_state["mustering_out"] = st.text_area("Benefits / Cash / Notes", height=80)

    st.markdown('---')

    # Save action
    save_col1, save_col2 = st.columns([3,1])
    with save_col1:
        desc = st.text_input("Short note / description (optional)", placeholder="e.g. 'Trench scout - campaign start'")
    with save_col2:
        if st.button("Save Character", type="primary"):
            payload = {
                "character_info": st.session_state.get("character_info", {}),
                "characteristics": st.session_state.get("characteristics", {}),
                "vital_statistics": st.session_state.get("vital_statistics", {}),
                "skills": st.session_state.get("skills", []),
                "background": st.session_state.get("background", []),
                "advanced_education": st.session_state.get("advanced_education", {}),
                "equipment": st.session_state.get("equipment",""),
                "weapons": st.session_state.get("weapons",[]),
                "mustering_out": st.session_state.get("mustering_out",""),
                "note": desc,
                "saved_at": datetime.datetime.utcnow().isoformat()+"Z"
            }
            file = save_character(payload)
            st.success(f"Saved to {file.name}")
            st.experimental_rerun()

    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Saved Characters</div>', unsafe_allow_html=True)
    saved = list_saved()
    filenames = [p.name for p in saved]
    choice = st.selectbox("Load Saved Character (most recent first)", options=["-- none --"] + filenames)
    if choice and choice != "-- none --":
        selected_path = SAVE_DIR / choice
        loaded = load_character(selected_path)
        st.markdown(f"**Preview — {choice}**", unsafe_allow_html=True)
        st.write(f"Saved at: {loaded.get('saved_at','?')}")
        st.write("Note:", loaded.get("note","(no description)"))
        with st.expander("View JSON"):
            st.json(loaded)

        if st.button("Load into Form"):
            # populate form fields from loaded data
            ci = loaded.get("character_info", {})
            # basic
            st.session_state["character_info"] = ci
            # characteristics
            for k,v in loaded.get("characteristics", {}).items():
                base_key = f"{k.replace(' ','_')}_base"
                cur_key = f"{k.replace(' ','_')}_cur"
                # adapt to our keys
                # e.g. 'strength' -> Strength_base key
                pretty = k
                # attempt to set values for each known characteristic
                # We used keys like Strength_base in session; map accordingly
            # Set values for our explicit characteristic inputs
            for label in ["Strength","Dexterity","Endurance","Intelligence","Education","Social Status","Psionics"]:
                k = label.lower().replace(" ", "_")
                val = loaded.get("characteristics", {}).get(k, {})
                if val:
                    st.session_state[f"{label}_base"] = val.get("base", st.session_state.get(f"{label}_base", 8))
                    st.session_state[f"{label}_cur"] = val.get("current", st.session_state.get(f"{label}_cur", val.get("base", 8)))
            # vitals
            st.session_state["vital_statistics"] = loaded.get("vital_statistics", {})
            # skills/background/weapons
            st.session_state["skills"] = loaded.get("skills", [{"skill":"","base_char":"","level":""}])
            st.session_state["background"] = loaded.get("background", [{"term":"","career":"","injury":"","commission":"","promotion":"","rank":""}])
            st.session_state["weapons"] = loaded.get("weapons", [{"name":"","tech":"","mass":"","range":"","shots":"","damage":""}])
            st.session_state["advanced_education"] = loaded.get("advanced_education", {})
            st.session_state["equipment"] = loaded.get("equipment","")
            st.session_state["mustering_out"] = loaded.get("mustering_out","")
            st.success("Loaded into form — scroll left to edit. (Note: input focus may not jump automatically.)")
            st.experimental_rerun()

    st.markdown('---')
    st.markdown('<div class="section-title">Quick Preview</div>', unsafe_allow_html=True)
    preview_name = st.text_input("Preview by Character Name (type exact saved file prefix)", value="")
    if st.button("Show Preview"):
        if preview_name:
            matches = [p for p in saved if p.name.startswith(preview_name)]
            if not matches:
                st.warning("No saved character matched that prefix.")
            else:
                p = matches[0]
                data = load_character(p)
                st.subheader(data.get("character_info", {}).get("character_name", p.stem))
                st.write("Player:", data.get("character_info", {}).get("player_name",""))
                st.write("Note:", data.get("note",""))
                st.markdown("**Characteristics**")
                st.table({k:v for k,v in data.get("characteristics", {}).items()})
                st.markdown("**Equipment**")
                st.write(data.get("equipment","(none)"))
        else:
            st.info("Type a saved character prefix to preview (filename prefix).")

    st.markdown('</div>', unsafe_allow_html=True)

# Footer hint
st.markdown("<div class='small-muted' style='margin-top:1rem'>Tip: This is manual-first. We can add generation, PDF export, and cloud saves later.</div>", unsafe_allow_html=True)
