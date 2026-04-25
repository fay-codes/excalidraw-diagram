#!/usr/bin/env python3
"""Build a valid .excalidraw JSON file from a JSON spec.

Self-contained — uses only the Python standard library.

Usage:
  build_diagram.py <spec.json> <output.excalidraw>

Spec schema (JSON):
  {
    "title": "optional",
    "layout": "horizontal|vertical|manual",   // default: horizontal
    "background": "#ffffff",                  // default: white
    "nodes": [
      {
        "id": "unique-string",
        "label": "Display label\\nWith linebreaks",
        "shape": "rectangle|ellipse|diamond", // default: rectangle
        "x": 0, "y": 0,                       // required only when layout=manual
        "width": 0, "height": 0,              // optional, auto-sized to label
        "strokeColor": "#1e1e1e",             // optional
        "backgroundColor": "transparent",     // optional
        "fillStyle": "hachure|solid|cross-hatch"
      }
    ],
    "edges": [
      {
        "from": "node-id",
        "to": "node-id",
        "label": "optional",
        "style": "solid|dashed|dotted",
        "arrow": true
      }
    ]
  }
"""
from __future__ import annotations

import json
import random
import string
import sys
from pathlib import Path
from typing import Any


def _id() -> str:
    return "".join(random.choices(string.ascii_letters + string.digits + "_-", k=21))


def _seed() -> int:
    return random.randint(1, 2**31 - 1)


def _base_element(eid: str, etype: str, x: float, y: float, w: float, h: float, *, stroke="#1e1e1e", bg="transparent", fill="hachure", stroke_style="solid") -> dict[str, Any]:
    return {
        "id": eid,
        "type": etype,
        "x": x,
        "y": y,
        "width": w,
        "height": h,
        "angle": 0,
        "strokeColor": stroke,
        "backgroundColor": bg,
        "fillStyle": fill,
        "strokeWidth": 2,
        "strokeStyle": stroke_style,
        "roughness": 1,
        "opacity": 100,
        "groupIds": [],
        "frameId": None,
        "roundness": {"type": 3} if etype == "rectangle" else None,
        "seed": _seed(),
        "version": 1,
        "versionNonce": _seed(),
        "isDeleted": False,
        "boundElements": [],
        "updated": 1,
        "link": None,
        "locked": False,
    }


def _text_element(eid: str, x: float, y: float, w: float, h: float, text: str, container_id: str | None = None, font_size: int = 20) -> dict[str, Any]:
    line_height = 1.25
    return {
        "id": eid,
        "type": "text",
        "x": x,
        "y": y,
        "width": w,
        "height": h,
        "angle": 0,
        "strokeColor": "#1e1e1e",
        "backgroundColor": "transparent",
        "fillStyle": "hachure",
        "strokeWidth": 2,
        "strokeStyle": "solid",
        "roughness": 1,
        "opacity": 100,
        "groupIds": [],
        "frameId": None,
        "roundness": None,
        "seed": _seed(),
        "version": 1,
        "versionNonce": _seed(),
        "isDeleted": False,
        "boundElements": [],
        "updated": 1,
        "link": None,
        "locked": False,
        "text": text,
        "fontSize": font_size,
        "fontFamily": 1,
        "textAlign": "center",
        "verticalAlign": "middle",
        "containerId": container_id,
        "originalText": text,
        "lineHeight": line_height,
        "baseline": int(font_size * 0.85),
    }


def _measure_label(label: str, font_size: int = 20, padding: int = 24) -> tuple[float, float]:
    lines = label.split("\n")
    longest = max((len(line) for line in lines), default=1)
    char_w = font_size * 0.6
    line_h = font_size * 1.25
    w = max(140, longest * char_w + padding * 2)
    h = max(60, len(lines) * line_h + padding)
    return w, h


def _layout_nodes(nodes: list[dict[str, Any]], layout: str) -> None:
    gap = 80
    if layout == "manual":
        for n in nodes:
            n.setdefault("x", 0)
            n.setdefault("y", 0)
        return

    cursor = 100
    for n in nodes:
        w, h = _measure_label(n.get("label", ""))
        n.setdefault("width", w)
        n.setdefault("height", h)
        if layout == "vertical":
            n["x"] = 200
            n["y"] = cursor
            cursor += n["height"] + gap
        else:  # horizontal
            n["x"] = cursor
            n["y"] = 200
            cursor += n["width"] + gap


