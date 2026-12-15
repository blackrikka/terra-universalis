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
             "\tvisible = { has_country_flag = TU_VIC_route_duk }\n\tcost = 60\n\tdays_re_enable = 60\n\tfire_only_once = no\n\tcomplete_effect = { add_to_variable = { TU_VIC_b_stance = 8 } }\n\tai_will_do = { base = 1 modifier = { factor = 0 political_power < 90 } }")
    decision("TU_VIC_dec_b_grand_session", "대공 대회의", "Grand Session", "모든 공작을 불러 서약을 새로 한다. 모든 공작의 충성도 +4, 합의도 +5. 정치력 100, 180일마다.",
             "Summon every duke and renew the oaths. Every duke's loyalty +4, consensus +5. 100 PP, every 180 days.",
             "\tvisible = { has_country_flag = TU_VIC_route_duk }\n\tcost = 100\n\tdays_re_enable = 180\n\tfire_only_once = no\n\tcomplete_effect = {\n"
             + "".join("\t\t%s\n" % loy(d, 4) for d in DUKES) + "\t\tadd_to_variable = { TU_VIC_b_stance = 5 }\n\t}\n\tai_will_do = { base = 1 modifier = { factor = 0 political_power < 90 } }")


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
                "\t\tTU_build_civ_factory = yes\n%s%s\t}\n\tai_will_do = { base = 1 modifier = { factor = 0 political_power < 90 } }") % (
            d, d, d, d, ind, "\t\tTU_build_civ_factory = yes\n" if d in big else "",
            "".join("\t\tif = { limit = { NOT = { has_country_flag = TU_VIC_dissolved_%s } } %s }\n" % (n, loy(n, -6)) for n in ("caster", "abercorn") if n != d))
        decision("TU_VIC_dec_d_dissolve_%s" % d, "공작령 해체: %s" % KO[d], "Dissolve the Estate of %s" % EN[d],
                 "%s 공작령을 시민 자치로 넘긴다. 혁명 열기 §Y25§! 이상, 반발 §Y70§! 미만, 정치력 50. 공장 출력과 안정도, 연구 속도가 영구히 오르고 민간 공장이 선다. 열기 -20, 반발 +18. 귀족 공작의 충성도가 떨어진다. 60일에 한 곳." % KO[d],
                 "Hand the estate of %s to civic self-rule. Needs fervor §Y25§!+, reaction under §Y70§!, 50 PP. Permanently raises factory output, stability and research, and builds a civilian factory. Fervor -20, reaction +18. Noble dukes lose loyalty. One per 60 days." % EN[d],
                 body, "GFX_decision_generic_civil_support")
    decision("TU_VIC_dec_d_rally", "시민 대집회", "Great Rally", "시민 대집회를 연다. 혁명 열기 +10. 정치력 40, 45일마다.", "Hold a great rally. Fervor +10. 40 PP, every 45 days.",
             "\tvisible = { has_country_flag = TU_VIC_route_par }\n\tcost = 40\n\tdays_re_enable = 45\n\tfire_only_once = no\n\tcomplete_effect = { add_to_variable = { TU_VIC_d_fervor = 10 } }\n\tai_will_do = { base = 2 modifier = { factor = 0 political_power < 90 } }")
    decision("TU_VIC_dec_d_broadcast", "지하 방송", "Underground Broadcast", "지하 방송으로 귀족의 선전에 맞선다. 열기 +6, 반발 -8. 정치력 30, 30일마다.", "Counter noble propaganda by underground broadcast. Fervor +6, reaction -8. 30 PP, every 30 days.",
             "\tvisible = { has_country_flag = TU_VIC_route_par }\n\tcost = 30\n\tdays_re_enable = 30\n\tfire_only_once = no\n\tcomplete_effect = { add_to_variable = { TU_VIC_d_fervor = 6 } add_to_variable = { TU_VIC_d_reaction = -8 } }\n\tai_will_do = { base = 2 modifier = { factor = 0 political_power < 90 } }")
    decision("TU_VIC_dec_d_rhodes_aid", "로도스의 지원", "Aid from Rhodes Island", "로도스 아일랜드가 혁명을 돕는다. 열기 +12. 로도스가 있어야 한다. 정치력 60, 120일마다.", "Rhodes Island aids the revolution. Fervor +12. Rhodes must exist. 60 PP, every 120 days.",
             "\tvisible = { has_country_flag = TU_VIC_route_par country_exists = RHO }\n\tcost = 60\n\tdays_re_enable = 120\n\tfire_only_once = no\n\tcomplete_effect = { add_to_variable = { TU_VIC_d_fervor = 12 } }\n\tai_will_do = { base = 1 modifier = { factor = 0 political_power < 90 } }")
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


