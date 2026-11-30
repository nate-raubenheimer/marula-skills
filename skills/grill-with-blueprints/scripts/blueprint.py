#!/usr/bin/env python3
"""blueprint.py - read, diff, patch and preview a shared .excalidraw blueprint.

The agent and the user take turns on one .excalidraw file. This tool keeps that
safe and cheap:

  init    FILE --title T [--subtitle S]   create the file (or adopt an existing one)
  status  FILE [--frame KEY|NAME]         readable outline of the drawing, by frame
  diff    FILE                            what changed on disk since the agent last wrote or acked
  ack     FILE                            mark the current disk state as seen
  apply   FILE OPS.json|-                 apply a JSON list of ops (upsert by stable key)
  render  FILE OUT.png [--frame K] [--max-width PX]   preview image for the agent to look at
  editors [FILE]                          which live editor to use here, best first
  serve   FILE [--port N] [--no-open]     live browser editor that autosaves to FILE

Agent-made elements carry customData.gwb.key, a stable key such as "f2.detector".
Everything without a key was made by the user. The last state the agent wrote or
acked is kept in <dir>/.blueprint/<file>.last.json; diff compares against it.

`apply` refuses to run while the disk holds changes the agent has not seen.
Run `diff`, take the user's edits into account, then `ack` (or pass --ack).

Stdlib only. Python 3.9+.
"""

import argparse
import json
import math
import os
import random
import shutil
import string
import subprocess
import sys
import tempfile
import textwrap
import time

# --------------------------------------------------------------------------- palette

INK = "#1e1e1e"
PALETTE = {
    # name: (stroke, fill, light fill)
    "teal": ("#0c8599", "#99e9f2", "#e3fafc"),
    "amber": ("#e67700", "#ffec99", "#fff9db"),
    "violet": ("#6741d9", "#d0bfff", "#f3f0ff"),
    "green": ("#2f9e44", "#b2f2bb", "#ebfbee"),
    "red": ("#e03131", "#ffc9c9", "#fff5f5"),
    "blue": ("#1971c2", "#a5d8ff", "#e7f5ff"),
    "pink": ("#c2255c", "#fcc2d7", "#fff0f6"),
    "grey": ("#495057", "#dee2e6", "#f8f9fa"),
    "ink": (INK, "transparent", "transparent"),
}
FONTS = {"hand": 5, "sans": 6, "mono": 8}
CHAR_W = {5: 0.60, 6: 0.55, 8: 0.62, 1: 0.60, 2: 0.55, 3: 0.62}
LINE_H = 1.25
QUESTION_STYLE = {
    "open": ("red", "OPEN"),
    "resolved": ("green", "RESOLVED"),
    "parked": ("grey", "PARKED"),
}
QFRAME_KEY = "questions"
QCARD_W = 680
QCOLS = 2
QGAP = 30

# --------------------------------------------------------------------------- io


def die(msg, code=1):
    sys.stderr.write("blueprint: " + msg + "\n")
    sys.exit(code)


def empty_scene():
    return {
        "type": "excalidraw",
        "version": 2,
        "source": "https://excalidraw.com",
        "elements": [],
        "appState": {"gridSize": None, "viewBackgroundColor": "#ffffff"},
        "files": {},
    }


def load(path):
    if not os.path.exists(path):
        die("no such file: %s (run init first)" % path)
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    if not raw.strip():
        return empty_scene()
    try:
        scene = json.loads(raw)
    except ValueError as e:
        die("%s is not valid JSON: %s" % (path, e))
    scene.setdefault("elements", [])
    scene.setdefault("appState", {"viewBackgroundColor": "#ffffff"})
    scene.setdefault("files", {})
    return scene


def write_json_atomic(path, data):
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".bp-", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    mode = (os.stat(path).st_mode & 0o777) if os.path.exists(path) else 0o644
    os.chmod(tmp, mode)
    os.replace(tmp, path)


def snap_path(path):
    a = os.path.abspath(path)
    return os.path.join(os.path.dirname(a), ".blueprint", os.path.basename(a) + ".last.json")


def load_snapshot(path):
    p = snap_path(path)
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save_snapshot(path, scene):
    write_json_atomic(snap_path(path), scene)


def save(path, scene):
    write_json_atomic(path, scene)
    save_snapshot(path, scene)


# --------------------------------------------------------------------------- element helpers


def new_id():
    return "".join(random.choice(string.ascii_letters + string.digits) for _ in range(20))


def now_ms():
    return int(time.time() * 1000)


def gwb(el):
    cd = el.get("customData") or {}
    return cd.get("gwb") or {}


def key_of(el):
    return gwb(el).get("key")


def live(elements):
    return [e for e in elements if not e.get("isDeleted")]


def base(etype, x, y, w, h, stroke=INK, fill="transparent", key=None, **kw):
    el = {
        "id": new_id(),
        "type": etype,
        "x": x,
        "y": y,
        "width": w,
        "height": h,
        "angle": 0,
        "strokeColor": stroke,
        "backgroundColor": fill,
        "fillStyle": "solid",
        "strokeWidth": 2,
        "strokeStyle": "solid",
        "roughness": 0,
        "opacity": 100,
        "groupIds": [],
        "frameId": None,
        "roundness": None,
        "seed": random.randint(1, 2 ** 31 - 1),
        "version": 1,
        "versionNonce": random.randint(1, 2 ** 31 - 1),
        "isDeleted": False,
        "boundElements": [],
        "updated": now_ms(),
        "link": None,
        "locked": False,
    }
    if key:
        el["customData"] = {"gwb": {"key": key}}
    el.update(kw)
    return el


def touch(el):
    el["version"] = int(el.get("version", 1)) + 1
    el["versionNonce"] = random.randint(1, 2 ** 31 - 1)
    el["updated"] = now_ms()


def char_w(font, size):
    return CHAR_W.get(font, 0.58) * size


def wrap(text, font, size, width):
    if not width:
        return text
    cols = max(8, int(width / char_w(font, size)))
    out = []
    for para in text.split("\n"):
        if not para.strip():
            out.append("")
            continue
        indent = len(para) - len(para.lstrip(" "))
        bullet = para.lstrip().startswith(("•", "-", "*")) and 2 or 0
        out.extend(
            textwrap.wrap(
                para,
                cols,
                subsequent_indent=" " * (indent + bullet),
                break_long_words=False,
                break_on_hyphens=False,
            )
            or [""]
        )
    return "\n".join(out)


def measure(text, font, size):
    lines = text.split("\n")
    w = max([len(l) for l in lines] + [1]) * char_w(font, size)
    h = len(lines) * size * LINE_H
    return w, h


def colors(name):
    if not name:
        name = "ink"
    if name.startswith("#"):
        return name, "transparent", "transparent"
    if name not in PALETTE:
        die("unknown color %r (use one of %s or a #hex)" % (name, ", ".join(PALETTE)))
    return PALETTE[name]


# --------------------------------------------------------------------------- scene index


class Scene:
    def __init__(self, scene):
        self.scene = scene
        self.els = scene["elements"]
        self.created = []
        self.changed = set()
        self.kept_user_geometry = []

    def by_key(self, key):
        for e in self.els:
            if key_of(e) == key and not e.get("isDeleted"):
                return e
        return None

    def by_id(self, eid):
        for e in self.els:
            if e["id"] == eid:
                return e
        return None

    def frame(self, ref):
        if ref is None:
            return None
        f = self.by_key(ref)
        if f is None:
            for e in live(self.els):
                if e["type"] == "frame" and (e.get("name") or "").startswith(ref):
                    return e
        if f is None or f["type"] != "frame":
            die("frame %r not found (create it with a frame op first)" % ref)
        return f

    def add(self, el, frame=None):
        if frame is not None:
            el["frameId"] = frame["id"]
            idx = self.els.index(frame)
            self.els.insert(idx, el)
        else:
            self.els.append(el)
        self.created.append(el["id"])
        return el

    def mark(self, el):
        if el["id"] not in self.changed and el["id"] not in self.created:
            touch(el)
            self.changed.add(el["id"])

    def delete(self, el):
        if el.get("isDeleted"):
            return
        self.mark(el)
        el["isDeleted"] = True
        for b in el.get("boundElements") or []:
            child = self.by_id(b["id"])
            if child is not None and b.get("type") == "text":
                self.delete(child)
        for other in live(self.els):
            bes = other.get("boundElements") or []
            if any(b["id"] == el["id"] for b in bes):
                self.mark(other)
                other["boundElements"] = [b for b in bes if b["id"] != el["id"]]
            for side in ("startBinding", "endBinding"):
                if (other.get(side) or {}).get("elementId") == el["id"]:
                    self.mark(other)
                    other[side] = None
        if el["type"] == "frame":
            for child in live(self.els):
                if child.get("frameId") == el["id"]:
                    self.mark(child)
                    child["frameId"] = None


