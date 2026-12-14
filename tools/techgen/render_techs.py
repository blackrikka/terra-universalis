#!/usr/bin/env python3
"""테라 연구 트리 시안 (오프라인 HTML). 사용법: python -I tools/techgen/render_techs.py <out.html>"""

import sys
from html import escape
from pathlib import Path
from string import Template

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_techs as B  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import unit_names  # noqa: E402

BUILDINGS = {"originium_refinery": "오리지늄 정제소", "radar_station": "관측소", "fuel_silo": "연료 비축고",
             "synthetic_refinery": "합성 공장", "anti_air_building": "방공 시설"}
FLAT = {"encryption": "암호화", "decryption": "해독", "bunker_max_level_terrain_limit": "육상 요새 상한",
        "coastal_bunker_max_level_terrain_limit": "해안 요새 상한", "recon": "정찰", "max_organisation": "조직력",
        "entrenchment": "참호 구축"}
PERCENT = {
    "stability_factor": "안정도", "monthly_population": "월간 인구 증가", "conscription_factor": "징병 가능 인구 비율",
    "production_speed_buildings_factor": "건설 속도", "industry_repair_factor": "공장 수리 속도",
    "local_resources_factor": "자원 획득량", "industrial_capacity_factory": "공장 생산량",
    "line_change_production_efficiency_factor": "생산 전환 시 효율 유지", "production_factory_max_efficiency_factor": "생산 효율 상한",
    "industry_air_damage_factor": "공습에 따른 산업 피해", "research_speed_factor": "연구 속도",
    "production_speed_infrastructure_factor": "기반시설 건설 속도", "production_speed_rail_way_factor": "철도 건설 속도",
    "fuel_gain_factor": "연료 획득량", "army_fuel_consumption_factor": "육군 연료 소비", "supply_consumption_factor": "보급 소모",
    "land_reinforce_rate": "증원율", "coordination_bonus": "협조성", "army_morale_factor": "육군 회복률",
    "soft_attack": "대인 공격", "hard_attack": "대물 공격", "defense": "방어", "breakthrough": "돌파",
    "suppression": "진압", "casualty_trickleback": "부상병 복귀율",
}


def stats_text(stats):
    labels = []
    for key, value in stats.items():
        if key in PERCENT:
            labels.append(f"{PERCENT[key]} {value * 100:+g}%")
        else:
            labels.append(f"{FLAT.get(key, key)} {value:+g}")
    return ", ".join(labels)


def unit_label(key):
    if key == "category_all_infantry":
        return "모든 보병"
    return unit_names.name(key, "korean")


def effect(t):
    out = []
    if t["eq"]:
        out.append("장비 " + ", ".join(t["eq"]))
    if t["sub"]:
        out.append("부대 " + ", ".join(t["sub"]))
    if t["bld"]:
        out.append("건물 %s %d" % t["bld"])
    out += ["%s %+g" % kv for kv in t["mods"].items()]
    for u, st in t["unit"].items():
        out.append("%s: %s" % (u, ", ".join("%s %+g" % kv for kv in st.items())))
    return "\n".join(out)