def build(spec: dict[str, Any]) -> dict[str, Any]:
    nodes_in = spec.get("nodes", [])
    edges_in = spec.get("edges", [])
    layout = spec.get("layout", "horizontal")
    bg = spec.get("background", "#ffffff")

    _layout_nodes(nodes_in, layout)

    elements: list[dict[str, Any]] = []
    node_lookup: dict[str, dict[str, Any]] = {}

    for n in nodes_in:
        nid = n["id"]
        shape = n.get("shape", "rectangle")
        w = n.get("width") or _measure_label(n.get("label", ""))[0]
        h = n.get("height") or _measure_label(n.get("label", ""))[1]
        shape_id = _id()
        text_id = _id()
        shape_el = _base_element(
            shape_id, shape, n["x"], n["y"], w, h,
            stroke=n.get("strokeColor", "#1e1e1e"),
            bg=n.get("backgroundColor", "transparent"),
            fill=n.get("fillStyle", "hachure"),
        )
        shape_el["boundElements"].append({"id": text_id, "type": "text"})
        text_el = _text_element(text_id, n["x"], n["y"], w, h, n.get("label", ""), container_id=shape_id)
        elements.append(shape_el)
        elements.append(text_el)
        node_lookup[nid] = {"shape": shape_el, "text": text_el}

    for e in edges_in:
        src = node_lookup[e["from"]]["shape"]
        dst = node_lookup[e["to"]]["shape"]
        arrow_id = _id()

        # Anchor arrow on shape edges so it doesn't pierce through.
        scx = src["x"] + src["width"] / 2
        scy = src["y"] + src["height"] / 2
        dcx = dst["x"] + dst["width"] / 2
        dcy = dst["y"] + dst["height"] / 2

        if abs(dcx - scx) >= abs(dcy - scy):
            if dcx >= scx:
                sx, sy = src["x"] + src["width"], scy
                dx, dy = dst["x"], dcy
            else:
                sx, sy = src["x"], scy
                dx, dy = dst["x"] + dst["width"], dcy
        else:
            if dcy >= scy:
                sx, sy = scx, src["y"] + src["height"]
                dx, dy = dcx, dst["y"]
            else:
                sx, sy = scx, src["y"]
                dx, dy = dcx, dst["y"] + dst["height"]

        arrow = {
            "id": arrow_id,
            "type": "arrow" if e.get("arrow", True) else "line",
            "x": sx, "y": sy,
            "width": dx - sx, "height": dy - sy,
            "angle": 0,
            "strokeColor": "#1e1e1e",
            "backgroundColor": "transparent",
            "fillStyle": "hachure",
            "strokeWidth": 2,
            "strokeStyle": e.get("style", "solid"),
            "roughness": 1,
            "opacity": 100,
            "groupIds": [],
            "frameId": None,
            "roundness": {"type": 2},
            "seed": _seed(),
            "version": 1,
            "versionNonce": _seed(),
            "isDeleted": False,
            "boundElements": [],
            "updated": 1,
            "link": None,
            "locked": False,
            "points": [[0, 0], [dx - sx, dy - sy]],
            "lastCommittedPoint": None,
            "startBinding": {"elementId": src["id"], "focus": 0, "gap": 4},
            "endBinding": {"elementId": dst["id"], "focus": 0, "gap": 4},
            "startArrowhead": None,
            "endArrowhead": "arrow" if e.get("arrow", True) else None,
        }
        src["boundElements"].append({"id": arrow_id, "type": "arrow"})
        dst["boundElements"].append({"id": arrow_id, "type": "arrow"})
        elements.append(arrow)

        if e.get("label"):
            label = e["label"]
            w, h = _measure_label(label, font_size=16, padding=8)
            mid_x = (sx + dx) / 2 - w / 2
            mid_y = (sy + dy) / 2 - h / 2
            if abs(dx - sx) >= abs(dy - sy):
                mid_y -= h / 2 + 6
            else:
                mid_x += w / 2 + 8
            elements.append(_text_element(_id(), mid_x, mid_y, w, h, label, font_size=16))

    return {
        "type": "excalidraw",
        "version": 2,
        "source": "excalidraw-diagram-plugin",
        "elements": elements,
        "appState": {
            "viewBackgroundColor": bg,
            "gridSize": None,
        },
        "files": {},
    }


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__)
        return 2
    spec_path = Path(argv[1])
    out_path = Path(argv[2])
    spec = json.loads(spec_path.read_text())
    result = build(spec)
    out_path.write_text(json.dumps(result, indent=2))
    print(f"Wrote {out_path} ({len(result['elements'])} elements)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