# --------------------------------------------------------------------------- user-touch detection


def snapshot_versions(path):
    snap = load_snapshot(path)
    if not snap:
        return {}
    return {e["id"]: e.get("version", 1) for e in snap["elements"]}


# --------------------------------------------------------------------------- ops


def rel(sc, op, frame):
    x = float(op.get("x", 0))
    y = float(op.get("y", 0))
    if frame is not None:
        x += frame["x"]
        y += frame["y"]
    return x, y


def make_text_el(text, x, y, size, font, color, key, align="left", wrap_w=None):
    stroke = colors(color)[0] if color else INK
    shown = wrap(text, font, size, wrap_w)
    w, h = measure(shown, font, size)
    return base(
        "text",
        x,
        y,
        w,
        h,
        stroke=stroke,
        key=key,
        strokeWidth=1,
        text=shown,
        originalText=shown,
        fontSize=size,
        fontFamily=font,
        textAlign=align,
        verticalAlign="top",
        containerId=None,
        lineHeight=LINE_H,
        autoResize=True,
    )


def set_label(sc, box, text, size, font, color=None):
    """Create or update the text bound inside a container."""
    label = None
    for b in box.get("boundElements") or []:
        if b.get("type") == "text":
            label = sc.by_id(b["id"])
    pad = 12
    inner_w = max(20, box["width"] - 2 * pad)
    shown = wrap(text, font, size, inner_w)
    tw, th = measure(shown, font, size)
    tw = min(tw, inner_w)
    cx = box["x"] + box["width"] / 2
    cy = box["y"] + box["height"] / 2
    stroke = colors(color)[0] if color else INK
    if label is None or label.get("isDeleted"):
        label = base(
            "text",
            cx - tw / 2,
            cy - th / 2,
            tw,
            th,
            stroke=stroke,
            strokeWidth=1,
            key=(key_of(box) or box["id"]) + ".label",
            text=shown,
            originalText=text,
            fontSize=size,
            fontFamily=font,
            textAlign="center",
            verticalAlign="middle",
            containerId=box["id"],
            lineHeight=LINE_H,
            autoResize=True,
        )
        frame = sc.by_id(box.get("frameId")) if box.get("frameId") else None
        sc.add(label, frame)
        box.setdefault("boundElements", [])
        box["boundElements"] = [b for b in box["boundElements"] if b.get("type") != "text"]
        box["boundElements"].append({"type": "text", "id": label["id"]})
    else:
        sc.mark(label)
        label.update(
            x=cx - tw / 2,
            y=cy - th / 2,
            width=tw,
            height=th,
            text=shown,
            originalText=text,
            fontSize=size,
            fontFamily=font,
            strokeColor=stroke,
            frameId=box.get("frameId"),
        )
    return label, th


def op_frame(sc, op, uv):
    key = op["key"]
    f = sc.by_key(key)
    x, y = float(op.get("x", 0)), float(op.get("y", 0))
    w, h = float(op.get("w", 1200)), float(op.get("h", 800))
    if f is None:
        f = base("frame", x, y, w, h, stroke="#bbb", key=key, name=op.get("name", key))
        sc.add(f)
    else:
        sc.mark(f)
        dx = (x - f["x"]) if "x" in op else 0
        dy = (y - f["y"]) if "y" in op else 0
        if "name" in op:
            f["name"] = op["name"]
        if "w" in op:
            f["width"] = w
        if "h" in op:
            f["height"] = h
        if dx or dy:
            f["x"] += dx
            f["y"] += dy
            for c in live(sc.els):
                if c.get("frameId") == f["id"]:
                    sc.mark(c)
                    c["x"] += dx
                    c["y"] += dy
    return f


def op_box(sc, op, uv):
    key = op["key"]
    frame = sc.frame(op.get("in")) if op.get("in") else None
    stroke, fill, light = colors(op.get("color", "grey"))
    if op.get("light"):
        fill = light
    shape = op.get("shape", "rectangle")
    font = FONTS[op.get("font", "hand")]
    size = int(op.get("size", 18))
    text = op.get("text", "")
    w = float(op.get("w", 200))
    if "h" in op:
        h = float(op["h"])
    else:
        _, th = measure(wrap(text, font, size, w - 24), font, size)
        h = max(56.0, th + 28)
        if shape != "rectangle":
            h *= 1.4
    x, y = rel(sc, op, frame)
    el = sc.by_key(key)
    if el is None:
        el = base(
            shape,
            x,
            y,
            w,
            h,
            stroke=stroke,
            fill=fill,
            key=key,
            roughness=int(op.get("roughness", 1)),
            roundness={"type": 3} if shape == "rectangle" else {"type": 2},
            strokeStyle="dashed" if op.get("dashed") else "solid",
        )
        sc.add(el, frame)
    else:
        sc.mark(el)
        if "x" in op or "y" in op:
            el["x"], el["y"] = x, y
        if "w" in op:
            el["width"] = w
        if "h" in op or "text" in op:
            el["height"] = h
        if "color" in op or "light" in op:
            el["strokeColor"], el["backgroundColor"] = stroke, fill
        if "dashed" in op:
            el["strokeStyle"] = "dashed" if op["dashed"] else "solid"
        if frame is not None:
            el["frameId"] = frame["id"]
    if text or "text" in op:
        set_label(sc, el, text, size, font)
    reroute_arrows(sc, el)
    return el


def op_text(sc, op, uv):
    key = op["key"]
    frame = sc.frame(op.get("in")) if op.get("in") else None
    font = FONTS[op.get("font", "sans")]
    size = int(op.get("size", 16))
    x, y = rel(sc, op, frame)
    el = sc.by_key(key)
    fresh = make_text_el(
        op.get("text", ""), x, y, size, font, op.get("color"), key, op.get("align", "left"), op.get("w")
    )
    if el is None:
        sc.add(fresh, frame)
        return fresh
    sc.mark(el)
    for k in ("text", "originalText", "width", "height", "fontSize", "fontFamily", "strokeColor", "textAlign"):
        el[k] = fresh[k]
    if "x" in op or "y" in op:
        el["x"], el["y"] = x, y
    return el