def card(tech, column, row, parents, names):
    name = names[tech["id"]]
    year = B.ERA[tech["era"]][0]
    label = ""
    if tech["ab"] == B.LAT:
        label = '<small class="lat">라테라노 전용</small>'
    elif tech["xor"]:
        label = '<small class="choice">택일</small>'

    def related(ids):
        return ", ".join(names[key] for key in ids)

    rows = [("선행 연구", related(parents) or "없음")]
    if tech["xor"]:
        rows.append(("함께 연구 불가", related(tech["xor"])))
    if tech["leads"]:
        rows.append(("후속 연구", related(tech["leads"])))
    if tech["eq"]:
        rows.append(("생산 해금", name))
    if tech["sub"]:
        rows.append(("편성 해금", ", ".join(unit_label(sub) for sub in tech["sub"])))
    if tech["bld"]:
        building, level = tech["bld"]
        rows.append(("건설 해금", f"{BUILDINGS[building]} {level}단계"))
    if tech["mods"]:
        rows.append(("국가 효과", stats_text(tech["mods"])))
    for unit, stats in tech["unit"].items():
        rows.append(("부대 효과", f"{unit_label(unit)} · {stats_text(stats)}"))
    links = "".join(f"<dt>{key}</dt><dd>{value}</dd>" for key, value in rows)
    code = escape(effect(tech))
    details = f"<details><summary>게임 효과 코드</summary><pre>{code}</pre></details>" if code else ""
    return f"""
    <button class="tech" style="grid-area:{row + 2}/{column + 2}" aria-haspopup="dialog">
      {name}{label}
    </button>
    <dialog aria-label="{name}" closedby="any">
      <form method="dialog"><button>닫기</button></form>
      <div class="meta">테라력 {year}년 {label}</div>
      <h2>{name}</h2><p>{escape(tech["desc"][0])}</p>
      <dl>{links}</dl>{details}
    </dialog>"""


def tree(folder, heading, names, parents):
    techs = [t for t in B.TECHS if t["folder"] == folder]
    columns = sorted({t["x"] for t in techs})
    eras = sorted(B.ERA, key=lambda era: B.ERA[era][1])
    positions = {t["id"]: (columns.index(t["x"]), eras.index(t["era"])) for t in techs}
    headers = "".join(f"<b>{escape(ko)}</b>" for ko, _ in B.COLUMNS[folder])
    years = "".join(f'<span style="grid-row:{i + 2}">{B.ERA[era][0]}</span>' for i, era in enumerate(eras))

    # SVG와 버튼이 같은 그리드를 쓴다. 행 사이의 빈 공간에서 갈라지고 다음 버튼 위에 닿는다.
    lines, cards = [], []
    for tech in sorted(techs, key=lambda t: (t["era"], t["x"])):
        column, row = positions[tech["id"]]
        cards.append(card(tech, column, row, parents[tech["id"]], names))
        for child in tech["leads"]:
            if child not in positions:
                continue
            target_column, target_row = positions[child]
            x, y = 100 * column + 50, 100 * (row + 1)
            end_x, end_y = 100 * target_column + 50, 100 * target_row + 18
            lines.append(f'<path d="M{x} {y - 18} V{y} H{end_x} V{end_y} m-2.5 -6 l2.5 6 2.5 -6"/>')
    return f"""
    <section>
      <h2>{heading} <small>{len(techs)}개</small></h2>
      <div class="scroll"><div class="tree" style="--cols:{len(columns)};--rows:{len(eras)}">
        <b>테라력</b>{headers}{years}
        <svg aria-hidden="true" viewBox="0 0 {len(columns) * 100} {len(eras) * 100}" preserveAspectRatio="none">
          {''.join(lines)}
        </svg>
        {''.join(cards)}
      </div></div>
    </section>"""


