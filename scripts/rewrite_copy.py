#!/usr/bin/env python3
"""Rewrite a page's copy as data, keeping every claim, link and tag.

    rewrite_copy.py extract PAGE.html [OUT.jsonl]      text blocks, one JSON per line: i, h, k, ctx, t
    rewrite_copy.py apply PAGE.html EDITS.jsonl... [--check]
                                                       EDITS lines: {"i": n, "h": "...", "new": "..."}
    rewrite_copy.py review PAGE.html EDITS.jsonl...    old and new plain text of each edit, with warnings
    rewrite_copy.py pair OLD.html NEW.html [...]       compare a regenerated page block by block
    rewrite_copy.py pair --ref REF PAGE.html... [--show] same, against PAGE.html as committed at REF (--show prints each change)
    rewrite_copy.py json-extract DATA.json REGEX... [--out=OUT.jsonl]
                                                       string fields whose path (.promesas[3].nota) matches
    rewrite_copy.py json-apply DATA.json EDITS.jsonl... [--check]
                                                       EDITS lines: {"p": path, "h": "...", "new": "..."}

A block's text `t` shows each tag that carries attributes (links, spans, abbr…) as a numbered
placeholder, <a1>…</a1> or <img2/>. A rewrite must keep every placeholder, once, under the same
parent; it may add or drop <strong>, <b>, <em> and <i>, and change nothing else in the page.
Each edit must keep the block's numbers, dates, weekdays, months, «quotes», names, negations
and hedges, and add no cause, no new charged word and no new figure: errors block `apply`,
warnings are for a reader. Script, style, svg, nav, footer and generator-marked regions
(<!-- X --> … <!-- /X -->) are never touched.
"""
import hashlib
import html
import json
import re
import subprocess
import sys
import unicodedata
from collections import Counter
from html.parser import HTMLParser

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
INLINE = {"a", "abbr", "b", "bdi", "bdo", "br", "cite", "data", "dfn", "em", "i", "img", "kbd", "mark", "q",
          "s", "samp", "small", "span", "strong", "sub", "sup", "time", "u", "var", "wbr"}
FREE = {"b", "strong", "em", "i"}  # may be added or dropped when they carry no attributes
SKIP = {"script", "style", "svg", "noscript", "template", "code", "pre", "textarea", "select", "iframe",
        "video", "audio", "canvas", "math", "nav", "footer", "head", "object", "button", "input", "form"}
UI = {"label", "legend", "summary", "option", "button"}
DATA = re.compile(r"\b(bars?|serie|cien|leyenda|legend|tabla|chart|grafica|mapa|contador|cifra|stat|kpi)\b")


class Node:
    __slots__ = ("tag", "attrs", "raw", "s", "e_open", "e_close", "end", "kids", "parent", "text")

    def __init__(self, tag, attrs, raw, s, e_open, parent):
        self.tag, self.attrs, self.raw, self.s, self.e_open, self.parent = tag, attrs, raw, s, e_open, parent
        self.e_close = self.end = None
        self.kids = []
        self.text = None  # for text nodes: (start, end)


class Tree(HTMLParser):
    def __init__(self, src):
        super().__init__(convert_charrefs=False)
        self.src = src
        self.lines = [0]
        for m in re.finditer(r"\n", src):
            self.lines.append(m.end())
        self.root = Node("#root", [], "", 0, 0, None)
        self.stack = [self.root]
        self.comments = []
        self.feed(src)
        self.close()
        for n in self.stack[1:]:
            n.e_close = n.end = len(src)

    def off(self):
        line, col = self.getpos()
        return self.lines[line - 1] + col

    def handle_starttag(self, tag, attrs):
        s = self.off()
        raw = self.get_starttag_text()
        n = Node(tag, attrs, raw, s, s + len(raw), self.stack[-1])
        self.stack[-1].kids.append(n)
        if tag in VOID or raw.endswith("/>"):
            n.e_close = n.end = n.e_open
        else:
            self.stack.append(n)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        s = self.off()
        e = self.src.index(">", s) + 1
        if not any(n.tag == tag for n in self.stack[1:]):
            return
        while self.stack[-1].tag != tag:
            n = self.stack.pop()
            n.e_close = n.end = s
        n = self.stack.pop()
        n.e_close, n.end = s, e

    def _text(self, length):
        s = self.off()
        n = Node("#text", [], "", s, s, self.stack[-1])
        n.text = (s, s + length)
        n.e_close = n.end = s + length
        self.stack[-1].kids.append(n)

    def handle_data(self, d):
        self._text(len(d))

    def handle_entityref(self, name):
        s = self.off()
        e = s + len(name) + 1
        if self.src.startswith(";", e):
            e += 1
        self._text(e - s)

    def handle_charref(self, name):
        s = self.off()
        e = s + len(name) + 2
        if self.src.startswith(";", e):
            e += 1
        self._text(e - s)

    def handle_comment(self, data):
        s = self.off()
        self.comments.append((s, s + len(data) + 7, data.strip()))