def op_note(sc, op, uv):
    """A titled note: tinted card + title + body, grouped so they move together."""
    key = op["key"]
    frame = sc.frame(op.get("in")) if op.get("in") else None
    stroke, fill, light = colors(op.get("color", "grey"))
    w = float(op.get("w", 560))
    pad = 18
    x, y = rel(sc, op, frame)
    title = op.get("title", "")
    body = op.get("body", "")
    tsize, bsize = int(op.get("title_size", 20)), int(op.get("size", 15))
    title_el = make_text_el(title, x + pad, y + pad, tsize, FONTS["hand"], op.get("color", "ink"), key + ".title", wrap_w=w - 2 * pad)
    ty = y + pad + title_el["height"] + (10 if title else 0)
    body_el = make_text_el(body, x + pad, ty, bsize, FONTS["sans"], "ink", key + ".body", wrap_w=w - 2 * pad)
    h = float(op.get("h", (ty - y) + body_el["height"] + pad))
    card = sc.by_key(key)
    if card is None:
        gid = new_id()
        card = base("rectangle", x, y, w, h, stroke=stroke, fill=light, key=key, roundness={"type": 3}, strokeWidth=1, groupIds=[gid])
        sc.add(card, frame)
        for el in (title_el, body_el):
            el["groupIds"] = [gid]
            sc.add(el, frame)
        return card
    sc.mark(card)
    if "x" in op or "y" in op:
        card["x"], card["y"] = x, y
    card["width"], card["height"] = w, h
    card["strokeColor"], card["backgroundColor"] = stroke, light
    for fresh in (title_el, body_el):
        old = sc.by_key(key_of(fresh))
        if old is None:
            fresh["groupIds"] = list(card.get("groupIds") or [])
            sc.add(fresh, frame)
            continue
        sc.mark(old)
        for k in ("text", "originalText", "width", "height", "fontSize", "strokeColor"):
            old[k] = fresh[k]
        old["x"], old["y"] = fresh["x"], fresh["y"]
    return card


def edge_point(el, tx, ty, gap=6):
    """Point on el's outline facing (tx, ty)."""
    cx = el["x"] + el["width"] / 2
    cy = el["y"] + el["height"] / 2
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    hw, hh = el["width"] / 2 + gap, el["height"] / 2 + gap
    if el["type"] == "ellipse":
        t = 1.0 / math.sqrt((dx / hw) ** 2 + (dy / hh) ** 2)
    elif el["type"] == "diamond":
        t = 1.0 / (abs(dx) / hw + abs(dy) / hh)
    else:
        t = min(hw / abs(dx) if dx else 1e9, hh / abs(dy) if dy else 1e9)
    return cx + dx * t, cy + dy * t


def center(el):
    return el["x"] + el["width"] / 2, el["y"] + el["height"] / 2


def route(a, b, via):
    """Absolute points from a to b. Straight when the boxes overlap on an axis."""
    ax, ay = center(a)
    bx, by = center(b)
    if via:
        first, last = via[0], via[-1]
        p0 = edge_point(a, first[0], first[1])
        p1 = edge_point(b, last[0], last[1])
        return [p0] + [tuple(p) for p in via] + [p1]
    # straight horizontal / vertical when the shapes share a band
    if a["y"] < b["y"] + b["height"] and b["y"] < a["y"] + a["height"]:
        y = (max(a["y"], b["y"]) + min(a["y"] + a["height"], b["y"] + b["height"])) / 2
        if bx >= ax:
            return [(a["x"] + a["width"] + 6, y), (b["x"] - 6, y)]
        return [(a["x"] - 6, y), (b["x"] + b["width"] + 6, y)]
    if a["x"] < b["x"] + b["width"] and b["x"] < a["x"] + a["width"]:
        x = (max(a["x"], b["x"]) + min(a["x"] + a["width"], b["x"] + b["width"])) / 2
        if by >= ay:
            return [(x, a["y"] + a["height"] + 6), (x, b["y"] - 6)]
        return [(x, a["y"] - 6), (x, b["y"] + b["height"] + 6)]
    return [edge_point(a, bx, by), edge_point(b, ax, ay)]


def place_line(el, pts):
    x0, y0 = pts[0]
    el["x"], el["y"] = x0, y0
    el["points"] = [[round(px - x0, 2), round(py - y0, 2)] for px, py in pts]
    xs = [p[0] for p in el["points"]]
    ys = [p[1] for p in el["points"]]
    el["width"] = max(xs) - min(xs)
    el["height"] = max(ys) - min(ys)


def sync_label(sc, box):
    """Keep a container's bound text centred on it after the container moves or resizes."""
    for b in box.get("boundElements") or []:
        if b.get("type") != "text":
            continue
        lab = sc.by_id(b["id"])
        if lab is None or lab.get("isDeleted"):
            continue
        nx = box["x"] + box["width"] / 2 - lab["width"] / 2
        ny = box["y"] + box["height"] / 2 - lab["height"] / 2
        if abs(lab["x"] - nx) > 0.5 or abs(lab["y"] - ny) > 0.5 or lab.get("frameId") != box.get("frameId"):
            sc.mark(lab)
            lab["x"], lab["y"], lab["frameId"] = nx, ny, box.get("frameId")


def reroute_arrows(sc, box):
    sync_label(sc, box)
    for b in box.get("boundElements") or []:
        if b.get("type") != "arrow":
            continue
        arr = sc.by_id(b["id"])
        if arr is None or arr.get("isDeleted"):
            continue
        s = sc.by_id((arr.get("startBinding") or {}).get("elementId"))
        e = sc.by_id((arr.get("endBinding") or {}).get("elementId"))
        if s is None or e is None:
            continue
        via = gwb(arr).get("via")
        sc.mark(arr)
        place_line(arr, route(s, e, via))
        lab = sc.by_key(key_of(arr) + ".label") if key_of(arr) else None
        if lab is not None:
            position_arrow_label(sc, arr, lab)


