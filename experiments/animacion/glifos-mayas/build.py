#!/usr/bin/env python3
"""Writes datos.js for film.html and asserts every figure and line the ten tests put on screen.

Sources: web/zones.json (SIAPA's weekly calendar, checked 2026-11-03), api/data/rotation.json,
api/internal/bot/messages.go (when the reminders come), web/index.html (the bot's handle) and web/llms.txt (free).
The asserts pin the 3 Nov 2026 calendar on purpose: when SIAPA changes the days they fail, and the films need a new look.
"""
import json
import pathlib

here = pathlib.Path(__file__).resolve().parent
repo = here.parents[2]

z = json.loads((repo / "web/zones.json").read_text())
rot = json.loads((repo / "api/data/rotation.json").read_text())
zonas = z["zones"]
assert [x["zone"] for x in zonas] == [1, 2, 3, 4, 5, 6, 7]
assert z["checked"] == rot["checked"] == "2026-11-03"

ING = ["sun", "mon", "tue", "wed", "thu", "fri", "sat"]
for x in zonas:  # zones.json and rotation.json say the same days
    assert sorted(ING[d] for d in x["weekdays"]) == sorted(rot["zones"][str(x["zone"])]), x["zone"]

ORDEN = [1, 2, 3, 4, 5, 6, 0]  # lunes … domingo (0 = domingo in zones.json)
NOMBRES = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
dias = [{"n": n, "z": [x["zone"] for x in zonas if d in x["weekdays"]]} for n, d in zip(NOMBRES, ORDEN)]

total = sum(len(x["weekdays"]) for x in zonas)
assert total == sum(len(d["z"]) for d in dias) == 24
assert [len(d["z"]) for d in dias] == [4, 3, 2, 4, 3, 3, 5]
assert min(dias, key=lambda d: len(d["z"]))["n"] == "Miércoles"
assert max(dias, key=lambda d: len(d["z"]))["n"] == "Domingo"
assert divmod(total, 20) == (1, 4)  # 24 = 1 × 20 + 4 in the bar-and-dot count

msg = (repo / "api/internal/bot/messages.go").read_text()
assert "dos días antes y otra vez la noche antes" in msg  # Telegram's reminders
assert "AvisoAguaGDLbot" in (repo / "web/index.html").read_text()
assert "avisos gratuitos por Telegram" in (repo / "web/llms.txt").read_text()  # «Gratis, por Telegram»

datos = {"zonas": 7, "total": total, "casillas": 49, "dias": dias, "revisado": z["checked"], "bot": "@AvisoAguaGDLbot"}
(here / "datos.js").write_text("/* written by build.py; do not edit */\nwindow.DATOS = " + json.dumps(datos, ensure_ascii=False) + ";\n")
print("datos.js:", total, "días de corte por semana;", [len(d["z"]) for d in dias])
