"""Fact or quote of the day (design.md 1.1, ui-spec.md 4.4): candidates.json, which holds every entry with its sources,
rights and notes, becomes assets/content/daily-facts.json (what the game shows) and CANDIDATES.md (to read through).

    python assets-raw/daily/make_daily.py

Change the texts in candidates.json, never in the two files it writes. Ids are stored in turn reports: never rename or
reuse one. "reserve" entries are not in the game: move one to "entries" to add it, after checking it.
"""
import json
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
THEMES = {
    "solar-system": "The Solar System", "stars-and-galaxies": "Stars and galaxies", "scale-and-time": "Scale and time",
    "physics": "Physics", "living-in-space": "Living in space", "engineering": "Engineering", "probes": "Robotic probes",
    "mishaps": "Mishaps", "people": "People", "animals": "Animals and plants", "today": "Today's missions",
    "in-flight": "Said in flight", "on-the-ground": "On the ground", "at-the-telescope": "At the telescope",
    "looking-up": "Looking up"}
data = json.loads((HERE / "candidates.json").read_text(encoding="utf8"))
entries = data["entries"]
game = []
for e in entries:
    assert e["sources"] and e["checked"]["source"], e["id"] + ": not checked"
    quote = e["kind"] == "quote"
    out = {"id": e["id"], "kind": e["kind"].upper(), "theme": THEMES[e["theme"]],
           "text": e["text"].replace('"', "'") if quote else e["text"]}
    if quote:
        out |= {k: str(e[k]) for k in ("speaker", "role", "occasion", "date")}
    game.append(out)
assert len({e["id"] for e in game}) == len(game), "an id twice"
comment = ("The turn report's fact or quote of the day (design.md 1.1), one a turn for the whole game. Written by "
           "assets-raw/daily/make_daily.py from candidates.json, which holds the sources: change that file, not this one. "
           "Outside the frozen content pack, so changes reach running games. Ids are stored in turn reports: never "
           "rename or reuse one.")
(HERE.parents[1] / "assets/content/daily-facts.json").write_text(
    json.dumps({"_comment": comment, "entries": game}, ensure_ascii=False, indent=2) + "\n", encoding="utf8", newline="\n")
facts = sum(e["kind"] == "fact" for e in entries)
md = ["# Fact or quote of the day", "",
      f"{facts} facts and {len(entries) - facts} quotes, all in the game. Written by `make_daily.py` from `candidates.json`; "
      f"{len(data['reserve'])} more are under \"reserve\" there and not in the game. The year in brackets is when it "
      "happened or became known.", ""]
n = 0
groups = [(title, [e for e in entries if e["theme"] == theme]) for theme, title in THEMES.items()]
for title, group in groups + [("In reserve: not in the game", data["reserve"])]:
    if not group:
        continue
    md += [f"## {title} ({len(group)})", ""]
    for e in group:
        n += 1
        if e["kind"] == "quote":
            line = f"\"{e['text']}\" {e['speaker']}, {e['role']}; {e['occasion']}, {e['date']}"
        else:
            line = f"{e['text']} ({e['knownSince']})"
        # The page the fact check opened comes first; some of the researcher's own have died since or refuse robots.
        urls = dict.fromkeys([e["checked"]["source"]] + [s["url"] for s in e["sources"]])
        links = " · ".join(f"[{urlparse(url).netloc}]({url})" for url in urls)
        note = f" · {e['note']}" if e.get("note") else ""
        md += [f"{n}. {line}  ", f"   <sub>{links}{note}</sub>"]
    md.append("")
(HERE / "CANDIDATES.md").write_text("\n".join(md), encoding="utf8", newline="\n")
print(f"{len(entries)} entries: {facts} facts, {len(entries) - facts} quotes")
