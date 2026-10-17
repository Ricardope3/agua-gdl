"""Votómetro: validate the data and write the static list in web/votometro.html.

    python3 pipelines/votometro.py --source ~/agua-gdl-notes/votometro/fuente.json
        Rebuilds web/votometro.json from the private editorial file, keeping only statements and
        events checked by two people (one of them not "IA"), without internal notes, then renders.
    python3 pipelines/votometro.py
        Validates web/votometro.json against web/diputados.js and renders web/votometro.html.
    python3 pipelines/votometro.py --check
        Same validation; fails if web/votometro.html is stale. Writes nothing.
    python3 pipelines/votometro.py --source FILE --drafts --out DIR
        Preview for review: also shows unchecked statements and events, without archive links, in DIR
        (a copy of web/). Never point --out at web/ with --drafts.
"""
import argparse
import datetime
import html
import json
import pathlib
import re
import sys
import unicodedata
import urllib.parse
import zoneinfo

root = pathlib.Path(__file__).resolve().parent.parent
PUBLIC = root / "web/votometro.json"
PAGE = root / "web/votometro.html"

STANCES = {"a_favor": "A favor", "en_contra": "En contra", "condicionado": "Con condiciones", "sin_postura": "Sin postura pública"}
STRIP_ORDER = ["a_favor", "condicionado", "sin_postura", "en_contra"]
MEDIA = {"video", "post", "boletin", "nota", "sesion", "correo"}
EVENT_TYPES = {"pleno", "comision", "video_grupal", "rueda_de_prensa", "reunion_informativa"}
EVENT_STATUS = {"programada": "programada", "celebrada": "celebrada", "no_celebrada": "no se celebró por falta de quórum", "pospuesta": "pospuesta"}
ATTENDANCE = {"presente": "asistió", "ausente": "no asistió", "licencia": "con licencia", "desconocido": "sin dato"}
VOTES = {"a_favor": "votó a favor", "en_contra": "votó en contra", "abstencion": "se abstuvo", "no_voto": "no votó", "ausente": "no asistió"}
MONTHS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
INTERNAL = {"checked_by", "note"}
TODAY = datetime.datetime.now(zoneinfo.ZoneInfo("America/Mexico_City")).date()

errors = []
DRAFTS = False


def fail(msg):
    errors.append(msg)


def roster():
    """{id: (name, seat, party)} from the rows of web/diputados.js, which are JSON arrays."""
    out = {}
    for line in (root / "web/diputados.js").read_text().splitlines():
        line = line.strip().rstrip(",")
        if line.startswith('["'):
            name, _email, _x, _fb, info = json.loads(line)
            out[info["id"]] = (name, f"Distrito {info['d']}" if info["d"] else "Representación proporcional", info["p"])
    assert len(out) == 38, f"expected 38 deputies in diputados.js, found {len(out)}"
    return out


def date(s, where):
    try:
        d = datetime.date.fromisoformat(s)
    except (TypeError, ValueError):
        fail(f"{where}: bad date {s!r}")
        return None
    if d > TODAY:
        fail(f"{where}: date {s} is in the future")
    return d


def url(u, where, required=True):
    if u is None and not required:
        return
    if not isinstance(u, str) or not u.startswith("https://"):
        fail(f"{where}: URL must start with https:// ({u!r})")


def published(item):
    if DRAFTS:
        return item.get("quote") is not False and ("eid" in item or bool(item.get("quote")))
    checks = set(item.get("checked_by") or [])
    return len(checks) >= 2 and any(c != "IA" for c in checks)