def position_arrow_label(sc, arr, lab):
    pts = arr["points"]
    i = max(0, len(pts) // 2 - 1)
    mx = arr["x"] + (pts[i][0] + pts[i + 1][0]) / 2 if len(pts) > 1 else arr["x"]
    my = arr["y"] + (pts[i][1] + pts[i + 1][1]) / 2 if len(pts) > 1 else arr["y"]
    sc.mark(lab)
    lab["x"] = mx - lab["width"] / 2
    lab["y"] = my - lab["height"] - 6


def resolve_endpoint(sc, ref):
    el = sc.by_key(ref) or sc.by_id(ref)
    if el is None:
        die("arrow endpoint %r not found" % ref)
    return el


def op_arrow(sc, op, uv):
    key = op["key"]
    a = resolve_endpoint(sc, op["from"])
    b = resolve_endpoint(sc, op["to"])
    stroke = colors(op.get("color", "ink"))[0]
    frame = sc.by_id(a.get("frameId")) if a.get("frameId") else None
    via = op.get("via")
    if via and frame is not None and op.get("via_rel", True):
        via = [[p[0] + frame["x"], p[1] + frame["y"]] for p in via]
    el = sc.by_key(key)
    if el is None:
        el = base(
            "arrow",
            0,
            0,
            0,
            0,
            stroke=stroke,
            key=key,
            points=[[0, 0], [1, 0]],
            lastCommittedPoint=None,
            startArrowhead="arrow" if op.get("both") else None,
            endArrowhead=None if op.get("plain") else "arrow",
            elbowed=False,
            strokeStyle="dashed" if op.get("dashed") else "solid",
        )
        sc.add(el, frame)
    else:
        sc.mark(el)
        el["strokeColor"] = stroke
        if "dashed" in op:
            el["strokeStyle"] = "dashed" if op["dashed"] else "solid"
        # unbind from old endpoints
        for side in ("startBinding", "endBinding"):
            old = sc.by_id((el.get(side) or {}).get("elementId"))
            if old is not None and old not in (a, b):
                sc.mark(old)
                old["boundElements"] = [x for x in old.get("boundElements") or [] if x["id"] != el["id"]]
    el["customData"]["gwb"]["via"] = via
    el["startBinding"] = {"elementId": a["id"], "focus": 0, "gap": 6}
    el["endBinding"] = {"elementId": b["id"], "focus": 0, "gap": 6}
    for end in (a, b):
        bes = end.setdefault("boundElements", []) or []
        if not any(x["id"] == el["id"] for x in bes):
            sc.mark(end)
            bes.append({"type": "arrow", "id": el["id"]})
            end["boundElements"] = bes
    place_line(el, route(a, b, via))
    if "label" in op:
        set_arrow_label(sc, el, op["label"], int(op.get("size", 14)), op.get("color", "ink"))
    return el


def set_arrow_label(sc, arr, label, size=14, color="ink"):
    """Create, change or (with an empty label) remove the text riding on a keyed arrow."""
    key = key_of(arr)
    if not key:
        die("label: arrow %s has no key; only arrows drawn with the arrow op can carry a label" % arr["id"])
    lab = sc.by_key(key + ".label")
    if not label:
        if lab is not None:
            sc.delete(lab)
        return None
    fresh = make_text_el(label, 0, 0, size, FONTS["sans"], color, key + ".label", "center")
    if lab is None:
        frame = sc.by_id(arr.get("frameId")) if arr.get("frameId") else None
        lab = sc.add(fresh, frame)
    else:
        sc.mark(lab)
        for k in ("text", "originalText", "width", "height", "strokeColor"):
            lab[k] = fresh[k]
    position_arrow_label(sc, arr, lab)
    return lab


def op_line(sc, op, uv):
    key = op["key"]
    frame = sc.frame(op.get("in")) if op.get("in") else None
    ox, oy = (frame["x"], frame["y"]) if frame is not None else (0, 0)
    pts = [(p[0] + ox, p[1] + oy) for p in op["points"]]
    stroke = colors(op.get("color", "ink"))[0]
    el = sc.by_key(key)
    if el is None:
        el = base(
            "arrow" if op.get("arrow") else "line",
            0,
            0,
            0,
            0,
            stroke=stroke,
            key=key,
            points=[[0, 0]],
            lastCommittedPoint=None,
            startArrowhead=None,
            endArrowhead="arrow" if op.get("arrow") else None,
            strokeStyle="dashed" if op.get("dashed") else "solid",
            strokeWidth=int(op.get("width", 2)),
        )
        sc.add(el, frame)
    else:
        sc.mark(el)
        el["strokeColor"] = stroke
    place_line(el, pts)
    return el


def op_title(sc, op, uv):
    """Title block above everything: title, subtitle, optional read-order line."""
    x, y = float(op.get("x", 0)), float(op.get("y", -260))
    op_text(sc, {"key": "title", "x": x, "y": y, "text": op["title"], "size": 40, "font": "hand"}, uv)
    if op.get("subtitle") is not None:
        op_text(sc, {"key": "subtitle", "x": x, "y": y + 62, "text": op["subtitle"], "size": 18, "w": op.get("w", 1800)}, uv)
    if op.get("read_order") is not None:
        op_text(sc, {"key": "read-order", "x": x, "y": y + 200, "text": op["read_order"], "size": 16, "color": "grey", "w": op.get("w", 1800)}, uv)
    return sc.by_key("title")


def op_legend(sc, op, uv):
    """Row of colour chips, e.g. items: [["teal", "Delay / filter"], ["ink-dashed", "control signal"]]."""
    x, y = float(op.get("x", 0)), float(op.get("y", -150))
    cx = x
    for i, (color, label) in enumerate(op["items"]):
        k = "legend.%d" % i
        if color.endswith("-dashed") or color == "audio" or color.endswith("-arrow"):
            c = color.replace("-dashed", "").replace("-arrow", "")
            c = "ink" if c == "audio" else c
            op_line(sc, {"key": k, "points": [[cx, y + 27], [cx + 70, y + 27]], "arrow": True, "dashed": color.endswith("-dashed"), "color": c}, uv)
            op_text(sc, {"key": k + ".text", "x": cx + 80, "y": y + 17, "text": label, "size": 16}, uv)
            cx += 80 + len(label) * 9 + 50
        else:
            w = max(150, len(label) * 9 + 40)
            op_box(sc, {"key": k, "x": cx, "y": y, "w": w, "h": 54, "text": label, "color": color, "size": 15}, uv)
            cx += w + 20
    # drop chips left over from a longer legend
    i = len(op["items"])
    while sc.by_key("legend.%d" % i) is not None:
        sc.delete(sc.by_key("legend.%d" % i))
        t = sc.by_key("legend.%d.text" % i)
        if t is not None:
            sc.delete(t)
        i += 1
    return None


def content_bounds(sc, exclude_frame=None):
    xs, ys, xe, ye = [], [], [], []
    for e in live(sc.els):
        if exclude_frame is not None and (e["id"] == exclude_frame["id"] or e.get("frameId") == exclude_frame["id"]):
            continue
        if gwb(e).get("question"):
            continue
        xs.append(e["x"])
        ys.append(e["y"])
        xe.append(e["x"] + e["width"])
        ye.append(e["y"] + e["height"])
    if not xs:
        return 0, 0, 0, 0
    return min(xs), min(ys), max(xe), max(ye)


def questions_frame(sc):
    f = sc.by_key(QFRAME_KEY)
    if f is not None:
        return f
    x0, y0, x1, y1 = content_bounds(sc)
    w = QCOLS * QCARD_W + (QCOLS + 1) * QGAP
    f = base("frame", x1 + 120 if x1 else 0, max(0, y0), w, 400, stroke="#e03131", key=QFRAME_KEY, name="? · Questions — open, resolved, parked")
    sc.add(f)
    return f


def op_question(sc, op, uv):
    """Numbered question card in the Questions frame, plus a marker beside the element it is about."""
    n = int(op["n"])
    key = op.get("key", "q%d" % n)
    status = op.get("status", "open")
    if status not in QUESTION_STYLE:
        die("question status must be open, resolved or parked")
    color, tag = QUESTION_STYLE[status]
    f = questions_frame(sc)
    title = "Q%d · %s · %s" % (n, tag, op.get("title", ""))
    parts = []
    if op.get("body"):
        parts.append(op["body"])
    if status == "open" and op.get("rec"):
        parts.append("➡ Recommended: " + op["rec"])
    if status != "open" and op.get("decision"):
        parts.append(("Decided: " if status == "resolved" else "Parked: ") + op["decision"])
    if status == "open":
        parts.append("✎ Answer in chat, or write / draw your answer right on the canvas.")
    card = op_note(
        sc,
        {"key": key, "in": QFRAME_KEY, "x": 0, "y": 0, "w": QCARD_W, "title": title, "body": "\n\n".join(parts), "color": color, "title_size": 19, "size": 15},
        uv,
    )
    card["customData"]["gwb"].update({"question": n, "status": status})
    for k in (key + ".title", key + ".body"):
        el = sc.by_key(k)
        if el is not None:
            el["customData"]["gwb"]["question"] = n
    # marker next to the element the question is about
    mkey = key + ".marker"
    marker = sc.by_key(mkey)
    near = op.get("near")
    if status == "open" and near:
        target = resolve_endpoint(sc, near)
        mx = target["x"] + target["width"] - 18
        my = target["y"] - 26
        tframe = sc.by_id(target.get("frameId")) if target.get("frameId") else None
        if marker is None:
            marker = base("ellipse", mx, my, 64, 40, stroke=PALETTE["red"][0], fill=PALETTE["red"][1], key=mkey, roundness={"type": 2})
            marker["customData"]["gwb"]["question"] = n
            sc.add(marker, tframe)
        else:
            sc.mark(marker)
            marker["x"], marker["y"] = mx, my
        set_label(sc, marker, "Q%d" % n, 16, FONTS["hand"], "red")
    elif marker is not None and status != "open":
        sc.delete(marker)
    layout_questions(sc)
    return card


def layout_questions(sc):
    f = sc.by_key(QFRAME_KEY)
    if f is None:
        return
    cards = [e for e in live(sc.els) if gwb(e).get("question") and e.get("frameId") == f["id"] and key_of(e) and not key_of(e).endswith((".title", ".body", ".marker", ".label"))]
    order = {"open": 0, "parked": 2, "resolved": 1}
    cards.sort(key=lambda c: (order.get(gwb(c).get("status"), 0), gwb(c).get("question", 0)))
    col_y = [f["y"] + 70] * QCOLS
    for c in cards:
        col = col_y.index(min(col_y))
        nx = f["x"] + QGAP + col * (QCARD_W + QGAP)
        ny = col_y[col]
        dx, dy = nx - c["x"], ny - c["y"]
        if dx or dy:
            sc.mark(c)
            c["x"], c["y"] = nx, ny
            for k in (key_of(c) + ".title", key_of(c) + ".body"):
                el = sc.by_key(k)
                if el is not None:
                    sc.mark(el)
                    el["x"] += dx
                    el["y"] += dy
        col_y[col] += c["height"] + QGAP
    new_h = max(300, max(col_y) - f["y"] + 20)
    if abs(f["height"] - new_h) > 1:
        sc.mark(f)
        f["height"] = new_h


UPDATE_FIELDS = {"op", "key", "id", "x", "y", "w", "h", "color", "light", "dashed", "name", "text", "label", "size", "font"}


def op_update(sc, op, uv):
    unknown = sorted(set(op) - UPDATE_FIELDS)
    if unknown:
        die("update: unknown field(s) %s (update takes %s). To change anything else, re-send the element's own op with the same key." % (", ".join(unknown), ", ".join(sorted(UPDATE_FIELDS - {"op"}))))
    el = sc.by_key(op["key"]) if op.get("key") else sc.by_id(op.get("id"))
    if el is None:
        die("update: %r not found" % (op.get("key") or op.get("id")))
    if "name" in op and el["type"] != "frame":
        die("update: 'name' only applies to frames; use 'text' for %r" % (op.get("key") or op.get("id")))
    if "label" in op and el["type"] != "arrow":
        die("update: 'label' only applies to arrows; use 'text' for %r" % (op.get("key") or op.get("id")))
    sc.mark(el)
    frame = sc.by_id(el.get("frameId")) if el.get("frameId") else None
    if "x" in op or "y" in op:
        x, y = rel(sc, {"x": op.get("x", el["x"] - (frame["x"] if frame else 0)), "y": op.get("y", el["y"] - (frame["y"] if frame else 0))}, frame)
        el["x"], el["y"] = x, y
    if "w" in op:
        el["width"] = float(op["w"])
    if "h" in op:
        el["height"] = float(op["h"])
    if "color" in op:
        stroke, fill, light = colors(op["color"])
        el["strokeColor"] = stroke
        if el["type"] not in ("text", "arrow", "line"):
            el["backgroundColor"] = light if op.get("light") else fill
    if "dashed" in op:
        el["strokeStyle"] = "dashed" if op["dashed"] else "solid"
    if "name" in op and el["type"] == "frame":
        el["name"] = op["name"]
    if el["type"] == "arrow" and ("label" in op or "text" in op):
        set_arrow_label(sc, el, op.get("label", op.get("text")), int(op.get("size", 14)), op.get("color", "ink"))
    elif "text" in op:
        if el["type"] == "text":
            fresh = make_text_el(op["text"], el["x"], el["y"], el["fontSize"], el["fontFamily"], None, None, el.get("textAlign", "left"), op.get("w"))
            for k in ("text", "originalText", "width", "height"):
                el[k] = fresh[k]
        else:
            set_label(sc, el, op["text"], int(op.get("size", 18)), FONTS[op.get("font", "hand")])
    reroute_arrows(sc, el)
    return el


def op_delete(sc, op, uv):
    el = sc.by_key(op["key"]) if op.get("key") else sc.by_id(op.get("id"))
    if el is None:
        sys.stderr.write("blueprint: delete: %r not found, skipped\n" % (op.get("key") or op.get("id")))
        return None
    if gwb(el).get("question") and key_of(el) and not key_of(el).endswith((".title", ".body", ".marker")):
        for suffix in (".title", ".body", ".marker"):
            c = sc.by_key(key_of(el) + suffix)
            if c is not None:
                sc.delete(c)
    if el["type"] in ("rectangle",) and key_of(el):
        for suffix in (".title", ".body"):
            c = sc.by_key(key_of(el) + suffix)
            if c is not None:
                sc.delete(c)
    if el["type"] == "arrow" and key_of(el):
        lab = sc.by_key(key_of(el) + ".label")
        if lab is not None:
            sc.delete(lab)
    if op.get("with_children") and el["type"] == "frame":
        for c in live(sc.els):
            if c.get("frameId") == el["id"]:
                sc.delete(c)
    sc.delete(el)
    layout_questions(sc)
    return el


OPS = {
    "frame": op_frame,
    "box": op_box,
    "text": op_text,
    "note": op_note,
    "arrow": op_arrow,
    "line": op_line,
    "title": op_title,
    "legend": op_legend,
    "question": op_question,
    "update": op_update,
    "delete": op_delete,
}

# --------------------------------------------------------------------------- describe


def frame_name(sc, el):
    fid = el.get("frameId")
    if not fid:
        return None
    f = sc.by_id(fid)
    return f.get("name") if f else None


def label_text(sc, el):
    if el["type"] == "text":
        return el.get("originalText") or el.get("text") or ""
    for b in el.get("boundElements") or []:
        if b.get("type") == "text":
            t = sc.by_id(b["id"])
            if t is not None and not t.get("isDeleted"):
                return t.get("originalText") or t.get("text") or ""
    if el["type"] == "frame":
        return el.get("name") or ""
    return ""


def short(s, n=90):
    s = " ".join((s or "").split())
    return s if len(s) <= n else s[: n - 1] + "…"


def describe(sc, el):
    t = el["type"]
    txt = label_text(sc, el)
    if t in ("arrow", "line"):
        s = sc.by_id((el.get("startBinding") or {}).get("elementId"))
        e = sc.by_id((el.get("endBinding") or {}).get("elementId"))
        ends = ""
        if s is not None or e is not None:
            ends = " %s → %s" % (short(label_text(sc, s), 30) if s else "·", short(label_text(sc, e), 30) if e else "·")
        lab = sc.by_key(key_of(el) + ".label") if key_of(el) else None
        return "%s%s%s%s" % (t, " (dashed)" if el.get("strokeStyle") == "dashed" else "", ends, (" '%s'" % short(label_text(sc, lab), 40)) if lab else "")
    if t == "text" and el.get("containerId"):
        return "label '%s'" % short(txt)
    if t == "freedraw":
        return "freehand stroke (%d pts)" % len(el.get("points") or [])
    if t == "image":
        return "image"
    return "%s%s" % (t, (" '%s'" % short(txt)) if txt else "")


def nearest_agent(sc, el):
    cx, cy = center(el)
    best, bd = None, 1e18
    for o in live(sc.els):
        if o is el or not key_of(o) or o["type"] in ("frame",) or o.get("containerId"):
            continue
        if key_of(o).endswith((".title", ".body")):
            continue
        ox, oy = center(o)
        d = (ox - cx) ** 2 + (oy - cy) ** 2
        if d < bd:
            best, bd = o, d
    if best is None:
        return None
    return best, math.sqrt(bd)


def where(sc, el):
    bits = []
    fn = frame_name(sc, el)
    if fn:
        bits.append("in frame '%s'" % short(fn, 50))
    if el["type"] not in ("arrow", "line"):
        near = nearest_agent(sc, el)
        if near:
            o, d = near
            bits.append("near %s [%s] (%dpx)" % (describe(sc, o), key_of(o), d))
    return ", ".join(bits)


# --------------------------------------------------------------------------- commands


def cmd_init(args):
    path = args.file
    if os.path.exists(path) and os.path.getsize(path) > 0:
        scene = load(path)
        print("adopted existing drawing: %s (%d elements)" % (path, len(live(scene["elements"]))))
    else:
        scene = empty_scene()
        print("created %s" % path)
    sc = Scene(scene)
    if args.title:
        op_title(sc, {"title": args.title, "subtitle": args.subtitle}, {})
    save(path, scene)
    print("snapshot: %s" % snap_path(path))


def cmd_status(args):
    scene = load(args.file)
    sc = Scene(scene)
    els = live(scene["elements"])
    frames = [e for e in els if e["type"] == "frame"]
    if args.frame:
        frames = [f for f in frames if key_of(f) == args.frame or (f.get("name") or "").startswith(args.frame)]
    loose = [e for e in els if not e.get("frameId") and e["type"] != "frame"]
    user_made = [e for e in els if not key_of(e) and not e.get("containerId")]

    def dump(items, indent="  "):
        items = [e for e in items if not e.get("containerId")]
        items.sort(key=lambda e: (round(e["y"] / 40), e["x"]))
        for e in items:
            k = key_of(e)
            tag = "[%s]" % k if k else "[user %s]" % e["id"][:8]
            print("%s%s %s" % (indent, tag, describe(sc, e)))

    print("# %s — %d elements, %d frames, %d made by the user" % (args.file, len(els), len([e for e in els if e["type"] == "frame"]), len(user_made)))
    snap = load_snapshot(args.file)
    if snap is not None and not args.frame:
        changes = compute_diff(snap, scene)
        n = sum(len(v) for v in changes.values())
        print("unseen changes since last agent write/ack: %s" % (n if n else "none"))
    if not args.frame and loose:
        print("\n## (outside frames)")
        dump(loose)
    for f in sorted(frames, key=lambda f: (f["y"], f["x"])):
        print("\n## %s [%s]  @(%d,%d) %dx%d" % (f.get("name"), key_of(f) or "user", f["x"], f["y"], f["width"], f["height"]))
        dump([e for e in els if e.get("frameId") == f["id"]])
    qs = [e for e in els if gwb(e).get("status") and gwb(e).get("question")]
    if qs and not args.frame:
        print("\n## Question cards")
        for q in sorted(qs, key=lambda q: gwb(q)["question"]):
            t = sc.by_key(key_of(q) + ".title")
            print("  Q%d %s — %s" % (gwb(q)["question"], gwb(q)["status"], short(label_text(sc, t) if t else "", 100)))


def compute_diff(old, new):
    o = {e["id"]: e for e in old["elements"]}
    n = {e["id"]: e for e in new["elements"]}
    added, changed, removed = [], [], []
    for eid, e in n.items():
        if eid not in o:
            if not e.get("isDeleted"):
                added.append(e)
            continue
        oe = o[eid]
        if e.get("isDeleted") and not oe.get("isDeleted"):
            removed.append(oe)
            continue
        if e.get("isDeleted"):
            continue
        if e.get("version") == oe.get("version") and e.get("versionNonce") == oe.get("versionNonce"):
            continue
        what = []
        for k in ("text", "name"):
            if e.get(k) != oe.get(k):
                what.append((k, oe.get(k), e.get(k)))
        if abs(e["x"] - oe["x"]) > 2 or abs(e["y"] - oe["y"]) > 2:
            what.append(("moved", (round(oe["x"]), round(oe["y"])), (round(e["x"]), round(e["y"]))))
        if abs(e["width"] - oe["width"]) > 2 or abs(e["height"] - oe["height"]) > 2:
            what.append(("resized", (round(oe["width"]), round(oe["height"])), (round(e["width"]), round(e["height"]))))
        for k in ("strokeColor", "backgroundColor", "strokeStyle", "frameId", "link"):
            if e.get(k) != oe.get(k):
                what.append((k, oe.get(k), e.get(k)))
        for side in ("startBinding", "endBinding"):
            if (e.get(side) or {}).get("elementId") != (oe.get(side) or {}).get("elementId"):
                what.append(("rebound " + side[:-7], None, None))
        if what:
            changed.append((e, what))
    for eid, oe in o.items():
        if eid not in n and not oe.get("isDeleted"):
            removed.append(oe)
    return {"added": added, "changed": changed, "removed": removed}


def cmd_diff(args):
    scene = load(args.file)
    snap = load_snapshot(args.file)
    mtime = time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(args.file)))
    if snap is None:
        print("no snapshot yet for %s: everything on the canvas is unseen. Read it with `status`, then `ack`." % args.file)
        return
    d = compute_diff(snap, scene)
    total = sum(len(v) for v in d.values())
    if not total:
        print("no changes on disk since the agent last wrote or acked (file mtime %s)." % mtime)
        print("If the user says they drew or wrote something, it has not been saved to disk yet:")
        print("  Orca: Cmd+S, or Settings → Editor → Auto Save Files.  excalidraw.com: Save (Cmd+S) back to this same file.")
        return
    sc_new = Scene(scene)
    sc_old = Scene(snap)
    print("# %d change(s) on disk since the agent last wrote or acked (file mtime %s)" % (total, mtime))
    if d["added"]:
        print("\n## Added (made by the user — comments, answers, sketches)")
        for e in sorted(d["added"], key=lambda e: (e["y"], e["x"])):
            if e.get("containerId"):
                parent = sc_new.by_id(e["containerId"])
                if parent is not None and parent in d["added"]:
                    continue
                print("  [id %s] text in %s: '%s'  %s" % (e["id"], describe(sc_new, parent) if parent else "?", short(e.get("originalText") or e.get("text"), 300), where(sc_new, parent or e)))
                continue
            txt = label_text(sc_new, e)
            print("  [id %s] %s%s  %s" % (e["id"], describe(sc_new, e) if e["type"] != "text" else "text", (": '%s'" % short(txt, 300)) if txt and e["type"] == "text" else "", where(sc_new, e)))
    if d["changed"]:
        print("\n## Changed")
        for e, what in d["changed"]:
            owner = "[%s]" % key_of(e) if key_of(e) else "[user id %s]" % e["id"]
            if e.get("containerId"):
                parent = sc_new.by_id(e["containerId"])
                owner += " (label of %s)" % (describe(sc_new, parent) if parent else "?")
            print("  %s %s" % (owner, describe(sc_new, e)))
            for k, a, b in what:
                if k in ("text", "name"):
                    print("      %s: '%s' → '%s'" % (k, short(a, 200), short(b, 200)))
                elif a is None and b is None:
                    print("      %s" % k)
                else:
                    print("      %s: %s → %s" % (k, a, b))
    if d["removed"]:
        print("\n## Removed by the user")
        for e in d["removed"]:
            print("  [%s] %s" % (key_of(e) or "id " + e["id"], describe(sc_old, e)))
    print("\nFold these into the design, then run `ack` (or `apply --ack`).")


