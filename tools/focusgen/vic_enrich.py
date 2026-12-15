#!/usr/bin/env python3
"""빅토리아 중점 보강 (사양서 81). 사용자 지적: 효과·설명이 밋밋하고, 루트별 중점이 적고, 공작·파편 시스템과 안 이어지고, 화면이 허전하다.

하는 일 (다시 돌려도 같다):
  1. 기존 VIC 중점 조각(p0~p4)에서 '같은 줄이 두 번 들어간' 보상(정치력·안정도·경험치 등)을 한 번으로 줄인다.
  2. 기존 루트 중점마다 그 루트의 공작 영향력을 올리는 효과를 한 줄 더한다 (`# vic_enrich` 표시).
  3. 루트마다 새 중점 7~8개 (p5_enrich.txt): 공작 충성도·영향력, 사변 후 복구, 특수 프로젝트 해금, 고유 국민정신, 루트 마지막 이벤트.
  4. 루트별 디시전 2개씩 (공작 시스템과 연결), 루트 마무리 이벤트 5개 (tu_vic_enr.1~5), 국민정신 5개.
사용법 (python -I):  python -I tools/focusgen/vic_enrich.py   그다음  python -I tools/focusgen/merge_focus.py --tag VIC
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
MOD = REPO / "terra_universalis"
sys.path.insert(0, str(HERE))
from vic_acts import focus_text, INF, LOY, P  # noqa: E402

MARK = "# vic_enrich"
ALL = ["caster", "wellington", "windermere", "godolphin", "normandy", "abercorn", "stafford", "fife"]
ROUTE_DUKES = {"duk": ("caster", "abercorn"), "asl": ("normandy", "fife"), "drc": ("wellington", "windermere"), "par": ("stafford", "godolphin")}
ICON = {"pol": "GFX_goal_generic_political_pressure", "army": "GFX_goal_generic_army_tanks", "war": "GFX_goal_generic_major_war",
        "ind": "GFX_goal_generic_construct_infrastructure", "sec": "GFX_goal_generic_secret_weapon", "arm": "GFX_goal_generic_small_arms",
        "prop": "GFX_goal_generic_propaganda", "unity": "GFX_goal_generic_national_unity", "dem": "GFX_goal_generic_demand_territory"}

# 새 중점: 루트, id, 한국어, 영어, 설명 ko, en, 비용, 선행(목록, 리스트는 OR 묶음), 효과, 아이콘
# 효과 끝의 country_event 는 루트 마지막 중점의 마무리 이벤트
NEW = [
    # ---- B. 철혈의 대공 의회 (duk)
    ("duk", "iron_blood_oath", "철혈의 서약", "Oath of Iron and Blood", "대공들이 피로 서약해 의회를 한 몸으로 묶는다. 모든 공작의 충성도가 오르고 캐스터의 영향력이 커진다. 철혈의 서약 국민정신.",
     "The dukes swear in blood and bind the council into one body. Every duke's loyalty rises and Caster's influence grows.", 10, ["duk_oligarchic_order"],
     [INF("caster", 15)] + [LOY(d, 4) for d in ALL] + ["add_ideas = TU_VIC_iron_blood_oath", "add_to_variable = { TU_VIC_b_stance = 10 }"], "unity"),
    ("duk", "shard_levy", "파편 대비 동원령", "Levy Against the Shard", "각 영지에서 파편 피해에 대비할 구호대를 모집한다. 지휘력과 인력을 얻지만 애버콘의 충성도가 떨어진다.",
     "The estates muster relief teams to deal with the Shard’s aftermath. Gain command power and manpower at the cost of Abercorn’s loyalty.", 10, ["duk_fortified_estates"],
     ["add_command_power = 10", "add_manpower = 25000", LOY("abercorn", -3), INF("abercorn", 8)], "war"),
    ("duk", "wellington_deal", "웰링턴 군부 협약", "Pact with Wellington's Junta", "웰링턴 공작에게 군부의 자율을 약속한다. 웰링턴 충성도가 크게 오르지만 캐스터는 못마땅해한다.",
     "Promise Duke Wellington the army's autonomy. His loyalty rises sharply; Caster is displeased.", 10, ["iron_blood_oath"],
     [LOY("wellington", 14), INF("wellington", 8), LOY("caster", -4), "army_experience = 30", "add_to_variable = { TU_VIC_b_stance = 4 }"], "army"),
    ("duk", "windermere_front", "윈더미어 전선군", "Windermere's Frontier Corps", "윈더미어 공작의 전선 돌파군을 정규군으로 편입한다. 기갑 기술 보너스.",
     "Fold Duke Windermere's Breakthrough Corps into the regular army. An armour research bonus.", 10, ["iron_blood_oath"],
     [LOY("windermere", 12), INF("windermere", 8), "add_tech_bonus = { name = TU_VIC_duk_windermere bonus = 0.75 uses = 1 category = armor }", "army_experience = 25"], "arm"),
    ("duk", "ducal_levies", "공작 사병 편입", "Absorb the Ducal Retinues", "공작 사병을 의회군으로 편입한다. 인력과 보병 장비를 얻는다.",
     "Absorb ducal retinues into the council army. Gain manpower and infantry equipment.", 10, ["shard_levy"],
     ["add_manpower = 30000", "add_equipment_to_stockpile = { type = infantry_equipment amount = 1500 producer = VIC }", INF("caster", 8)], "army"),
    ("duk", "estate_courts", "영지 재판소", "Estate Courts", "영지마다 재판소를 두어 치안을 세운다. 안정도가 오르고 공작들의 충성도가 조금씩 오른다.",
     "Set up courts in each estate. Stability rises and every duke's loyalty improves a little.", 10, ["duk_treasury_loans"],
     ["add_stability = 0.05"] + [LOY(d, 3) for d in ALL] + ["add_political_power = 50", "add_to_variable = { TU_VIC_b_stance = 6 }"], "pol"),
    ("duk", "grand_council", "대공 대회의", "The Grand Council", "모든 공작이 글래스고에 모인다. 영향력이 가장 높은 공작에게 더 큰 몫이 돌아간다. 이후 철혈 헌장에 이른다.",
     "All dukes gather in Glasgow. The most influential duke is rewarded most. Leads to the Iron Charter.", 15, ["estate_courts", "wellington_deal"],
     [INF("caster", 10), INF("abercorn", 10), "add_political_power = 100", "add_stability = 0.03", "add_to_variable = { TU_VIC_b_stance = 8 }"], "pol"),
    ("duk", "iron_charter", "철혈 헌장", "The Iron Charter", "대공 의회가 철혈 헌장을 반포한다. 군수 공장 2개, 고속 육상전함 프로젝트 해금, 의회 마무리 이벤트.",
     "The council proclaims the Iron Charter. Two military factories, unlocks the fast landship project, and a closing event.", 15, ["grand_council", "windermere_front", "ducal_levies"],
     ["TU_build_mil_factory = yes", "TU_build_mil_factory = yes", "set_country_flag = TU_VIC_dread_ready", "army_experience = 40", "country_event = { id = tu_vic_enr.1 }"], "ind"),
    # ---- A. 아슬란의 새벽 (asl)
    ("asl", "vina_proclamation", "비나의 선언", "Vina's Proclamation", "비나 빅토리아가 아슬란의 이름으로 전국에 선언한다. 왕당 공작들의 영향력이 오른다. 아슬란의 새벽 국민정신.",
     "Vina Victoria proclaims in Aslan's name across the land. Royalist dukes gain influence.", 10, ["aslan_legitimacy"],
     [INF("normandy", 15), INF("fife", 12), "add_ideas = TU_VIC_aslan_dawn", "add_political_power = 50", "add_to_variable = { TU_VIC_a_auth = 8 }"], "prop"),
    ("asl", "royal_oath", "근위대 서약", "Oath of the Royal Guard", "옛 근위대가 다시 아슬란에게 충성을 맹세한다. 노르망디 충성도가 오르고 인력이 늘어난다.",
     "The old guard swears loyalty to Aslan again. Normandy's loyalty rises and manpower grows.", 10, ["vina_proclamation"],
     [LOY("normandy", 12), "add_manpower = 20000", "army_experience = 25", "add_to_variable = { TU_VIC_a_auth = 6 }"], "army"),
    ("asl", "exemplar_academy", "모범군 사관학교", "Exemplar Academy", "모범군의 장교를 키우는 학교를 연다. 육군 경험치와 보병 연구 보너스를 얻는다.",
     "Open a school for Exemplar officers. Gain army experience and an infantry research bonus.", 10, ["asl_royal_army"],
     ["army_experience = 50", "add_tech_bonus = { name = TU_VIC_asl_academy bonus = 0.75 uses = 1 category = infantry_weapons }", INF("fife", 8), "add_to_variable = { TU_VIC_a_auth = 4 }"], "arm"),
    ("asl", "steam_restoration", "스팀 나이트 복원 칙령", "Edict of Steam Restoration", "옛 스팀 나이트 공방을 복원하라는 칙령. 특수 프로젝트 '스팀 나이트 재건'이 열린다.",
     "An edict to restore the old Steam Knight workshops. Unlocks the Special Project 'Rebuild the Steam Knights'.", 10, ["exemplar_academy"],
     ["set_country_flag = TU_VIC_steam_ready", "TU_build_mil_factory = yes", "add_political_power = 40"], "ind"),
    ("asl", "royal_shard_edict", "파편 금지 칙령", "Edict Against the Shard", "아슬란의 이름으로 파편의 재가동을 금한다. 왕실은 시민들을 보호할 재앙 대응 연구에 자금을 댄다.",
     "Ban reactivation of the Shard in Aslan’s name. The Crown funds Catastrophe response research to protect civilians.", 10, ["royal_oath"],
     ["add_tech_bonus = { name = TU_VIC_asl_royal_shard_edict bonus = 0.75 uses = 1 category = tu_oripathy_tech }", "add_stability = 0.03", INF("normandy", 6)], "sec"),
    ("asl", "street_ministry", "거리의 내각", "Ministry of the Streets", "갱단 두목과 시민 대표를 내각에 앉힌다. 정치력과 안정도를 얻고 귀족은 반발한다.",
     "Seat gang bosses and citizen delegates in the cabinet. Gain political power and stability; nobles resent it.", 10, ["asl_gang_pact"],
     ["add_political_power = 75", "add_stability = 0.04", INF("caster", -5), LOY("caster", -3)], "pol"),
    ("asl", "aslan_banner", "아슬란의 깃발", "The Banner of Aslan", "글래스고 광장에 아슬란의 깃발을 건다. 전쟁 지지가 오르고 인력이 늘어난다.",
     "Raise Aslan's banner in Glasgow's square. War support and manpower rise.", 10, ["royal_shard_edict", "steam_restoration"],
     ["add_war_support = 0.08", "add_manpower = 25000", INF("normandy", 8), INF("fife", 8), "add_to_variable = { TU_VIC_a_auth = 6 }"], "war"),
    ("asl", "dawn_enthroned", "새벽의 즉위식", "The Enthronement of Dawn", "새벽에 맞춰 왕좌에 오른다. 정치력과 안정도를 얻고 마무리 이벤트가 열린다.",
     "Take the throne at dawn. Gain political power and stability; a closing event follows.", 15, ["aslan_banner", "asl_coronation"],
     ["add_political_power = 100", "add_stability = 0.05", "set_country_flag = TU_VIC_exemplars_unlocked", "country_event = { id = tu_vic_enr.2 }"], "unity"),
    # ---- C. 자줏빛 불꽃 (drc)
    ("drc", "tara_envoys", "타라 사절단", "Tara Envoys", "타라 각지에 사절을 보내 불꽃의 동조자를 모은다. 웰링턴과 윈더미어의 영향력이 오른다. 자줏빛 불꽃 국민정신.",
     "Send envoys across Tara to gather sympathisers. Wellington and Windermere gain influence.", 10, ["drc_flame_arts"],
     [INF("wellington", 12), INF("windermere", 10), "add_ideas = TU_VIC_purple_flame", "add_political_power = 40", "add_to_variable = { TU_VIC_c_fervor = 8 }"], "pol"),
    ("drc", "land_battleship_refit", "육상전함 개수", "Landship Refit", "웰링턴의 육상전함을 불꽃 연료로 개수한다. 웰링턴 충성도가 오르고 포병 연구 보너스를 얻는다.",
     "Refit Wellington's landships with flame fuel. His loyalty rises; artillery research bonus.", 10, ["drc_tara_arsenal"],
     [LOY("wellington", 12), "add_tech_bonus = { name = TU_VIC_drc_refit bonus = 0.75 uses = 1 category = artillery }", "army_experience = 30"], "arm"),
    ("drc", "purple_banners", "자줏빛 깃발", "Purple Banners", "자줏빛 깃발 아래 지원병이 모인다. 전쟁 지지와 인력이 오른다.",
     "Volunteers rally beneath purple banners. War support and manpower rise.", 10, ["tara_envoys"],
     ["add_war_support = 0.08", "add_manpower = 25000", INF("windermere", 6), "add_to_variable = { TU_VIC_c_fervor = 8 }"], "war"),
    ("drc", "flame_forges", "불꽃 용광로", "Flame Forges", "불꽃 아츠로 달군 용광로를 세운다. 군수 공장과 산업 연구 보너스.",
     "Build forges heated by flame Arts. A military factory and an industry research bonus.", 10, ["drc_flame_academies"],
     ["TU_build_mil_factory = yes", "add_tech_bonus = { name = TU_VIC_drc_forges bonus = 0.75 uses = 1 category = industry }", "add_to_variable = { TU_VIC_c_fervor = 4 }"], "ind"),
    ("drc", "shard_burning", "파편 태우기", "Burn the Shard", "불꽃 아츠로 파편의 잔류 에너지를 소진한다. 오리지늄 공학 연구에 쓸 기록을 얻지만 시민들의 불안이 커진다.",
     "Burn off the Shard’s residual energy with flame Arts. The findings aid Originium engineering research, but public anxiety grows.", 10, ["purple_banners"],
     ["add_tech_bonus = { name = TU_VIC_drc_shard_burning bonus = 0.75 uses = 1 category = tu_originium_tech }", "add_stability = -0.02", LOY("windermere", 6)], "sec"),
    ("drc", "tara_pact", "타라 군사 협약", "Tara Military Pact", "타라 군벌과 군사 협약을 맺는다. 군 경험치와 보병 장비를 얻는다.",
     "Sign a military pact with Tara's warlords. Army experience and infantry equipment.", 10, ["land_battleship_refit", "flame_forges"],
     ["army_experience = 40", "add_equipment_to_stockpile = { type = infantry_equipment amount = 2000 producer = VIC }", INF("wellington", 8), "add_to_variable = { TU_VIC_c_fervor = 6 }"], "army"),
    ("drc", "reed_legacy", "리드의 유산", "Reed's Legacy", "웰링턴 충성도가 높으면 숨은 불꽃의 계승자가 나선다. 충성도 80 이상이면 전쟁 지지와 인력을 크게 얻고, 아니면 정치력만 얻는다.",
     "If Wellington's loyalty is high, a hidden heir of the flame steps forward: big war support and manpower at 80+, otherwise only political power.", 10, ["drc_draco_leader"],
     ["if = { limit = { check_variable = { TU_VIC_loyalty_wellington > 79 } } add_war_support = 0.10 add_manpower = 40000 army_experience = 50 }",
      "else = { add_political_power = 60 }"], "sec"),
    ("drc", "purple_dawn", "자줏빛 새벽", "Purple Dawn", "자줏빛 불꽃이 빅토리아를 밝힌다. 정치력과 안정도를 얻고 마무리 이벤트가 열린다.",
     "The purple flame lights Victoria. Gain political power and stability; a closing event follows.", 15, ["tara_pact", "shard_burning", "reed_legacy"],
     ["add_political_power = 100", "add_stability = 0.04", "country_event = { id = tu_vic_enr.3 }"], "unity"),
    # ---- D. 자구군 혁명 (par)
    ("par", "corps_networks", "자구군 연락망", "Self-Salvation Networks", "론디니움 안팎의 자구군 연락망을 잇는다. 지휘력을 얻고 개혁 공작들의 영향력을 높인다. 자구군 혁명 국민정신을 얻는다.",
     "Link the Self-Salvation Corps cells in and outside Londinium. Gain command power for relief work, reformist influence and the Self-Salvation Revolution national spirit.", 10, ["par_free_press"],
     [INF("stafford", 12), INF("godolphin", 10), "add_command_power = 10", "add_ideas = TU_VIC_corps_revolution", "add_to_variable = { TU_VIC_d_fervor = 10 }"], "sec"),
    ("par", "rhodes_pact", "로도스 연락선", "Rhodes Island Link", "론디니움의 구호 기록을 모아 광석병 연구를 지원한다. 로도스 아일랜드와 교전 중이 아니라면 기록을 공유해 관계를 개선한다.",
     "Collect relief records from Londinium for Oripathy research. Share the records with Rhodes Island to improve relations if the two countries are at peace.", 10, ["corps_networks"],
     ["add_tech_bonus = { name = TU_VIC_par_rhodes_pact bonus = 0.5 uses = 1 category = tu_oripathy_tech }", "if = { limit = { country_exists = RHO NOT = { has_war_with = RHO } } RHO = { add_opinion_modifier = { target = VIC modifier = TU_dip_trade } } }", "add_political_power = 40", "add_to_variable = { TU_VIC_d_fervor = 8 }"], "dem"),
    ("par", "citizen_militia", "시민 민병대", "Citizen Militia", "시민 민병대에 소총을 나눈다. 인력과 보병 장비를 얻는다.",
     "Arm the citizen militia. Manpower and infantry equipment.", 10, ["corps_networks"],
     ["add_manpower = 30000", "add_equipment_to_stockpile = { type = infantry_equipment amount = 2000 producer = VIC }", LOY("godolphin", 6)], "arm"),
    ("par", "reform_assembly", "개혁 의회", "Reform Assembly", "개혁 의회를 열어 공작령의 개혁을 논한다. 개혁 공작의 영향력이 오르고 귀족이 반발한다.",
     "Convene a reform assembly. Reformist dukes gain influence; nobles object.", 10, ["par_elections"],
     [INF("stafford", 10), INF("godolphin", 8), INF("caster", -6), LOY("caster", -3), "add_political_power = 50", "add_to_variable = { TU_VIC_d_fervor = 10 }"], "pol"),
    ("par", "clovisia_charter", "클로비시아 헌장", "Clovisia's Charter", "클로비시아가 새 헌장을 기초한다. 안정도와 정치력을 얻는다.",
     "Clovisia drafts a new charter. Gain stability and political power.", 10, ["reform_assembly", "par_rule_of_law"],
     ["add_stability = 0.05", "add_political_power = 75", LOY("stafford", 8), "add_to_variable = { TU_VIC_d_fervor = 6 }"], "pol"),
    ("par", "faust_command", "파이스트의 지휘", "Faust's Command", "파이스트가 민병대를 전선 부대로 키운다. 육군 경험치와 기갑 연구 보너스.",
     "Faust turns the militia into frontline units. Army experience and an armour research bonus.", 10, ["citizen_militia"],
     ["army_experience = 50", "add_tech_bonus = { name = TU_VIC_par_faust bonus = 0.75 uses = 1 category = armor }"], "army"),
    ("par", "shard_dismantle", "파편 해체 작전", "Operation: Dismantle the Shard", "자구군이 파편의 핵심을 해체하고 그 기록을 연구소에 넘긴다. 안정도가 오르고 오리지늄 공학과 재앙 대응 연구에 보너스를 얻는다.",
     "The Corps dismantles the Shard’s core and shares its findings with local laboratories. Gain stability and a research bonus for Originium engineering or Catastrophe response.", 10, ["rhodes_pact", "faust_command"],
     ["add_tech_bonus = { name = TU_VIC_par_shard_dismantle bonus = 1.0 uses = 1 category = tu_originium_tech category = tu_oripathy_tech }", "add_stability = 0.03", INF("godolphin", 8), "add_to_variable = { TU_VIC_d_fervor = 6 }"], "sec"),
    ("par", "republic_dawn", "공화정의 새벽", "Dawn of the Republic", "자구군의 혁명이 공화정으로 이어진다. 정치력을 얻고 마무리 이벤트가 열린다.",
     "The Corps' revolution becomes a republic. Gain political power; a closing event follows.", 15, ["clovisia_charter", "shard_dismantle", "par_pm_election"],
     ["add_political_power = 100", "add_stability = 0.05", "country_event = { id = tu_vic_enr.4 }"], "unity"),
    # ---- E. 살카즈의 용광로 (kzd)
    ("kzd", "crucible_ovens", "용광로 가동", "Fire the Crucible", "용광로를 가동해 카즈델에 오리론을 바친다. 대신 민수 공장이 늘고 정치력을 얻는다.",
     "Fire the crucible and feed Kazdel oriron. In return a civilian factory and political power.", 10, ["kz_levy"],
     ["TU_build_civ_factory = yes", "add_political_power = 60", "add_stability = -0.02"], "ind"),
    ("kzd", "confessor_rites", "고해 의식", "Rites of Confession", "고해신부가 모든 공작을 불러 고해를 받는다. 공작들의 충성도가 조금씩 오른다.",
     "The Confessor summons every duke to confess. Every duke's loyalty improves.", 10, ["kz_governor"],
     [LOY(d, 4) for d in ALL] + ["add_stability = 0.03"], "pol"),
    ("kzd", "theresis_decree", "테레시스의 포고", "Theresis's Decree", "테레시스가 빅토리아의 징병을 명한다. 인력은 늘지만 전쟁 지지가 떨어진다.",
     "Theresis orders a levy in Victoria. Manpower grows, war support falls.", 10, ["crucible_ovens"],
     ["add_manpower = 40000", "add_war_support = -0.05", "army_experience = 30"], "war"),
    ("kzd", "sarkaz_end", "용광로의 끝", "End of the Crucible", "용광로가 식고 빅토리아는 마지막 선택 앞에 선다. 마무리 이벤트가 열린다.",
     "The crucible cools and Victoria faces its last choice. A closing event follows.", 10, ["kz_free", "confessor_rites", "theresis_decree"],
     ["add_political_power = 100", "add_stability = 0.05", "country_event = { id = tu_vic_enr.5 }"], "unity"),
]
# 루트 플래그 (kzd 는 TU_VIC_route_kzd)
ROUTE_FLAG = {"duk": "duk", "asl": "asl", "drc": "drc", "par": "par", "kzd": "kzd"}

IDEAS = [
    ("TU_VIC_iron_blood_oath", "철혈의 서약", "Oath of Iron and Blood", "대공들이 한 몸으로 묶였다. 안정도 +3%, 방어력 +5%, 정치력 +5%.",
     "The dukes are bound as one. Stability +3%, defence +5%, political power +5%.", ["stability_factor = 0.03", "army_defence_factor = 0.05", "political_power_gain = 0.05"]),
    ("TU_VIC_aslan_dawn", "아슬란의 새벽", "The Dawn of Aslan", "왕의 이름으로 사람들이 모인다. 전쟁 지지 +8%, 징집 +2%, 안정도 +2%.",
     "People rally in the king's name. War support +8%, conscription +2%, stability +2%.", ["war_support_factor = 0.08", "conscription = 0.02", "stability_factor = 0.02"]),
    ("TU_VIC_purple_flame", "자줏빛 불꽃", "The Purple Flame", "불꽃 아츠가 군을 달군다. 공격력 +8%, 경험치 획득 +10%.",
     "Flame Arts fire the army. Attack +8%, experience gain +10%.", ["army_attack_factor = 0.08", "experience_gain_army_factor = 0.10"]),
    ("TU_VIC_corps_revolution", "자구군 혁명", "Self-Salvation Revolution", "자구군의 연락망이 나라를 움직인다. 연구 속도 +5%, 정치력 +10%, 안정도 +2%.",
     "The Corps' networks move the country. Research +5%, political power +10%, stability +2%.", ["research_speed_factor = 0.05", "political_power_gain = 0.10", "stability_factor = 0.02"]),
]

# (route, id, 정치력/지속, 효과, 조건) 루트별 디시전 2개
DECISIONS = [
    ("duk", "levy_tour", "공작 사병 순회", "Tour the Ducal Retinues", "공작들의 사병을 순회 점검한다. 인력 15000을 얻고 애버콘의 영향력이 오른다. (정치력 60, 90일마다)",
     "Inspect the ducal retinues. Gain 15000 manpower; Abercorn gains influence. (60 PP, every 90 days)", 60, 90,
     ["add_manpower = 15000", INF("abercorn", 4)]),
    ("duk", "audit_estates", "영지 감사", "Audit the Estates", "영지 장부를 감사해 모든 공작의 충성도를 올린다. 정치력 75, 120일마다.",
     "Audit estate ledgers; every duke's loyalty rises. 75 PP, every 120 days.", 75, 120, [LOY(d, 3) for d in ALL]),
    ("asl", "banner_march", "깃발 행진", "Banner March", "아슬란의 깃발을 들고 행진한다. 전쟁 지지가 오르고 왕당 공작의 영향력이 오른다. 정치력 50, 90일마다.",
     "March under Aslan's banner. War support and royalist influence rise. 50 PP, every 90 days.", 50, 90, ["add_war_support = 0.02", INF("normandy", 4), INF("fife", 4)]),
    ("asl", "exemplar_drill", "모범군 시범 훈련", "Exemplar Drill", "모범군이 시범 훈련을 한다. 육군 경험치 25. 모범군 개편 이후. 정치력 40, 60일마다.",
     "The Exemplars hold a drill. 25 army experience. After the Exemplar reform. 40 PP, every 60 days.", 40, 60, ["army_experience = 25"]),
    ("drc", "flame_rite", "불꽃 의식", "Flame Rite", "불꽃 의식을 열어 전쟁 지지를 올린다. 안정도가 조금 떨어진다. 정치력 50, 90일마다.",
     "Hold a flame rite to raise war support; stability dips slightly. 50 PP, every 90 days.", 50, 90, ["add_war_support = 0.03", "add_stability = -0.01", LOY("windermere", 3)]),
    ("drc", "tara_muster", "타라 소집", "Tara Muster", "타라 지원병을 소집한다. 인력 20000, 웰링턴의 영향력이 오른다. 정치력 60, 120일마다.",
     "Muster Tara volunteers. 20000 manpower; Wellington gains influence. 60 PP, every 120 days.", 60, 120, ["add_manpower = 20000", INF("wellington", 4)]),
    ("par", "rally", "시민 집회", "Citizen Rally", "시민 집회를 열어 개혁 공작의 영향력을 올린다. 안정도가 오른다. 정치력 50, 90일마다.",
     "Hold a citizen rally; reformist influence and stability rise. 50 PP, every 90 days.", 50, 90, [INF("stafford", 4), INF("godolphin", 4), "add_stability = 0.01"]),
    ("par", "shard_leaks", "파편 정보 유출", "Leak the Shard's Secrets", "자구군이 파편에 관한 조사 기록을 공개해 소문을 잠재운다. 정치력 40을 사용해 안정도를 2% 높인다. 120일마다 실행할 수 있다.",
     "The Corps releases records of the Shard inquiry to quiet rumours. Spend 40 political power for 2% stability every 120 days.", 40, 120, ["add_stability = 0.02"]),
    ("kzd", "tribute", "카즈델 조공", "Tribute to Kazdel", "카즈델에 조공을 바쳐 정치력을 얻는다. 안정도가 조금 떨어진다. 120일마다.",
     "Pay Kazdel tribute to gain political power; stability dips slightly. Every 120 days.", 0, 120, ["add_political_power = 60", "add_stability = -0.01"]),
    ("kzd", "smuggled_arms", "빼돌린 무기", "Smuggled Arms", "징발에서 빼돌린 무기를 모은다. 보병 장비 1000. 정치력 50, 90일마다.",
     "Gather arms diverted from the levy. 1000 infantry equipment. 50 PP, every 90 days.", 50, 90,
     ["add_equipment_to_stockpile = { type = infantry_equipment amount = 1000 producer = VIC }"]),
]

# 루트 마무리 이벤트 (tu_vic_enr.1~5): (번호, ko 제목, en 제목, ko 본문, en 본문, 선택 a ko/en, 효과 a, 선택 b ko/en, 효과 b)
ENDINGS = [
    (1, "철혈 헌장 반포", "The Iron Charter Proclaimed", "대공 의회가 철혈 헌장을 반포했다. 이제 의회의 앞날은 어디에 둘 것인가.", "The council has proclaimed the Iron Charter. Where will it set its course?",
     "군을 키운다.", "Expand the army.", ["army_experience = 50", "add_manpower = 30000", LOY("wellington", 6)],
     "공장을 키운다.", "Expand industry.", ["TU_build_civ_factory = yes", "TU_build_civ_factory = yes", LOY("caster", 6)]),
    (2, "새벽의 즉위식", "The Enthronement at Dawn", "새벽 광장에서 즉위식이 끝났다. 아슬란의 첫 칙령은 무엇인가.", "The enthronement is over. What is Aslan's first edict?",
     "모범군을 키운다.", "Grow the Exemplars.", ["army_experience = 60", LOY("normandy", 8)],
     "시민에게 연금을 준다.", "Grant citizens pensions.", ["add_stability = 0.08", "add_political_power = 50"]),
    (3, "자줏빛 새벽", "The Purple Dawn", "자줏빛 불꽃이 빅토리아를 밝혔다. 불꽃은 어디로 향할 것인가.", "The purple flame lights Victoria. Where will it turn?",
     "전선으로 번진다.", "Spread to the front.", ["add_war_support = 0.10", "army_experience = 50"],
     "나라 안을 다스린다.", "Govern at home.", ["add_stability = 0.08", "add_political_power = 75"]),
    (4, "공화정의 새벽", "Dawn of the Republic", "자구군의 혁명이 공화정으로 이어졌다. 새 공화정의 우선순위는 무엇인가.", "The revolution has become a republic. What is its priority?",
     "연구와 교육.", "Research and education.", ["add_tech_bonus = { name = TU_VIC_enr_4 bonus = 1.0 uses = 1 category = industry }", "add_political_power = 50"],
     "시민군 정비.", "Citizen army.", ["army_experience = 50", "add_manpower = 30000"]),
    (5, "용광로의 끝", "End of the Crucible", "용광로가 식었다. 빅토리아는 마지막 선택 앞에 섰다.", "The crucible has cooled. Victoria faces a last choice.",
     "카즈델과 협력을 이어 간다.", "Continue cooperation with Kazdel.", ["add_political_power = 120", "add_stability = 0.05"],
     "홀로 서겠다.", "Stand alone.", ["if = { limit = { is_subject_of = KZD } KZD = { end_puppet = VIC } }", "add_war_support = 0.10", "army_experience = 50"]),
]


def part_files():
    return [HERE / "vic" / n for n in ("p0_existing.txt", "p1_politics.txt", "p2_expansion.txt", "p3_economy.txt", "p4_extra.txt")]


def dedupe_and_flavor():
    """중복 줄을 없애고, 기존 루트 중점에 공작 영향력 줄을 더한다."""
    dedup_keys = ("add_political_power", "add_stability", "army_experience", "add_manpower", "add_war_support", "add_tech_bonus")
    total_dup = total_add = 0
    for f in part_files():
        s = f.read_text(encoding="utf-8")
        out, pos = [], 0
        for m in re.finditer(r"(\n\tfocus = \{\n\t\tid = (TU_VIC_\w+)\n)(.*?)(\n\t\})", s, re.S):
            out.append(s[pos:m.start()])
            body = m.group(3)
            cm = re.search(r"(\n\t\tcompletion_reward = \{\n)(.*?)(\n\t\t\})", body, re.S)
            if cm:
                lines = cm.group(2).split("\n")
                seen, kept = set(), []
                for ln in lines:
                    k = ln.strip()
                    if k.startswith(dedup_keys) and k in seen:
                        total_dup += 1
                        continue
                    seen.add(k)
                    kept.append(ln)
                fid = m.group(2)[len(P):]
                mm = re.match(r"(duk|asl|drc|par)_", fid)
                if mm and MARK not in cm.group(2):
                    d1, d2 = ROUTE_DUKES[mm.group(1)]
                    kept.append("\t\t\t%s" % MARK)
                    kept.append("\t\t\t%s" % INF(d1, 4))
                    kept.append("\t\t\t%s" % INF(d2, 3))
                    total_add += 1
                body = body[:cm.start()] + cm.group(1) + "\n".join(kept) + cm.group(3) + body[cm.end():]
            out.append(m.group(1) + body + m.group(4))
            pos = m.end()
        out.append(s[pos:])
        n = "".join(out)
        if n != s:
            f.write_text(n, encoding="utf-8")
    return total_dup, total_add


def resolve(route, name):
    """선행 이름 -> 중점 id. 새 중점 이름은 (route, name), 기존은 그대로."""
    new_ids = {n[1] for n in NEW if n[0] == route}
    if name in new_ids:
        return (route + "_" + name) if route != "kzd" else "kzx_" + name
    return name


def write_parts():
    text = []
    for route, fid, ko, en, dk, de, cost, pre, eff, icon in NEW:
        full = (route + "_" + fid) if route != "kzd" else "kzx_" + fid
        pr = [resolve(route, p) for p in pre]
        text.append(focus_text(full, ICON[icon], pr, [], cost, eff, route=ROUTE_FLAG[route]))
    (HERE / "vic" / "p5_enrich.txt").write_text("".join(text), encoding="utf-8")


def loc():
    ko = ["l_korean:", " # generated by tools/focusgen/vic_enrich.py (spec 81)"]
    en = ["l_english:", " # generated by tools/focusgen/vic_enrich.py (spec 81)"]
    for route, fid, k, e, dk, de, *_ in NEW:
        full = (route + "_" + fid) if route != "kzd" else "kzx_" + fid
        ko += [' %s%s:0 "%s"' % (P, full, k), ' %s%s_desc:0 "%s"' % (P, full, dk)]
        en += [' %s%s:0 "%s"' % (P, full, e), ' %s%s_desc:0 "%s"' % (P, full, de)]
    for iid, k, e, dk, de, _ in IDEAS:
        ko += [' %s:0 "%s"' % (iid, k), ' %s_desc:0 "%s"' % (iid, dk)]
        en += [' %s:0 "%s"' % (iid, e), ' %s_desc:0 "%s"' % (iid, de)]
    ko += [' TU_VIC_route_category:0 "노선 활동"', ' TU_VIC_route_category_desc:0 "선택한 노선의 고유 활동. 공작 의회와 사변 이후의 복구에 영향을 준다."']
    en += [' TU_VIC_route_category:0 "Route Actions"', ' TU_VIC_route_category_desc:0 "Actions of the chosen route. They affect the dukes and recovery after the Incident."']
    for route, did, k, e, dk, de, *_ in DECISIONS:
        ko += [' TU_VIC_dec_%s_%s:0 "%s"' % (route, did, k), ' TU_VIC_dec_%s_%s_desc:0 "%s"' % (route, did, dk)]
        en += [' TU_VIC_dec_%s_%s:0 "%s"' % (route, did, e), ' TU_VIC_dec_%s_%s_desc:0 "%s"' % (route, did, de)]
    for n, tk, te, bk, be, ak, ae, _, bk2, be2, _ in ENDINGS:
        ko += [' tu_vic_enr.%d.t:0 "%s"' % (n, tk), ' tu_vic_enr.%d.d:0 "%s"' % (n, bk), ' tu_vic_enr.%d.a:0 "%s"' % (n, ak), ' tu_vic_enr.%d.b:0 "%s"' % (n, bk2)]
        en += [' tu_vic_enr.%d.t:0 "%s"' % (n, te), ' tu_vic_enr.%d.d:0 "%s"' % (n, be), ' tu_vic_enr.%d.a:0 "%s"' % (n, ae), ' tu_vic_enr.%d.b:0 "%s"' % (n, be2)]
    (MOD / "localisation" / "korean" / "tu_vic_enrich_l_korean.yml").write_bytes(("\n".join(ko) + "\n").encode("utf-8-sig"))
    (MOD / "localisation" / "english" / "tu_vic_enrich_l_english.yml").write_bytes(("\n".join(en) + "\n").encode("utf-8-sig"))


def game_files():
    ideas = ["# generated by tools/focusgen/vic_enrich.py (spec 81)", "ideas = {", "\tcountry = {"]
    for iid, _, _, _, _, mods in IDEAS:
        ideas += ["\t\t%s = {" % iid, "\t\t\tpicture = generic_fortify_the_borders", "\t\t\tallowed = { always = no }", "\t\t\tallowed_civil_war = { always = yes }",
                  "\t\t\tremoval_cost = -1", "\t\t\tmodifier = {"] + ["\t\t\t\t%s" % m for m in mods] + ["\t\t\t}", "\t\t}"]
    ideas += ["\t}", "}", ""]
    (MOD / "common" / "ideas" / "tu_vic_enrich_ideas.txt").write_text("\n".join(ideas), encoding="utf-8")
    (MOD / "common" / "decisions" / "categories" / "tu_vic_route_categories.txt").write_text(
        "# generated by tools/focusgen/vic_enrich.py (spec 81)\nTU_VIC_route_category = {\n\ticon = GFX_decision_category_generic_political_actions\n"
        "\tallowed = { original_tag = VIC }\n\tpriority = 97\n}\n", encoding="utf-8")
    dec = ["# generated by tools/focusgen/vic_enrich.py (spec 81)", "TU_VIC_route_category = {"]
    for route, did, _, _, _, _, pp, days, eff in DECISIONS:
        extra = {"exemplar_drill": "has_country_flag = TU_VIC_exemplars_unlocked", "shard_leaks": "NOT = { has_country_flag = TU_VIC_shard_fired }"}.get(did, "")
        dec += ["\tTU_VIC_dec_%s_%s = {" % (route, did), "\t\ticon = GFX_decision_generic_political_discourse", "\t\tallowed = { original_tag = VIC }",
                "\t\tvisible = { has_country_flag = TU_VIC_route_%s }" % ROUTE_FLAG[route]]
        if extra:
            dec += ["\t\tavailable = { %s }" % extra]
        if pp:
            dec += ["\t\tcost = %d" % pp]
        dec += ["\t\tdays_re_enable = %d" % days, "\t\tfire_only_once = no", "\t\tcomplete_effect = {"] + ["\t\t\t%s" % e for e in eff] + ["\t\t}", "\t\tai_will_do = { base = 1 }", "\t}", ""]
    dec += ["}", ""]
    (MOD / "common" / "decisions" / "tu_vic_route_decisions.txt").write_text("\n".join(dec), encoding="utf-8")
    ev = ["# generated by tools/focusgen/vic_enrich.py (spec 81)", "add_namespace = tu_vic_enr", ""]
    for n, _, _, _, _, _, _, ea, _, _, eb in ENDINGS:
        ev += ["country_event = {", "\tid = tu_vic_enr.%d" % n, "\ttitle = tu_vic_enr.%d.t" % n, "\tdesc = tu_vic_enr.%d.d" % n,
               "\tpicture = GFX_report_event_generic_conference", "\tis_triggered_only = yes", "",
               "\toption = {", "\t\tname = tu_vic_enr.%d.a" % n, "\t\tai_chance = { factor = 10 }"] + ["\t\t%s" % e for e in ea] + ["\t}",
              "\toption = {", "\t\tname = tu_vic_enr.%d.b" % n, "\t\tai_chance = { factor = 10 }"] + ["\t\t%s" % e for e in eb] + ["\t}", "}", ""]
    (MOD / "events" / "tu_vic_enrich_events.txt").write_text("\n".join(ev), encoding="utf-8")


def patch_projects():
    p = REPO / "tools" / "vic_projects.py"
    s = p.read_text(encoding="utf-8")
    s = s.replace('"has_completed_focus = TU_VIC_steam_knight_formation", "", 1)', '"OR = { has_completed_focus = TU_VIC_steam_knight_formation has_country_flag = TU_VIC_steam_ready }", "", 1)')
    s = s.replace('"OR = { has_completed_focus = TU_VIC_eco_industry_charter check_variable = { TU_VIC_loyalty_wellington > 59 } }", 1)',
                  '"OR = { has_completed_focus = TU_VIC_eco_industry_charter has_country_flag = TU_VIC_dread_ready check_variable = { TU_VIC_loyalty_wellington > 59 } }", 1)')
    s = s.replace('200, 300, "has_completed_focus = TU_VIC_eco_industry_charter",', '200, 300, "OR = { has_completed_focus = TU_VIC_eco_industry_charter has_country_flag = TU_VIC_dread_ready }",')
    p.write_text(s, encoding="utf-8")


def main():
    dup, add = dedupe_and_flavor()
    write_parts()
    loc()
    game_files()
    patch_projects()
    print("VIC_ENRICH new_focuses=%d deduped_lines=%d flavored=%d ideas=%d decisions=%d events=%d" % (len(NEW), dup, add, len(IDEAS), len(DECISIONS), len(ENDINGS)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
