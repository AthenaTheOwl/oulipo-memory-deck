"""render the card deck to a single static print.html page."""

from __future__ import annotations

import html
from pathlib import Path

import yaml


_PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>oulipo memory deck</title>
<style>
  body {{
    font-family: Georgia, "Times New Roman", serif;
    max-width: 42rem;
    margin: 2rem auto;
    padding: 0 1rem;
    color: #1d1d1d;
    line-height: 1.55;
  }}
  h1 {{
    font-size: 1.4rem;
    font-weight: normal;
    font-variant: small-caps;
    letter-spacing: 0.12em;
    margin: 0 0 2.5rem 0;
  }}
  .card {{
    margin-bottom: 2.5rem;
    border-top: 1px solid #c9c9c9;
    padding-top: 1.2rem;
    page-break-inside: avoid;
  }}
  .object {{
    font-variant: small-caps;
    letter-spacing: 0.18em;
    color: #6a6a6a;
    font-size: 0.85rem;
  }}
  .base-line {{
    color: #7a7a7a;
    font-style: italic;
    margin-top: 0.4rem;
  }}
  .swap-line {{
    font-weight: bold;
    margin-top: 0.5rem;
    font-size: 1.1rem;
  }}
  .vignette {{
    margin-top: 1rem;
  }}
  .writing-space {{ margin-top: 1.25rem; }}
  .writing-space span {{ display: block; height: 1.8rem; border-bottom: 1px solid #bbb; }}
  @media print {{
    .card {{ page-break-after: always; }}
    h1 {{ page-break-after: avoid; }}
  }}
</style>
</head>
<body>
<h1>oulipo memory deck</h1>
{cards}
</body>
</html>
"""

_CARD = """<section class="card" id="card-{slug}">
  <div class="object">{object}</div>
  <div class="base-line">{base_line}</div>
  <div class="swap-line">{s_plus_7_line}</div>
  {exercise}
</section>"""


_CUT_SHEET = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Oulipo memory deck · Eight prompt slips</title>
<style>
  @page {{ margin: 12mm; }}
  * {{ box-sizing: border-box; }}
  body {{ max-width: 185mm; margin: auto; color: #181818; font: 12pt/1.35 Georgia, serif; }}
  h1 {{ font-size: 20pt; margin: 0 0 4pt; }}
  header p {{ margin: 0 0 12pt; }}
  main {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .card {{ border: 1px dashed #777; padding: 5mm; break-inside: avoid; }}
  .object {{ font: bold 10pt/1.3 system-ui, sans-serif; text-transform: uppercase; letter-spacing: .08em; }}
  .base-line {{ margin: 5pt 0; }}
  .swap-line {{ font-style: italic; }}
  .instruction {{ margin: 8pt 0 0; font-size: 9pt; }}
  @media screen {{ body {{ padding: 1rem; }} }}
  @media screen and (max-width: 32rem) {{ main {{ grid-template-columns: 1fr; }} }}
</style></head><body>
<header><h1>Oulipo memory deck</h1>
<p>Cut along the lines and deal one slip to each writer. Read the plain sentence,
then the italic one. Its nouns moved seven places in the deck’s dictionary.
Take one detail it brings to mind and write a memory on a separate piece of paper.</p></header>
<main>{cards}</main></body></html>"""


def _render_one(card: dict, prompts_only: bool, cut_sheet: bool) -> str:
    if cut_sheet:
        exercise = '<p class="instruction">Your memory · 40–80 words</p>'
    elif prompts_only:
        exercise = (
            '<p>Use the swapped line as a prompt for a memory in 40–80 words.</p>'
            '<div class="writing-space" aria-hidden="true">' + "<span></span>" * 8 + "</div>"
        )
    else:
        exercise = '<p class="vignette">' + html.escape(card["vignette"]) + "</p>"
    return _CARD.format(
        slug=html.escape(card["id"]),
        object=html.escape(card["object"]),
        base_line=html.escape(card["base_line"]),
        s_plus_7_line=html.escape(card["s_plus_7_line"]),
        exercise=exercise,
    )


def render_deck(cards: list[dict], *, prompts_only: bool = False, cut_sheet: bool = False) -> str:
    body = "\n".join(_render_one(c, prompts_only, cut_sheet) for c in cards)
    template = _CUT_SHEET if cut_sheet else _PAGE
    return template.format(cards=body)


def render_all(root: Path, out_path: Path, *, prompts_only: bool = False, cut_sheet: bool = False) -> int:
    cards_dir = root / "cards" / "objects"
    files = sorted(cards_dir.glob("*.yaml"))
    if not files:
        print("no cards to render", file=__import__("sys").stderr)
        return 1
    cards = [yaml.safe_load(p.read_text(encoding="utf-8")) for p in files]
    page = render_deck(cards, prompts_only=prompts_only, cut_sheet=cut_sheet)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(page, encoding="utf-8")
    print(f"wrote {out_path} ({len(cards)} cards)")
    return 0