def cmd_ack(args):
    scene = load(args.file)
    save_snapshot(args.file, scene)
    print("acked: current disk state of %s marked as seen" % args.file)


def cmd_apply(args):
    path = args.file
    raw = sys.stdin.read() if args.ops == "-" else open(args.ops, encoding="utf-8").read()
    try:
        ops = json.loads(raw)
    except ValueError as e:
        die("ops are not valid JSON: %s" % e)
    if isinstance(ops, dict):
        ops = ops.get("ops", [ops])
    scene = load(path)
    snap = load_snapshot(path)
    if snap is not None and not args.ack:
        d = compute_diff(snap, scene)
        n = sum(len(v) for v in d.values())
        if n:
            die("the drawing has %d change(s) you have not seen. Run `diff`, take them into account, then re-run with --ack." % n, 3)
    uv = snapshot_versions(path)
    sc = Scene(scene)
    for i, op in enumerate(ops):
        kind = op.get("op")
        if kind not in OPS:
            die("op %d: unknown op %r (one of %s)" % (i, kind, ", ".join(OPS)))
        if kind not in ("title", "legend", "update", "delete", "question") and "key" not in op:
            die("op %d (%s) needs a stable 'key'" % (i, kind))
        OPS[kind](sc, op, uv)
    save(path, scene)
    print("applied %d op(s): %d created, %d updated → %s" % (len(ops), len(sc.created), len(sc.changed), path))


