# BTech Walo Ka Cafe — QR-Based AI Chatbot

A Python (Flask + SQLite) chatbot project: customers scan a QR code on their
table, and a chat assistant lets them browse the menu, see today's specials,
check which dishes are trending, get help deciding what to order, **and place
their order right there** — with a live countdown showing when it will
arrive, so nobody has to stand around waiting.

Built as a college team project. Menu style inspired by Gulabji Chai Wale,
Jaipur.

## Features

- 📋 **Menu browsing** — full menu or by category (chai, snacks, rolls, etc.)
- ⭐ **Today's specials** — highlights the cafe's signature dishes
- 🔥 **Popularity tracking** — every dish has a like button; the bot can tell
  customers "aaj kitne logo ne like kiya" and which dishes are trending overall
- 🤔 **Confused customer helper** — recommends a dish when someone doesn't
  know what to pick
- 🛒 **Order straight from chat** — no waiting for a waiter to note it down
- ⏱️ **Live ETA countdown** — after ordering, the customer's own phone shows
  a live timer counting down to when the order should arrive at the table
- 🧾 **Per-table tracking** — every table gets its own link/QR code, so
  orders and chat history stay scoped to that table

## Project structure

```
btech_walo_ka_cafe/
├── app.py            # Flask routes (pages + API)
├── chatbot.py         # Rule-based chatbot logic (intents, responses)
├── db.py               # SQLite schema + all queries (menu, likes, orders)
├── menu_seed.py    # One-time script to load the starting menu
├── generate_qr.py  # Generates a printable QR code per table
├── requirements.txt
├── templates/
│   ├── home.html    # Demo page listing all tables (stand-in for QR codes)
│   └── chat.html     # The actual chatbot page a QR code opens
└── static/
    ├── style.css
    └── script.js       # Chat logic + live countdown timer
```

## How it works — ETA logic

When an order is placed, the backend calculates an estimated time using:

```
ETA = dish's base prep time
    + extra time for quantity > 1
    + a small queue buffer if the kitchen already has other orders "preparing"
```

This is a simple, transparent simulation (no real kitchen hardware) — good
enough to demo the *idea* of live order tracking for a college project. It's
documented in `db.py` inside `place_order()` if you want to explain it in
your viva.

## Running it locally

```bash
pip install -r requirements.txt
python app.py
```

This automatically creates `cafe.db` and seeds the menu on first run.
Open `http://127.0.0.1:5000` in your browser — you'll see a list of demo
tables (1–8). Click any table to open its chatbot page, exactly like
scanning that table's real QR code would.

## Generating real QR codes (optional, for a live demo)

Find your laptop's local IP (same WiFi as your phone), then:

```bash
python generate_qr.py --host 192.168.1.XX --port 5000 --tables 8
```

PNG QR codes will appear in `qr_codes/` — print and stick one per table.
Scanning one with a phone opens that table's chatbot directly.

## Example things to ask the bot

- "menu dikhao"
- "aaj ka special kya hai"
- "sabse popular dish kaunsi hai"
- "confuse hu, kya lu?"
- "mujhe bun samosa order karna hai"
- "mera order kitni der me aayega"

## Possible future improvements (good for a viva Q&A)

- Replace rule-based matching with a proper NLP intent classifier
- Add a kitchen-side dashboard to update real order status manually
- Add payment integration (UPI QR) after order confirmation
- Multi-language support (Hindi/English toggle)