def validate(data, ids, public):
    known = lambda key, where: key.isdigit() and int(key) in ids or fail(f"{where}: unknown deputy id {key!r}")
    date(data.get("updated"), "updated")
    for name, com in data.get("committees", {}).items():
        url(com.get("url"), f"committees.{name}")
        for key in com.get("members", {}):
            known(key, f"committees.{name}")
    sids = set()
    for key, dep in data.get("deputies", {}).items():
        known(key, "deputies")
        for s in dep.get("statements", []):
            where = f"deputies.{key}.{s.get('sid')}"
            if s.get("sid") in sids:
                fail(f"{where}: duplicate sid")
            sids.add(s.get("sid"))
            date(s.get("date"), where)
            if s.get("time") is not None and not re.fullmatch(r"\d\d:\d\d", s["time"]):
                fail(f"{where}: bad time {s['time']!r}")
            if s.get("stance") is not None and s["stance"] not in STANCES:
                fail(f"{where}: unknown stance {s['stance']!r}")
            if s.get("paraphrase") and s.get("stance"):
                fail(f"{where}: a paraphrase is context and can't set a stance")
            if s.get("medium") not in MEDIA:
                fail(f"{where}: unknown medium {s.get('medium')!r}")
            if public or published(s):
                quote = s.get("quote") or ""
                if not quote.strip():
                    fail(f"{where}: a published statement needs a verbatim quote")
                if len(quote.split()) > 40:
                    fail(f"{where}: quote longer than 40 words")
                url(s.get("url"), where)
                if s.get("capture") != "privada" and not DRAFTS:
                    url(s.get("archive_url"), f"{where} archive_url")
                if s.get("medium") == "video" and not s.get("t"):
                    fail(f"{where}: a video quote needs its timestamp (t)")
                if s.get("appears_in") and s["appears_in"] not in {ev.get("eid") for ev in data.get("events", [])} and not public:
                    fail(f"{where}: appears_in names an unknown event")
            if public and INTERNAL & s.keys():
                fail(f"{where}: internal fields in the public file")
    last = None
    for ev in data.get("events", []):
        where = f"events.{ev.get('eid')}"
        d = date(ev.get("date"), where)
        if d and last and d < last:
            fail(f"{where}: events must be in date order")
        last = d or last
        if ev.get("type") not in EVENT_TYPES:
            fail(f"{where}: unknown type {ev.get('type')!r}")
        if ev.get("type") in {"pleno", "comision"} and ev.get("status") not in EVENT_STATUS:
            fail(f"{where}: unknown status {ev.get('status')!r}")
        for src in ev.get("sources", []):
            url(src.get("url"), where)
            if (public or published(ev)) and not DRAFTS:
                url(src.get("archive_url"), f"{where} archive_url")
        for key, value in (ev.get("attendance") or {}).items():
            known(key, f"{where}.attendance")
            if value not in ATTENDANCE:
                fail(f"{where}: unknown attendance {value!r}")
        for key, value in (ev.get("votes") or {}).items():
            known(key, f"{where}.votes")
            if value not in VOTES:
                fail(f"{where}: unknown vote {value!r}")
        if (ev.get("attendance") or ev.get("votes")) and not ev.get("attendance_basis"):
            fail(f"{where}: attendance or votes need attendance_basis (official or reported)")
        if public and INTERNAL & ev.keys():
            fail(f"{where}: internal fields in the public file")
    for c in data.get("corrections", []):
        date(c.get("date"), "corrections")


def strip(item):
    return {k: v for k, v in item.items() if k not in INTERNAL}


def public_from(source):
    deputies = {}
    for key, dep in source.get("deputies", {}).items():
        statements = [strip(s) for s in dep.get("statements", []) if published(s)]
        rest = {k: v for k, v in strip(dep).items() if k != "statements" and v is not None}
        if statements or rest:
            deputies[key] = {"statements": statements, **rest}
    return {
        "updated": source["updated"],
        "asked": source.get("asked"),
        "committees": source.get("committees", {}),
        "deputies": dict(sorted(deputies.items(), key=lambda kv: int(kv[0]))),
        "events": [strip(ev) for ev in source.get("events", []) if published(ev)],
        "corrections": source.get("corrections", []),
    }


def long_date(s):
    d = datetime.date.fromisoformat(s)
    return f"{d.day} de {MONTHS[d.month - 1]} de {d.year}"


def sort_key(s):
    return (s["date"], s.get("time") or "00:00")


def collate(name):
    return unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().casefold()


e = html.escape


def link(href, text):
    return f'<a href="{e(href)}" rel="noopener" target="_blank">{e(text)}</a>'


def cite(s):
    when = long_date(s["date"]) + (f", {s['t']} del video" if s.get("t") else "")
    parts = [f"{e(s['outlet'])}, {when}", link(s["url"], "Fuente")]
    if s.get("archive_url"):
        parts.append(link(s["archive_url"], "Archivo"))
    elif s.get("capture") == "privada":
        parts.append("Archivo: captura privada")
    return " · ".join(parts)


def quote_block(s, extra=""):
    context = f'<small class="context">{e(s["context"])}</small>' if s.get("context") else ""
    said = f'<p class="para">Según {e(s["outlet"])}: {e(s["quote"])}</p>' if s.get("paraphrase") else f'<blockquote>«{e(s["quote"])}»</blockquote>'
    return f'<figure class="quote{extra}">{said}<figcaption>{cite(s)}</figcaption>{context}</figure>'