def marked_ranges(tree):
    out, opened = [], {}
    for s, e, d in tree.comments:
        if d.startswith("/") and d[1:].strip() in opened:
            out.append((opened.pop(d[1:].strip()), e))
        elif not d.startswith("/"):
            opened[d] = s
    return out


def all_inline(n):
    return all(k.tag == "#text" or (k.tag in INLINE and all_inline(k)) for k in n.kids)


def has_text(nodes, src):
    for k in nodes:
        if k.tag == "#text":
            if src[k.text[0]:k.text[1]].strip():
                return True
        elif k.tag not in SKIP and has_text(k.kids, src):
            return True
    return False


def ancestors(n):
    while n is not None:
        yield n
        n = n.parent


def label(n):
    cls = dict(n.attrs).get("class") or ""
    idv = dict(n.attrs).get("id") or ""
    return n.tag + (("#" + idv) if idv else "") + (("." + ".".join(cls.split())) if cls else "")


class Seg:
    def __init__(self, nodes, start, end, owner):
        self.nodes, self.start, self.end, self.owner = nodes, start, end, owner


def segments(src):
    tree = Tree(src)
    marked = marked_ranges(tree)
    segs = []

    def skipped(n):
        return any(a <= n.s < b for a, b in marked)

    def walk(n):
        for k in n.kids:
            if k.tag == "#text" or k.tag in SKIP or skipped(k):
                continue
            if k.tag == "header" and "top" in (dict(k.attrs).get("class") or ""):
                continue
            if k.tag not in INLINE and all_inline(k):
                if has_text(k.kids, src) and k.kids:
                    segs.append(Seg(k.kids, k.e_open, k.e_close, k))
                continue
            if k.tag in INLINE and all_inline(k):
                continue  # part of its parent's run
            run = []
            for c in k.kids + [None]:
                if c is not None and (c.tag == "#text" or (c.tag in INLINE and all_inline(c))) and not (c.tag != "#text" and skipped(c)):
                    run.append(c)
                    continue
                if run and has_text(run, src):
                    segs.append(Seg(run, run[0].s, run[-1].end, k))
                run = []
            walk(k)

    walk(tree.root)
    # titles and descriptions
    heads = []

    def find(n):
        for k in n.kids:
            if k.tag == "title" and k.kids:
                heads.append(Seg(k.kids, k.e_open, k.e_close, k))
            elif k.tag == "meta":
                a = dict(k.attrs)
                if (a.get("name") or a.get("property") or "") in ("description", "og:title", "og:description", "twitter:title", "twitter:description"):
                    m = re.search(r'content="([^"]*)"', k.raw)
                    if m:
                        st = k.s + m.start(1)
                        t = Node("#text", [], "", st, st, k)
                        t.text = (st, k.s + m.end(1))
                        t.end = t.text[1]
                        heads.append(Seg([t], st, k.s + m.end(1), k))
            if k.tag not in ("script", "style", "svg"):
                find(k)

    find(tree.root)
    segs = sorted(heads + segs, key=lambda x: x.start)
    segs = [g for g in segs if not any(g.start <= c < g.end for c, _, _ in tree.comments)]
    return tree, segs


def compact(seg, src):
    """Segment inner HTML with attribute-carrying tags as numbered placeholders."""
    ph = {}
    parts = []

    def emit(nodes, parent):
        for k in nodes:
            if k.tag == "#text":
                parts.append(src[k.text[0]:k.text[1]])
                continue
            plain = k.raw.lower() in (f"<{k.tag}>", f"<{k.tag}/>", f"<{k.tag} />")
            if k.tag == "br" and plain:
                parts.append("<br>")
                continue
            if k.tag in FREE and plain:
                parts.append(f"<{k.tag}>")
                emit(k.kids, parent)
                parts.append(f"</{k.tag}>")
                continue
            name = f"{k.tag}{len(ph) + 1}"
            close = src[k.e_close:k.end] if k.end and k.end > k.e_close else None
            ph[name] = {"open": k.raw, "close": close, "parent": parent, "void": k.tag in VOID or k.raw.endswith("/>")}
            if ph[name]["void"]:
                parts.append(f"<{name}/>")
            else:
                parts.append(f"<{name}>")
                emit(k.kids, name)
                parts.append(f"</{name}>")

    emit(seg.nodes, None)
    return "".join(parts), ph


TAG = re.compile(r"<(/?)([a-z]+)(\d*)\s*(/?)>")
ENT = re.compile(r"&(#\d+|#x[0-9a-f]+|[a-z][a-z0-9]*);", re.I)