# =====================================================================  A. 아슬란의 새벽 — 왕권
def build_a(est):
    EFFECTS.append("""# 아슬란의 새벽: 처음 한 번
TU_VIC_route_init_asl = {
	set_variable = { TU_VIC_a_auth = 20 }
	set_variable = { TU_VIC_a_absorbed = 0 }
	set_variable = { TU_VIC_a_fear = 0 }
	set_variable = { TU_VIC_a_exem = 0 }
	set_variable = { TU_VIC_a_absorbed_plus = 1 }
	set_variable = { TU_VIC_a_ind = 0 }
	set_variable = { TU_VIC_a_conscr = 0 }
	add_dynamic_modifier = { modifier = TU_VIC_crown_lands }
}

# 매달: 왕권은 꾸준히 오르고(접수한 공작령이 많을수록 더), 귀족의 불안은 가라앉는다. 불안이 70을 넘으면 귀족의 음모
TU_VIC_route_monthly_asl = {
	add_to_variable = { TU_VIC_a_auth = 1 }
	if = { limit = { check_variable = { TU_VIC_a_absorbed > 2 } } add_to_variable = { TU_VIC_a_auth = 1 } }
	if = { limit = { check_variable = { TU_VIC_a_absorbed > 5 } } add_to_variable = { TU_VIC_a_auth = 1 } }
	add_to_variable = { TU_VIC_a_fear = -2 }
	clamp_variable = { var = TU_VIC_a_auth min = 0 max = 100 }
	clamp_variable = { var = TU_VIC_a_fear min = 0 max = 100 }
	clamp_variable = { var = TU_VIC_a_absorbed min = 0 max = 8 }
	if = {
		limit = { check_variable = { TU_VIC_a_fear > 69 } NOT = { has_country_flag = TU_VIC_a_plot_cd } }
		set_country_flag = { flag = TU_VIC_a_plot_cd days = 120 }
		country_event = { id = tu_vic_a.1 }
	}
	if = {
		limit = { check_variable = { TU_VIC_a_absorbed > 5 } NOT = { has_idea = TU_VIC_a_t2 } NOT = { has_country_flag = TU_VIC_a_absolutism } }
		remove_ideas = TU_VIC_a_t1
		add_ideas = TU_VIC_a_t2
	}
	else_if = {
		limit = { check_variable = { TU_VIC_a_absorbed > 2 } NOT = { has_idea = TU_VIC_a_t1 } NOT = { has_idea = TU_VIC_a_t2 } NOT = { has_country_flag = TU_VIC_a_absolutism } }
		add_ideas = TU_VIC_a_t1
	}
	# 후반 대폭발: 여섯 곳 이상 접수하고 왕권 60 이상
	if = {
		limit = { check_variable = { TU_VIC_a_absorbed > 5 } check_variable = { TU_VIC_a_auth > 59 } NOT = { has_country_flag = TU_VIC_a_absolutism } }
		set_country_flag = TU_VIC_a_absolutism
		country_event = { id = tu_vic_a.20 }
	}
}
""")
    ONMONTH.append("\tif = {\n\t\tlimit = { has_country_flag = TU_VIC_route_asl has_completed_focus = TU_VIC_a1_end }\n"
                   "\t\tif = { limit = { NOT = { has_country_flag = TU_VIC_rt_init_asl } } set_country_flag = TU_VIC_rt_init_asl TU_VIC_route_init_asl = yes }\n"
                   "\t\tTU_VIC_route_monthly_asl = yes\n\t}")
    DYN.append("""TU_VIC_crown_lands = {
	icon = GFX_modifiers_generic_military_plans
	enable = { check_variable = { TU_VIC_a_ind > 0.0001 } }

	industrial_capacity_factory = TU_VIC_a_ind
	conscription = TU_VIC_a_conscr
}
""")
    big = sorted(DUKES, key=lambda d: -est[d][1])[:3]
    for d in DUKES:
        royal = d in ("normandy", "fife")
        ind = round(est[d][1] * 0.25, 4)
        body = ("\tvisible = {\n\t\thas_country_flag = TU_VIC_route_asl\n\t\tNOT = { has_country_flag = TU_VIC_absorbed_%s }\n\t}\n"
                "\tavailable = {\n\t\tcheck_variable = { TU_VIC_a_auth > 29 }\n\t\tcheck_variable = { TU_VIC_a_fear < 70 }\n\t\tNOT = { has_country_flag = TU_VIC_a_absorb_cd }\n\t}\n"
                "\tcost = 60\n\tfire_only_once = yes\n\tcomplete_effect = {\n\t\tset_country_flag = TU_VIC_absorbed_%s\n\t\tset_country_flag = { flag = TU_VIC_a_absorb_cd days = 60 }\n"
                "\t\tadd_to_variable = { TU_VIC_a_absorbed = 1 }\n\t\tadd_to_variable = { TU_VIC_a_absorbed_plus = 1 }\n\t\tadd_to_variable = { TU_VIC_a_auth = -25 }\n\t\tadd_to_variable = { TU_VIC_a_fear = %d }\n"
                "\t\tset_variable = { TU_VIC_loyalty_%s = 100 }\n\t\tset_variable = { TU_VIC_influence_%s = 0 }\n"
                "\t\tadd_to_variable = { TU_VIC_a_ind = %.4f }\n\t\tadd_to_variable = { TU_VIC_a_conscr = 0.004 }\n\t\tadd_manpower = 15000\n"
                "\t\tTU_build_civ_factory = yes\n%s%s\t}\n\tai_will_do = { base = 1 modifier = { factor = 0 political_power < 90 } }") % (
            d, d, 4 if royal else 14, d, d, ind, "\t\tTU_build_mil_factory = yes\n" if d in big else "",
            "".join("\t\tif = { limit = { NOT = { has_country_flag = TU_VIC_absorbed_%s } } %s }\n" % (n, loy(n, -6)) for n in ("caster", "abercorn") if n != d and not royal))
        decision("TU_VIC_dec_a_absorb_%s" % d, "공작령 접수: %s" % KO[d], "Take the Estate of %s" % EN[d],
                 "%s 공작령을 왕령으로 접수한다. 왕권 §Y30§! 이상, 귀족 불안 §Y70§! 미만, 정치력 60. 왕권 -25, %s 공장 출력과 징집이 영구히 오르고 민간 공장이 선다. 60일에 한 곳." % (
                     KO[d], "왕당 공작은 불안이 조금만 오른다." if royal else "귀족 불안 +14, 귀족 공작의 충성도가 떨어진다."),
                 "Take the estate of %s into the crown lands. Needs authority §Y30§!+, noble unease under §Y70§!, 60 PP. Authority -25; permanently raises factory output and conscription and builds a civilian factory. %s One per 60 days." % (
                     EN[d], "Royalist dukes cause little unease." if royal else "Unease +14; noble dukes lose loyalty."),
                 body, "GFX_decision_generic_civil_support")
    decision("TU_VIC_dec_a_exemplars", "모범군 편성", "Muster an Exemplar Division", "모범군 사단 한 개를 수도에 세운다. 편성한 수는 접수한 공작령 수 + 1을 넘을 수 없다. 왕권 10, 정치력 80, 60일마다.",
             "Raise one Exemplar division at the capital. The total cannot exceed the number of estates taken + 1. Authority 10, 80 PP, every 60 days.",
             "\tvisible = { has_country_flag = TU_VIC_route_asl has_country_flag = TU_VIC_exemplars_unlocked }\n\tavailable = {\n\t\tcheck_variable = { TU_VIC_a_auth > 9 }\n"
             "\t\tcheck_variable = { TU_VIC_a_exem < TU_VIC_a_absorbed_plus }\n\t}\n\tcost = 80\n\tdays_re_enable = 60\n\tfire_only_once = no\n\tcomplete_effect = {\n"
             "\t\tadd_to_variable = { TU_VIC_a_auth = -10 }\n\t\tadd_to_variable = { TU_VIC_a_exem = 1 }\n\t\tset_division_template_lock = { division_template = \"TU_VIC_exemplars\" is_locked = no }\n"
             "\t\tcapital_scope = { create_unit = { division = \"division_template = \\\"TU_VIC_exemplars\\\" start_experience_factor = 0.6 start_equipment_factor = 1\" owner = VIC count = 1 } }\n\t}\n\tai_will_do = { base = 1 modifier = { factor = 0 political_power < 90 } }",
             "GFX_decision_generic_military")
    decision("TU_VIC_dec_a_court_ball", "궁정 연회", "Court Banquet", "귀족을 불러 연회를 연다. 귀족 불안 -10, 왕권 +6. 정치력 50, 45일마다.", "Invite the nobles to a banquet. Unease -10, authority +6. 50 PP, every 45 days.",
             "\tvisible = { has_country_flag = TU_VIC_route_asl }\n\tcost = 50\n\tdays_re_enable = 45\n\tfire_only_once = no\n\tcomplete_effect = { add_to_variable = { TU_VIC_a_fear = -10 } add_to_variable = { TU_VIC_a_auth = 6 } }\n\tai_will_do = { base = 2 modifier = { factor = 0 political_power < 90 } }")
    decision("TU_VIC_dec_a_progress", "왕령 순행", "Royal Progress", "왕이 영지를 순행한다. 왕권 +10, 안정도 +1%. 정치력 60, 90일마다.", "The king tours the estates. Authority +10, stability +1%. 60 PP, every 90 days.",
             "\tvisible = { has_country_flag = TU_VIC_route_asl }\n\tcost = 60\n\tdays_re_enable = 90\n\tfire_only_once = no\n\tcomplete_effect = { add_to_variable = { TU_VIC_a_auth = 10 } add_stability = 0.01 }\n\tai_will_do = { base = 2 modifier = { factor = 0 political_power < 90 } }")
    event("tu_vic_a.1", "귀족의 음모", "A Noble Plot", "공작령을 잇달아 접수하자 귀족들이 글래스고 밖에서 모의를 시작했다.", "Dukes have begun to plot outside Glasgow as estate after estate is taken.", [
        ("a", "음모를 짓밟는다.", "Crush the plot.", ["add_to_variable = { TU_VIC_a_fear = -25 }", "add_to_variable = { TU_VIC_a_auth = -10 }", "add_stability = -0.03", "army_experience = 30"], "", 10),
        ("b", "귀족을 회유한다.", "Placate the nobles.", ["add_to_variable = { TU_VIC_a_fear = -35 }", "add_political_power = -60"] + [
            "if = { limit = { NOT = { has_country_flag = TU_VIC_absorbed_%s } } %s }" % (d, loy(d, 8)) for d in ("caster", "abercorn")], "", 10)])
    event("tu_vic_a.20", "절대 왕정", "Absolute Monarchy", "여섯 곳이 넘는 공작령이 왕령이 되었다. 아슬란의 이름 아래 왕권은 의심할 수 없다. 남은 공작들은 신하의 예를 올린다. 모범군이 전국에서 모여든다.",
          "More than six estates are now crown lands. Under Aslan's name the royal authority is beyond doubt. The remaining dukes kneel as vassals. The Exemplars gather from every corner of the realm.", [
              ("a", "왕이 곧 나라다.", "The king is the realm.", [
                  "remove_ideas = TU_VIC_a_t1", "remove_ideas = TU_VIC_a_t2", "add_ideas = TU_VIC_absolutism",
                  "TU_build_mil_factory = yes", "TU_build_mil_factory = yes", "TU_build_mil_factory = yes", "TU_build_civ_factory = yes", "TU_build_civ_factory = yes", "TU_build_civ_factory = yes",
                  "add_manpower = 100000", "army_experience = 150", "add_political_power = 250", "add_stability = 0.12", "set_country_flag = TU_VIC_exemplars_unlocked",
                  "set_division_template_lock = { division_template = \"TU_VIC_exemplars\" is_locked = no }",
                  "capital_scope = { create_unit = { division = \"division_template = \\\"TU_VIC_exemplars\\\" start_experience_factor = 0.7 start_equipment_factor = 1\" owner = VIC count = 4 } }"] + [loy(d, 20) for d in DUKES], "", 10)])
    idea("TU_VIC_a_t1", "왕령의 확대 (초기)", "Growing Crown Lands (Early)", "세 곳 이상이 왕령이 됐다. 정치력 +8%, 징집 +1%, 전쟁 지지 +3%.", "Three or more estates are crown lands. Political power +8%, conscription +1%, war support +3%.",
         ["political_power_gain = 0.08", "conscription = 0.01", "war_support_factor = 0.03"])
    idea("TU_VIC_a_t2", "왕령의 확대 (확산)", "Growing Crown Lands (Spreading)", "여섯 곳 가까이가 왕령이다. 정치력 +12%, 징집 +2%, 전쟁 지지 +6%, 공격력 +5%.", "Nearly six estates are crown lands. Political power +12%, conscription +2%, war support +6%, attack +5%.",
         ["political_power_gain = 0.12", "conscription = 0.02", "war_support_factor = 0.06", "army_attack_factor = 0.05"])
    idea("TU_VIC_absolutism", "절대 왕정", "Absolute Monarchy", "왕이 곧 나라다. 징집 +5%, 전쟁 지지 +15%, 공격·방어력 +15%, 공장 출력 +15%, 경험치 +30%, 정치력 +20%, 안정도 +12%.",
         "The king is the realm. Conscription +5%, war support +15%, attack and defence +15%, factory output +15%, experience +30%, political power +20%, stability +12%.",
         ["conscription = 0.05", "war_support_factor = 0.15", "army_attack_factor = 0.15", "army_defence_factor = 0.15", "industrial_capacity_factory = 0.15",
          "experience_gain_army_factor = 0.30", "political_power_gain = 0.20", "stability_factor = 0.12"])
    category("TU_VIC_acourt_category", "왕권과 왕령", "Crown and Crown Lands",
             "아슬란의 왕권과 왕령의 현황입니다. 왕권 §Y30§! 이상이어야 공작령을 접수할 수 있고, 귀족 불안이 §Y70§!을 넘으면 음모가 터집니다. 여섯 곳을 접수하고 왕권 §Y60§!이면 절대 왕정이 섭니다.",
             "Status of Aslan's authority and the crown lands. Taking an estate needs authority §Y30§!+, and noble unease above §Y70§! sparks a plot. Take six and hold authority §Y60§! for Absolute Monarchy.", "asl", 94)


