#!/usr/bin/env python3
"""Check a board: python3 check-board.py design.excalidraw [--look board.html]
Prints what is wrong, one thing a line; exit code 1 when something is. --look also writes a page that shows the board roughly as the person
will see it, with its files in their places: for your own eyes, in a headless browser. Delete it afterwards."""
import html, json, os, sys
from pathlib import Path
from urllib.parse import quote, unquote, urlparse

KNOWN = {"rectangle", "diamond", "ellipse", "arrow", "line", "freedraw", "text", "image", "frame", "magicframe", "embeddable", "iframe"}


def main(board):
    try:
        doc = json.load(open(board, encoding="utf-8"))
    except (OSError, ValueError) as e:
        return [f"{board} can't be read: {e}"], 0
    if not isinstance(doc, dict) or doc.get("type") != "excalidraw" or not isinstance(doc.get("elements"), list):
        return ['it needs "type": "excalidraw" and a list of "elements"'], 0
    wrong, by_id = [], {}
    live = [e for e in doc["elements"] if not e.get("isDeleted")]
    frames, placed = lined_up(live)
    for e in live:
        name = e.get("id") or f"a {e.get('type')} without an id"
        if not e.get("id") or name in by_id:
            wrong.append(f"{name}: every element needs an id of its own")
        by_id[name] = e
        if e.get("type") not in KNOWN:
            wrong.append(f"{name}: Excalidraw has no element type {e.get('type')!r} and would delete it")
        for key in ("x", "y", "width", "height"):
            by_board = key in ("x", "y") and name in placed or key in ("width", "height") and name in frames
            if not isinstance(e.get(key), (int, float)) and not by_board:
                wrong.append(f"{name}: {key} is missing")
    folder = os.path.dirname(os.path.abspath(board))
    files = []
    for name, e in by_id.items():
        listed = {b.get("id") for b in e.get("boundElements") or []}
        for other in listed - set(by_id):
            wrong.append(f"{name}: boundElements names {other}, which isn't on the board")
        for side in ("startBinding", "endBinding"):
            to = (e.get(side) or {}).get("elementId")
            if to and to not in by_id:
                wrong.append(f"{name}: {side} names {to}, which isn't on the board")
            elif to and name not in {b.get("id") for b in by_id[to].get("boundElements") or []}:
                wrong.append(f"{to}: boundElements doesn't list the arrow {name}")
        box = e.get("containerId")
        if box and (box not in by_id or name not in {b.get("id") for b in by_id[box].get("boundElements") or []}):
            wrong.append(f"{name}: its container {box} isn't there or doesn't list it")
        if e.get("type") == "arrow" and (e.get("points") or [[0, 0]])[0] != [0, 0]:
            wrong.append(f"{name}: the first point has to be [0, 0]")
        if e.get("type") != "embeddable":
            continue
        files.append((name, e))
        link = e.get("link") or ""
        if not link:
            wrong.append(f"{name}: no link, so the box is empty")
        elif link.startswith("file:"):
            path = unquote(urlparse(link).path)
            if not os.path.exists(path):
                wrong.append(f"{name}: {path} doesn't exist")
        elif "://" not in link:
            path = link.split("#")[0].split("?")[0]
            if "\\" in path:
                wrong.append(f"{name}: write the link with /, not \\")
            if not os.path.exists(os.path.join(folder, path)):
                plain = unquote(path)
                hint = ". Links aren't percent-encoded" if plain != path and os.path.exists(os.path.join(folder, plain)) else ""
                wrong.append(f"{name}: {path} doesn't exist beside the board{hint}")
    box = lambda e: [e.get(k) or 0 for k in ("x", "y", "width", "height")]
    for i, (a, ea) in enumerate(files):
        ax, ay, aw, ah = box(ea)
        for b, eb in files[i + 1:]:
            if a in placed or b in placed:
                continue
            bx, by, bw, bh = box(eb)
            if ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah:
                wrong.append(f"{a} and {b} lie on each other")
    return wrong, len(files)


