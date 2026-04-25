# Excalidraw Diagram

A Claude Code / Cowork plugin that generates hand-drawn-style `.excalidraw` JSON diagrams — flowcharts, biological cascades, decision trees, anatomical schematics. Files drop straight into [excalidraw.com](https://excalidraw.com) for editing and export.

## Install

In Claude Code:

```
/plugin marketplace add fay-codes/excalidraw-diagram
/plugin install excalidraw-diagram@fay-diagrams
```

## What it does

Ask Claude to "draw the type I hypersensitivity cascade" or "make a decision tree for anaphylaxis management" and you get back a `.excalidraw` file with:

- Hand-drawn-feeling shapes (rectangles, ellipses, diamonds)
- Edge-anchored arrows (no piercing through shapes)
- Pale fills suited to clinical/biological conventions
- Multi-line labels
- Auto-layout (horizontal/vertical) or manual placement

## Best for

- Patient-handout teaching diagrams
- Lecture explainer sketches
- Decision trees for clinical workflows
- Cascades — immune, complement, coagulation
- Anything you'd otherwise sketch on a whiteboard

## Not for

- Polished slide graphics — use Gamma or PowerPoint
- Photorealistic anatomy
- Tables — use a spreadsheet skill

## Requirements

- Python 3 (uses standard library only — no `pip install`)

## License

MIT — see [LICENSE](./LICENSE).

## Author

Dr. Fatemah AlYaqout (Allergy & Immunology)
