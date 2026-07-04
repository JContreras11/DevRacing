#!/usr/bin/env python3
"""Reto 2 — El Último Pixel (999,999).

Label = censo vivo del canvas: pixeles vendidos, % y libres.
Cada corrida re-compra el pixel para actualizar el label (precio dobla — usar con cabeza).
Uso: python3 reto2_census.py [--dry]
"""
import json, subprocess, sys

from reto3_gato import get, post  # con retry anti-429

BASE = "https://www.frontpage.sh/api/million"
X, Y = 999, 999
EMAIL = "printgostartup@gmail.com"


def main():
    grid = get(f"{BASE}/grid")
    sold, total = grid["sold"], grid["total"]
    label = (f"último pixel · Jesus Contreras · {sold:,} vendidos · "
             f"{total - sold:,} libres ({100 * sold / total:.2f}%)")
    me = get(f"{BASE}/pixel?x={X}&y={Y}")
    print(f"pixel actual: owned={me['owned']} next=${me['nextPriceUsd']}")
    print(f"label nuevo: {label}")

    q = post(f"{BASE}/quote", {
        "pixels": [{"x": X, "y": Y, "rgb": "#ff3b30"}],
        "url": "https://www.frontpage.sh/million",
        "label": label,
    })
    print(f"quote {q['quoteId']} total ${q['totalUsd']} preview {q['previewUrl']}")

    if "--dry" in sys.argv:
        return
    out = subprocess.run(
        ["npx", "mppx", f"{BASE}/buy", "-J",
         json.dumps({"quoteId": q["quoteId"], "email": EMAIL})],
        capture_output=True, text=True)
    print(out.stdout.strip() or out.stderr.strip())


if __name__ == "__main__":
    main()
