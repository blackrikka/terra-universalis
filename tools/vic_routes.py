#!/usr/bin/env python3
"""빅토리아 2막 루트별 고유 시스템 (설계안: docs/설계안_빅토리아_루트별_시스템.md).

이 파일이 하는 일 (다시 돌려도 같다):
  공통  사변의 종결로 루트 플래그가 서면 처음 한 번 그 루트의 init 효과를 돌리고, 매달 루트 월간 효과를 돌린다.
  B     철혈의 대공 의회 '표결':  합의도 · 법안(분기마다 이벤트 3종이 돌아가며) · 의석 불참 · 국민정신 3단계 · '철혈 헌장 완성' (후반 대폭발)
  D     자구군 혁명 '해체':       혁명 열기 · 공작령 해체 디시전 8개 · 반혁명 · 해체 수별 보상 · '공화정의 새벽' (후반 대폭발)
  (A 왕권, C 격앙, E 할당량은 다음 단계에서 이 파일에 더한다.)
만드는 것: scripted_effects/tu_vic_routes_effects.txt, on_actions/tu_vic_routes_on_actions.txt, decisions(+categories), events/tu_vic_routes_events.txt,
          ideas/tu_vic_routes_ideas.txt, dynamic_modifiers, localisation/*/tu_vic_routes_l_*.yml.  상태창 수치는 tools/gauges/countries.py (build_gauges.py).
사용법 (python -I):  python -I tools/vic_routes.py
"""

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
MOD = REPO / "terra_universalis"
sys.path.insert(0, str(REPO / "tools"))
import vic_dukes  # noqa: E402

DUKES = [d[0] for d in vic_dukes.DUKES]
KO = {d[0]: d[1] for d in vic_dukes.DUKES}
EN = {d[0]: d[2] for d in vic_dukes.DUKES}
LOYAL_MIN = vic_dukes.LOYAL_MIN
CONF = "GFX_report_event_generic_conference"

EFFECTS, ONMONTH, CATS, DECS, EVENTS, IDEAS, DYN = [], [], [], [], [], [], []
LOC_KO, LOC_EN = [], []


def loc(key, ko, en):
    LOC_KO.append(' %s:0 "%s"' % (key, ko))
    LOC_EN.append(' %s:0 "%s"' % (key, en))


def loy(d, n):
    return "add_to_variable = { TU_VIC_loyalty_%s = %d }" % (d, n)


def inf(d, n):
    return "add_to_variable = { TU_VIC_influence_%s = %d }" % (d, n)


def idea(iid, ko, en, dk, de, mods):
    IDEAS.append("\t\t%s = {\n\t\t\tpicture = generic_fortify_the_borders\n\t\t\tallowed = { always = no }\n\t\t\tallowed_civil_war = { always = yes }\n"
                 "\t\t\tremoval_cost = -1\n\t\t\tmodifier = {\n%s\n\t\t\t}\n\t\t}" % (iid, "\n".join("\t\t\t\t%s" % m for m in mods)))
    loc(iid, ko, en)
    loc(iid + "_desc", dk, de)


def decision(did, ko, en, dk, de, body, icon="GFX_decision_generic_political_discourse"):
    DECS.append("\t%s = {\n\ticon = %s\n\tallowed = { original_tag = VIC }\n%s\n\t}\n" % (did, icon, body))
    loc(did, ko, en)
    loc(did + "_desc", dk, de)


def event(eid, tk, te, bk, be, options, immediate="", trigger=""):
    """options: [(키, 한국어, 영어, 효과 목록, 조건(없으면 ''), ai 가중치)]"""
    t = "country_event = {\n\tid = %s\n\ttitle = %s.t\n\tdesc = %s.d\n\tpicture = %s\n\tis_triggered_only = yes\n" % (eid, eid, eid, CONF)
    if immediate:
        t += "\n\timmediate = { %s }\n" % immediate
    for key, ok, oe, eff, cond, ai in options:
        t += "\n\toption = {\n\t\tname = %s.%s\n" % (eid, key)
        if cond:
            t += "\t\ttrigger = { %s }\n" % cond
        t += "\t\tai_chance = { factor = %d }\n" % ai
        t += "".join("\t\t%s\n" % e for e in eff) + "\t}\n"
        loc("%s.%s" % (eid, key), ok, oe)
    t += "}\n"
    EVENTS.append(t)
    loc(eid + ".t", tk, te)
    loc(eid + ".d", bk, be)