# =====================================================================  C. 자줏빛 불꽃 — 격앙
def build_c(est):
    EFFECTS.append("""# 자줏빛 불꽃: 처음 한 번
TU_VIC_route_init_drc = {
	set_variable = { TU_VIC_c_fervor = 20 }
	set_variable = { TU_VIC_c_purged = 0 }
	set_variable = { TU_VIC_c_att = 0 }
	set_variable = { TU_VIC_c_exp = 0 }
	set_variable = { TU_VIC_c_stab = 0 }
	set_variable = { TU_VIC_c_ind = 0 }
	set_variable = { TU_VIC_c_conscr = 0 }
	add_dynamic_modifier = { modifier = TU_VIC_flame_fervor }
}

# 매달: 전쟁 중이면 격앙도가 오르고 평화로우면 식는다. 격앙도가 모디파이어(공격력, 경험치, 안정도)로 바뀐다
TU_VIC_route_monthly_drc = {
	if = { limit = { has_war = yes } add_to_variable = { TU_VIC_c_fervor = 3 } }
	else = { add_to_variable = { TU_VIC_c_fervor = -2 } }
	if = { limit = { has_character = TU_VIC_reed_leader } add_to_variable = { TU_VIC_c_fervor = 1 } }
	clamp_variable = { var = TU_VIC_c_fervor min = 0 max = 100 }
	clamp_variable = { var = TU_VIC_c_purged min = 0 max = 6 }
	set_variable = { TU_VIC_c_att = TU_VIC_c_fervor }
	multiply_variable = { TU_VIC_c_att = 0.0015 }
	set_variable = { TU_VIC_c_exp = TU_VIC_c_fervor }
	multiply_variable = { TU_VIC_c_exp = 0.002 }
	set_variable = { TU_VIC_c_stab = 0 }
	if = {
		limit = { check_variable = { TU_VIC_c_fervor > 60 } }
		set_variable = { TU_VIC_c_stab = TU_VIC_c_fervor }
		subtract_from_variable = { TU_VIC_c_stab = 60 }
		multiply_variable = { TU_VIC_c_stab = -0.002 }
	}
	# 군부의 압박: 격앙도가 90을 넘으면
	if = {
		limit = { check_variable = { TU_VIC_c_fervor > 89 } NOT = { has_country_flag = TU_VIC_c_pressure_cd } }
		set_country_flag = { flag = TU_VIC_c_pressure_cd days = 150 }
		country_event = { id = tu_vic_c.1 }
	}
	if = {
		limit = { check_variable = { TU_VIC_c_purged > 3 } NOT = { has_idea = TU_VIC_c_t2 } NOT = { has_country_flag = TU_VIC_c_dawn } }
		remove_ideas = TU_VIC_c_t1
		add_ideas = TU_VIC_c_t2
	}
	else_if = {
		limit = { check_variable = { TU_VIC_c_purged > 1 } NOT = { has_idea = TU_VIC_c_t1 } NOT = { has_idea = TU_VIC_c_t2 } NOT = { has_country_flag = TU_VIC_c_dawn } }
		add_ideas = TU_VIC_c_t1
	}
	# 후반 대폭발: 숙청 4건 이상 + 격앙도 70 이상
	if = {
		limit = { check_variable = { TU_VIC_c_purged > 3 } check_variable = { TU_VIC_c_fervor > 69 } NOT = { has_country_flag = TU_VIC_c_dawn } }
		set_country_flag = TU_VIC_c_dawn
		country_event = { id = tu_vic_c.20 }
	}
}
""")
    ONMONTH.append("\tif = {\n\t\tlimit = { has_country_flag = TU_VIC_route_drc has_completed_focus = TU_VIC_a1_end }\n"
                   "\t\tif = { limit = { NOT = { has_country_flag = TU_VIC_rt_init_drc } } set_country_flag = TU_VIC_rt_init_drc TU_VIC_route_init_drc = yes }\n"
                   "\t\tTU_VIC_route_monthly_drc = yes\n\t}")
    DYN.append("""TU_VIC_flame_fervor = {
	icon = GFX_modifiers_generic_military_plans
	enable = { check_variable = { TU_VIC_c_fervor > 0.5 } }

	army_attack_factor = TU_VIC_c_att
	experience_gain_army_factor = TU_VIC_c_exp
	stability_factor = TU_VIC_c_stab
	industrial_capacity_factory = TU_VIC_c_ind
	conscription = TU_VIC_c_conscr
}
""")
    purgeable = [d for d in DUKES if d not in ("wellington", "windermere")]
    for d in purgeable:
        ind = round(est[d][1] * 0.20, 4)
        body = ("\tvisible = {\n\t\thas_country_flag = TU_VIC_route_drc\n\t\tNOT = { has_country_flag = TU_VIC_purged_%s }\n\t}\n"
                "\tavailable = {\n\t\tcheck_variable = { TU_VIC_c_fervor > 39 }\n\t\tNOT = { has_country_flag = TU_VIC_c_purge_cd }\n\t}\n"
                "\tcost = 60\n\tfire_only_once = yes\n\tcomplete_effect = {\n\t\tset_country_flag = TU_VIC_purged_%s\n\t\tset_country_flag = { flag = TU_VIC_c_purge_cd days = 60 }\n"
                "\t\tadd_to_variable = { TU_VIC_c_purged = 1 }\n\t\tadd_to_variable = { TU_VIC_c_fervor = -10 }\n"
                "\t\tset_variable = { TU_VIC_loyalty_%s = 100 }\n\t\tset_variable = { TU_VIC_influence_%s = 0 }\n"
                "\t\tadd_to_variable = { TU_VIC_c_ind = %.4f }\n\t\tadd_to_variable = { TU_VIC_c_conscr = 0.005 }\n"
                "\t\tadd_manpower = 25000\n\t\tarmy_experience = 25\n\t\tadd_stability = -0.02\n\t\tTU_build_mil_factory = yes\n\t}\n\tai_will_do = { base = 1 modifier = { factor = 0 political_power < 90 } }") % (d, d, d, d, ind)
        decision("TU_VIC_dec_c_purge_%s" % d, "공작 숙청: %s" % KO[d], "Purge Duke %s" % EN[d],
                 "%s 공작의 영지를 군정 구역으로 바꾼다. 격앙도 §Y40§! 이상, 정치력 60. 영지 공장은 군수 중심이 되어 영구히 출력이 오르고 징집이 늘며 군수 공장이 선다. 격앙도 -10, 안정도 -2%%. 60일에 한 곳. (웰링턴·윈더미어는 군부라 대상이 아니다.)" % KO[d],
                 "Turn the estate of Duke %s into a martial district. Needs fervor §Y40§!+, 60 PP. The estate's factories shift to munitions, permanently raising output and conscription and building a military factory. Fervor -10, stability -2%%. One per 60 days. (Wellington and Windermere are the army and cannot be purged.)" % EN[d],
                 body, "GFX_decision_generic_civil_support")
    decision("TU_VIC_dec_c_flame_rite", "불꽃 의식", "Flame Rite", "불꽃 의식을 연다. 격앙도 +8, 전쟁 지지 +2%. 정치력 40, 45일마다.", "Hold a flame rite. Fervor +8, war support +2%. 40 PP, every 45 days.",
             "\tvisible = { has_country_flag = TU_VIC_route_drc }\n\tcost = 40\n\tdays_re_enable = 45\n\tfire_only_once = no\n\tcomplete_effect = { add_to_variable = { TU_VIC_c_fervor = 8 } add_war_support = 0.02 }\n\tai_will_do = { base = 2 modifier = { factor = 0 political_power < 90 } }")
    decision("TU_VIC_dec_c_requisition", "타라 징발", "Tara Requisition", "타라에서 장정을 징발한다. 인력 20000, 격앙도 +4. 정치력 50, 90일마다.", "Requisition men from Tara. 20000 manpower, fervor +4. 50 PP, every 90 days.",
             "\tvisible = { has_country_flag = TU_VIC_route_drc }\n\tcost = 50\n\tdays_re_enable = 90\n\tfire_only_once = no\n\tcomplete_effect = { add_manpower = 20000 add_to_variable = { TU_VIC_c_fervor = 4 } }\n\tai_will_do = { base = 1 modifier = { factor = 0 political_power < 90 } }")
    decision("TU_VIC_dec_c_martial_law", "군정 포고", "Martial Decree", "불꽃을 잠시 가라앉힌다. 격앙도 -15, 안정도 +3%. 정치력 40, 120일마다.", "Cool the flame for a while. Fervor -15, stability +3%. 40 PP, every 120 days.",
             "\tvisible = { has_country_flag = TU_VIC_route_drc }\n\tcost = 40\n\tdays_re_enable = 120\n\tfire_only_once = no\n\tcomplete_effect = { add_to_variable = { TU_VIC_c_fervor = -15 } add_stability = 0.03 }\n\tai_will_do = { base = 1 modifier = { factor = 0 political_power < 90 } }")
    event("tu_vic_c.1", "군부의 압박", "Pressure from the Army", "격앙이 가라앉지 않는다. 군부는 더 큰 전쟁을 요구하고, 영지에서는 징발에 지친 목소리가 나온다.",
          "The fervor will not subside. The army demands a larger war while the estates grow weary of requisitions.", [
              ("a", "불꽃을 키운다.", "Fan the flame.", ["add_war_support = 0.08", "army_experience = 40", "add_stability = -0.04", "add_to_variable = { TU_VIC_c_fervor = 3 }"], "", 10),
              ("b", "열기를 식힌다.", "Cool it down.", ["add_to_variable = { TU_VIC_c_fervor = -25 }", "add_stability = 0.03", "add_political_power = -50"], "", 10)])
    event("tu_vic_c.20", "자줏빛 새벽", "The Purple Dawn", "공작들의 영지는 군정 아래 통합되었고 불꽃은 정점에 이르렀다. 자줏빛 새벽이 밝는다. 타라의 불꽃이 전선 전체를 달군다.",
          "The estates are united under martial law and the flame is at its peak. The purple dawn breaks. Tara's fire heats the entire front.", [
              ("a", "불꽃이 새벽을 밝힌다.", "The flame lights the dawn.", [
                  "remove_ideas = TU_VIC_c_t1", "remove_ideas = TU_VIC_c_t2", "add_ideas = TU_VIC_purple_dawn",
                  "TU_build_mil_factory = yes", "TU_build_mil_factory = yes", "TU_build_mil_factory = yes", "TU_build_mil_factory = yes", "TU_build_civ_factory = yes", "TU_build_civ_factory = yes",
                  "add_manpower = 120000", "army_experience = 150", "add_political_power = 200", "add_war_support = 0.15",
                  "if = { limit = { has_character = TU_VIC_reed_leader } army_experience = 100 add_war_support = 0.10 add_stability = 0.05 }",
                  "capital_scope = { create_unit = { division = \"division_template = \\\"TU_VIC_windermere_bc\\\" start_experience_factor = 0.7 start_equipment_factor = 1\" owner = VIC count = 4 } }",
                  "capital_scope = { create_unit = { division = \"division_template = \\\"TU_VIC_wellington_ls\\\" start_experience_factor = 0.7 start_equipment_factor = 1\" owner = VIC count = 2 } }",
                  "set_country_flag = TU_VIC_dread_ready", loy("wellington", 20), loy("windermere", 20)], "", 10)])
    idea("TU_VIC_c_t1", "불꽃의 군정 (초기)", "Flame Martial Rule (Early)", "두 곳 이상이 군정 구역이 됐다. 징집 +1%, 공격력 +3%.", "Two or more estates are martial districts. Conscription +1%, attack +3%.",
         ["conscription = 0.01", "army_attack_factor = 0.03"])
    idea("TU_VIC_c_t2", "불꽃의 군정 (확산)", "Flame Martial Rule (Spreading)", "네 곳 가까이가 군정 구역이다. 징집 +2%, 공격력 +6%, 경험치 +10%.", "Nearly four estates are martial districts. Conscription +2%, attack +6%, experience +10%.",
         ["conscription = 0.02", "army_attack_factor = 0.06", "experience_gain_army_factor = 0.10"])
    idea("TU_VIC_purple_dawn", "자줏빛 새벽", "The Purple Dawn", "불꽃이 전선을 달군다. 공격력 +25%, 방어력 +15%, 경험치 +40%, 징집 +6%, 공장 출력 +15%, 전쟁 지지 +20%, 건설 속도 +15%.",
         "Flame heats the front. Attack +25%, defence +15%, experience +40%, conscription +6%, factory output +15%, war support +20%, construction +15%.",
         ["army_attack_factor = 0.25", "army_defence_factor = 0.15", "experience_gain_army_factor = 0.40", "conscription = 0.06", "industrial_capacity_factory = 0.15",
          "war_support_factor = 0.20", "production_speed_buildings_factor = 0.15"])
    category("TU_VIC_flame_category", "불꽃의 격앙", "Fervor of the Flame",
             "자줏빛 불꽃의 격앙도 현황입니다. 전쟁 중에는 매달 오르고 평화로우면 식습니다. 격앙도에 따라 공격력과 경험치가 오르고, §Y60§!을 넘으면 안정도가 깎입니다. 공작 네 명을 숙청하고 격앙도 §Y70§!이면 자줏빛 새벽이 밝습니다.",
             "Status of the purple flame's fervor. It rises monthly in war and fades in peace. Fervor raises attack and experience, and above §Y60§! it costs stability. Purge four dukes and hold fervor §Y70§! for the Purple Dawn.", "drc", 93)


