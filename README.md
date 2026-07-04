# Dev Racing × frontpage.sh/million — entrega

Wallet agente (mppx): `0x9BC9B4a9065fa6cfA7dF51cE58F7Bb10FC4871E6`

## 🪙 Reto 1 — One Dollar Challenge
Logo **"500"** pixel-art (128 pixeles, un solo buy de **$0.64** ≤ $1.00).

- Coordenadas: bloque (480,566) → (519,584), 40×19
- Color: `#13202d` · link: https://500.co · label: "500 Global"
- **buyId entrega: `01KWQG9F0X3PK0T02D4DJ46K96`** (128 settled, 0 lost)
- Preview: https://www.frontpage.sh/million/preview?id=TNwF0Uvw1a8P
- Pipeline: PNG → resize LANCZOS 40px → umbral alpha/luma → quote → buy (`logo_pixels.json`)

## 🎯 Reto 2 — One Pixel Challenge
**El Último Pixel** — (999,999), la esquina final del canvas.

Label = censo vivo del canvas mismo (autorreferencial): cuántos pixeles
vendidos, cuántos libres, % — leído de `/api/million/grid`. Link al propio
board. `python3 reto2_census.py` lo re-compra con datos frescos (cada update
dobla precio — el bot lo sabe y lo imprime).

- Pixel entrega: **(999,999)** rojo `#ff3b30`
- buyId inicial: `01KWQGB7Y6PAWS4BDYY3NZRHG5`
- Demo: correr el script → label se actualiza con el censo del momento

## ⭕❌ Reto 3 — Gato en el canvas
`python3 reto3_gato.py` — humano (X roja `#ff3b30`) vs **bot minimax** (O azul `#007aff`).

- Tablero 3×3 espaciado (3px), busca 9 pixeles vírgenes solo → tablero nuevo
  por partida, cada casilla se pinta UNA vez ($0.045/partida máx)
- Estado SIEMPRE leído del canvas (`GET /api/million/pixel`), no memoria local
- Detección automática de ganador/empate + bot imbatible (minimax)
- Partida de prueba jugada en (530,590) — bot ganó con diagonal

## Archivos
- `reto2_census.py` — bot censo del último pixel
- `reto3_gato.py` — gato interactivo (tests en `test()`)
- `logo_pixels.json` / `logo_quote.json` — datos del buy del reto 1