def category(cid, ko, en, dk, de, flag, prio):
    CATS.append("%s = {\n\ticon = GFX_decision_category_generic_political_actions\n\tscripted_gui = %s\n\tvisible_when_empty = yes\n"
                "\tallowed = { original_tag = VIC }\n\tvisible = { has_country_flag = TU_VIC_route_%s }\n\tpriority = %d\n}\n" % (cid, cid.replace("_category", "_status_ui"), flag, prio))
    loc(cid, ko, en)
    loc(cid + "_desc", dk, de)


# =====================================================================  B. 철혈의 대공 의회 — 표결
LAW_DUKES = {  # 법안: (이득 공작, 반대 공작, 성공 효과, 한국어 이름/본문/선택지)
    1: ("military", ["wellington", "windermere"], ["abercorn", "stafford"], ["army_experience = 50", "add_manpower = 35000", "TU_build_mil_factory = yes"],
        "군비 확장 법안", "Military Expansion Bill", "웰링턴과 윈더미어가 상비군 증강안을 의회에 올렸다. 애버콘과 스태퍼드는 영지 부담을 이유로 반대한다.",
        "Wellington and Windermere table a bill to expand the standing army. Abercorn and Stafford object to the cost on their estates."),
    2: ("finance", ["caster", "normandy"], ["stafford", "fife"], ["add_political_power = 120", "TU_build_civ_factory = yes", "add_stability = 0.02"],
        "재정 개혁 법안", "Fiscal Reform Bill", "캐스터와 노르망디가 대공 금고를 통합하는 재정 개혁안을 올렸다. 스태퍼드와 파이프는 영지 재정을 뺏긴다며 반발한다.",
        "Caster and Normandy propose merging the ducal treasuries. Stafford and Fife resent losing their estate finances."),
    3: ("order", ["abercorn", "fife"], ["godolphin", "wellington"], ["add_stability = 0.06", "add_war_support = 0.04", "add_manpower = 15000"],
        "치안 질서 법안", "Public Order Bill", "애버콘과 파이프가 영지 치안군을 의회 아래 두는 치안 법안을 올렸다. 고도딘과 웰링턴은 자치권 침해라고 반발한다.",
        "Abercorn and Fife propose placing estate constabularies under the council. Godolphin and Wellington call it an assault on their autonomy."),
}


