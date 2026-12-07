
import streamlit as st
import random
import html

# ============================================================
# STICKVILLE - BROWSER EDITION
# ============================================================

st.set_page_config(
    page_title="Stickville",
    page_icon="😊",
    layout="wide"
)

# -------------------- COLORS & STYLE --------------------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #172554, #312e81, #581c87);
    color: white;
}
h1, h2, h3, p, label {
    color: white !important;
}
div.stButton > button {
    border-radius: 12px;
    font-weight: bold;
    min-height: 42px;
}
div[data-testid="stMetric"] {
    background: rgba(255,255,255,0.10);
    padding: 12px;
    border-radius: 12px;
}
.town {
    background: linear-gradient(135deg, #bbf7d0, #86efac);
    color: #14532d;
    border: 5px solid #166534;
    border-radius: 18px;
    padding: 16px;
    text-align: center;
    min-height: 340px;
}
.town-title {
    font-size: 27px;
    font-weight: 900;
    color: #14532d;
}
.tile {
    display: inline-block;
    width: 48px;
    height: 48px;
    line-height: 48px;
    text-align: center;
    border-radius: 9px;
    margin: 2px;
    background: #86c98d;
    font-size: 25px;
}
.player {
    background: #facc15;
    border: 3px solid #854d0e;
}
.building {
    background: #60a5fa;
}
</style>
""", unsafe_allow_html=True)

# -------------------- GAME DATA --------------------

CATALOG = [
    {"name": "Red Cap", "slot": "hat", "cost": 20, "emoji": "🧢"},
    {"name": "Wizard Hat", "slot": "hat", "cost": 45, "emoji": "🧙"},
    {"name": "Golden Crown", "slot": "hat", "cost": 80, "emoji": "👑"},
    {"name": "Cool Shades", "slot": "eyes", "cost": 25, "emoji": "🕶️"},
    {"name": "Cyber Visor", "slot": "eyes", "cost": 55, "emoji": "🥽"},
    {"name": "Mini Slime", "slot": "pet", "cost": 40, "emoji": "🟢"},
    {"name": "Tiny Ghost", "slot": "pet", "cost": 65, "emoji": "👻"},
]

BUILDINGS = {
    "Apple Orchard": {
        "position": (2, 2),
        "emoji": "🍎",
        "reward": 20,
        "description": "Pick 5 apples!"
    },
    "Post Office": {
        "position": (8, 2),
        "emoji": "📬",
        "reward": 25,
        "description": "Sort 6 mail packages!"
    },
    "Tech Lab": {
        "position": (8, 6),
        "emoji": "💻",
        "reward": 35,
        "description": "Crack the security code!"
    },
    "Hat & Gear Shop": {
        "position": (2, 6),
        "emoji": "🎩",
        "reward": 0,
        "description": "Buy cool accessories!"
    },
}

NPCS = {
    "Mayor Smiley": {
        "emoji": "😎",
        "building": "Post Office",
        "quest": "Deliver a package to the Post Office!",
        "reward": 30,
    },
    "Farmer Pip": {
        "emoji": "👨‍🌾",
        "building": "Apple Orchard",
        "quest": "Help me harvest apples!",
        "reward": 25,
    },
}

# -------------------- INITIALIZE GAME --------------------

def initialize_game():
    defaults = {
        "player_x": 5,
        "player_y": 4,
        "coins": 10,
        "tasks_done": 0,
        "owned": [],
        "hat": None,
        "eyes": None,
        "pet": None,
        "quests": {
            name: {"active": False, "ready": False, "completed": False}
            for name in NPCS
        },
        "completed_tasks": [],
        "game": None,
        "apples_collected": 0,
        "mail_score": 0,
        "mail_direction": None,
        "hack_code": None,
        "hack_attempts": 0,
        "message": "Welcome to Stickville! Explore the town and earn coins!",
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value.copy() if isinstance(value, (dict, list)) else value

initialize_game()

# -------------------- HELPER FUNCTIONS --------------------

def set_message(message):
    st.session_state.message = message

def move_player(dx, dy):
    new_x = st.session_state.player_x + dx
    new_y = st.session_state.player_y + dy

    if 0 <= new_x <= 10 and 0 <= new_y <= 8:
        st.session_state.player_x = new_x
        st.session_state.player_y = new_y

def player_near(position, distance=1):
    x, y = position
    px = st.session_state.player_x
    py = st.session_state.player_y
    return abs(px - x) + abs(py - y) <= distance

def building_near(name):
    return player_near(BUILDINGS[name]["position"], 1)

def complete_task(name):
    building = BUILDINGS[name]

    st.session_state.coins += building["reward"]
    st.session_state.tasks_done += 1
    st.session_state.completed_tasks.append(name)

    # Complete any matching NPC quests.
    for npc_name, npc in NPCS.items():
        quest = st.session_state.quests[npc_name]
        if quest["active"] and npc["building"] == name:
            quest["ready"] = True

    set_message(
        f"🎉 You completed {name}! "
        f"You earned {building['reward']} coins!"
    )
    st.session_state.game = None

def start_game(name):
    if name == "Apple Orchard":
        st.session_state.game = "apples"
        st.session_state.apples_collected = 0

    elif name == "Post Office":
        st.session_state.game = "mail"
        st.session_state.mail_score = 0
        st.session_state.mail_direction = random.choice(
            ["UP", "DOWN", "LEFT", "RIGHT"]
        )

    elif name == "Tech Lab":
        st.session_state.game = "hack"
        st.session_state.hack_code = "".join(
            random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ23456789", k=5)
        )
        st.session_state.hack_attempts = 0

def collect_apple():
    st.session_state.apples_collected += 1

    if st.session_state.apples_collected >= 5:
        complete_task("Apple Orchard")
    else:
        set_message(
            f"🍎 Great! You picked an apple. "
            f"{st.session_state.apples_collected}/5 collected!"
        )

def sort_mail(direction):
    if direction == st.session_state.mail_direction:
        st.session_state.mail_score += 1

        if st.session_state.mail_score >= 6:
            complete_task("Post Office")
        else:
            st.session_state.mail_direction = random.choice(
                ["UP", "DOWN", "LEFT", "RIGHT"]
            )
            set_message(
                f"📦 Correct! Packages sorted: "
                f"{st.session_state.mail_score}/6"
            )
    else:
        st.session_state.mail_score = 0
        st.session_state.mail_direction = random.choice(
            ["UP", "DOWN", "LEFT", "RIGHT"]
        )
        set_message("❌ Wrong direction! Your sorting streak reset.")

def attempt_hack(code):
    st.session_state.hack_attempts += 1

    if code.strip().upper() == st.session_state.hack_code:
        complete_task("Tech Lab")
    else:
        set_message("❌ Incorrect code! Try again.")

def interact_npc(name):
    quest = st.session_state.quests[name]
    npc = NPCS[name]

    if quest["completed"]:
        set_message(f"{name}: Thanks again for helping Stickville!")
    elif quest["ready"]:
        st.session_state.coins += npc["reward"]
        quest["ready"] = False
        quest["active"] = False
        quest["completed"] = True
        set_message(
            f"🏆 {name}: Amazing work! "
            f"You earned {npc['reward']} bonus coins!"
        )
    elif not quest["active"]:
        quest["active"] = True
        set_message(f"{name}: {npc['quest']}")
    else:
        set_message(
            f"{name}: I'm still waiting for you to visit "
            f"the {npc['building']}!"
        )

def buy_or_equip(item):
    name = item["name"]
    slot = item["slot"]

    if name not in st.session_state.owned:
        if st.session_state.coins < item["cost"]:
            set_message(
                f"Not enough coins! You need {item['cost']} coins."
            )
            return

        st.session_state.coins -= item["cost"]
        st.session_state.owned.append(name)
        set_message(f"🎉 You unlocked {name}!")

    st.session_state[slot] = name
    set_message(f"✨ {name} equipped!")

# -------------------- HEADER --------------------

st.title("🌟 STICKVILLE 🌟")
st.markdown("### Your town. Your adventures. Your style.")

col1, col2, col3, col4 = st.columns(4)

col1.metric("🪙 Coins", st.session_state.coins)
col2.metric("✅ Tasks", st.session_state.tasks_done)
col3.metric("🎩 Items", len(st.session_state.owned))
col4.metric("🏆 Quests", sum(
    1 for q in st.session_state.quests.values() if q["completed"]
))

st.divider()

# -------------------- PLAYER CHARACTER --------------------

hat_emoji = next(
    (item["emoji"] for item in CATALOG
     if item["name"] == st.session_state.hat), ""
)

eyes_emoji = next(
    (item["emoji"] for item in CATALOG
     if item["name"] == st.session_state.eyes), ""
)

pet_emoji = next(
    (item["emoji"] for item in CATALOG
     if item["name"] == st.session_state.pet), ""
)

st.markdown(
    f"""
    <div style="
        background:rgba(255,255,255,0.12);
        padding:15px;
        border-radius:15px;
        text-align:center;
        margin-bottom:12px;">
        <div style="font-size:65px;">
            {hat_emoji}
            😊
            {eyes_emoji}
            {pet_emoji}
        </div>
        <div style="font-size:18px;font-weight:bold;">
            YOUR CHARACTER
        </div>
        <div>
            Hat: {html.escape(st.session_state.hat or "None")} |
            Eyes: {html.escape(st.session_state.eyes or "None")} |
            Pet: {html.escape(st.session_state.pet or "None")}
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

# -------------------- TOWN MAP --------------------

st.subheader("🗺️ Explore Stickville")

px = st.session_state.player_x
py = st.session_state.player_y

map_rows = []

for y in range(9):
    row = []

    for x in range(11):
        symbol = "🌳" if (x + y) % 4 == 0 else "🌿"

        for name, building in BUILDINGS.items():
            if building["position"] == (x, y):
                symbol = building["emoji"]

        if (x, y) == (4, 2):
            symbol = "😎"
        elif (x, y) == (6, 6):
            symbol = "👨‍🌾"

        if (x, y) == (px, py):
            symbol = "😊"

        row.append(symbol)

    map_rows.append(row)

map_html = """
<div class="town">
<div class="town-title">🏘️ STICKVILLE TOWN 🏘️</div>
<div style="font-size:12px;color:#166534;margin-bottom:10px;">
Find the buildings, meet villagers, and complete tasks!
</div>
"""

for row in map_rows:
    map_html += "<div>"
    for symbol in row:
        map_html += f'<span class="tile">{symbol}</span>'
    map_html += "</div>"

map_html += """
<div style="margin-top:10px;font-size:13px;color:#14532d;">
😊 You &nbsp; 🍎 Orchard &nbsp; 📬 Post Office &nbsp;
💻 Tech Lab &nbsp; 🎩 Shop
</div>
</div>
"""

st.markdown(map_html, unsafe_allow_html=True)

st.caption("Your smiley face is 😊. Move around the map using the controls below.")

# -------------------- MOVEMENT CONTROLS --------------------

st.markdown("### 🎮 Movement")

left, middle, right = st.columns([1, 1, 1])

with middle:
    if st.button("⬆️ UP", use_container_width=True):
        move_player(0, -1)

left, middle, right = st.columns([1, 1, 1])

with left:
    if st.button("⬅️ LEFT", use_container_width=True):
        move_player(-1, 0)

with middle:
    if st.button("⬇️ DOWN", use_container_width=True):
        move_player(0, 1)

with right:
    if st.button("➡️ RIGHT", use_container_width=True):
        move_player(1, 0)

# -------------------- BUILDINGS --------------------

st.divider()
st.subheader("🏠 Town Buildings")

building_columns = st.columns(2)

for index, (name, building) in enumerate(BUILDINGS.items()):
    with building_columns[index % 2]:
        st.markdown(f"### {building['emoji']} {name}")

        if name == "Hat & Gear Shop":
            st.write("Find new hats, glasses, and pets.")

            if st.button("🛍️ Visit Gear Shop", key="shop_button",
                         use_container_width=True):
                st.session_state.game = "shop"

        else:
            st.write(building["description"])
            st.write(f"Reward: 🪙 {building['reward']} coins")

            if st.button(
                f"🚪 Enter {name}",
                key=f"enter_{name}",
                use_container_width=True
            ):
                if building_near(name):
                    start_game(name)
                else:
                    set_message(
                        f"Walk closer to {name} before entering!"
                    )

# -------------------- NPC VILLAGERS --------------------

st.divider()
st.subheader("👥 Stickville Villagers")

npc_columns = st.columns(2)

for index, (name, npc) in enumerate(NPCS.items()):
    with npc_columns[index]:
        st.markdown(f"### {npc['emoji']} {name}")
        st.write(npc["quest"])

        quest = st.session_state.quests[name]

        if quest["completed"]:
            st.success("Quest completed!")

        elif quest["ready"]:
            st.info("Return to this villager for your bonus!")

        elif quest["active"]:
            st.warning("Quest in progress!")

        else:
            st.caption("New quest available")

        if st.button(
            f"💬 Talk to {name}",
            key=f"talk_{name}",
            use_container_width=True
        ):
            # NPC locations on the map.
            npc_position = (4, 2) if name == "Mayor Smiley" else (6, 6)

            if player_near(npc_position, 1):
                interact_npc(name)
            else:
                set_message(f"Walk closer to {name} to talk!")

# -------------------- ACTIVE GAME --------------------

st.divider()

if st.session_state.game == "apples":
    st.subheader("🍎 Apple Orchard Challenge")
    st.write("Click the button to pick 5 apples!")

    st.progress(st.session_state.apples_collected / 5)
    st.write(
        f"Apples collected: "
        f"{st.session_state.apples_collected}/5"
    )

    if st.button("🍎 PICK AN APPLE!", use_container_width=True):
        collect_apple()

    if st.button("Leave Mini-Game"):
        st.session_state.game = None

elif st.session_state.game == "mail":
    st.subheader("📬 Post Office Mail Sorting")
    st.write("Choose the direction shown on the package!")

    direction = st.session_state.mail_direction

    direction_emojis = {
        "UP": "⬆️",
        "DOWN": "⬇️",
        "LEFT": "⬅️",
        "RIGHT": "➡️"
    }

    st.markdown(
        f"""
        <div style="
            background:#dbeafe;
            color:#1e3a8a;
            text-align:center;
            border-radius:15px;
            padding:25px;
            font-size:55px;">
            {direction_emojis[direction]}
        </div>
        """,
        unsafe_allow_html=True
    )

    st.write(f"Packages sorted: {st.session_state.mail_score}/6")

    buttons = st.columns(4)

    for index, choice in enumerate(
        ["UP", "DOWN", "LEFT", "RIGHT"]
    ):
        with buttons[index]:
            if st.button(
                direction_emojis[choice],
                key=f"mail_{choice}",
                use_container_width=True
            ):
                sort_mail(choice)

    if st.button("Leave Mini-Game"):
        st.session_state.game = None

elif st.session_state.game == "hack":
    st.subheader("💻 Tech Lab Security Challenge")
    st.write("A security system needs your help!")
    st.write("Enter the 5-character security code.")

    st.markdown(
        f"""
        <div style="
            background:#111827;
            border:2px solid #22d3ee;
            color:#22d3ee;
            border-radius:12px;
            padding:20px;
            text-align:center;
            font-size:30px;
            letter-spacing:8px;">
            {st.session_state.hack_code}
        </div>
        """,
        unsafe_allow_html=True
    )

    with st.form("hack_form"):
        entered_code = st.text_input(
            "Security code",
            max_chars=5
        ).upper()

        submitted = st.form_submit_button("🔓 UNLOCK SYSTEM")

        if submitted:
            attempt_hack(entered_code)

    if st.button("Leave Mini-Game"):
        st.session_state.game = None

# -------------------- SHOP --------------------

elif st.session_state.game == "shop":
    st.subheader("🎩 Hat & Gear Shop")
    st.write(f"Your coins: 🪙 {st.session_state.coins}")

    for item in CATALOG:
        col1, col2, col3 = st.columns([2, 1, 1])

        with col1:
            st.markdown(
                f"**{item['emoji']} {item['name']}**"
            )
            st.caption(
                f"{item['slot'].upper()} | {item['cost']} coins"
            )

        with col2:
            if item["name"] in st.session_state.owned:
                st.success("OWNED")
            else:
                st.write(f"🪙 {item['cost']}")

        with col3:
            if st.session_state[item["slot"]] == item["name"]:
                st.button(
                    "EQUIPPED",
                    key=f"equipped_{item['name']}",
                    disabled=True
                )

            elif st.button(
                "EQUIP" if item["name"] in st.session_state.owned
                else "BUY",
                key=f"buy_{item['name']}"
            ):
                buy_or_equip(item)

    if st.button("🚪 Leave Shop"):
        st.session_state.game = None

# -------------------- STATUS MESSAGE --------------------

st.divider()
st.subheader("📢 Town News")

st.info(st.session_state.message)

# -------------------- QUEST TRACKER --------------------

st.subheader("📜 Quest Tracker")

for name, quest in st.session_state.quests.items():
    if quest["completed"]:
        st.write(f"✅ {name}: Completed")
    elif quest["ready"]:
        st.write(f"🏆 {name}: Return to collect your bonus!")
    elif quest["active"]:
        st.write(f"🔄 {name}: In progress")
    else:
        st.write(f"⬜ {name}: Not started")

# -------------------- RESET GAME --------------------

st.divider()

with st.expander("⚙️ Game Settings"):
    st.warning("Resetting will erase your current game progress.")

    if st.button("🔄 RESET STICKVILLE"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]

        st.rerun()

st.caption(
    "Stickville Browser Edition | Explore • Work • Earn • Customize"
)