def stance_of(statements):
    counted = sorted((s for s in statements if s.get("stance")), key=sort_key)
    return (counted[-1]["stance"], counted[-1], counted[:-1]) if counted else ("sin_postura", None, [])


def chip(stance, explicit):
    label = "Dice que aún no decide" if stance == "sin_postura" and explicit else STANCES[stance]
    return f'<span class="chip chip-{stance}">{label}</span>'


def render(data, ids):
    updated = long_date(data["updated"])
    committees = data.get("committees", {})
    events = data.get("events", [])
    rows, stances = [], {}
    for did, (name, seat, party) in ids.items():
        dep = data.get("deputies", {}).get(str(did), {})
        statements = dep.get("statements", [])
        stance, latest, older = stance_of(statements)
        stances[did] = stance
        roles = [f"{com['name']} ({com['members'][str(did)].lower()})" for com in committees.values() if str(did) in com.get("members", {})]
        info = " · ".join([seat, party, *(f"Comisión de {r}" for r in roles)])
        body = [quote_block(latest)] if latest else []
        changed = [s for s in older if s["stance"] != stance]
        if changed:
            body.insert(0, f'<p class="changed">Cambió de postura: antes, {STANCES[changed[-1]["stance"]].lower()} ({long_date(changed[-1]["date"])}).</p>')
        asked = data.get("asked")
        if asked and stance == "sin_postura":
            reply = dep.get("reply")
            sent = long_date(asked["sent"][:10])
            if reply:
                body.append(f'<p class="facts">Le preguntamos por correo el {sent}. Respondió el {long_date(reply["date"])}.</p>')
            elif asked["deadline"][:10] <= data["updated"]:
                body.append(f'<p class="facts">Le preguntamos por correo el {sent}. Sin respuesta al {long_date(asked["deadline"][:10])}.</p>')
            else:
                body.append(f'<p class="facts">Le preguntamos por correo el {sent}; puede responder hasta el {long_date(asked["deadline"][:10])}.</p>')
        for ev in (ev for ev in events if ev["type"] in {"pleno", "comision"}):
            label = e(ev.get("short_title") or ev["title"])
            source = f' ({e(ev["attendance_short"])})' if ev.get("attendance_short") else ""
            if str(did) in (ev.get("votes") or {}):
                body.append(f'<p class="facts">{label}: {VOTES[ev["votes"][str(did)]]}{source}.</p>')
            elif str(did) in (ev.get("attendance") or {}):
                body.append(f'<p class="facts">{label}: {ATTENDANCE[ev["attendance"][str(did)]]}{source}.</p>')
        history = [s for s in sorted(statements, key=sort_key, reverse=True) if s is not latest]
        if history:
            items = "".join(f"<li>{quote_block(s, '' if s.get('stance') else ' aside')}<small>{STANCES[s['stance']] if s.get('stance') else 'No define postura'}</small></li>" for s in history)
            body.append(f'<details><summary>Otras declaraciones ({len(history)})</summary><ul class="history">{items}</ul></details>')
        explicit = latest is not None and latest["stance"] == "sin_postura"
        error = "mailto:soporte@aguagdl.com?subject=" + urllib.parse.quote(f"Votómetro: {name}")
        rows.append((stance != "sin_postura", collate(name), "\n".join([
            f'<li id="d-{did}" data-stance="{stance}" data-group="{e(party)}"{" data-hacienda" if str(did) in committees.get("hacienda", {}).get("members", {}) else ""}>',
            f'  <div class="row-head"><div class="who"><a class="name" href="https://www.congresojal.gob.mx/diputados/perfil?id_dip={did}" rel="noopener" target="_blank">{e(name)}</a><small>{e(info)}</small></div>{chip(stance, explicit)}</div>',
            *(f"  {b}" for b in body),
            f'  <p class="act"><a href="/escribe?dip={did}#lista"><svg class="i" aria-hidden="true"><use href="/icons.svg?v=4#mail"/></svg>Escribirle</a><a href="{e(error)}">¿Un error?</a></p>',
            "</li>",
        ])))
    rows.sort(key=lambda r: r[:2])
    counts = {s: sum(1 for v in stances.values() if v == s) for s in STANCES}
    cells = "".join(f'<span class="cell cell-{s}"></span>' for s in STRIP_ORDER for _ in range(counts[s]))
    summary = "\n".join([
        f'<p class="updated">Actualizado el {updated}.</p>',
        '<ul class="counts">',
        *(f'  <li class="count-{s}"><strong>{counts[s]}</strong> {STANCES[s].lower()}</li>' for s in STRIP_ORDER),
        "</ul>",
        f'<div class="strip" aria-hidden="true">{cells}<span class="mark mark-yes"></span></div>',
    ])
    corrections = data.get("corrections", [])
    log = "\n".join(f'<li><strong>{long_date(c["date"])}</strong>: {e(c["text"])}' + (f' ({link(c["url"], "fuente")})' if c.get("url") else "") + "</li>" for c in sorted(corrections, key=lambda c: c["date"], reverse=True))
    sessions = []
    for ev in (ev for ev in events if ev["type"] in {"pleno", "comision"}):
        srcs = ", ".join(link(src["url"], src["outlet"]) + (" (" + link(src["archive_url"], "archivo") + ")" if src.get("archive_url") else "") for src in ev.get("sources", []))
        status = EVENT_STATUS[ev["status"]]
        sessions.append(f'<li><strong>{long_date(ev["date"])}</strong>: {e(ev["title"])}, {status}' + (f'. Tema: {e(ev["agenda_item"])}' if ev.get("agenda_item") else "") + f". {e(ev.get('attendance_basis', ''))} Fuentes: {srcs}.</li>")
    asked = data.get("asked")
    question = "\n".join([
        '<section aria-labelledby="pregunta">',
        '  <h2 id="pregunta">Les preguntamos</h2>',
        f'  <p>El {long_date(asked["sent"][:10])} le escribimos a cada una de las 38 diputaciones, por separado, a su correo institucional, para preguntarle su postura. Publicamos cada respuesta tal cual, con su fecha, aunque llegue después del {long_date(asked["deadline"][:10])}.</p>',
        "</section>",
    ]) if asked else ""
    return {
        "nota": f'<p class="note">«Sin postura pública» quiere decir que, al {updated}, no encontramos una declaración suya que cumpla nuestra regla (ver <a href="#como">Cómo lo hacemos</a>).</p>',
        "resumen": summary,
        "pregunta": question,
        "lista": "\n".join(r[2] for r in rows),
        "sesiones": "\n".join(sessions) or "<li>Todavía no hay sesiones con asistencia o votos registrados.</li>",
        "correcciones": log or "<li>Sin correcciones por ahora.</li>",
    }, counts