def build_b():
    EFFECTS.append("""# 철혈의 대공 의회: 처음 한 번
TU_VIC_route_init_duk = {
	set_variable = { TU_VIC_b_stance = 50 }
	set_variable = { TU_VIC_b_laws = 0 }
	set_variable = { TU_VIC_b_avg = 50 }
	set_variable = { TU_VIC_b_absent = 0 }
	country_event = { id = tu_vic_b.1 days = 45 }
}

# 매달: 합의도는 공작들의 평균 충성도를 따라가고, 충성도 %d 미만 공작의 의석은 불참으로 센다
TU_VIC_route_monthly_duk = {
	set_variable = { TU_VIC_b_avg = 0 }
	set_variable = { TU_VIC_b_absent = 0 }
%s
	divide_variable = { TU_VIC_b_avg = 8 }
	set_temp_variable = { t_diff = TU_VIC_b_avg }
	subtract_from_temp_variable = { t_diff = TU_VIC_b_stance }
	divide_temp_variable = { t_diff = 12 }
	add_to_variable = { TU_VIC_b_stance = t_diff }
	set_temp_variable = { t_pen = TU_VIC_b_absent }
	multiply_temp_variable = { t_pen = -3 }
	add_to_variable = { TU_VIC_b_stance = t_pen }
	clamp_variable = { var = TU_VIC_b_stance min = 0 max = 100 }
	clamp_variable = { var = TU_VIC_b_laws min = 0 max = 12 }
	# 국민정신 단계: 통과한 법안 3 / 6 / 9건
	if = {
		limit = { check_variable = { TU_VIC_b_laws > 8 } NOT = { has_idea = TU_VIC_b_t3 } NOT = { has_country_flag = TU_VIC_b_charter } }
		remove_ideas = TU_VIC_b_t2
		add_ideas = TU_VIC_b_t3
	}
	else_if = {
		limit = { check_variable = { TU_VIC_b_laws > 5 } NOT = { has_idea = TU_VIC_b_t2 } NOT = { has_idea = TU_VIC_b_t3 } NOT = { has_country_flag = TU_VIC_b_charter } }
		remove_ideas = TU_VIC_b_t1
		add_ideas = TU_VIC_b_t2
	}
	else_if = {
		limit = { check_variable = { TU_VIC_b_laws > 2 } NOT = { has_idea = TU_VIC_b_t1 } NOT = { has_idea = TU_VIC_b_t2 } NOT = { has_idea = TU_VIC_b_t3 } NOT = { has_country_flag = TU_VIC_b_charter } }
		add_ideas = TU_VIC_b_t1
	}
	# 의석 분쟁: 불참 공작이 둘 이상이면 (180일에 한 번)
	if = {
		limit = { check_variable = { TU_VIC_b_absent > 1 } NOT = { has_country_flag = TU_VIC_b_dispute_cd } }
		set_country_flag = { flag = TU_VIC_b_dispute_cd days = 180 }
		country_event = { id = tu_vic_b.4 }
	}
	# 후반 대폭발: 법안 10건 이상 + 평균 충성도 60 이상
	if = {
		limit = { check_variable = { TU_VIC_b_laws > 9 } check_variable = { TU_VIC_b_avg > 59 } NOT = { has_country_flag = TU_VIC_b_charter } }
		set_country_flag = TU_VIC_b_charter
		country_event = { id = tu_vic_b.20 }
	}
}
""" % (LOYAL_MIN, "\n".join(
        "\tadd_to_variable = { TU_VIC_b_avg = TU_VIC_loyalty_%s }\n\tif = { limit = { check_variable = { TU_VIC_loyalty_%s < %d } } add_to_variable = { TU_VIC_b_absent = 1 } }" % (d, d, LOYAL_MIN) for d in DUKES)))
    ONMONTH.append("\tif = {\n\t\tlimit = { has_country_flag = TU_VIC_route_duk has_completed_focus = TU_VIC_a1_end }\n"
                   "\t\tif = { limit = { NOT = { has_country_flag = TU_VIC_rt_init_duk } } set_country_flag = TU_VIC_rt_init_duk TU_VIC_route_init_duk = yes }\n"
                   "\t\tTU_VIC_route_monthly_duk = yes\n\t}")
    # 법안 이벤트 3종 (돌아가며 90일마다)
    for n, (key, win, lose, ok_eff, tk, te, bk, be) in LAW_DUKES.items():
        nxt = n % 3 + 1
        win_eff = [loy(d, 6) for d in win] + [inf(d, 4) for d in win]
        lose_eff = [loy(d, -5) for d in lose]
        event("tu_vic_b.%d" % n, tk, te, bk, be, [
            ("a", "통과시킨다.", "Pass it.", [
                "if = {", "\tlimit = { check_variable = { TU_VIC_b_stance > 44 } }"] + ["\t" + e for e in ok_eff + win_eff + lose_eff] + [
                "\tadd_to_variable = { TU_VIC_b_laws = 1 }", "\tadd_to_variable = { TU_VIC_b_stance = 4 }", "}",
                "else = {", "\tadd_stability = -0.03", "\tadd_political_power = -30", "\tadd_to_variable = { TU_VIC_b_stance = -5 }", "\tcustom_effect_tooltip = TU_VIC_b_failed_tt", "}"], "", 20),
            ("b", "수정안으로 타협한다.", "Amend and compromise.", [loy(d, 3) for d in win] + [loy(d, -1) for d in lose] + [
                "add_to_variable = { TU_VIC_b_laws = 1 }", "add_political_power = 25", "army_experience = 15"], "", 15),
            ("c", "보류한다.", "Table it.", ["add_to_variable = { TU_VIC_b_stance = -3 }"] + [loy(d, 2) for d in lose], "", 5)],
            immediate="country_event = { id = tu_vic_b.%d days = 90 }" % nxt)
    loc("TU_VIC_b_failed_tt", "§R합의도가 부족해 법안이 부결된다.§! 안정도 -3%, 정치력 -30, 합의도 -5", "§RWith too little consensus the bill is voted down.§! Stability -3%, political power -30, consensus -5")
    event("tu_vic_b.4", "의석 분쟁", "A Dispute over Seats", "충성을 잃은 공작들이 의석에 나오지 않는다. 의회가 파행하고 있다.",
          "Dukes who have lost faith no longer attend the council. The assembly is paralysed.", [
              ("a", "의석을 매수한다. (정치력 75)", "Buy their seats. (75 PP)", ["add_political_power = -75", "add_to_variable = { TU_VIC_b_stance = 10 }"] + [
                  "if = { limit = { check_variable = { TU_VIC_loyalty_%s < %d } } add_to_variable = { TU_VIC_loyalty_%s = 10 } }" % (d, LOYAL_MIN, d) for d in DUKES], "", 15),
              ("b", "외면한다.", "Ignore it.", ["add_to_variable = { TU_VIC_b_stance = -10 }", "add_stability = -0.02"], "", 5)])
    event("tu_vic_b.20", "철혈 헌장 완성", "The Iron Charter Complete",
          "열 건이 넘는 법안과 공작들의 충성이 하나로 맺혔다. 대공 의회는 이제 빅토리아의 뼈대다. 철혈 헌장이 완성되고, 공작들은 의회 아래 정예 군단을 내어놓는다.",
          "More than ten laws and the dukes' loyalty have fused. The council is now Victoria's backbone. The Iron Charter is complete and the dukes surrender their elite corps to the council.", [
              ("a", "철혈의 시대를 연다.", "Begin the age of iron and blood.", [
                  "remove_ideas = TU_VIC_b_t1", "remove_ideas = TU_VIC_b_t2", "remove_ideas = TU_VIC_b_t3", "add_ideas = TU_VIC_iron_charter",
                  "TU_build_mil_factory = yes", "TU_build_mil_factory = yes", "TU_build_civ_factory = yes", "TU_build_civ_factory = yes", "TU_build_civ_factory = yes",
                  "army_experience = 100", "add_political_power = 200", "add_stability = 0.10",
                  "capital_scope = { create_unit = { division = \"division_template = \\\"TU_VIC_wellington_ls\\\" start_experience_factor = 0.6 start_equipment_factor = 1\" owner = VIC count = 2 } }",
                  "capital_scope = { create_unit = { division = \"division_template = \\\"TU_VIC_windermere_bc\\\" start_experience_factor = 0.6 start_equipment_factor = 1\" owner = VIC count = 2 } }",
                  "set_country_flag = TU_VIC_dread_ready"] + [loy(d, 20) for d in DUKES], "", 10)])
    idea("TU_VIC_b_t1", "의회 제1기", "First Council Term", "법안 몇 건이 통과돼 의회가 자리를 잡았다. 정치력 +5%, 안정도 +2%.",
         "A few bills passed and the council has settled. Political power +5%, stability +2%.", ["political_power_gain = 0.05", "stability_factor = 0.02"])
    idea("TU_VIC_b_t2", "의회 제2기", "Second Council Term", "의회의 법이 영지를 묶는다. 정치력 +10%, 안정도 +4%, 공장 출력 +5%.",
         "Council law binds the estates. Political power +10%, stability +4%, factory output +5%.", ["political_power_gain = 0.10", "stability_factor = 0.04", "industrial_capacity_factory = 0.05"])
    idea("TU_VIC_b_t3", "의회 제3기", "Third Council Term", "의회가 나라를 이끈다. 정치력 +15%, 안정도 +6%, 공장 출력 +10%, 방어력 +5%.",
         "The council leads the nation. Political power +15%, stability +6%, factory output +10%, defence +5%.",
         ["political_power_gain = 0.15", "stability_factor = 0.06", "industrial_capacity_factory = 0.10", "army_defence_factor = 0.05"])
    idea("TU_VIC_iron_charter", "철혈 헌장", "The Iron Charter", "법과 칼이 한 몸이 된 대공 의회. 공장 출력 +20%, 건설 속도 +25%, 공격·방어력 +15%, 경험치 +25%, 안정도 +10%, 정치력 +25%, 징집 +3%.",
         "Law and sword in one body. Factory output +20%, construction +25%, attack and defence +15%, experience +25%, stability +10%, political power +25%, conscription +3%.",
         ["industrial_capacity_factory = 0.20", "production_speed_buildings_factor = 0.25", "army_attack_factor = 0.15", "army_defence_factor = 0.15",
          "experience_gain_army_factor = 0.25", "stability_factor = 0.10", "political_power_gain = 0.25", "conscription = 0.03"])
    category("TU_VIC_bcouncil_category", "대공 의회 표결", "Council Votes", "대공 의회의 표결 현황입니다. 합의도가 §Y45§! 이상이어야 법안이 통과하고, 충성도 §Y%d§! 미만 공작은 의석에 나오지 않습니다. 법안 §Y10§!건과 평균 충성도 §Y60§!이면 철혈 헌장이 완성됩니다." % LOYAL_MIN,
             "Status of the council's votes. A bill passes only with consensus of §Y45§! or more; dukes under loyalty §Y%d§! skip their seats. Ten laws and an average loyalty of §Y60§! complete the Iron Charter." % LOYAL_MIN, "duk", 96)
    decision("TU_VIC_dec_b_buy_seats", "의석 매수", "Buy Seats", "의석을 사서 합의도를 §Y8§! 올린다. 정치력 60, 60일마다.",
             "Buy seats to raise consensus by §Y8§!. 60 PP, every 60 days.",
             "\tvisible = { has_country_flag = TU_VIC_route_duk }\n\tcost = 60\n\tdays_re_enable = 60\n\tfire_only_once = no\n\tcomplete_effect = { add_to_variable = { TU_VIC_b_stance = 8 } }\n\tai_will_do = { base = 1 }")
    decision("TU_VIC_dec_b_grand_session", "대공 대회의", "Grand Session", "모든 공작을 불러 서약을 새로 한다. 모든 공작의 충성도 +4, 합의도 +5. 정치력 100, 180일마다.",
             "Summon every duke and renew the oaths. Every duke's loyalty +4, consensus +5. 100 PP, every 180 days.",
             "\tvisible = { has_country_flag = TU_VIC_route_duk }\n\tcost = 100\n\tdays_re_enable = 180\n\tfire_only_once = no\n\tcomplete_effect = {\n"
             + "".join("\t\t%s\n" % loy(d, 4) for d in DUKES) + "\t\tadd_to_variable = { TU_VIC_b_stance = 5 }\n\t}\n\tai_will_do = { base = 1 }")