def expand(text, ph):
    """Placeholder text back to HTML. Returns (html, errors)."""
    out, errs, stack, seen = [], [], [], Counter()
    pos = 0
    for m in TAG.finditer(text):
        out.append(escape_text(text[pos:m.start()]))
        pos = m.end()
        slash, tag, num, selfclose = m.groups()
        name = tag + num
        if num:
            if name not in ph:
                errs.append(f"unknown placeholder <{name}>")
                continue
            p = ph[name]
            if p["void"]:
                out.append(p["open"])
                seen[name] += 2
                if (stack[-1] if stack else None) != p["parent"]:
                    errs.append(f"<{name}/> moved out of <{p['parent']}>")
                continue
            if not slash:
                if (stack[-1] if stack else None) != p["parent"]:
                    errs.append(f"<{name}> moved out of <{p['parent']}>")
                stack.append(name)
                out.append(p["open"])
            else:
                if not stack or stack[-1] != name:
                    errs.append(f"</{name}> closes out of order")
                else:
                    stack.pop()
                out.append(p["close"] or "")
            seen[name] += 1
        elif tag in FREE or tag == "br":
            if tag == "br":
                out.append("<br>")
            else:
                out.append(f"<{slash}{tag}>")
        else:
            errs.append(f"tag <{slash}{tag}> not allowed: keep placeholders, add only <strong>/<b>/<em>/<i>")
    out.append(escape_text(text[pos:]))
    if stack:
        errs.append(f"unclosed {stack}")
    for name, p in ph.items():
        if seen[name] != 2:
            errs.append(f"placeholder <{name}> used {seen[name] // 2 if seen[name] else 0} times (must be once)")
    free_open = Counter(re.findall(r"<(strong|b|em|i)>", text))
    free_close = Counter(re.findall(r"</(strong|b|em|i)>", text))
    if free_open != free_close:
        errs.append("unbalanced <strong>/<b>/<em>/<i>")
    return "".join(out), errs


def escape_text(t):
    t = re.sub(r"&(?!(#\d+|#x[0-9a-fA-F]+|[a-zA-Z][a-zA-Z0-9]*);)", "&amp;", t)
    return t.replace("<", "&lt;").replace(">", "&gt;")


def plain(t):
    t = re.sub(r"<[^>]*>", " ", t)
    t = html.unescape(t)
    return re.sub(r"\s+", " ", t).strip()


def fold(t):
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")


# ---- invariants ---------------------------------------------------------------------------------

MONTHS = "enero febrero marzo abril mayo junio julio agosto septiembre setiembre octubre noviembre diciembre".split()
DAYS = "lunes martes miercoles jueves viernes sabado domingo".split()
UNITS = {"dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7, "ocho": 8, "nueve": 9, "diez": 10,
         "once": 11, "doce": 12, "trece": 13, "catorce": 14, "quince": 15, "dieciseis": 16, "diecisiete": 17,
         "dieciocho": 18, "diecinueve": 19, "veinte": 20, "veintiun": 21, "veintiuno": 21, "veintidos": 22,
         "veintitres": 23, "veinticuatro": 24, "veinticinco": 25, "veintiseis": 26, "veintisiete": 27,
         "veintiocho": 28, "veintinueve": 29, "treinta": 30, "cuarenta": 40, "cincuenta": 50, "sesenta": 60,
         "setenta": 70, "ochenta": 80, "noventa": 90, "cien": 100, "ciento": 100, "doscientos": 200,
         "doscientas": 200, "trescientos": 300, "trescientas": 300, "cuatrocientos": 400, "quinientos": 500,
         "seiscientos": 600, "setecientos": 700, "ochocientos": 800, "novecientos": 900}
ORD = {"primer": 1, "primero": 1, "primera": 1, "segundo": 2, "segunda": 2, "tercer": 3, "tercero": 3, "tercera": 3,
       "cuarto": 4, "cuarta": 4, "quinto": 5, "quinta": 5, "sexto": 6, "sexta": 6, "septimo": 7, "septima": 7,
       "octavo": 8, "octava": 8, "noveno": 9, "novena": 9, "decimo": 10, "decima": 10}