def fill(page, parts):
    for name, content in parts.items():
        page, n = re.subn(rf"(<!-- votometro:{name}:start -->).*?([ \t]*<!-- votometro:{name}:end -->)", lambda m: m.group(1) + "\n" + (content + "\n" if content else "") + m.group(2), page, flags=re.S)
        assert n == 1, f"markers for {name!r} not found in votometro.html"
    return page


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=pathlib.Path, help="private editorial file to rebuild web/votometro.json from")
    ap.add_argument("--check", action="store_true", help="fail if web/votometro.html is stale; write nothing")
    ap.add_argument("--drafts", action="store_true", help="with --source and --out: include unchecked items, for review")
    ap.add_argument("--out", type=pathlib.Path, help="write votometro.json and votometro.html here instead of web/")
    args = ap.parse_args()
    global DRAFTS
    if args.drafts:
        if not (args.source and args.out) or args.out.resolve() == PAGE.parent:
            sys.exit("votometro: --drafts needs --source and an --out other than web/")
        DRAFTS = True
    ids = roster()
    if args.source:
        source = json.loads(args.source.expanduser().read_text())
        validate(source, ids, public=False)
        data = public_from(source)
    else:
        data = json.loads(PUBLIC.read_text())
    validate(data, ids, public=True)
    if errors:
        sys.exit("votometro: " + "\n  ".join(["invalid data:", *errors]))
    parts, counts = render(data, ids)
    page = fill(PAGE.read_text(), parts)
    text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if args.check:
        stale = [p.name for p, new in [(PAGE, page), (PUBLIC, text)] if p.read_text() != new]
        if stale:
            sys.exit(f"votometro: stale {', '.join(stale)}; run python3 pipelines/votometro.py")
    else:
        out = args.out.expanduser() if args.out else PAGE.parent
        (out / PUBLIC.name).write_text(text)
        (out / PAGE.name).write_text(page)
    print("  ".join(f"{STANCES[s]}: {counts[s]}" for s in STANCES))


main()