def lined_up(live):
    """The ids of what Ensemble places itself: things without x and y in a frame that lines them up, and such frames' sizes."""
    def arranges(e):
        return bool(((e.get("customData") or {}).get("ensemble") or {}).get("arrange"))
    frames = {e.get("id") for e in live if e.get("type") == "frame" and arranges(e)}
    return frames, {e.get("id") for e in live if e.get("frameId") in frames and ("x" not in e or "y" not in e)}


def look(board, page, across=1600):
    """The board as a page, fitted to `across` pixels: files, words and the lines of arrows, nothing else."""
    live = [e for e in json.load(open(board, encoding="utf-8"))["elements"] if not e.get("isDeleted")]
    frames, placed = lined_up(live)
    if placed:
        print(f"{len(placed)} things without x and y are lined up by Ensemble when it opens the board; this picture leaves them out")
    live = [e for e in live if e.get("id") not in placed | frames]
    if not live:
        return Path(page).write_text("", encoding="utf-8")
    left, top = min(e["x"] for e in live), min(e["y"] for e in live)
    width, height = max(e["x"] + e["width"] for e in live) - left, max(e["y"] + e["height"] for e in live) - top
    folder, zoom, out = Path(board).resolve().parent, across / (width + 80), []
    for e in live:
        at = f'position:absolute;left:{e["x"] - left + 40}px;top:{e["y"] - top + 40}px;width:{e["width"]}px;height:{e["height"]}px'
        if e["type"] == "embeddable":
            link = e.get("link") or ""
            path, _, place = link.partition("#")
            src = link if "://" in link or link.startswith("file:") else (folder / path).as_uri() + (f"#{quote(place, safe='=,:')}" if place else "")
            kind = path.rsplit(".", 1)[-1].lower()
            if kind in ("png", "jpg", "jpeg", "gif", "webp"):
                out.append(f'<img src="{html.escape(src)}" style="{at};object-fit:contain">')
            elif kind in ("html", "htm"):
                out.append(f'<iframe src="{html.escape(src)}" scrolling="no" style="{at};border:0"></iframe>')
            else:
                out.append(f'<div style="{at};background:#eee;font:40px sans-serif">{html.escape(link)}</div>')
        elif e["type"] == "text":
            size = e.get("fontSize", 20)
            back = ";background:#fff" if e.get("containerId") else ""
            out.append(f'<div style="{at};z-index:1;font:{size}px/{e.get("lineHeight", 1.25)} Arial,sans-serif;white-space:pre{back}">{html.escape(e.get("text", ""))}</div>')
        elif e["type"] in ("arrow", "line"):
            points = " ".join(f"{x},{y}" for x, y in e.get("points", []))
            tip = e["points"][-1] if e["type"] == "arrow" else None
            dot = f'<circle cx="{tip[0]}" cy="{tip[1]}" r="8"/>' if tip else ""
            out.append(f'<svg style="{at};min-width:1px;min-height:1px;overflow:visible"><polyline points="{points}" fill="none" stroke="#1e1e1e" stroke-width="3"/>{dot}</svg>')
    body = f'<div style="position:absolute;transform-origin:0 0;transform:scale({zoom:.4f})">{"".join(out)}</div>'
    Path(page).write_text(f'<!doctype html><meta charset="utf-8"><body style="margin:0;background:#fff">{body}', encoding="utf-8")
    print(f"{page}: {across} by {round((height + 80) * zoom)}")


if __name__ == "__main__":
    args = sys.argv[1:]
    page = args.pop(args.index("--look") + 1) if "--look" in args[:-1] else None
    args = [a for a in args if a != "--look"]
    if len(args) != 1:
        sys.exit(__doc__)
    wrong, files = main(args[0])
    if page:
        look(args[0], page)
    print("\n".join(wrong) if wrong else f"nothing wrong; {files} files on the board")
    sys.exit(bool(wrong))