# --------------------------------------------------------------------------- render

FONT_CSS = {5: "'Excalifont','Virgil','Comic Sans MS','Segoe Print',cursive", 6: "'Nunito','Helvetica Neue',Arial,sans-serif", 8: "'Comic Shanns','Menlo',monospace", 1: "'Virgil','Comic Sans MS',cursive", 2: "Helvetica,Arial,sans-serif", 3: "Menlo,monospace"}


def esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def svg_for(scene, frame_ref=None, pad=40):
    sc = Scene(scene)
    els = live(scene["elements"])
    if frame_ref:
        f = sc.frame(frame_ref)
        els = [e for e in els if e["id"] == f["id"] or e.get("frameId") == f["id"] or (e.get("containerId") and (sc.by_id(e["containerId"]) or {}).get("frameId") == f["id"])]
    if not els:
        return '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="80"><text x="10" y="40">empty</text></svg>', 200, 80
    x0 = min(e["x"] for e in els) - pad
    y0 = min(e["y"] for e in els) - pad - 30
    x1 = max(e["x"] + max(e["width"], 1) for e in els) + pad
    y1 = max(e["y"] + max(e["height"], 1) for e in els) + pad
    W, H = x1 - x0, y1 - y0
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="%f %f %f %f" width="%d" height="%d">' % (x0, y0, W, H, W, H),
        '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10" fill="none" stroke="context-stroke" stroke-width="1.6"/></marker></defs>',
        '<rect x="%f" y="%f" width="%f" height="%f" fill="%s"/>' % (x0, y0, W, H, scene.get("appState", {}).get("viewBackgroundColor", "#ffffff")),
    ]
    for e in els:
        stroke = e.get("strokeColor", INK)
        fill = e.get("backgroundColor", "transparent")
        fill = "none" if fill in ("transparent", None) else fill
        sw = e.get("strokeWidth", 2)
        dash = ' stroke-dasharray="8 6"' if e.get("strokeStyle") == "dashed" else (' stroke-dasharray="2 5"' if e.get("strokeStyle") == "dotted" else "")
        op = e.get("opacity", 100) / 100.0
        common = 'stroke="%s" stroke-width="%s" fill="%s" opacity="%.2f"%s' % (stroke, sw, fill, op, dash)
        x, y, w, h = e["x"], e["y"], e["width"], e["height"]
        t = e["type"]
        if t == "frame":
            out.append('<rect x="%f" y="%f" width="%f" height="%f" rx="8" fill="none" stroke="#bbb" stroke-width="2"/>' % (x, y, w, h))
            out.append('<text x="%f" y="%f" font-family="%s" font-size="16" fill="#555">%s</text>' % (x + 4, y - 10, FONT_CSS[6], esc(e.get("name"))))
        elif t == "rectangle":
            rx = min(w, h) * 0.12 if e.get("roundness") else 0
            out.append('<rect x="%f" y="%f" width="%f" height="%f" rx="%f" %s/>' % (x, y, w, h, rx, common))
        elif t == "ellipse":
            out.append('<ellipse cx="%f" cy="%f" rx="%f" ry="%f" %s/>' % (x + w / 2, y + h / 2, w / 2, h / 2, common))
        elif t == "diamond":
            out.append('<polygon points="%f,%f %f,%f %f,%f %f,%f" %s/>' % (x + w / 2, y, x + w, y + h / 2, x + w / 2, y + h, x, y + h / 2, common))
        elif t in ("line", "arrow", "freedraw"):
            pts = " ".join("%f,%f" % (x + p[0], y + p[1]) for p in e.get("points") or [])
            ms = ' marker-end="url(#ah)"' if e.get("endArrowhead") else ""
            ms += ' marker-start="url(#ah)"' if e.get("startArrowhead") else ""
            out.append('<polyline points="%s" stroke="%s" stroke-width="%s" fill="none" opacity="%.2f"%s%s stroke-linejoin="round" stroke-linecap="round"/>' % (pts, stroke, sw if t != "freedraw" else 2, op, dash, ms))
        elif t == "image":
            out.append('<rect x="%f" y="%f" width="%f" height="%f" fill="#eee" stroke="#999"/><text x="%f" y="%f" font-size="14" fill="#666">[image]</text>' % (x, y, w, h, x + 6, y + 20))
        elif t == "text":
            size = e.get("fontSize", 16)
            lh = size * e.get("lineHeight", LINE_H)
            lines = (e.get("text") or "").split("\n")
            align = e.get("textAlign", "left")
            anchor = {"left": "start", "center": "middle", "right": "end"}.get(align, "start")
            tx = x if align == "left" else (x + w / 2 if align == "center" else x + w)
            if e.get("containerId"):
                tx, anchor = x + w / 2, "middle"  # where Excalidraw will actually draw it
            ff = FONT_CSS.get(e.get("fontFamily", 6), FONT_CSS[6])
            spans = "".join('<tspan x="%f" y="%f">%s</tspan>' % (tx, y + (i + 0.8) * lh, esc(l) or " ") for i, l in enumerate(lines))
            out.append('<text font-family="%s" font-size="%s" fill="%s" text-anchor="%s" opacity="%.2f" xml:space="preserve">%s</text>' % (ff, size, stroke, anchor, op, spans))
    out.append("</svg>")
    return "\n".join(out), W, H


