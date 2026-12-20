"""Rebuild only the reviewed public fixtures. No input paths or network calls."""
from hashlib import sha256

import lab
from scoring import compare

ROOT = lab.ROOT
SAMPLE = ROOT / "examples/recorded"
DIGESTS = {
    "answers.jsonl": "446c15e96d5b34ca7aabefe2f2b0a1d753d8e6d3215d0768a56e403fbe2aa696",
    "complete": "e595be81bf15aa95763adb4fc0ba525bbed1971cf5fccdf3a946cd37025fb2c9",
    "run.json": "cb1537b87a88f90768ea9f50e04c582d707ac765ed9d1920cdcf254f2d80fe2a",
}


def graphic(results):
    """Group refund IDs by which model passed with generic advice."""
    groups = compare(results, "current.generic", "candidate.generic")
    color = {"loss": "#74e3ce", "gain": "#ffc581", "both": "#d5e3ed", "neither": "#b3bed2"}
    parts = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="532" viewBox="0 0 1120 532" role="img" aria-labelledby="title desc">
<title id="title">Same score. Eight different outcomes.</title>
<desc id="desc">With generic advice IBM Granite and Qwen each passed seven of twelve synthetic refunds. Four passes were unique to each model, three were shared and one case defeated both.</desc>
<rect width="1120" height="532" rx="24" fill="#102e3b"/>
<g font-family="Arial,Helvetica,sans-serif" fill="#fff">
<text x="40" y="50" fill="#8ce3d5" font-size="19" font-weight="bold" letter-spacing="2">AI UPGRADE LAB   /   RECORDED RESULTS</text>
<text x="1080" y="50" text-anchor="end" font-size="20" fill="#c7dae4">12 synthetic refunds · Generic advice</text>
<text x="39" y="119" font-size="54" font-family="Georgia,serif">Same score. Eight different outcomes.</text>
<text x="40" y="164" font-size="24" fill="#cedfe8">Each model passed seven cases. Only three of those passes overlapped.</text>''']
    x = 260
    for k, label in [('loss','Granite only'), ('gain','Qwen only'), ('both','Both pass'), ('neither','Neither')]:
        ids = groups[k]
        w = 60 * len(ids) - 6
        parts.append(f'<text x="{x+w/2}" y="218" text-anchor="middle" fill="{color[k]}" font-size="20" font-weight="bold">{label}</text>')
        for name in ids:
            parts.append(f'<text x="{x+27}" y="252" font-size="18" fill="#c7dae4" text-anchor="middle">{name}</text>')
            for row, passed in enumerate([(k in ("loss","both")), (k in ("gain","both"))]):
                y = 266 + 62 * row
                fill = color[k] if passed else "#183847"
                ink = "#102e3b" if passed else "#adc3ce"
                mark = "M-11 0 l8 8 14 -16" if passed else "M-7 -7 l14 14 M-7 7 l14 -14"
                parts.append(f'<rect x="{x}" y="{y}" width="54" height="50" rx="9" fill="{fill}" stroke="{ink}" stroke-width="1"/>')
                parts.append(f'<path transform="translate({x+27} {y+25})" d="{mark}" fill="none" stroke="{ink}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
            x += 60
        x += 14
    for j, (model, key) in enumerate([("IBM Granite 4.1 3B", "loss"), ("Qwen3.5 4B", "gain")]):
        y = 299+j*62
        total = len(groups[key])+len(groups["both"])
        parts.append(f'<text x="40" y="{y}" fill="{color[key]}" font-weight="bold" font-size="23">{model}</text>')
        parts.append(f'<text x="1084" y="{y}" font-size="25" text-anchor="end" font-weight="bold">{total}/12</text>')
    parts.append('''<path d="M40 408H1080" stroke="#527181"/>
<text x="40" y="456" font-size="25" font-weight="bold" fill="#85ebdb">Day 30 · R03</text>
<text x="227" y="456" font-size="24">Granite chose the correct $44 refund on all three attempts.</text>
<text x="40" y="497" font-size="20" fill="#c7dae4">A pass requires at least two correct choices in three attempts. Each column is one case.</text>
</g></svg>''')
    return "\n".join(parts)+"\n"


def assets():
    for name, expected in DIGESTS.items():
        if sha256((SAMPLE / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Recorded sample changed: {name}")
    recorded, results = lab.report(*lab.replay(SAMPLE), False, published=True)
    scripted, _ = lab.report(*lab.demo(), True)
    return {"docs/index.html": recorded, "docs/scripted.html": scripted,
            "examples/recorded.svg": graphic(results)}


if __name__ == "__main__":
    for name, content in assets().items():
        (ROOT / name).write_text(content, encoding="utf-8", newline="\n")