# =====================================================================  D. 자구군 혁명 — 해체
def build_d(est):
    EFFECTS.append("""# 자구군 혁명: 처음 한 번
TU_VIC_route_init_par = {
	set_variable = { TU_VIC_d_fervor = 30 }
	set_variable = { TU_VIC_d_dissolved = 0 }
	set_variable = { TU_VIC_d_reaction = 0 }
	set_variable = { TU_VIC_d_ind = 0 }
	set_variable = { TU_VIC_d_stab = 0 }
	set_variable = { TU_VIC_d_res = 0 }
	add_dynamic_modifier = { modifier = TU_VIC_dissolved_boost }
}

# 매달: 혁명 열기는 천천히 오르고, 반발은 가라앉는다. 반발이 70을 넘으면 반혁명
TU_VIC_route_monthly_par = {
	add_to_variable = { TU_VIC_d_fervor = 1 }
	if = { limit = { check_variable = { TU_VIC_d_dissolved > 2 } } add_to_variable = { TU_VIC_d_fervor = 1 } }
	if = { limit = { check_variable = { TU_VIC_d_reaction > 50 } } add_to_variable = { TU_VIC_d_fervor = -1 } }
	add_to_variable = { TU_VIC_d_reaction = -2 }
	clamp_variable = { var = TU_VIC_d_fervor min = 0 max = 100 }
	clamp_variable = { var = TU_VIC_d_reaction min = 0 max = 100 }
	clamp_variable = { var = TU_VIC_d_dissolved min = 0 max = 8 }
	if = {
		limit = { check_variable = { TU_VIC_d_reaction > 69 } NOT = { has_country_flag = TU_VIC_d_counter_cd } }
		set_country_flag = { flag = TU_VIC_d_counter_cd days = 120 }
		country_event = { id = tu_vic_d.1 }
	}
	# 국민정신 단계: 해체 3 / 6곳
	if = {
		limit = { check_variable = { TU_VIC_d_dissolved > 5 } NOT = { has_idea = TU_VIC_d_t2 } NOT = { has_country_flag = TU_VIC_d_republic } }
		remove_ideas = TU_VIC_d_t1
		add_ideas = TU_VIC_d_t2
	}
	else_if = {
		limit = { check_variable = { TU_VIC_d_dissolved > 2 } NOT = { has_idea = TU_VIC_d_t1 } NOT = { has_idea = TU_VIC_d_t2 } NOT = { has_country_flag = TU_VIC_d_republic } }
		add_ideas = TU_VIC_d_t1
	}
	# 후반 대폭발: 8곳 모두 해체
	if = {
		limit = { check_variable = { TU_VIC_d_dissolved > 7 } NOT = { has_country_flag = TU_VIC_d_republic } }
		set_country_flag = TU_VIC_d_republic
		country_event = { id = tu_vic_d.20 }
	}
}
""")
    ONMONTH.append("\tif = {\n\t\tlimit = { has_country_flag = TU_VIC_route_par has_completed_focus = TU_VIC_a1_end }\n"
                   "\t\tif = { limit = { NOT = { has_country_flag = TU_VIC_rt_init_par } } set_country_flag = TU_VIC_rt_init_par TU_VIC_route_init_par = yes }\n"
                   "\t\tTU_VIC_route_monthly_par = yes\n\t}")
    DYN.append("""TU_VIC_dissolved_boost = {
	icon = GFX_modifiers_generic_military_plans
	enable = { check_variable = { TU_VIC_d_ind > 0.0001 } }

	industrial_capacity_factory = TU_VIC_d_ind
	stability_factor = TU_VIC_d_stab
	research_speed_factor = TU_VIC_d_res
}
""")
    big = sorted(DUKES, key=lambda d: -est[d][1])[:3]
    for d in DUKES:
        share = est[d][1]
        ind = round(share * 0.30, 4)
        body = ("\tvisible = {\n\t\thas_country_flag = TU_VIC_route_par\n\t\tNOT = { has_country_flag = TU_VIC_dissolved_%s }\n\t}\n"
                "\tavailable = {\n\t\tcheck_variable = { TU_VIC_d_fervor > 24 }\n\t\tcheck_variable = { TU_VIC_d_reaction < 70 }\n\t\tNOT = { has_country_flag = TU_VIC_d_dissolve_cd }\n\t}\n"
                "\tcost = 50\n\tfire_only_once = yes\n\tcomplete_effect = {\n\t\tset_country_flag = TU_VIC_dissolved_%s\n\t\tset_country_flag = { flag = TU_VIC_d_dissolve_cd days = 60 }\n"
                "\t\tadd_to_variable = { TU_VIC_d_dissolved = 1 }\n\t\tadd_to_variable = { TU_VIC_d_fervor = -20 }\n\t\tadd_to_variable = { TU_VIC_d_reaction = 18 }\n"
                "\t\tset_variable = { TU_VIC_loyalty_%s = 100 }\n\t\tset_variable = { TU_VIC_influence_%s = 0 }\n"
                "\t\tadd_to_variable = { TU_VIC_d_ind = %.4f }\n\t\tadd_to_variable = { TU_VIC_d_stab = 0.015 }\n\t\tadd_to_variable = { TU_VIC_d_res = 0.012 }\n"
                "\t\tTU_build_civ_factory = yes\n%s%s\t}\n\tai_will_do = { base = 1 }") % (
            d, d, d, d, ind, "\t\tTU_build_civ_factory = yes\n" if d in big else "",
            "".join("\t\tif = { limit = { NOT = { has_country_flag = TU_VIC_dissolved_%s } } %s }\n" % (n, loy(n, -6)) for n in ("caster", "abercorn") if n != d))
        decision("TU_VIC_dec_d_dissolve_%s" % d, "공작령 해체: %s" % KO[d], "Dissolve the Estate of %s" % EN[d],
                 "%s 공작령을 시민 자치로 넘긴다. 혁명 열기 §Y25§! 이상, 반발 §Y70§! 미만, 정치력 50. 공장 출력과 안정도, 연구 속도가 영구히 오르고 민간 공장이 선다. 열기 -20, 반발 +18. 귀족 공작의 충성도가 떨어진다. 60일에 한 곳." % KO[d],
                 "Hand the estate of %s to civic self-rule. Needs fervor §Y25§!+, reaction under §Y70§!, 50 PP. Permanently raises factory output, stability and research, and builds a civilian factory. Fervor -20, reaction +18. Noble dukes lose loyalty. One per 60 days." % EN[d],
                 body, "GFX_decision_generic_civil_support")
    decision("TU_VIC_dec_d_rally", "시민 대집회", "Great Rally", "시민 대집회를 연다. 혁명 열기 +10. 정치력 40, 45일마다.", "Hold a great rally. Fervor +10. 40 PP, every 45 days.",
             "\tvisible = { has_country_flag = TU_VIC_route_par }\n\tcost = 40\n\tdays_re_enable = 45\n\tfire_only_once = no\n\tcomplete_effect = { add_to_variable = { TU_VIC_d_fervor = 10 } }\n\tai_will_do = { base = 2 }")
    decision("TU_VIC_dec_d_broadcast", "지하 방송", "Underground Broadcast", "지하 방송으로 귀족의 선전에 맞선다. 열기 +6, 반발 -8. 정치력 30, 30일마다.", "Counter noble propaganda by underground broadcast. Fervor +6, reaction -8. 30 PP, every 30 days.",
             "\tvisible = { has_country_flag = TU_VIC_route_par }\n\tcost = 30\n\tdays_re_enable = 30\n\tfire_only_once = no\n\tcomplete_effect = { add_to_variable = { TU_VIC_d_fervor = 6 } add_to_variable = { TU_VIC_d_reaction = -8 } }\n\tai_will_do = { base = 2 }")
    decision("TU_VIC_dec_d_rhodes_aid", "로도스의 지원", "Aid from Rhodes Island", "로도스 아일랜드가 혁명을 돕는다. 열기 +12. 로도스가 있어야 한다. 정치력 60, 120일마다.", "Rhodes Island aids the revolution. Fervor +12. Rhodes must exist. 60 PP, every 120 days.",
             "\tvisible = { has_country_flag = TU_VIC_route_par country_exists = RHO }\n\tcost = 60\n\tdays_re_enable = 120\n\tfire_only_once = no\n\tcomplete_effect = { add_to_variable = { TU_VIC_d_fervor = 12 } }\n\tai_will_do = { base = 1 }")
    event("tu_vic_d.1", "반혁명", "Counter-Revolution", "공작령 해체에 맞서 귀족들이 무기를 들었다. 영지마다 소요가 번진다.",
          "The nobles have taken up arms against the dissolutions. Unrest spreads across the estates.", [
              ("a", "진압한다.", "Crush them.", ["add_to_variable = { TU_VIC_d_fervor = -15 }", "add_to_variable = { TU_VIC_d_reaction = -25 }", "add_stability = -0.03", "army_experience = 30"], "", 10),
              ("b", "양보한다.", "Make concessions.", ["add_to_variable = { TU_VIC_d_reaction = -35 }", "add_to_variable = { TU_VIC_d_fervor = 5 }", "add_political_power = -50"] + [
                  "if = { limit = { NOT = { has_country_flag = TU_VIC_dissolved_%s } } %s }" % (d, loy(d, 8)) for d in ("caster", "abercorn")], "", 10)])
    event("tu_vic_d.20", "공화정의 새벽", "Dawn of the Republic",
          "마지막 공작령이 시민의 손에 넘어갔다. 자구군의 혁명이 끝나고, 빅토리아는 시민의 공화정이 된다. 해체된 영지의 공장들은 이제 시민 자치로 돌아간다.",
          "The last ducal estate has passed into civic hands. The Corps' revolution is over and Victoria is a republic of citizens. The factories of the dissolved estates now run under civic self-rule.", [
              ("a", "새벽이 왔다.", "The dawn has come.", [
                  "remove_ideas = TU_VIC_d_t1", "remove_ideas = TU_VIC_d_t2", "add_ideas = TU_VIC_d_republic",
                  "TU_build_civ_factory = yes", "TU_build_civ_factory = yes", "TU_build_civ_factory = yes", "TU_build_civ_factory = yes", "TU_build_civ_factory = yes",
                  "TU_build_mil_factory = yes", "TU_build_mil_factory = yes", "add_political_power = 250", "add_stability = 0.15", "army_experience = 80",
                  "add_tech_bonus = { name = TU_VIC_d_republic bonus = 1.0 uses = 3 category = industry }",
                  "add_tech_bonus = { name = TU_VIC_d_republic_2 bonus = 1.0 uses = 2 category = infantry_weapons }",
                  "capital_scope = { create_unit = { division = \"division_template = \\\"TU_VIC_line_infantry\\\" start_experience_factor = 0.5 start_equipment_factor = 1\" owner = VIC count = 4 } }"], "", 10)])
    idea("TU_VIC_d_t1", "시민 자치 (초기)", "Civic Self-Rule (Early)", "세 곳 이상의 영지가 시민의 것이 됐다. 정치력 +10%, 연구 속도 +5%.", "Three or more estates are now civic. Political power +10%, research +5%.",
         ["political_power_gain = 0.10", "research_speed_factor = 0.05"])
    idea("TU_VIC_d_t2", "시민 자치 (확산)", "Civic Self-Rule (Spreading)", "여섯 곳 이상이 시민의 것이다. 정치력 +15%, 연구 속도 +10%, 안정도 +5%.", "Six or more estates are civic. Political power +15%, research +10%, stability +5%.",
         ["political_power_gain = 0.15", "research_speed_factor = 0.10", "stability_factor = 0.05"])
    idea("TU_VIC_d_republic", "시민 공화정", "Civic Republic", "모든 공작령이 시민의 손에 있다. 연구 속도 +25%, 공장 출력 +20%, 건설 속도 +30%, 안정도 +15%, 정치력 +25%, 징집 +4%, 육군 경험치 +15%.",
         "Every estate is in civic hands. Research +25%, factory output +20%, construction +30%, stability +15%, political power +25%, conscription +4%, army experience +15%.",
         ["research_speed_factor = 0.25", "industrial_capacity_factory = 0.20", "production_speed_buildings_factor = 0.30", "stability_factor = 0.15",
          "political_power_gain = 0.25", "conscription = 0.04", "experience_gain_army_factor = 0.15"])
    category("TU_VIC_dissolve_category", "공작령 해체", "Dissolving the Estates",
             "자구군이 공작령을 시민 자치로 넘기는 일의 현황입니다. 혁명 열기가 §Y25§! 이상이어야 한 곳을 해체할 수 있고, 반발이 §Y70§!을 넘으면 반혁명이 터집니다. 여덟 곳을 모두 해체하면 시민 공화정이 섭니다.",
             "Status of the Corps dissolving the ducal estates. Dissolving one needs fervor of §Y25§!+, and a reaction above §Y70§! sparks a counter-revolution. Dissolve all eight to found the Civic Republic.", "par", 95)