PAGE = Template("""<!doctype html>
<html lang="ko">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>테라 연구 트리 · Terra Universalis</title>
<style>
* {box-sizing:border-box}
body {max-width:1480px; margin:auto; padding:clamp(14px,3vw,40px); color:#eef4f6; background:#10161e;
      font:15px/1.55 "Pretendard","Malgun Gothic","Noto Sans CJK KR",sans-serif; word-break:keep-all}
h1,h2,p {margin:0}
header {display:flex; align-items:baseline; flex-wrap:wrap; gap:4px 20px; margin-bottom:20px}
header p,small {color:#b1bfcd; font-size:14px; font-weight:400}
nav {display:flex; flex-wrap:wrap; gap:5px; border-bottom:1px solid #324150; padding-bottom:14px}
button,summary {font:inherit; color:inherit; cursor:pointer}
button {background:#1e2a38; border:1px solid transparent; border-radius:5px; padding:7px 12px}
button:hover {border-color:#89d6da}
button:focus-visible,summary:focus-visible {outline:3px solid #f3cb77; outline-offset:2px}
nav [aria-pressed=true] {background:#8adbd4; color:#122631; font-weight:700}
h2 {font-size:20px; margin:16px 0 12px}
.scroll {overflow-x:auto; scroll-padding-left:58px; background:#151f29; border:1px solid #31414e; border-radius:8px}
.tree {--row:clamp(75px,9.5vh,84px); display:grid; grid-template-columns:58px repeat(var(--cols),1fr);
       grid-template-rows:46px repeat(var(--rows),var(--row)); width:clamp(calc(58px + 142px * var(--cols)),100%,calc(58px + 246px * var(--cols)));
       margin:auto; text-align:center; align-items:center}
.tree b {grid-row:1; font-size:14px; color:#92dfd9}
.tree span,.tree b:first-child {grid-column:1; position:sticky; left:0; z-index:2; color:#aabdd0;
      background:#151f29; height:100%; align-content:center; font-size:13px; font-variant-numeric:tabular-nums}
svg {grid-area:2/2/-1/-1; width:100%; height:100%; min-width:0; fill:none; stroke:#81a9bb; pointer-events:none;
     background:linear-gradient(#273440 1px,transparent 1px) 0 0/100% var(--row)}
path {stroke-width:1.7px; vector-effect:non-scaling-stroke}
.tech {height:64%; padding:0 4px; margin:0 7px; background:#243849; border-color:#486578; font-size:14px; font-weight:600}
.tech:hover,.tech:focus-visible {background:#315262; border-color:#92dfd9}
.tech small {display:block; font-size:12px}
.lat {color:#ffb49a}
.choice {color:#f4ce7f}
dialog {width:min(440px,94vw); padding:24px; border:1px solid #486578; border-radius:10px; background:#182531; color:inherit; text-align:left}
dialog::backdrop {background:#070c13bf}
dialog form {float:right; font-size:13px}
dialog form button {border-color:#486578}
.meta {color:#92dfd9; font-size:14px}
dialog p,dd {color:#d4dee8}
dl {display:grid; grid-template-columns:auto 1fr; gap:8px 16px; border-top:1px solid #354958; padding-top:16px; margin-bottom:0}
dt,summary {color:#aabdd0; font-size:14px}
dd {margin:0}
details {margin-top:16px}
pre {white-space:pre-wrap; overflow-wrap:anywhere; font-size:12px; color:#c0cfda}
@media (max-width:650px) {
    nav button {font-size:13px; flex:1 0 30%; padding:9px 3px}
    h1 {font-size:24px}
}
</style>
<header><h1>테라 연구 트리</h1><p>Terra Universalis · 테라력 1097년 시작 · 연구 ${total}개</p></header>
<nav aria-label="연구 분야">$tabs</nav>
<main>$trees</main>
<script>
const sections = document.querySelectorAll('section');
const tabs = document.querySelectorAll('nav button');
function select(index) {
    sections.forEach((section, i) => section.hidden = i !== index);
    tabs.forEach((button, i) => button.setAttribute('aria-pressed', i === index));
}
tabs.forEach((button, i) => button.addEventListener('click', () => select(i)));
select(0);
for (const button of document.querySelectorAll('.tech')) {
    button.addEventListener('click', () => button.nextElementSibling.showModal());
}
</script>
</html>""")


def main(out):
    names = {t["id"]: escape(t["ko"]) for t in B.TECHS}
    parents = {key: [] for key in names}
    for tech in B.TECHS:
        for child in tech["leads"]:
            parents[child].append(tech["id"])
    tabs, trees = [], []
    for folder, (ko, _) in B.FOLDERS.items():
        heading = escape(ko)
        tabs.append(f"<button>{heading}</button>")
        trees.append(tree(folder, heading, names, parents))
    page = PAGE.substitute(total=len(names), tabs="".join(tabs), trees="".join(trees))
    Path(out).write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
