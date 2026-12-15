#!/usr/bin/env python3
"""빅토리아 확장·경제 중점을 공작 의회와 잇는다 (사양서 84).
p2_expansion / p3_economy 의 일부 중점 보상에 공작 영향력·충성도 변동을 한 줄씩 넣는다.
다시 돌려도 같다 (이미 넣은 중점은 건너뛴다).
사용법 (python -I):  python -I tools/focusgen/vic_tie.py   (그다음 merge_focus.py --tag VIC)
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
MARK = "# vic_tie"


def inf(d, n):
    return "add_to_variable = { TU_VIC_influence_%s = %d }" % (d, n)


def loy(d, n):
    return "add_to_variable = { TU_VIC_loyalty_%s = %d }" % (d, n)


# 중점 id (TU_VIC_ 뒤) -> 효과 목록
TIE = {
    "p3_economy": {
        "eco_industry_charter": [inf("stafford", 4)],
        "eco_london_foundries": [inf("caster", 4)],
        "eco_coal_fields": [inf("stafford", 3), loy("stafford", 2)],
        "eco_rail_network": [inf("caster", 3), inf("abercorn", 3)],
        "eco_steel_mills": [inf("windermere", 4)],
        "eco_dock_city": [inf("normandy", 5)],
        "eco_industrial_summit": [loy("stafford", 3), loy("caster", 3)],
        "eco_steam_boilers": [inf("wellington", 4)],
        "eco_armour_doctrine": [inf("wellington", 4), loy("wellington", 2)],
        "eco_steam_heart": [inf("windermere", 4)],
        "eco_knight_legion": [inf("wellington", 5), loy("windermere", 3)],
        "eco_convoy_lanes": [inf("normandy", 4)],
        "eco_island_fortress": [loy("normandy", 4), inf("fife", 3)],
        "eco_air_ministry": [inf("fife", 4)],
        "eco_airship_fleet": [inf("godolphin", 4)],
        "eco_royal_academy": [inf("godolphin", 4), loy("godolphin", 2)],
        "eco_university_expansion": [inf("stafford", 3), inf("godolphin", 3)],
        "eco_research_hall": [loy("godolphin", 4)],
    },
    "p2_expansion": {
        "kzd_mercenaries": [inf("windermere", 4)],
        "kzd_spoils": [loy("caster", 3), loy("wellington", 3)],
        "kzd_victory_parade": [loy("caster", 2), loy("windermere", 2), loy("normandy", 2)],
        "lei_claim": [inf("abercorn", 4)],
        "lei_supply_hub": [loy("abercorn", 4)],
        "col_claim": [inf("normandy", 4)],
        "col_tariff_reform": [inf("stafford", 3), loy("normandy", 3)],
        "col_harbour_legacy": [loy("normandy", 4), inf("godolphin", 3)],
        "bol_claim": [inf("godolphin", 4)],
        "bol_southern_fair": [loy("godolphin", 4), inf("normandy", 3)],
        "urs_claim": [inf("fife", 4)],
        "urs_northern_bloc": [loy("fife", 4), inf("abercorn", 3)],
        "kaz_claim": [inf("windermere", 4)],
        "kaz_settlers": [loy("windermere", 3), loy("wellington", 3)],
    },
}


def patch(text, fid, lines):
    m = re.search(r"\tfocus = \{\n\t\tid = TU_VIC_%s\n" % fid, text)
    if not m:
        return text, False
    rest = text[m.start():]
    nxt = rest.find("\n\tfocus = {", 5)
    blk = rest[: nxt if nxt > 0 else len(rest)]
    if MARK in blk:
        return text, False
    i = blk.find("completion_reward = {")
    j = blk.find("\n\t\t}", i)
    if i < 0 or j < 0:
        return text, False
    add = "\n\t\t\t%s" % MARK + "".join("\n\t\t\t%s" % l for l in lines)
    nb = blk[:j] + add + blk[j:]
    return text[: m.start()] + nb + rest[len(blk):], True


def main():
    n = 0
    for part, tie in TIE.items():
        p = HERE / "vic" / (part + ".txt")
        t = p.read_text(encoding="utf-8")
        for fid, lines in tie.items():
            t, ok = patch(t, fid, lines)
            n += ok
            if not ok and ("id = TU_VIC_%s\n" % fid) not in t:
                print("missing focus", fid)
        p.write_text(t, encoding="utf-8")
    print("VIC_TIE patched=%d" % n)


if __name__ == "__main__":
    main()