# =====================================================================  E. 살카즈의 용광로 — 할당량
def build_e():
    EFFECTS.append("""# 살카즈의 용광로: 처음 한 번
TU_VIC_route_init_kzd = {
	set_variable = { TU_VIC_e_debt = 20 }
	set_variable = { TU_VIC_e_resist = 5 }
	set_variable = { TU_VIC_e_ind = 0 }
	set_variable = { TU_VIC_e_stab = 0 }
	add_dynamic_modifier = { modifier = TU_VIC_crucible_toll }
}

# 매달: 카즈델의 공납 요구가 밀린다 (테레시스는 더 가혹하고 고해신부는 덜 가혹하다). 밀린 공납이 클수록 공장 출력과 안정도가 깎인다
TU_VIC_route_monthly_kzd = {
	add_to_variable = { TU_VIC_e_debt = 6 }
	if = { limit = { has_country_leader = { character = TU_VIC_theresis_leader ruling_only = yes } } add_to_variable = { TU_VIC_e_debt = 4 } }
	if = { limit = { has_country_leader = { character = TU_VIC_confessor_leader ruling_only = yes } } add_to_variable = { TU_VIC_e_resist = 1 } }
	# 조용히 바치고 있으면 저항이 은밀히 자란다. 가혹하게 눌리면 꺾인다
	if = { limit = { check_variable = { TU_VIC_e_debt < 30 } } add_to_variable = { TU_VIC_e_resist = 2 } }
	if = { limit = { check_variable = { TU_VIC_e_debt > 60 } } add_to_variable = { TU_VIC_e_resist = -1 } }
	clamp_variable = { var = TU_VIC_e_debt min = 0 max = 100 }
	clamp_variable = { var = TU_VIC_e_resist min = 0 max = 100 }
	set_variable = { TU_VIC_e_ind = 0 }
	set_variable = { TU_VIC_e_stab = 0 }
	if = {
		limit = { check_variable = { TU_VIC_e_debt > 40 } }
		set_variable = { TU_VIC_e_ind = TU_VIC_e_debt }
		subtract_from_variable = { TU_VIC_e_ind = 40 }
		multiply_variable = { TU_VIC_e_ind = -0.0025 }
		set_variable = { TU_VIC_e_stab = TU_VIC_e_ind }
		multiply_variable = { TU_VIC_e_stab = 0.6 }
	}
	if = {
		limit = { check_variable = { TU_VIC_e_debt > 60 } NOT = { has_country_flag = TU_VIC_e_punish_cd } }
		set_country_flag = { flag = TU_VIC_e_punish_cd days = 90 }
		country_event = { id = tu_vic_e.1 }
	}
	if = {
		limit = { check_variable = { TU_VIC_e_resist > 65 } NOT = { has_idea = TU_VIC_e_t2 } }
		remove_ideas = TU_VIC_e_t1
		add_ideas = TU_VIC_e_t2
	}
	else_if = {
		limit = { check_variable = { TU_VIC_e_resist > 40 } NOT = { has_idea = TU_VIC_e_t1 } NOT = { has_idea = TU_VIC_e_t2 } }
		add_ideas = TU_VIC_e_t1
	}
	# 후반 대폭발: 저항 80 이상 + 밀린 공납 50 미만이면 용광로가 터진다
	if = {
		limit = { check_variable = { TU_VIC_e_resist > 79 } check_variable = { TU_VIC_e_debt < 50 } NOT = { has_country_flag = TU_VIC_e_payoff } }
		set_country_flag = TU_VIC_e_payoff
		country_event = { id = tu_vic_e.20 }
	}
}
""")
    ONMONTH.append("\tif = {\n\t\tlimit = { has_country_flag = TU_VIC_route_kzd has_country_flag = TU_VIC_kz_signed NOT = { has_country_flag = TU_VIC_e_done } }\n"
                   "\t\tif = { limit = { NOT = { has_country_flag = TU_VIC_rt_init_kzd } } set_country_flag = TU_VIC_rt_init_kzd TU_VIC_route_init_kzd = yes }\n"
                   "\t\tTU_VIC_route_monthly_kzd = yes\n\t}")
    DYN.append("""TU_VIC_crucible_toll = {
	icon = GFX_modifiers_generic_military_plans
	enable = { check_variable = { TU_VIC_e_ind < -0.0001 } }

	industrial_capacity_factory = TU_VIC_e_ind
	stability_factor = TU_VIC_e_stab
}
""")
    vis = "\tvisible = { has_country_flag = TU_VIC_route_kzd NOT = { has_country_flag = TU_VIC_e_done } }\n"
    decision("TU_VIC_dec_e_pay", "공납 납부", "Pay the Tribute", "밀린 공납을 바친다. 밀린 공납 -30, 저항 +4, 모든 공작의 충성도 +2(몫을 나눠 갖는다). 정치력 40, 30일마다.",
             "Pay the overdue tribute. Overdue tribute -30, resistance +4, every duke's loyalty +2 (they share the spoils). 40 PP, every 30 days.",
             vis + "\tcost = 40\n\tdays_re_enable = 30\n\tfire_only_once = no\n\tcomplete_effect = {\n\t\tadd_to_variable = { TU_VIC_e_debt = -30 }\n\t\tadd_to_variable = { TU_VIC_e_resist = 4 }\n"
             + "".join("\t\t%s\n" % loy(d, 2) for d in DUKES) + "\t}\n\tai_will_do = { base = 3 modifier = { factor = 0 political_power < 90 } }")
    decision("TU_VIC_dec_e_bribe", "총독부 뇌물", "Bribe the Governorate", "총독부 관리에게 뇌물을 바친다. 밀린 공납 -15, 저항 -3. 정치력 60, 60일마다.",
             "Bribe governorate officials. Overdue tribute -15, resistance -3. 60 PP, every 60 days.",
             vis + "\tcost = 60\n\tdays_re_enable = 60\n\tfire_only_once = no\n\tcomplete_effect = { add_to_variable = { TU_VIC_e_debt = -15 } add_to_variable = { TU_VIC_e_resist = -3 } }\n\tai_will_do = { base = 1 modifier = { factor = 0 political_power < 90 } }")
    decision("TU_VIC_dec_e_network", "지하 저항망 확장", "Expand the Underground Network", "저항망을 넓힌다. 저항 +10, 밀린 공납 +6(카즈델의 의심). 정치력 50, 60일마다.",
             "Widen the underground network. Resistance +10, overdue tribute +6 (Kazdel grows suspicious). 50 PP, every 60 days.",
             vis + "\tcost = 50\n\tdays_re_enable = 60\n\tfire_only_once = no\n\tcomplete_effect = { add_to_variable = { TU_VIC_e_resist = 10 } add_to_variable = { TU_VIC_e_debt = 6 } }\n\tai_will_do = { base = 2 modifier = { factor = 0 political_power < 90 } }")
    decision("TU_VIC_dec_e_sabotage", "용광로 태업", "Sabotage the Crucible", "용광로 가동을 일부러 늦춘다. 밀린 공납 +12, 저항 +8, 안정도 -1%. 120일마다.",
             "Deliberately slow the crucible. Overdue tribute +12, resistance +8, stability -1%. Every 120 days.",
             vis + "\tavailable = { check_variable = { TU_VIC_e_resist > 29 } }\n\tdays_re_enable = 120\n\tfire_only_once = no\n\tcomplete_effect = { add_to_variable = { TU_VIC_e_debt = 12 } add_to_variable = { TU_VIC_e_resist = 8 } add_stability = -0.01 }\n\tai_will_do = { base = 1 modifier = { factor = 0 political_power < 90 } }")
    event("tu_vic_e.1", "카즈델의 징벌", "Kazdel's Punishment", "공납이 너무 오래 밀렸다. 카즈델의 징수관이 공장에 들이닥쳤다.",
          "The tribute has gone unpaid too long. Kazdel's collectors have descended on the factories.", [
              ("a", "즉시 바친다.", "Pay at once.", ["add_to_variable = { TU_VIC_e_debt = -40 }", "add_political_power = -60"], "", 15),
              ("b", "맞선다.", "Defy them.", ["add_to_variable = { TU_VIC_e_resist = 12 }", "add_to_variable = { TU_VIC_e_debt = 10 }", "add_stability = -0.05", "army_experience = 30"], "", 5)])
    event("tu_vic_e.20", "용광로가 터지다", "The Crucible Bursts", "오래 눌려 있던 저항이 마침내 터졌다. 공납은 가볍고 저항은 뜨겁다. 용광로의 불꽃은 이제 카즈델이 아니라 빅토리아의 것이다.",
          "The long-suppressed resistance has burst at last. The tribute is light and the resistance hot. The crucible's fire now belongs to Victoria, not Kazdel.", [
              ("a", "독립한다.", "Break free.", [
                  "if = { limit = { is_subject_of = KZD } KZD = { end_puppet = VIC } }", "set_country_flag = TU_VIC_e_done", "remove_ideas = TU_VIC_kz_extortion", "remove_ideas = TU_VIC_e_t1", "remove_ideas = TU_VIC_e_t2",
                  "add_ideas = TU_VIC_crucible_free", "TU_build_mil_factory = yes", "TU_build_mil_factory = yes", "TU_build_mil_factory = yes", "TU_build_civ_factory = yes", "TU_build_civ_factory = yes", "TU_build_civ_factory = yes",
                  "add_manpower = 120000", "army_experience = 150", "add_political_power = 200", "add_stability = 0.15", "add_war_support = 0.15"], "", 10),
              ("b", "용광로의 주인이 된다.", "Become master of the crucible.", [
                  "set_country_flag = TU_VIC_e_done", "remove_ideas = TU_VIC_kz_extortion", "remove_ideas = TU_VIC_e_t1", "remove_ideas = TU_VIC_e_t2",
                  "add_ideas = TU_VIC_crucible_master", "TU_build_civ_factory = yes", "TU_build_civ_factory = yes", "TU_build_civ_factory = yes", "TU_build_civ_factory = yes", "TU_build_civ_factory = yes",
                  "TU_build_mil_factory = yes", "TU_build_mil_factory = yes", "add_political_power = 300", "add_tech_bonus = { name = TU_VIC_e_master bonus = 1.0 uses = 3 category = industry }",
                  "add_stability = 0.10"], "", 5)])
    idea("TU_VIC_e_t1", "저항의 불씨", "Embers of Resistance", "저항이 자라고 있다. 징집 +1%, 전쟁 지지 +4%.", "Resistance is growing. Conscription +1%, war support +4%.", ["conscription = 0.01", "war_support_factor = 0.04"])
    idea("TU_VIC_e_t2", "저항의 불꽃", "Flame of Resistance", "저항이 타오른다. 징집 +2%, 공격력 +5%, 전쟁 지지 +6%.", "Resistance burns. Conscription +2%, attack +5%, war support +6%.", ["conscription = 0.02", "army_attack_factor = 0.05", "war_support_factor = 0.06"])
    idea("TU_VIC_crucible_free", "자유로운 용광로", "The Free Crucible", "용광로의 불꽃은 이제 빅토리아의 것이다. 공장 출력 +25%, 건설 속도 +25%, 징집 +4%, 전쟁 지지 +15%, 안정도 +12%, 경험치 +25%.",
         "The crucible's fire is Victoria's. Factory output +25%, construction +25%, conscription +4%, war support +15%, stability +12%, experience +25%.",
         ["industrial_capacity_factory = 0.25", "production_speed_buildings_factor = 0.25", "conscription = 0.04", "war_support_factor = 0.15", "stability_factor = 0.12", "experience_gain_army_factor = 0.25"])
    idea("TU_VIC_crucible_master", "용광로의 주인", "Master of the Crucible", "카즈델의 보호 아래 용광로를 손에 넣었다. 공장 출력 +30%, 건설 속도 +30%, 연구 속도 +15%, 정치력 +20%, 안정도 +8%.",
         "Under Kazdel's protection the crucible is yours. Factory output +30%, construction +30%, research +15%, political power +20%, stability +8%.",
         ["industrial_capacity_factory = 0.30", "production_speed_buildings_factor = 0.30", "research_speed_factor = 0.15", "political_power_gain = 0.20", "stability_factor = 0.08"])
    category("TU_VIC_crucible_category", "용광로의 공납", "Tribute of the Crucible",
             "카즈델이 매달 요구하는 공납의 현황입니다. 밀린 공납이 §Y40§!을 넘으면 공장 출력과 안정도가 깎이고 §R60§!을 넘으면 징수관이 들이닥칩니다. 조용히 바치면 저항이 자랍니다. 저항 §Y80§!에 밀린 공납 §Y50§! 미만이면 용광로가 터집니다.",
             "Status of the tribute Kazdel demands each month. Overdue tribute above §Y40§! cuts factory output and stability; above §R60§! the collectors arrive. Paying quietly grows the resistance. Resistance §Y80§! with overdue tribute under §Y50§! bursts the crucible.", "kzd", 92)


