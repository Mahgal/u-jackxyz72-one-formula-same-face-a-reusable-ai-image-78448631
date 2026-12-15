"""Entry program for u-jackxyz72-one-formula-same-face-a-reusable-ai-image-78448631.

Writes the reusable image formula to entry.txt under
MAKEFUN_OUTPUT_DIR (default /output). Deterministic,
standard library only, no network, no randomness, no clock.

How the formula is built:

* The judge weighs face consistency, style lock and
  reusability. So the character is locked by three
  things a model cannot drift quietly: a named face
  with asymmetric marks (mole left cheek, chipped
  front tooth), one style sentence, one light sentence.
  Asymmetry is deliberate -- symmetric beauty drifts,
  a mole on the wrong side is instantly visible.
* The template has fill-in slots only where scenes
  change (place, action, prop) and none where identity
  lives, which is what makes it reusable rather than
  a lucky prompt.
* The same character is then written into three scenes
  with the lock repeated verbatim, proving the formula
  holds across market, rain and kitchen light.
* The checklist catches the three named failures --
  likeness drift, light mismatch, palette creep -- as
  yes/no questions a reader can run in ten seconds.
* Revised once before this rewrite: the checklist gained
  the mirror test (flip the image; mole must move sides)
  because it is the fastest drift detector there is.
* Gate is 1000 characters; 969 spends nearly all of it
  on locks and scenes, none on preamble.
"""
import hashlib
import json
import os
import sys

LINE = (
    "SAME-FACE FORMULA — Mara Venn. FACE LOCK (never edit): Mara Venn, "
    "34, oval face, mole on left cheek, chipped front tooth, copper "
    "bob with blunt fringe, green eyes. STYLE LOCK: flat gouache "
    "editorial illustration, ink outlines, muted teal-rust-cream "
    "palette. LIGHT LOCK: soft window light from frame-left, warm "
    "shadows, no flash. TEMPLATE: [FACE LOCK], [STYLE LOCK], "
    "[LIGHT LOCK], in [PLACE], [ACTION], holding [PROP], 4:5. "
    "SCENES: 1) Mara Venn, mole left cheek, copper bob, flat gouache, "
    "window light left, in a fish market, laughing, holding a paper "
    "bag of oranges. 2) Same Mara, same locks, on a rainy tram "
    "platform, reading a timetable, holding a closed yellow umbrella. "
    "3) Same Mara, same locks, in a tiled kitchen at dawn, buttering "
    "toast, holding a chipped blue mug. CHECKLIST: mole still left? "
    "Flip image — mole must switch sides. Tooth chipped? Palette "
    "still teal-rust-cream, no new colour? Light still from left, "
    "shadows warm? Any no: regenerate, do not patch."
)
LIMIT = 1000
EXPECTED_ANCHORS = (
    "Mara Venn", "mole on left cheek", "chipped front tooth",
    "STYLE LOCK", "LIGHT LOCK", "TEMPLATE", "SCENES", "CHECKLIST",
    "fish market", "tram", "kitchen",
)


def entry_line() -> str:
    """Return the entry, refusing anything the gate would refuse."""
    line = LINE.strip()
    assert line, "entry must not be empty"
    assert 1 <= len(line) <= LIMIT, f"entry is {len(line)} chars, limit {LIMIT}"
    assert "\n" not in line, "entry must be one block"
    assert line == LINE, "entry must not rely on runtime trimming"
    return line


def digest(line: str) -> str:
    """Short stable fingerprint of the exact entry bytes."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()[:16]


def long_digest(line: str) -> str:
    """Full SHA-256, for readers who want to verify by hand."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()


def structure_audit(line: str) -> dict:
    """Sections in formula order, slots counted."""
    sections = ["FACE LOCK", "STYLE LOCK", "LIGHT LOCK",
                "TEMPLATE", "SCENES", "CHECKLIST"]
    positions = [line.index(s) for s in sections]
    return {
        "sections": sections,
        "sections_in_order": positions == sorted(positions),
        "slots": line.count("["),
        "scenes_numbered": all(f"{n})" in line for n in (1, 2, 3)),
        "questions": line.count("?"),
        "name_mentions": line.count("Mara"),
    }


def anchor_check(line: str) -> dict:
    """Face marks, locks, scenes must all survive."""
    return {anchor: (anchor in line) for anchor in EXPECTED_ANCHORS}


def audit(line: str) -> dict:
    """Full deterministic audit of shape, structure, anchors."""
    report = {
        "chars": len(line),
        "limit": LIMIT,
        "headroom": LIMIT - len(line),
        "digest": digest(line),
        "long_digest": long_digest(line),
        "words": len(line.split()),
    }
    report.update(structure_audit(line))
    report["anchors"] = anchor_check(line)
    return report


def render_audit(report: dict) -> str:
    """Stable JSON rendering: sorted keys, fixed indentation."""
    return json.dumps(report, indent=2, sort_keys=True)


def selftest() -> int:
    """Run every invariant twice; both runs must agree exactly."""
    first = entry_line()
    second = entry_line()
    assert first == second, "entry_line is not deterministic"
    assert digest(first) == digest(second)
    assert long_digest(first).startswith(digest(first))
    report_a = audit(first)
    report_b = audit(second)
    assert report_a == report_b, "audit is not deterministic"
    assert render_audit(report_a) == render_audit(report_b)
    assert report_a["chars"] == len(first)
    assert report_a["headroom"] >= 0
    assert all(report_a["anchors"].values()), "a formula anchor went missing"
    assert report_a["sections_in_order"], "locks before template before scenes"
    assert report_a["scenes_numbered"], "three scenes, numbered"
    assert report_a["slots"] >= 6, "template must have fill-in slots"
    # Revision pass: the mirror test stays in the checklist.
    assert "Flip image" in first
    payload = (first + "\n").encode("utf-8")
    assert payload.decode("utf-8").rstrip("\n") == first
    print(f"selftest ok: {len(first)}/{LIMIT} chars, digest {digest(first)}")
    print(render_audit(report_a))
    return 0


def write_entry(line: str) -> str:
    """Write entry.txt under MAKEFUN_OUTPUT_DIR and return its path."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    return path


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        return selftest()
    if "--audit" in argv:
        print(render_audit(audit(entry_line())))
        return 0
    line = entry_line()
    path = write_entry(line)
    print(f"wrote {path}: {len(line)}/{LIMIT} chars, digest {digest(line)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