def find_chrome():
    cands = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    ]
    for c in cands:
        if os.path.exists(c):
            return c
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "chrome"):
        p = shutil.which(name)
        if p:
            return p
    return None


def cmd_render(args):
    scene = load(args.file)
    svg, W, H = svg_for(scene, args.frame)
    scale = min(1.0, float(args.max_width) / W) if args.max_width else 1.0
    out = args.out
    svg_path = os.path.splitext(out)[0] + ".svg"
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(svg)
    if out.endswith(".svg"):
        print("wrote %s (%dx%d)" % (svg_path, W, H))
        return
    pw, ph = int(W * scale) + 1, int(H * scale) + 1
    if shutil.which("rsvg-convert"):
        subprocess.run(["rsvg-convert", "-w", str(pw), "-o", out, svg_path], check=True)
        print("wrote %s (%dx%d) via rsvg-convert" % (out, pw, ph))
        return
    chrome = find_chrome()
    if chrome:
        html_path = os.path.splitext(out)[0] + ".render.html"
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(
                "<!doctype html><html><head><meta charset='utf-8'>"
                "<link rel='stylesheet' href='https://fonts.googleapis.com/css2?family=Nunito:wght@400;600&display=block'>"
                "<style>html,body{margin:0;padding:0;background:#fff;overflow:hidden}svg{display:block;width:%dpx;height:%dpx}</style></head><body>%s</body></html>"
                % (pw, ph, svg)
            )
        with tempfile.TemporaryDirectory() as prof:
            cmd = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--no-default-browser-check", "--user-data-dir=" + prof, "--window-size=%d,%d" % (pw, ph), "--virtual-time-budget=1500", "--screenshot=" + os.path.abspath(out), "file://" + os.path.abspath(html_path)]
            r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
        os.remove(html_path)
        if r.returncode == 0 and os.path.exists(out):
            print("wrote %s (%dx%d) via headless Chrome" % (out, pw, ph))
            return
        sys.stderr.write(r.stderr.decode("utf-8", "replace")[-800:])
    if sys.platform == "darwin" and shutil.which("qlmanage"):
        d = tempfile.mkdtemp()
        subprocess.run(["qlmanage", "-t", "-s", str(max(pw, ph)), "-o", d, svg_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        got = os.path.join(d, os.path.basename(svg_path) + ".png")
        if os.path.exists(got):
            shutil.move(got, out)
            print("wrote %s via Quick Look" % out)
            return
    if chrome:
        print("PNG conversion failed: %s is installed but could not start. A sandboxed agent usually blocks it; "
              "re-run `render` with your environment's permission to run it outside the sandbox. "
              "Wrote %s meanwhile." % (os.path.basename(chrome), svg_path))
    else:
        print("no PNG converter found (install rsvg-convert, or Chrome/Chromium/Edge); wrote %s instead" % svg_path)


# --------------------------------------------------------------------------- editors


VSCODE_FAMILY = [
    # (name, CLI, extension dirs, hints found in env / bundle id / helper paths)
    ("Cursor", "cursor", ["~/.cursor/extensions"], ["cursor", "todesktop"]),
    ("Windsurf", "windsurf", ["~/.windsurf/extensions", "~/.codeium/windsurf/extensions"], ["windsurf", "codeium"]),
    ("Antigravity", "antigravity", ["~/.antigravity/extensions", "~/.gemini/antigravity/extensions"], ["antigravity"]),
    ("VS Code Insiders", "code-insiders", ["~/.vscode-insiders/extensions"], ["insiders"]),
    ("VSCodium", "codium", ["~/.vscode-oss/extensions"], ["vscodium", "codium"]),
    ("VS Code", "code", ["~/.vscode/extensions"], ["vscode", "visual studio code"]),
]
EXCALIDRAW_EXT = "pomdtr.excalidraw-editor"


def has_ext(dirs):
    for d in dirs:
        d = os.path.expanduser(d)
        if os.path.isdir(d) and any("excalidraw" in n.lower() for n in os.listdir(d)):
            return True
    return False


def host_ide():
    """Best guess at the IDE this agent runs inside, or None for a plain terminal."""
    env = os.environ
    if env.get("ORCA_APP_VERSION") or env.get("__CFBundleIdentifier", "").startswith("com.stablyai.orca"):
        return "Orca"
    hay = " ".join(
        env.get(k, "")
        for k in ("__CFBundleIdentifier", "TERM_PROGRAM", "VSCODE_GIT_ASKPASS_NODE", "VSCODE_IPC_HOOK_CLI", "GIT_ASKPASS", "CURSOR_TRACE_ID", "VSCODE_CWD")
    ).lower()
    if env.get("CURSOR_TRACE_ID"):
        return "Cursor"
    if env.get("TERM_PROGRAM") == "vscode" or "vscode" in hay or env.get("VSCODE_PID"):
        for name, _, _, hints in VSCODE_FAMILY:
            if any(h in hay for h in hints):
                return name
        return "VS Code"
    return None


def cmd_editors(args):
    """Print where the user should open the blueprint, best option first."""
    path = os.path.abspath(args.file) if args.file else None
    host = host_ide()
    picks = []
    if host == "Orca":
        orca = os.environ.get("ORCA_CLI_COMMAND") or shutil.which("orca")
        picks.append(("orca", "Orca's Excalidraw editor (live, merges your writes)", ("%s file open %s --focus" % (orca, json.dumps(path))) if orca and path else None,
                      "User: turn on Settings → Editor → Auto Save Files."))
    for name, cli, dirs, _ in VSCODE_FAMILY:
        if host != name:
            continue
        exe = shutil.which(cli)
        if has_ext(dirs):
            picks.append((cli, "%s with the Excalidraw extension (live)" % name, ("%s %s" % (exe, json.dumps(path))) if exe and path else None, "User: enable auto save (File → Auto Save)."))
        else:
            picks.append((cli + "-install", "%s: Excalidraw extension not installed" % name,
                          ("%s --install-extension %s" % (exe, EXCALIDRAW_EXT)) if exe else None,
                          "Ask the user before installing. Until then use the browser editor below."))
    picks.append(("serve", "Browser editor: `blueprint.py serve FILE` (any OS, any agent; live, autosaves; needs internet for the editor scripts)",
                  "python3 %s serve %s" % (json.dumps(os.path.abspath(__file__)), json.dumps(path) if path else "FILE"),
                  "Run it in the background; it prints the URL and opens the browser. Inside an IDE, the URL also works in its built-in browser."))
    print("host IDE: %s" % (host or "none detected (plain terminal or app)"))
    for i, (key, what, cmd, note) in enumerate(picks, 1):
        print("%d. [%s] %s" % (i, key, what))
        if cmd:
            print("     run:  %s" % cmd)
        print("     %s" % note)


def merge_elements(disk, posted):
    """Per-element merge: higher version wins; ties go to the lower versionNonce (Excalidraw's rule)."""
    by_id = {e["id"]: e for e in disk}
    out, seen = [], set()
    for p in posted:
        d = by_id.get(p["id"])
        if d is None or p.get("version", 0) > d.get("version", 0) or (p.get("version") == d.get("version") and p.get("versionNonce", 0) < d.get("versionNonce", 0)):
            out.append(p)
        else:
            out.append(d)
        seen.add(p["id"])
    out.extend(e for e in disk if e["id"] not in seen)
    return out


def cmd_serve(args):
    import http.server
    import threading
    import webbrowser

    path = os.path.abspath(args.file)
    if not os.path.exists(path):
        die("no such file: %s (run init first)" % path)
    lock = threading.Lock()
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "editor.html"), encoding="utf-8") as f:
        page = f.read().replace("__TITLE__", esc(os.path.basename(path))).replace("__FILE__", json.dumps(os.path.basename(path)))

    def sig(els):
        return sorted((e["id"], e.get("version")) for e in els)

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, code, body, ctype="application/json"):
            data = body.encode("utf-8") if isinstance(body, str) else body
            self.send_response(code)
            self.send_header("content-type", ctype + "; charset=utf-8")
            self.send_header("cache-control", "no-store")
            self.send_header("content-length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path == "/" or self.path.startswith("/?"):
                return self.send(200, page, "text/html")
            if self.path.startswith("/scene"):
                m = os.path.getmtime(path)
                since = self.path.partition("since=")[2]
                if since and abs(float(since) - m) < 1e-6:
                    return self.send(204, b"")
                with lock:
                    scene = load(path)
                return self.send(200, json.dumps({"mtime": m, "elements": scene["elements"], "files": scene.get("files", {}),
                                                  "background": scene.get("appState", {}).get("viewBackgroundColor", "#ffffff")}))
            self.send(404, '{"error":"not found"}')

        def do_POST(self):
            if self.path != "/save":
                return self.send(404, '{"error":"not found"}')
            if self.headers.get("origin") not in (None, "http://127.0.0.1:%d" % port, "http://localhost:%d" % port):
                return self.send(403, '{"error":"bad origin"}')
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))))
            except ValueError:
                return self.send(400, '{"error":"bad json"}')
            with lock:
                scene = load(path)
                merged = merge_elements(scene["elements"], body.get("elements") or [])
                files = dict(scene.get("files") or {})
                files.update(body.get("files") or {})
                if sig(merged) != sig(scene["elements"]) or files != scene.get("files"):
                    scene["elements"] = merged
                    scene["files"] = files
                    write_json_atomic(path, scene)  # not the snapshot: the agent must still see these edits in `diff`
            self.send(200, json.dumps({"mtime": os.path.getmtime(path)}))

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), H)
    port = srv.server_address[1]
    url = "http://127.0.0.1:%d/" % port
    print("blueprint editor for %s\n  %s\n(Ctrl+C to stop)" % (path, url), flush=True)
    if not args.no_open:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


