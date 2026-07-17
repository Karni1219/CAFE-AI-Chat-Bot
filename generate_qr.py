"""
generate_qr.py
---------------
Generates one QR code image per table. Each QR points to
http://<your-server-address>/table/<table_no> — print these and stick
one on each table. When a customer scans it, it opens the chatbot
straight to their table's ordering page.

Usage:
    python generate_qr.py --host 192.168.1.10 --port 5000 --tables 8

If you're just demoing on your own laptop, --host can stay as your
machine's local IP (find it with `ipconfig` / `ifconfig`) so that phones
on the same WiFi can scan and open it.
"""

import argparse
import os
import qrcode


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1", help="Server IP/hostname phones will hit")
    parser.add_argument("--port", default="5000", help="Server port")
    parser.add_argument("--tables", type=int, default=8, help="Number of tables to generate QR codes for")
    parser.add_argument("--out", default="qr_codes", help="Output folder for QR images")
    args = parser.parse_args()

    os.makedirs(args.out, exist_ok=True)

    for table_no in range(1, args.tables + 1):
        url = f"http://{args.host}:{args.port}/table/{table_no}"
        img = qrcode.make(url)
        path = os.path.join(args.out, f"table_{table_no}.png")
        img.save(path)
        print(f"Table {table_no}: {url} -> {path}")

    print(f"\nDone. Print the PNGs in '{args.out}/' and stick one on each table.")


if __name__ == "__main__":
    main()
