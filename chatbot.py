"""
chatbot.py
----------
Simple, transparent rule-based chatbot for BTech Walo Ka Cafe.
No external AI API needed — keyword/intent matching is enough for this
use case and keeps the project fully self-contained for a college demo.

Supported intents:
    - greeting
    - full menu / category menu
    - today's specials
    - most liked / popular dishes
    - "confused what to order" -> recommendation
    - price / info about a specific dish
    - like a dish
    - place an order  -> returns confirmation + ETA
    - check my order status / how much time left
    - fallback / help
"""

import re
import db

GREETING_WORDS = ["hi", "hello", "hey", "namaste", "namaskar"]
MENU_WORDS = ["menu", "items", "list", "kya kya", "kya milta"]
SPECIAL_WORDS = ["special", "specialty", "signature", "famous", "best"]
POPULAR_WORDS = ["popular", "like", "trending", "sabse zyada", "kitne log"]
CONFUSED_WORDS = ["confuse", "confus", "samajh nahi", "kya lu", "kya le", "suggest", "recommend", "help me choose"]
ORDER_WORDS = ["order", "bhej do", "de do", "chahiye", "de dena", "pack"]
STATUS_WORDS = ["kitna time", "kab tak", "status", "mera order", "time bacha", "wait"]


def _format_item_line(item, show_likes=False):
    tag = " ⭐ Special" if item.get("is_special") else ""
    line = f"{item['name']} — ₹{item['price']}{tag}"
    if show_likes:
        line += f"  ({item['total_likes']} likes)"
    return line


def _menu_text(items):
    if not items:
        return "Sorry, abhi is category me koi item nahi mila."
    return "\n".join(f"• {_format_item_line(i)}" for i in items)


def get_response(message, table_no=None):
    """
    Main entry point. Returns a dict:
        {
            "reply": str,                # chatbot's text reply
            "items": [ ... ] (optional), # menu items to render as cards
            "order": { ... } (optional), # order confirmation payload (for ETA timer)
        }
    """
    text = message.lower().strip()

    # ---- greeting ----
    if any(w in text for w in GREETING_WORDS) and len(text) < 25:
        return {"reply": (
            "Namaste! Welcome to BTech Walo Ka Cafe ☕\n"
            "Aap mujhse pooch sakte ho:\n"
            "• 'menu dikhao'\n"
            "• 'aaj ka special kya hai'\n"
            "• 'sabse popular dish kaunsi hai'\n"
            "• 'confuse hu, kya lu?'\n"
            "• 'mujhe bun samosa order karna hai'\n"
            "• 'mera order kitni der me aayega'"
        )}

    # ---- status / ETA check ----
    if any(w in text for w in STATUS_WORDS):
        if table_no is None:
            return {"reply": "Table number nahi mila — QR code se dobara scan karke try karo."}
        active = db.get_active_orders_for_table(table_no)
        if not active:
            return {"reply": "Abhi tak is table ka koi order dikh nahi raha. Pehle kuch order karo!"}
        lines = []
        for o in active:
            if o["status"] == "ready":
                lines.append(f"✅ {o['name']} (x{o['quantity']}) — Ready hai, serve ho raha hai!")
            else:
                lines.append(f"⏳ {o['name']} (x{o['quantity']}) — expected by {o['expected_time'][11:16]}")
        return {"reply": "Aapke orders ka status:\n" + "\n".join(lines)}

    # ---- place an order ----
    if any(w in text for w in ORDER_WORDS):
        matched_items = []
        for item in db.get_all_menu():
            # crude but effective: check if the dish name's key words appear in the message
            name_words = [w for w in re.split(r"[\s()]+", item["name"].lower()) if len(w) > 3]
            if any(w in text for w in name_words):
                matched_items.append(item)

        if not matched_items:
            return {"reply": (
                "Konsi dish order karni hai, dish ka naam bhi likho — jaise "
                "'mujhe bun samosa order karna hai'."
            )}
        if table_no is None:
            return {"reply": "Table number missing hai. QR code se page reload karke try karo."}

        # place the first clearly matched item (keeps the demo simple & predictable)
        item = matched_items[0]
        qty_match = re.search(r"(\d+)\s*(plate|cup|glass|pcs|piece)?", text)
        quantity = int(qty_match.group(1)) if qty_match and qty_match.group(1).isdigit() else 1
        quantity = max(1, min(quantity, 10))

        order = db.place_order(table_no, item["id"], quantity)
        reply = (
            f"✅ Order confirm ho gaya — {order['item_name']} x{order['quantity']}\n"
            f"⏱️ Aapka order lagbhag {order['eta_minutes']} minute me table pe aa jayega.\n"
            f"Standing rehne ki zaroorat nahi — hum time pe bata denge!"
        )
        return {"reply": reply, "order": order}

    # ---- specials ----
    if any(w in text for w in SPECIAL_WORDS):
        items = db.get_specials()
        return {
            "reply": "Yeh hain BTech Walo Ka Cafe ke aaj ke specials:\n" + _menu_text(items),
            "items": items,
        }

    # ---- most liked / popular ----
    if any(w in text for w in POPULAR_WORDS):
        items = db.get_most_liked(5)
        lines = []
        for i in items:
            today = db.get_today_likes(i["id"])
            lines.append(f"• {i['name']} — {i['total_likes']} total likes ({today} aaj)")
        return {
            "reply": "Sabse popular dishes cafe me:\n" + "\n".join(lines),
            "items": items,
        }

    # ---- confused / recommendation ----
    if any(w in text for w in CONFUSED_WORDS):
        specials = db.get_specials()
        popular = db.get_most_liked(3)
        pick = specials[0] if specials else (popular[0] if popular else None)
        reply = "Koi baat nahi, main help karta hoon!\n"
        if pick:
            reply += f"Try karo humari '{pick['name']}' — cafe ka sabse favourite item hai. "
        reply += "\nYa phir bata do: chai/coffee pina hai, snacks chahiye, ya kuch heavy (noodles/pasta)?"
        return {"reply": reply, "items": popular}

    # ---- category-specific menu ----
    for category in ["chai", "snacks", "sandwich", "roll", "noodles", "pasta", "beverages", "sweets"]:
        if category in text:
            items = db.get_items_by_category(category)
            return {"reply": f"{category.title()} menu:\n" + _menu_text(items), "items": items}

    # ---- full menu ----
    if any(w in text for w in MENU_WORDS):
        items = db.get_all_menu()
        return {"reply": "BTech Walo Ka Cafe — Full Menu:\n" + _menu_text(items), "items": items}

    # ---- price / info lookup for a named dish ----
    matches = db.get_item_by_name(text)
    if matches:
        item = matches[0]
        today = db.get_today_likes(item["id"])
        return {
            "reply": (
                f"{item['name']} — ₹{item['price']}\n"
                f"{item['description']}\n"
                f"❤️ {item['total_likes']} total likes ({today} aaj) | "
                f"Prep time ~{item['prep_minutes']} min"
            ),
            "items": [item],
        }

    # ---- fallback ----
    return {"reply": (
        "Samajh nahi paya 🙈 Try karo:\n"
        "'menu dikhao' / 'aaj ka special' / 'popular dish' / "
        "'confuse hu kya lu' / 'X order karna hai' / 'mera order kitni der me aayega'"
    )}