# --------------------------------------------------------------------------- main


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("init")
    s.add_argument("file")
    s.add_argument("--title")
    s.add_argument("--subtitle")
    s = sub.add_parser("status")
    s.add_argument("file")
    s.add_argument("--frame")
    s = sub.add_parser("diff")
    s.add_argument("file")
    s = sub.add_parser("ack")
    s.add_argument("file")
    s = sub.add_parser("apply")
    s.add_argument("file")
    s.add_argument("ops", help="JSON file with a list of ops, or - for stdin")
    s.add_argument("--ack", action="store_true", help="accept unseen user changes (after reading diff)")
    s = sub.add_parser("render")
    s.add_argument("file")
    s.add_argument("out", help=".png (or .svg)")
    s.add_argument("--frame")
    s.add_argument("--max-width", type=int, default=2400)
    s = sub.add_parser("editors")
    s.add_argument("file", nargs="?")
    s = sub.add_parser("serve")
    s.add_argument("file")
    s.add_argument("--port", type=int, default=0, help="default: a free port")
    s.add_argument("--no-open", action="store_true", help="don't open a browser")
    a = p.parse_args()
    {"init": cmd_init, "status": cmd_status, "diff": cmd_diff, "ack": cmd_ack, "apply": cmd_apply, "render": cmd_render,
     "editors": cmd_editors, "serve": cmd_serve}[a.cmd](a)


if __name__ == "__main__":
    main()