def main():
    est = vic_dukes.estates()
    build_b()
    build_d(est)
    (MOD / "common" / "scripted_effects" / "tu_vic_routes_effects.txt").write_text("# generated by tools/vic_routes.py\n" + "\n".join(EFFECTS), encoding="utf-8")
    (MOD / "common" / "on_actions" / "tu_vic_routes_on_actions.txt").write_text(
        "# generated by tools/vic_routes.py\non_actions = {\n\ton_monthly = {\n\t\teffect = {\n\t\t\tif = {\n\t\t\t\tlimit = { original_tag = VIC }\n"
        + "\n".join("\t\t" + l.replace("\n", "\n\t\t") for l in ONMONTH) + "\n\t\t\t}\n\t\t}\n\t}\n}\n", encoding="utf-8")
    (MOD / "common" / "decisions" / "categories" / "tu_vic_routes_categories.txt").write_text("# generated by tools/vic_routes.py\n" + "\n".join(CATS), encoding="utf-8")
    (MOD / "common" / "decisions" / "tu_vic_routes_decisions.txt").write_text("# generated by tools/vic_routes.py\n" + _group_decisions(), encoding="utf-8")
    (MOD / "events" / "tu_vic_routes_events.txt").write_text("# generated by tools/vic_routes.py\nadd_namespace = tu_vic_b\nadd_namespace = tu_vic_d\n\n" + "\n".join(EVENTS), encoding="utf-8")
    (MOD / "common" / "ideas" / "tu_vic_routes_ideas.txt").write_text("# generated by tools/vic_routes.py\nideas = {\n\tcountry = {\n" + "\n".join(IDEAS) + "\n\t}\n}\n", encoding="utf-8")
    (MOD / "common" / "dynamic_modifiers" / "tu_vic_routes_dynamic_modifiers.txt").write_text("# generated by tools/vic_routes.py\n" + "\n".join(DYN), encoding="utf-8")
    (MOD / "localisation" / "korean" / "tu_vic_routes_l_korean.yml").write_bytes(("l_korean:\n # generated by tools/vic_routes.py\n" + "\n".join(LOC_KO) + "\n").encode("utf-8-sig"))
    (MOD / "localisation" / "english" / "tu_vic_routes_l_english.yml").write_bytes(("l_english:\n # generated by tools/vic_routes.py\n" + "\n".join(LOC_EN) + "\n").encode("utf-8-sig"))
    print("VIC_ROUTES effects=%d decisions=%d events=%d ideas=%d" % (len(EFFECTS), len(DECS), len(EVENTS), len(IDEAS)))
    return 0


GROUPS = {"TU_VIC_bcouncil_category": ("_b_",), "TU_VIC_dissolve_category": ("_d_",)}


def _group_decisions():
    out = []
    for cat, keys in GROUPS.items():
        body = [x for x in DECS if any(k in x.split(" = ")[0] for k in keys)]
        out.append("%s = {\n%s}\n" % (cat, "\n".join(body)))
    return "\n".join(out)


if __name__ == "__main__":
    sys.exit(main())