def main():
    est = vic_dukes.estates()
    build_b()
    build_d(est)
    build_a(est)
    build_c(est)
    build_e()
    (MOD / "common" / "scripted_effects" / "tu_vic_routes_effects.txt").write_text("# generated by tools/vic_routes.py\n" + "\n".join(EFFECTS), encoding="utf-8")
    (MOD / "common" / "on_actions" / "tu_vic_routes_on_actions.txt").write_text(
        "# generated by tools/vic_routes.py\non_actions = {\n\ton_monthly = {\n\t\teffect = {\n\t\t\tif = {\n\t\t\t\tlimit = { original_tag = VIC }\n"
        + "\n".join("\t\t" + l.replace("\n", "\n\t\t") for l in ONMONTH) + "\n\t\t\t}\n\t\t}\n\t}\n}\n", encoding="utf-8")
    (MOD / "common" / "decisions" / "categories" / "tu_vic_routes_categories.txt").write_text("# generated by tools/vic_routes.py\n" + "\n".join(CATS), encoding="utf-8")
    (MOD / "common" / "decisions" / "tu_vic_routes_decisions.txt").write_text("# generated by tools/vic_routes.py\n" + _group_decisions(), encoding="utf-8")
    (MOD / "events" / "tu_vic_routes_events.txt").write_text("# generated by tools/vic_routes.py\nadd_namespace = tu_vic_b\nadd_namespace = tu_vic_d\nadd_namespace = tu_vic_a\nadd_namespace = tu_vic_c\nadd_namespace = tu_vic_e\n\n" + "\n".join(EVENTS), encoding="utf-8")
    (MOD / "common" / "ideas" / "tu_vic_routes_ideas.txt").write_text("# generated by tools/vic_routes.py\nideas = {\n\tcountry = {\n" + "\n".join(IDEAS) + "\n\t}\n}\n", encoding="utf-8")
    (MOD / "common" / "dynamic_modifiers" / "tu_vic_routes_dynamic_modifiers.txt").write_text("# generated by tools/vic_routes.py\n" + "\n".join(DYN), encoding="utf-8")
    (MOD / "localisation" / "korean" / "tu_vic_routes_l_korean.yml").write_bytes(("l_korean:\n # generated by tools/vic_routes.py\n" + "\n".join(LOC_KO) + "\n").encode("utf-8-sig"))
    (MOD / "localisation" / "english" / "tu_vic_routes_l_english.yml").write_bytes(("l_english:\n # generated by tools/vic_routes.py\n" + "\n".join(LOC_EN) + "\n").encode("utf-8-sig"))
    print("VIC_ROUTES effects=%d decisions=%d events=%d ideas=%d" % (len(EFFECTS), len(DECS), len(EVENTS), len(IDEAS)))
    return 0


GROUPS = {"TU_VIC_bcouncil_category": ("_dec_b_",), "TU_VIC_dissolve_category": ("_dec_d_",), "TU_VIC_acourt_category": ("_dec_a_",), "TU_VIC_flame_category": ("_dec_c_",), "TU_VIC_crucible_category": ("_dec_e_",)}


def _group_decisions():
    out = []
    for cat, keys in GROUPS.items():
        body = [x for x in DECS if any(k in x.split(" = ")[0] for k in keys)]
        out.append("%s = {\n%s}\n" % (cat, "\n".join(body)))
    return "\n".join(out)


if __name__ == "__main__":
    sys.exit(main())