FRACTIONS = ["mitad", "tercio", "tercera parte", "cuarta parte", "quinta parte", "doble", "triple", "y media", "y medio", "un medio", "una media"]
CLASSES = {
    "negation": (r"\b(no|sin|ni|nunca|nadie|ningun|ninguna|ninguno|tampoco|jamas|nada)\b", "drop"),
    "source": (r"\b(segun|de acuerdo (con|a|al)|a decir de|citad[oa]s? por|conforme a)\b", "drop"),
    "hedge": (r"\b(hasta|al menos|por lo menos|mas de|menos de|casi|cerca de|alrededor de|aproximadamente|apenas|poco mas de|presunt\w*|posibl\w*|podria\w*|habria\w*|parece\w*|aun|todavia|solo|unicamente)\b", "drop"),
    "cause": (r"\b(porque|ya que|debido a|por eso|por ello|por lo que|a causa de|provoc\w*|causa\w*|derivad\w*|a raiz de|gracias a|originad\w*|consecuencia\w*|culpa\w*|responsab\w*)\b", "add"),
    "charged": (r"\b(represi\w*|reprim\w*|simulaci\w*|omisi\w*|opacidad|corrupci\w*|corrupt\w*|abandon\w*|negligen\w*|impunidad|tortur\w*|criminal\w*|despojo|privatiz\w*|desigualdad|sacrificio|colapso|emergencia|envenen\w*|toxic\w*|enferm\w*|catastrof\w*|indolen\w*|abus\w*)\b", "add"),
    "general": (r"\b(todos|todas|toda la|todo el|miles|cientos|millones de (personas|familias|habitantes|hogares)|siempre|la mayoria|cada vez mas|muchos|muchas|cualquier\w*)\b", "warn-add"),
    "relative-date": (r"\b(hoy|ayer|manana|este (lunes|martes|miercoles|jueves|viernes|sabado|domingo)|esta semana|el pasado|la semana pasada|recientemente|actualmente|ahora)\b", "warn-add"),
    "cliche": (r"\b(vital liquido|preciado liquido)\b", "warn-add"),
    "framing": (r"\b(crisis|hidric\w*)\b", "warn-add"),
}
CLASSES = {k: (re.compile(v[0]), v[1]) for k, v in CLASSES.items()}
ATTRIB = re.compile(r"\b(segun|de acuerdo (con|a)|a decir de|conforme a|citad\w*|reconoc\w*|dij\w*|dice|dicen|afirm\w*|senal\w*|inform\w*|report\w*|anunci\w*|promet\w*|asegur\w*|declar\w*|explic\w*|public\w*|sosten\w*|sostuv\w*|precis\w*|reconoc\w*|admit\w*|respond\w*|calcul\w*|estim\w*)\b")
STOP = set("""el la los las un una unos unas en de del desde con por para segun si y a al cada este esta estos estas
hay no sin ese esa lo que como cuando donde mas pero tambien mientras ante tras durante entre hasta sobre toda todo todos
todas su sus nuestro nuestra nuestros nuestras tu tus te mi mis ya o u e ni se le les nos es son fue fueron era eran
otro otra otros otras aqui ahi alli asi aunque porque pues ademas solo antes despues hoy ayer cuanto cuanta cuantos
cuantas quien quienes cual cuales ver lee mira toca reporta exige pide consulta revisa abre busca escribe activa
recibir revisar pedir leer pidele exigele escribeles fuente fuentes nota""".split())


