#!/usr/bin/env python3
"""Reto 3 — Gato en el canvas de frontpage.sh/million.

Tablero: 9 pixeles en 3×3 espaciado (SPACING px) para verse desde lejos.
X = humano (rojo), O = bot minimax (azul), vacío = pixel virgen.
El estado SIEMPRE se lee del canvas (GET /pixel), no de memoria local.
Cada casilla se pinta una sola vez por partida (economía: $0.045/partida máx).

Uso:
  python3 reto3_gato.py                # busca tablero virgen y juega
  python3 reto3_gato.py --origin 530 590
"""
import json, subprocess, sys, time, urllib.error, urllib.request

BASE = "https://www.frontpage.sh/api/million"
EMAIL = "printgostartup@gmail.com"
SPACING = 3          # separación entre casillas
X_COLOR = "#ff3b30"  # humano
O_COLOR = "#007aff"  # bot
LINES = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]


def _open(req):
    # retry en 429 — el API rate-limitea
    for wait in (0, 3, 8, 15):
        if wait:
            time.sleep(wait)
        try:
            return json.load(urllib.request.urlopen(req))
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
    raise SystemExit("rate limit persistente, espera un poco")


def get(url):
    return _open(url)


def post(url, body):
    return _open(urllib.request.Request(url, data=json.dumps(body).encode(),
                                        headers={"content-type": "application/json"}))


def cells(ox, oy):
    return [(ox + SPACING * (i % 3), oy + SPACING * (i // 3)) for i in range(9)]


def find_virgin_board(start=(530, 590)):
    grid = get(f"{BASE}/grid")
    occ = {(p["x"], p["y"]) for p in grid["pixels"]}
    span = 2 * SPACING + 1
    for oy in range(start[1], 1000 - span - 2):
        for ox in range(start[0], 1000 - span - 2):
            # región completa libre (con margen 2) — no entrelazar con otros tableros
            if all((ox + dx, oy + dy) not in occ
                   for dy in range(-2, span + 2) for dx in range(-2, span + 2)):
                return ox, oy
    raise SystemExit("no hay tablero virgen")


def read_board(ox, oy):
    """Estado desde el canvas mismo — regla del reto."""
    board = []
    for (x, y) in cells(ox, oy):
        p = get(f"{BASE}/pixel?x={x}&y={y}")
        rgb = (p.get("rgb") or "").lower()
        board.append("X" if rgb == X_COLOR else "O" if rgb == O_COLOR else ".")
    return board


def winner(b):
    for a, m, c in LINES:
        if b[a] != "." and b[a] == b[m] == b[c]:
            return b[a]
    return "empate" if "." not in b else None


def minimax(b, player):
    w = winner(b)
    if w == "O": return 1, None
    if w == "X": return -1, None
    if w == "empate": return 0, None
    best = (-2, None) if player == "O" else (2, None)
    for i in range(9):
        if b[i] == ".":
            b[i] = player
            s, _ = minimax(b, "X" if player == "O" else "O")
            b[i] = "."
            if (player == "O" and s > best[0]) or (player == "X" and s < best[0]):
                best = (s, i)
    return best


def buy_cell(ox, oy, i, mark):
    x, y = cells(ox, oy)[i]
    color = X_COLOR if mark == "X" else O_COLOR
    q = post(f"{BASE}/quote", {
        "pixels": [{"x": x, "y": y, "rgb": color}],
        "url": "https://www.frontpage.sh/million",
        "label": f"gato DevRacing: {mark} en casilla {i+1}",
    })
    out = subprocess.run(
        ["npx", "mppx", f"{BASE}/buy", "-J",
         json.dumps({"quoteId": q["quoteId"], "email": EMAIL})],
        capture_output=True, text=True)
    r = json.loads(out.stdout.strip().splitlines()[-1])
    assert r["ok"] and r["lostCount"] == 0, r
    print(f"  {mark} → ({x},{y}) ${q['totalUsd']}")


def show(b):
    for r in range(3):
        print("  " + " ".join(b[3 * r:3 * r + 3]).replace(".", "·"))


def main():
    if "--origin" in sys.argv:
        i = sys.argv.index("--origin")
        ox, oy = int(sys.argv[i + 1]), int(sys.argv[i + 2])
    else:
        ox, oy = find_virgin_board()
    print(f"tablero en ({ox},{oy}), casillas 1-9, tú eres X\n")
    while True:
        b = read_board(ox, oy)
        show(b)
        w = winner(b)
        if w:
            print(f"\n{'¡empate!' if w == 'empate' else f'gana {w}'}")
            break
        mv = int(input("tu casilla (1-9): ")) - 1
        if b[mv] != ".":
            print("ocupada"); continue
        buy_cell(ox, oy, mv, "X")
        b = read_board(ox, oy)          # releer del canvas, no confiar en local
        if winner(b):
            show(b); print(f"\ngana X" if winner(b) == "X" else "\n¡empate!"); break
        _, i = minimax(b, "O")
        buy_cell(ox, oy, i, "O")


if __name__ == "__main__":
    main()


def test():
    b = list("XX.OO....")
    assert minimax(b, "O")[0] == 1 and minimax(b, "O")[1] in (2, 5)  # ambas fuerzan victoria
    assert minimax(list("XX.O....."), "O")[1] == 2                   # bloqueo obligado
    assert winner(list("XXXOO....")) == "X"
    assert winner(list("XOXXOXOXO")) == "empate"
