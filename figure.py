"""Regenerate the README illustration from the scripted example."""
from lab import ROOT, demo
from scoring import compare, score

meta, rows = demo()
results = score(meta["suite"], rows)
cells = ["current.checklist", "candidate.checklist"]
groups = compare(results, *cells)
parts = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="468" viewBox="0 0 1120 468" role="img" aria-labelledby="title desc">
<title id="title">The same score can hide new errors</title>
<desc id="desc">Scripted example with a team checklist. Both builds pass nine of twelve cases. Two gains and two losses.</desc>
<rect width="1120" height="468" rx="24" fill="#112e3b"/>
<g font-family="Arial,Helvetica,sans-serif" fill="#ffffff">
<text x="44" y="48" font-size="18" font-weight="bold" letter-spacing="2" fill="#8de0d4">AI UPGRADE LAB   /   SYNTHETIC REFUNDS</text>
<text x="1076" y="48" text-anchor="end" font-size="19" fill="#ffe0a6">Scripted example</text>
<text x="42" y="113" font-family="Georgia,serif" font-size="48">The same score can hide new errors.</text>
<text x="44" y="158" font-size="23" fill="#c4d8e2">Two builds, the same checklist and 12 customer decisions.</text>''']
for j, cell in enumerate(cells):
    passed = sum(item["decisions"][cell]["passed"] for item in results)
    y = 242 + j * 64
    parts.append(f'<text x="44" y="{y+7}" font-size="22">{["Current","Candidate"][j]}</text>')
    parts.append(f'<text x="1076" y="{y+8}" text-anchor="end" font-weight="bold" font-size="28">{passed} / {len(results)}</text>')
    for i, item in enumerate(results):
        case = item["case"]["id"]
        x = 211 + i * 64
        color = ("#7de0ce" if case in groups["gain"] else
                 "#ffc37e" if case in groups["loss"] else "#d3e2e9")
        if j == 0:
            parts.append(f'<text x="{x}" y="201" text-anchor="middle" font-size="17" fill="{color}">{case}</text>')
        good = item["decisions"][cell]["passed"]
        fill = color if good else "#112e3b"
        ink = "#112e3b" if good else color
        parts.append(f'<rect x="{x-26}" y="{y-23}" width="52" height="46" rx="9" fill="{fill}" stroke="{color}" stroke-width="2"/>')
        mark = "M-10 0 l7 7 13 -15" if good else "M-7 -7 l14 14 M-7 7 l14 -14"
        parts.append(f'<path transform="translate({x} {y})" d="{mark}" stroke="{ink}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" fill="none"/>')
parts.append('<path d="M44 361H1076" stroke="#486571"/>')
for x, group, label, color in [(44,"gain","gained","#7de0ce"),(380,"loss","lost","#ffc37e")]:
    ids = groups[group]
    parts.append(f'<text x="{x}" y="422" fill="{color}" font-size="24"><tspan font-weight="bold">{len(ids)} {label}</tspan> · {", ".join(ids)}</text>')
parts.append('<text x="1076" y="422" text-anchor="end" font-size="23">7 both pass · 1 both miss</text></g></svg>')
(ROOT / "examples/changes.svg").write_text("\n".join(parts)+"\n", encoding="utf-8")