def numbers(t):
    """Set of (kind, value) for every figure in plain text t: digits, number words, ordinals,
    fractions and times, with «mil» and «millones» folded in, so 9,828 == 9 mil 828."""
    f = fold(t)
    out = set()

    def hora(m):
        out.add(("hora", m.group(0)))
        return " "

    f = re.sub(r"\b\d{1,2}:\d{2}\b", hora, f)
    for fr in FRACTIONS:
        if re.search(r"\b" + fr + r"\b", f):
            out.add(("fraccion", fr))
            f = re.sub(r"\b" + fr + r"\b", " ", f)
    toks = re.findall(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?|[a-z]+|%", f)

    def num(tok):
        if re.match(r"\d", tok):
            return float(tok.replace(",", ""))
        return UNITS.get(tok)

    def words_tail(v, j):
        # «treinta y dos», «ciento veinte»
        if j + 1 < len(toks) and toks[j] == "y" and toks[j + 1] in UNITS and UNITS[toks[j + 1]] < 10 and v >= 20:
            return v + UNITS[toks[j + 1]], j + 2
        if j < len(toks) and toks[j] in UNITS and v >= 100 and UNITS[toks[j]] < 100:
            return words_tail(v + UNITS[toks[j]], j + 1)
        return v, j

    i = 0
    while i < len(toks):
        tk = toks[i]
        if tk in ORD and not (tk.startswith("cuart") and i + 1 < len(toks) and toks[i + 1] == "parte"):
            out.add(("ord", ORD[tk]))
            i += 1
            continue
        v, j = num(tk), i + 1
        if v is None:
            if tk != "mil":
                i += 1
                continue
            v = 1000.0
        elif tk in UNITS:
            v, j = words_tail(v, j)
        if tk != "mil" and j < len(toks) and toks[j] == "mil":
            v *= 1000
            j += 1
        if (tk == "mil" or toks[j - 1] == "mil") and j < len(toks) and num(toks[j]) is not None and num(toks[j]) < 1000:
            v2, j2 = num(toks[j]), j + 1
            if toks[j] in UNITS:
                v2, j2 = words_tail(v2, j2)
            v, j = v + v2, j2
        if j < len(toks) and toks[j] in ("millones", "millon"):
            v *= 1_000_000
            j += 1
            # «1 millón 10 mil», «2 millones 330 mil 753»
            if j < len(toks) and num(toks[j]) is not None and num(toks[j]) < 1000:
                k, rest = j + 1, num(toks[j])
                if k < len(toks) and toks[k] == "mil":
                    rest *= 1000
                    k += 1
                    if k < len(toks) and num(toks[k]) is not None and num(toks[k]) < 1000:
                        rest += num(toks[k])
                        k += 1
                    v, j = v + rest, k
        kind = "n"
        if j < len(toks) and toks[j] == "%":
            kind, j = "%", j + 1
        elif j + 1 < len(toks) and toks[j] == "por" and toks[j + 1] == "ciento":
            kind, j = "%", j + 2
        out.add((kind, round(v, 4)))
        i = j
    return out


def quotes(t):
    out, depth, cur = [], 0, []
    for ch in t:
        if ch in "«“":
            if depth:
                cur.append(ch)
            depth += 1
            if depth == 1:
                cur = []
            continue
        if ch in "»”" and depth:
            depth -= 1
            if depth == 0:
                out.append(re.sub(r"\s+", " ", "".join(cur)).strip())
                continue
            cur.append(ch)
            continue
        if depth:
            cur.append(ch)
    return Counter(out)


def names(t):
    toks = re.finditer(r"[A-ZÁÉÍÓÚÑ][\wÁÉÍÓÚÑáéíóúñü+&.-]*", t)
    out = {}
    for m in toks:
        w = m.group(0).rstrip(".")
        before = t[:m.start()].rstrip()
        initial = not before or before[-1] in ".!?¿¡:«“(—–-·|"
        strong = (not initial) or w.isupper() or any(c.isdigit() for c in w)
        out[w] = out.get(w, False) or strong
    return out


def compare(old, new):
    """Errors and warnings for one block rewrite (plain text in, lists out)."""
    errs, warns = [], []
    no, nn = numbers(old), numbers(new)
    if no - nn:
        errs.append(f"figure dropped: {sorted(no - nn)}")
    if nn - no:
        errs.append(f"figure added: {sorted(nn - no)}")
    fo, fn = fold(old), fold(new)
    for words, kind in ((MONTHS, "month"), (DAYS, "weekday")):
        a = {w for w in words if re.search(r"\b" + w + r"\b", fo) or (kind == "month" and re.search(r"\b\d{1,2}\s+(de\s+)?" + w[:3] + r"\b", fo))}
        b = {w for w in words if re.search(r"\b" + w + r"\b", fn) or (kind == "month" and re.search(r"\b\d{1,2}\s+(de\s+)?" + w[:3] + r"\b", fn))}
        if a != b:
            errs.append(f"{kind}s differ: {sorted(a)} -> {sorted(b)}")
    qo, qn = quotes(old), quotes(new)
    if qo != qn:
        errs.append(f"quotes differ: lost {sorted((qo - qn).elements())} added {sorted((qn - qo).elements())}")
    po, pn = names(old), names(new)
    lost = [w for w in po if w not in pn and not re.search(r"\b" + re.escape(fold(w)) + r"\b", fn)]
    hard = [w for w in lost if po[w] and fold(w) not in STOP]
    soft = [w for w in lost if w not in hard and fold(w) not in STOP]
    if hard:
        errs.append(f"names dropped: {hard}")
    if soft:
        warns.append(f"capitalised words dropped: {soft}")
    added = [w for w in pn if w not in po and not re.search(r"\b" + re.escape(fold(w)) + r"\b", fo) and fold(w) not in STOP]
    if added:
        warns.append(f"names added (check each is in the cited source): {added}")
    for k, (rx, mode) in CLASSES.items():
        a, b = Counter(m.group(0) for m in rx.finditer(fo)), Counter(m.group(0) for m in rx.finditer(fn))
        ca, cb = sum(a.values()), sum(b.values())
        if mode == "drop" and cb < ca:
            errs.append(f"{k} words dropped: {sorted((a - b).elements())}")
        elif mode == "drop" and cb > ca:
            warns.append(f"{k} words added: {sorted((b - a).elements())}")
        elif mode == "add" and cb > ca:
            errs.append(f"{k} words added: {sorted((b - a).elements())}")
        elif mode == "add" and cb < ca:
            warns.append(f"{k} words dropped: {sorted((a - b).elements())}")
        elif mode == "warn-add" and cb > ca:
            warns.append(f"{k} words added: {sorted((b - a).elements())}")
    if ATTRIB.search(fo) and not ATTRIB.search(fn):
        errs.append("attribution dropped (según, de acuerdo con, dijo, reconoció…)")
    lo, ln = len(old), len(new)
    if lo > 40 and (ln < 0.5 * lo or ln > 2.5 * lo):
        warns.append(f"length {lo} -> {ln}")
    return errs, warns


# ---- commands -----------------------------------------------------------------------------------

def h8(t):
    return hashlib.sha1(t.encode()).hexdigest()[:8]


def kind(seg):
    chain = list(ancestors(seg.owner))
    if any(n.tag in UI for n in chain):
        return "ui"
    if any(n.tag == "a" and re.search(r"\b(btn|boton|button|cta|chip|tab)\b", dict(n.attrs).get("class") or "") for n in chain):
        return "ui"
    if any(n.tag in ("table", "figure") or DATA.search(dict(n.attrs).get("class") or "") for n in chain):
        return "data"
    if seg.owner.tag in ("title", "meta"):
        return "head"
    return "prose"


def context(seg, src, heads):
    prev = [t for s, t in heads if s < seg.start]
    return (prev[-1] if prev else "")[:80]


def blocks(path):
    src = open(path, encoding="utf-8").read()
    tree, segs = segments(src)
    heads = [(n.s, plain(src[n.e_open:n.e_close])) for n in iter_nodes(tree.root) if re.fullmatch(r"h[1-4]", n.tag)]
    out = []
    for i, seg in enumerate(segs):
        t, ph = compact(seg, src)
        out.append({"i": i, "h": h8(t), "k": kind(seg), "ctx": context(seg, src, heads), "t": t, "_seg": seg, "_ph": ph})
    return src, out


def iter_nodes(n):
    for k in n.kids:
        yield k
        yield from iter_nodes(k)


def quoted_parts(t, ph):
    """Words inside <qN> placeholders: quotations that must stay as written."""
    out = []
    for name in ph:
        if re.fullmatch(r"q\d+", name):
            m = re.search(rf"<{name}>(.*?)</{name}>", t, re.S)
            out.append((name, plain(m.group(1)) if m else None))
    return out


def quote_errors(old_t, new_t, ph, owner):
    errs = [f"quoted words in <{n}> changed" for (n, a), (_, b) in zip(quoted_parts(old_t, ph), quoted_parts(new_t, ph)) if a != b]
    if any(n.tag in ("blockquote", "q") for n in ancestors(owner)) and plain(old_t) != plain(new_t):
        errs.append("this block is a quotation (inside <blockquote> or <q>): leave its words as written")
    return errs


# ---- CSS that restyles bold ---------------------------------------------------------------------

LAYOUT = re.compile(r"display|position|font-size|font:|white-space|float|grid|flex|width|height|margin|padding")
_css_cache = {}


def bold_rules(page_path, src):
    """CSS rules (selector, body) in the page's <style> and linked sheets whose last part is strong or b."""
    key = (page_path, len(src))
    if key in _css_cache:
        return _css_cache[key]
    import os
    css = " ".join(re.findall(r"(?is)<style[^>]*>(.*?)</style>", src))
    base = os.path.dirname(os.path.abspath(page_path))
    for href in re.findall(r'<link[^>]+rel="stylesheet"[^>]+href="/?([^"?#]+\.css)', src) + re.findall(r'<link[^>]+href="/?([^"?#]+\.css)"[^>]+rel="stylesheet"', src):
        f = os.path.join(base, href)
        if os.path.exists(f):
            css += " " + open(f, encoding="utf-8").read()
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    rules = []
    for sel, body in re.findall(r"([^{}@]+)\{([^{}]*)\}", css):
        for one in sel.split(","):
            parts = re.sub(r"\s*[>+~]\s*", " ", one.strip()).split()
            if parts and re.fullmatch(r"(strong|b)((\.[\w-]+)*)", re.sub(r"(::?[\w-]+(\([^)]*\))?|\[[^\]]*\])", "", parts[-1])):
                rules.append((one.strip(), parts, body.strip()))
    _css_cache[key] = rules
    return rules


def compound_ok(comp, node):
    comp = re.sub(r"(::?[\w-]+(\([^)]*\))?|\[[^\]]*\])", "", comp)
    m = re.match(r"([a-z0-9]+|\*)?", comp)
    tag = m.group(1) if m else None
    classes = re.findall(r"\.([\w-]+)", comp)
    ids = re.findall(r"#([\w-]+)", comp)
    a = dict(node["attrs"])
    if tag and tag != "*" and tag != node["tag"]:
        return False
    have = set((a.get("class") or "").split())
    return all(c in have for c in classes) and all(i == a.get("id") for i in ids)


def matches(parts, chain):
    """chain: outermost-first list of {"tag","attrs"} ending with the bold element itself."""
    if not compound_ok(parts[-1], chain[-1]):
        return False
    k = len(chain) - 2
    for comp in reversed(parts[:-1]):
        while k >= 0 and not compound_ok(comp, chain[k]):
            k -= 1
        if k < 0:
            return False
        k -= 1
    return True


def bold_conflicts(page_path, src, b, new_text):
    """Bold added by the edit that lands under a CSS rule restyling strong/b (display, size…)."""
    added = {t for t in ("strong", "b") if len(re.findall(f"<{t}>", new_text)) > len(re.findall(f"<{t}>", b["t"]))}
    if not added:
        return []
    rules = bold_rules(page_path, src)
    if not rules:
        return []
    outer = [{"tag": n.tag, "attrs": n.attrs} for n in reversed(list(ancestors(b["_seg"].owner))) if n.tag != "#root"]
    if b["_seg"].owner.tag in INLINE:
        pass
    out, stack = [], []
    for m in re.finditer(r"<(/?)([a-z]+)(\d*)\s*/?>", new_text):
        slash, tag, num = m.groups()
        name = tag + num
        if num and name in b["_ph"] and not b["_ph"][name]["void"]:
            if slash:
                if stack and stack[-1][0] == name:
                    stack.pop()
            else:
                raw = b["_ph"][name]["open"]
                attrs = re.findall(r'([\w-]+)="([^"]*)"', raw)
                stack.append((name, {"tag": tag, "attrs": attrs}))
        elif tag in added and not slash:
            chain = outer + [x[1] for x in stack] + [{"tag": tag, "attrs": []}]
            for sel, parts, body in rules:
                if matches(parts, chain) and LAYOUT.search(body):
                    out.append(f"added <{tag}> falls under CSS «{sel} {{{body[:60]}}}»: it would render as a label, not as emphasis")
    return sorted(set(out))


def cmd_extract(args):
    path = args[0]
    _, bl = blocks(path)
    lines = [json.dumps({k: v for k, v in b.items() if not k.startswith("_")}, ensure_ascii=False) for b in bl]
    if len(args) > 1:
        open(args[1], "w", encoding="utf-8").write("\n".join(lines) + "\n")
        kinds = Counter(b["k"] for b in bl)
        print(f"{path}: {len(bl)} blocks ({dict(kinds)}), {sum(len(plain(b['t']).split()) for b in bl)} words -> {args[1]}")
    else:
        print("\n".join(lines))


def load_edits(files):
    edits = []
    for f in files:
        for n, line in enumerate(open(f, encoding="utf-8"), 1):
            line = line.strip()
            if not line:
                continue
            try:
                e = json.loads(line)
            except json.JSONDecodeError as x:
                sys.exit(f"{f}:{n}: bad JSON: {x}")
            edits.append(e)
    return edits


def plan(path, files):
    src, bl = blocks(path)
    by_h = {}
    for b in bl:
        by_h.setdefault(b["h"], []).append(b)
    results = []
    for e in load_edits(files):
        cands = by_h.get(e.get("h"), [])
        b = next((c for c in cands if c["i"] == e.get("i")), None) or (cands[0] if len(cands) == 1 else None)
        if b is None:
            results.append((e, None, [f"stale: no block {e.get('i')} with hash {e.get('h')} (page changed?)"], [], None))
            continue
        new_html, errs = expand(e["new"], b["_ph"])
        if b["_seg"].owner.tag == "meta":
            new_html = new_html.replace('"', "&quot;")
        e2, w2 = compare(plain(b["t"]), plain(e["new"]))
        e2 += quote_errors(b["t"], e["new"], b["_ph"], b["_seg"].owner)
        e2 += bold_conflicts(path, src, b, e["new"])
        results.append((e, b, errs + e2, w2, new_html))
    return src, results


def cmd_apply(args):
    check = "--check" in args
    args = [a for a in args if a != "--check"]
    path, files = args[0], args[1:]
    src, results = plan(path, files)
    nerr = nwarn = 0
    ok = []
    seen = set()
    for e, b, errs, warns, new_html in results:
        if b is not None and b["i"] in seen:
            errs = errs + ["block edited twice"]
        if b is not None:
            seen.add(b["i"])
        tag = f"{path} block {e.get('i')}"
        for x in errs:
            print(f"ERROR {tag}: {x}")
        for x in warns:
            print(f"warn  {tag}: {x}")
        nerr += len(errs)
        nwarn += len(warns)
        if not errs and b is not None:
            ok.append((b["_seg"], new_html))
    changed = sum(1 for seg, new_html in ok if src[seg.start:seg.end] != new_html)
    print(f"{path}: {len(results)} edits, {changed} change text, {nerr} errors, {nwarn} warnings")
    if nerr or check:
        return 1 if nerr else 0
    out = src
    for seg, new_html in sorted(ok, key=lambda x: x[0].start, reverse=True):
        out = out[:seg.start] + new_html + out[seg.end:]
    open(path, "w", encoding="utf-8").write(out)
    # the rewrite must leave everything outside the blocks as it was
    _, after = blocks(path)
    if len(after) != len(blocks_cache(src)):
        print(f"ERROR {path}: block count changed after apply")
        return 1
    return 0


def blocks_cache(src):
    return segments(src)[1]


def cmd_review(args):
    path, files = args[0], args[1:]
    _, results = plan(path, files)
    for e, b, errs, warns, _ in results:
        if b is None:
            print(f"## {e.get('i')} STALE")
            continue
        o, n = plain(b["t"]), plain(e["new"])
        if o == n and "<strong>" not in e["new"]:
            continue
        print(f"## {b['i']} [{b['k']}] {b['ctx']}")
        print(f"- {o}")
        print(f"+ {plain(e['new'])}" + ("  (bold: " + "; ".join(plain(x) for x in re.findall(r"<(?:strong|b)>(.*?)</(?:strong|b)>", e["new"])) + ")" if re.search(r"<(strong|b)>", e["new"]) else ""))
        for x in errs:
            print(f"  ERROR {x}")
        for x in warns:
            print(f"  warn {x}")


SHOW = False


def pair_texts(old_src, new_src, name):
    _, so = segments(old_src)
    _, sn = segments(new_src)
    nerr = nwarn = changed = 0
    if len(so) != len(sn):
        print(f"ERROR {name}: {len(so)} blocks before, {len(sn)} after (structure changed)")
        return 1, 0, 0
    for i, (a, b) in enumerate(zip(so, sn)):
        ta, pa = compact(a, old_src)
        tb, pb = compact(b, new_src)
        if [p["open"] for p in pa.values()] != [p["open"] for p in pb.values()]:
            print(f"ERROR {name} block {i}: tags changed")
            nerr += 1
            continue
        if ta == tb:
            continue
        changed += 1
        if SHOW:
            print(f"## {name} block {i}\n- {plain(ta)}\n+ {plain(tb)}")
        errs, warns = compare(plain(ta), plain(tb))
        errs += quote_errors(ta, tb, pa, a.owner)
        for x in errs:
            print(f"ERROR {name} block {i}: {x}\n   - {plain(ta)[:300]}\n   + {plain(tb)[:300]}")
        for x in warns:
            print(f"warn  {name} block {i}: {x}")
        nerr += len(errs)
        nwarn += len(warns)
    # outside the blocks, nothing may change
    def skeleton(src, segs):
        parts, pos = [], 0
        for s in segs:
            parts.append(src[pos:s.start])
            pos = s.end
        parts.append(src[pos:])
        return "\x00".join(parts)
    if skeleton(old_src, so) != skeleton(new_src, sn):
        print(f"ERROR {name}: markup outside the text blocks changed")
        nerr += 1
    return nerr, nwarn, changed


def cmd_pair(args):
    global SHOW
    SHOW = "--show" in args
    args = [a for a in args if a != "--show"]
    total_e = total_w = total_c = files = 0
    if args and args[0] == "--ref":
        ref, pages = args[1], args[2:]
        pairs = []
        for p in pages:
            old = subprocess.run(["git", "show", f"{ref}:{p}"], capture_output=True, text=True)
            if old.returncode:
                print(f"skip {p}: not at {ref}")
                continue
            pairs.append((old.stdout, open(p, encoding="utf-8").read(), p))
    else:
        pairs = [(open(args[k], encoding="utf-8").read(), open(args[k + 1], encoding="utf-8").read(), args[k + 1]) for k in range(0, len(args), 2)]
    for old, new, name in pairs:
        e, w, c = pair_texts(old, new, name)
        total_e += e
        total_w += w
        total_c += c
        files += 1
    print(f"pair: {files} files, {total_c} blocks changed, {total_e} errors, {total_w} warnings")
    return 1 if total_e or not files else 0


# ---- JSON data files ----------------------------------------------------------------------------

def json_leaves(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from json_leaves(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from json_leaves(v, f"{path}[{i}]")
    elif isinstance(obj, str):
        yield path, obj


def cmd_json_extract(args):
    path, out, pats = args[0], None, []
    for a in args[1:]:
        if a.startswith("--out="):
            out = a[6:]
        else:
            pats.append(re.compile(a))
    data = json.load(open(path, encoding="utf-8"))
    lines = [json.dumps({"p": p, "h": h8(v), "t": v}, ensure_ascii=False)
             for p, v in json_leaves(data) if v.strip() and any(rx.search(p) for rx in pats)]
    if out:
        open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
        print(f"{path}: {len(lines)} fields, {sum(len(plain(json.loads(l)['t']).split()) for l in lines)} words -> {out}")
    else:
        print("\n".join(lines))


def tags_of(t):
    return Counter(x for x in re.findall(r"<[^>]+>", t) if not re.fullmatch(r"</?(strong|b|em|i)>", x))


def cmd_json_apply(args):
    check = "--check" in args
    args = [a for a in args if a != "--check"]
    path, files = args[0], args[1:]
    raw = open(path, encoding="utf-8").read()
    leaves = dict(json_leaves(json.loads(raw)))
    nerr = nwarn = 0
    reps, done = [], {}
    for e in load_edits(files):
        p, new = e.get("p"), e.get("new")
        old = leaves.get(p)
        tag = f"{path} {p}"
        if old is None or h8(old) != e.get("h"):
            print(f"ERROR {tag}: stale (no field with that path and hash)")
            nerr += 1
            continue
        errs, warns = compare(plain(old), plain(new))
        if tags_of(old) != tags_of(new):
            errs.append("tags differ: keep every tag; add only <strong>/<b>/<em>/<i>")
        for x in errs:
            print(f"ERROR {tag}: {x}")
        for x in warns:
            print(f"warn  {tag}: {x}")
        nerr += len(errs)
        nwarn += len(warns)
        if errs or old == new:
            continue
        for ascii_ in (False, True):
            enc_old = json.dumps(old, ensure_ascii=ascii_)
            if raw.count(enc_old):
                break
        n = raw.count(enc_old)
        if n != 1 and not all(leaves[q] != old or q == p or done.get(q) == new for q in leaves):
            print(f"ERROR {tag}: its text appears {n} times in the file; edit them together or reword one")
            nerr += 1
            continue
        reps.append((p, enc_old, json.dumps(new, ensure_ascii=ascii_)))
        done[p] = new
    print(f"{path}: {len(reps)} fields change, {nerr} errors, {nwarn} warnings")
    if nerr or check:
        return 1 if nerr else 0
    out = raw
    for p, a, b in reps:
        out = out.replace(a, b)
    after = dict(json_leaves(json.loads(out)))
    bad = [q for q in leaves if after.get(q) != done.get(q, leaves[q])]
    if bad or set(after) != set(leaves):
        print(f"ERROR {path}: other fields would change: {bad[:5]}")
        return 1
    open(path, "w", encoding="utf-8").write(out)
    return 0


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    cmd, args = sys.argv[1], sys.argv[2:]
    fn = {"extract": cmd_extract, "apply": cmd_apply, "review": cmd_review, "pair": cmd_pair,
          "json-extract": cmd_json_extract, "json-apply": cmd_json_apply}.get(cmd)
    if not fn:
        sys.exit(__doc__)
    sys.exit(fn(args) or 0)


if __name__ == "__main__":
    main()
