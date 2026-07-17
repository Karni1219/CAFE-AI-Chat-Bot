"""
app.py
------
Flask backend for BTech Walo Ka Cafe.

Flow:
    1. Customer scans the QR code on the table -> lands on /table/<table_no>
    2. That page loads a chat widget backed by /api/chat
    3. Customer can ask about menu/specials/popular dishes, or place an order
       right there without waiting for staff.
    4. Once an order is placed, the page shows a live countdown to the
       customer's own phone using the ETA the backend calculated.
"""

from flask import Flask, render_template, request, jsonify
import db
import chatbot

app = Flask(__name__)


@app.route("/")
def home():
    """Simple landing page listing demo tables (stand-in for scanning real QR codes)."""
    return render_template("home.html", tables=range(1, 9))


@app.route("/table/<int:table_no>")
def table_page(table_no):
    """This is the page a customer's QR code actually points to."""
    return render_template("chat.html", table_no=table_no)


@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.get_json(force=True)
    message = data.get("message", "")
    table_no = data.get("table_no")
    result = chatbot.get_response(message, table_no)
    return jsonify(result)


@app.route("/api/menu")
def api_menu():
    return jsonify(db.get_all_menu())


@app.route("/api/like", methods=["POST"])
def api_like():
    data = request.get_json(force=True)
    item_id = data.get("item_id")
    table_no = data.get("table_no")
    updated = db.add_like(item_id, table_no)
    if updated is None:
        return jsonify({"error": "item not found"}), 404
    today = db.get_today_likes(item_id)
    return jsonify({"item": updated, "today_likes": today})


@app.route("/api/orders/<int:table_no>")
def api_orders(table_no):
    """Used by the frontend countdown timer to poll live order status."""
    return jsonify(db.get_active_orders_for_table(table_no))


if __name__ == "__main__":
    db.init_db()
    import menu_seed
    menu_seed.seed()
    app.run(debug=True, host="0.0.0.0", port=5000)
