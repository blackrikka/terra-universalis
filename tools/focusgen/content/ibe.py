#!/usr/bin/env python3
"""이베리아(IBE) 고유 콘텐츠 (사양서 17).

장치
  1. 바다의 위협 TU_IBE_threat (0~100, 시작 30): 매달 +4 와 심해교단 세력에 따른 가산(+1~5), 온전한 등대 하나마다 -1. 70 이상이면
     이베리아 본토 해안이 매달 침식된다 (사양서 82). 낮게 눌러 두면 압력이 쌓여 대해일이 온다 (사양서 81). 해안 감시·정화 작전 디시전과 중점으로 낮춘다.
  2. 등대 복원 TU_IBE_lighthouses (0~5): 디시전으로 하나씩 복원 (기반시설 + 위협 감소).
  3. (세력 균형 "심판소 대 왕관"은 사양서 34에서 삭제)
정치 결말 셋 (서로 배타): 심판관의 나라(심판소 2단계) / 왕관의 부활(왕관 2단계) / 바다와의 화해(위협 20 이하 + 어비셜 헌터스 접촉).

실행: python -I tools/focusgen/content/ibe.py && python -I tools/focusgen/merge_focus.py --tag IBE
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from content_lib import Country  # noqa: E402

C = Country("IBE", "이베리아", "Iberia")
f = C.f
BOP = "TU_IBE_bop"
MAXV = {"threat": 100, "lighthouses": 5, "cult": 100}
MINV = {"cult": 10}     # 심해교단은 없앨 수 없다 (사양서 62)
NAMES = {"threat": ("§R바다의 위협§!", "§RSea Threat§!"), "cult": ("§R심해교단 세력§!", "§RDeep Sea Cult§!"), "lighthouses": ("§Y복원한 등대§!", "§YLighthouses Restored§!")}


def V(var, n):
    name = "TU_IBE_%s_%s%d" % (var, "m" if n < 0 else "", abs(n))
    if not any(e.startswith(name + " =") for e in C.effects):
        C.effects.append("""%s = {
	custom_effect_tooltip = %s_tt
	hidden_effect = {
		add_to_variable = { TU_IBE_%s = %d }
		clamp_variable = { var = TU_IBE_%s min = %d max = %d }
	}
}""" % (name, name, var, n, var, MINV.get(var, 0), MAXV[var]))
        ko, en = NAMES[var]
        C.loc(name + "_tt", "%s %s%d" % (ko, "+" if n > 0 else "", n), "%s %s%d" % (en, "+" if n > 0 else "", n))
    return "%s = yes" % name


def THR(n):
    return V("threat", n)


def CULT(n):
    return V("cult", n)


def AT_LEAST(var, n):
    return "check_variable = { TU_IBE_%s > %d }" % (var, n - 1)


def AT_MOST(var, n):
    return "check_variable = { TU_IBE_%s < %d }" % (var, n + 1)


def INQ(v):   # 세력 균형 삭제 (사양서 34): 효과 없음
    return ""


def CROWN(v):
    return ""


def FLAG(x):
    return "set_country_flag = TU_IBE_%s" % x


def HAS(x):
    return "has_country_flag = TU_IBE_%s" % x


def EV(n, days=0):
    return "country_event = { id = tu_ibe_ev.%d%s }" % (n, " days = %d" % days if days else "")


# 해안 일지 (사양서 82): 바다의 위협·교단·등대·압력 장치를 가진 나라. 이베리아가 합병되면 합병국으로 넘어간다
JOURNAL = "has_country_flag = TU_IBE_journal"
C.history += ["set_country_flag = TU_IBE_journal", "set_variable = { TU_IBE_threat = 30 }", "set_variable = { TU_IBE_cult = 45 }", "set_variable = { TU_IBE_calm_months = 0 }", "set_variable = { TU_IBE_lighthouses = 0 }",
              "set_variable = { TU_IBE_pressure = 0 }",
              "add_ideas = { TU_IBE_great_silence TU_IBE_fear_of_the_sea }"]
# 대침묵의 상흔 (사양서 62 6절): 산업 중점을 찍을 때마다 한 단계, 왕실 재정은 여러 단계 완화된다.
# 카이저라이히(BUL_industrial_transformation_1~3)처럼 단계마다 국민정신을 따로 두되 name 을 같게 한다.
# 같은 이름끼리 swap_ideas 하면 엔진이 중점 툴팁에 "대침묵의 상흔 변동치:" 와 바뀌는 수치만 보여 주므로 따로 문구를 쓰지 않는다.
SCAR_BASE = {"production_speed_buildings_factor": -0.25, "industrial_capacity_factory": -0.15, "monthly_population": -0.1,
             "consumer_goods_factor": 0.60, "conscription_factor": -0.5, "local_resources_factor": -0.2, "political_power_cost": 0.25}     # 정치력 비용은 하루 고정값 (사양서 82: 0.5 -> 0.25)
SCAR_LEVELS = 9          # 9단계가 되면 상흔이 사라진다
SCAR_TREASURY = 4        # 왕실 재정 = 4단계
# 서로 배타인 군수·민간 공장 계획은 둘 다 적었다 (하나만 찍을 수 있으니 닿을 수 있는 중점은 10개, 9개면 끝난다)
SCAR_INDUSTRY = ["harbour_rebuild", "industrial_district", "road_network", "salt_works", "civ_program", "arms_program",
                 "copper_mines", "rail_network", "power_plants", "steel_mills", "industrial_revival"]


def scar5(x):
    """페널티를 5% 단위로 끊는다 (단계마다 줄어드는 폭이 같지는 않다). 0이 되면 None."""
    q = int(abs(x) / 0.05 + 0.5) * 0.05
    return round(q if x > 0 else -q, 2) if q else None


def scar_id(lv):
    return "TU_IBE_great_silence" + ("_%d" % lv if lv else "")


def scar_steps(n, event=True):
    """지금 걸려 있는 단계에서 n단계 아문 국민정신으로 바꾼다. 마지막 단계를 넘으면 지운다 (event 면 알림 사건)."""
    out = []
    for lv in range(SCAR_LEVELS):
        to = lv + n
        if to >= SCAR_LEVELS:
            act = "remove_ideas = %s" % scar_id(lv) + ("\n\tcountry_event = { id = tu_ibe_ev.57 }" if event else "")
        else:
            act = "swap_ideas = { remove_idea = %s add_idea = %s }" % (scar_id(lv), scar_id(to))
        out.append("%s = {\n\tlimit = { has_idea = %s }\n\t%s\n}" % ("if" if lv == 0 else "else_if", scar_id(lv), act))
    return "\n".join(out)


C.effects.append("""TU_IBE_fear_check = {
	if = {
		limit = { OR = { has_idea = TU_IBE_fear_of_the_sea has_idea = TU_IBE_fear_of_the_sea_eased has_idea = TU_IBE_fear_of_the_sea_calmed } }
		if = {
			limit = { check_variable = { TU_IBE_threat < 25 } }
			add_to_variable = { TU_IBE_calm_months = 1 }
		}
		else = {
			set_variable = { TU_IBE_calm_months = 0 }
		}
		if = {
			limit = { check_variable = { TU_IBE_calm_months > 11 } }
			if = {
				limit = { has_idea = TU_IBE_fear_of_the_sea }
				remove_ideas = TU_IBE_fear_of_the_sea
			}
			if = {
				limit = { has_idea = TU_IBE_fear_of_the_sea_eased }
				remove_ideas = TU_IBE_fear_of_the_sea_eased
			}
			if = {
				limit = { has_idea = TU_IBE_fear_of_the_sea_calmed }
				remove_ideas = TU_IBE_fear_of_the_sea_calmed
			}
			country_event = { id = tu_ibe_ev.58 }
		}
	}
}""")
C.effects.append("""TU_IBE_monthly = {
	TU_IBE_lighthouse_monthly = yes
	TU_IBE_fear_check = yes
	add_to_variable = { TU_IBE_threat = 4 }
	set_temp_variable = { tu_ibe_lh = TU_IBE_lighthouses }
	subtract_from_temp_variable = { tu_ibe_lh = TU_IBE_lh_damaged }
	multiply_temp_variable = { tu_ibe_lh = -1 }
	add_to_variable = { TU_IBE_threat = tu_ibe_lh }
	# 조류 관측 (사양서 84)
	if = {
		limit = { has_idea = TU_IBE_tide_watch }
		add_to_variable = { TU_IBE_threat = -1 }
	}
	else_if = {
		limit = { has_idea = TU_IBE_tide_watch_2 }
		add_to_variable = { TU_IBE_threat = -2 }
	}
	TU_IBE_cult_monthly = yes
	clamp_variable = { var = TU_IBE_threat min = 0 max = 100 }
	if = {
		limit = { has_country_flag = TU_IBE_ishar_route }
		set_variable = { TU_IBE_threat = 0 }
	}
	TU_IBE_pressure_monthly = yes
	TU_IBE_erosion_monthly = yes
	TU_IBE_ending_check = yes
}""")
# 심해교단 (사양서 62): 매달 자라고, 세력만큼 바다의 위협을 더 올린다. 이샤믈라 루트에서는 신도가 힘이 된다
C.loc("TU_IBE_cult_boon", "심해의 신도들", "Followers of the Deep")
C.loc("TU_IBE_cult_bane", "퍼져 가는 심해교단", "The Spreading Cult")
C.effects.append("""TU_IBE_cult_modifiers = {
	# 이샤믈라: 세력 1당 공격력·조직력 +0.3%. 평시: 세력 40부터 20마다 안정도 -5%, 일일 정치력 -0.05
	set_variable = { TU_IBE_cult_power = TU_IBE_cult }
	multiply_variable = { TU_IBE_cult_power = 0.003 }
	set_variable = { TU_IBE_cult_stability = 0 }
	set_variable = { TU_IBE_cult_pp = 0 }
	if = {
		limit = { check_variable = { TU_IBE_cult > 99 } }
		set_variable = { TU_IBE_cult_stability = -0.20 }
		set_variable = { TU_IBE_cult_pp = -0.20 }
	}
	else_if = {
		limit = { check_variable = { TU_IBE_cult > 79 } }
		set_variable = { TU_IBE_cult_stability = -0.15 }
		set_variable = { TU_IBE_cult_pp = -0.15 }
	}
	else_if = {
		limit = { check_variable = { TU_IBE_cult > 59 } }
		set_variable = { TU_IBE_cult_stability = -0.10 }
		set_variable = { TU_IBE_cult_pp = -0.10 }
	}
	else_if = {
		limit = { check_variable = { TU_IBE_cult > 39 } }
		set_variable = { TU_IBE_cult_stability = -0.05 }
		set_variable = { TU_IBE_cult_pp = -0.05 }
	}
	if = {
		limit = { NOT = { has_dynamic_modifier = { modifier = TU_IBE_cult_boon } } }
		add_dynamic_modifier = { modifier = TU_IBE_cult_boon }
	}
	if = {
		limit = { NOT = { has_dynamic_modifier = { modifier = TU_IBE_cult_bane } } }
		add_dynamic_modifier = { modifier = TU_IBE_cult_bane }
	}
}""")
C.effects.append("""TU_IBE_cult_monthly = {
	# 사양서 81 6절: 자연 성장 +2 -> +1, 위협 가산 +1/+3/+5/+8 -> +1/+2/+3/+5
	set_temp_variable = { tu_ibe_ws = 0 }
	set_temp_variable = { tu_ibe_grow = 1 }
	if = {
		limit = { check_variable = { TU_IBE_threat > 49 } }
		add_to_temp_variable = { tu_ibe_grow = 1 }
	}
	# 전쟁 지지도 (사양서 84): 10%마다 성장 -0.2. 성장을 0 밑으로 내리지는 않는다
	if = {
		limit = { has_war_support > 0.09 }
		add_to_temp_variable = { tu_ibe_ws = -0.2 }
	}
	if = {
		limit = { has_war_support > 0.19 }
		add_to_temp_variable = { tu_ibe_ws = -0.2 }
	}
	if = {
		limit = { has_war_support > 0.29 }
		add_to_temp_variable = { tu_ibe_ws = -0.2 }
	}
	if = {
		limit = { has_war_support > 0.39 }
		add_to_temp_variable = { tu_ibe_ws = -0.2 }
	}
	if = {
		limit = { has_war_support > 0.49 }
		add_to_temp_variable = { tu_ibe_ws = -0.2 }
	}
	if = {
		limit = { has_war_support > 0.59 }
		add_to_temp_variable = { tu_ibe_ws = -0.2 }
	}
	if = {
		limit = { has_war_support > 0.69 }
		add_to_temp_variable = { tu_ibe_ws = -0.2 }
	}
	if = {
		limit = { has_war_support > 0.79 }
		add_to_temp_variable = { tu_ibe_ws = -0.2 }
	}
	if = {
		limit = { has_war_support > 0.89 }
		add_to_temp_variable = { tu_ibe_ws = -0.2 }
	}
	if = {
		limit = { has_war_support > 0.99 }
		add_to_temp_variable = { tu_ibe_ws = -0.2 }
	}
	if = {
		limit = { has_country_flag = TU_IBE_propaganda }
		multiply_temp_variable = { tu_ibe_ws = 1.5 }
	}
	add_to_temp_variable = { tu_ibe_grow = tu_ibe_ws }
	clamp_temp_variable = { var = tu_ibe_grow min = 0 max = 2 }
	if = {
		limit = { has_country_flag = TU_IBE_abbey }
		add_to_temp_variable = { tu_ibe_grow = -0.5 }
	}
	if = {
		limit = { has_country_flag = TU_IBE_scripture }
		add_to_temp_variable = { tu_ibe_grow = -1 }
	}
	# 이샤믈라 루트에서는 신도가 힘이므로 억제하지 않는다
	if = {
		limit = { has_country_flag = TU_IBE_ishar_route }
		set_temp_variable = { tu_ibe_grow = 1 }
	}
	add_to_variable = { TU_IBE_cult = tu_ibe_grow }
	if = {
		limit = { has_completed_focus = TU_IBE_faith_laws }
		add_to_variable = { TU_IBE_cult = -1 }
	}
	if = {
		limit = { has_country_flag = TU_IBE_path_inq }
		add_to_variable = { TU_IBE_cult = -1 }
	}
	clamp_variable = { var = TU_IBE_cult min = 10 max = 100 }
	TU_IBE_cult_modifiers = yes
	if = {
		limit = { has_country_flag = TU_IBE_ishar_route }
		if = {
			limit = { check_variable = { TU_IBE_cult > 79 } }
			add_political_power = 20
			add_manpower = 2000
		}
		else_if = {
			limit = { check_variable = { TU_IBE_cult > 49 } }
			add_political_power = 10
			add_manpower = 1000
		}
		else_if = {
			limit = { check_variable = { TU_IBE_cult > 19 } }
			add_political_power = 5
			add_manpower = 500
		}
	}
	else_if = {
		limit = { check_variable = { TU_IBE_cult > 79 } }
		add_to_variable = { TU_IBE_threat = 5 }
	}
	else_if = {
		limit = { check_variable = { TU_IBE_cult > 59 } }
		add_to_variable = { TU_IBE_threat = 3 }
	}
	else_if = {
		limit = { check_variable = { TU_IBE_cult > 39 } }
		add_to_variable = { TU_IBE_threat = 2 }
	}
	else_if = {
		limit = { check_variable = { TU_IBE_cult > 19 } }
		add_to_variable = { TU_IBE_threat = 1 }
	}
}""")
C.on_actions.append("""on_monthly = {
	effect = {
		if = {
			limit = { has_country_flag = TU_IBE_journal }
			TU_IBE_monthly = yes
		}
	}
}""")

# ------------------------------------------------------------------ 국민정신
# 대침묵의 상흔: 바닐라 미국 대공황(great_depression)을 본뜬 페널티. 산업 중점과 왕실 재정이 단계별로 줄인다 (SCAR_BASE)
for _lv in range(SCAR_LEVELS):
    _left = (SCAR_LEVELS - _lv) / SCAR_LEVELS
    C.idea(scar_id(_lv)[len("TU_IBE_"):], "대침묵의 상흔", "Scars of the Great Silence",
           {k: scar5(v * _left) for k, v in SCAR_BASE.items() if scar5(v * _left)}, "generic_army_problems",
           ("바다에서 무언가가 올라왔고, 이베리아의 해안은 침묵했다.\\n산업이 되살아날수록 상흔이 아문다.",
            "Something rose from the sea, and Iberia's coast fell silent.\\nThe scars heal as industry revives."),
           extra="\t\t\tname = TU_IBE_great_silence\n")
# 바다의 공포: 안정도 페널티를 크게 올렸다. 왕실 회의를 열면 누그러진다 (fear_of_the_sea_eased)
C.idea("fear_of_the_sea", "바다의 공포", "Fear of the Sea", {"political_power_gain": -0.1, "stability_factor": -0.40}, "generic_economic_increase",
       ("어부들은 더 이상 먼바다로 나가지 않는다.\\n바다의 위협이 25 아래로 12개월 이어지면 공포가 걷힌다. 왕립군과 왕관 헌장이 단계적으로 누그러뜨린다.",
        "Fishermen no longer sail into deep waters.\\nThe fear lifts when the sea threat stays below 25 for 12 months. The Royal Army and the Crown Charter ease it in stages."))
C.idea("fear_of_the_sea_eased", "누그러진 바다의 공포", "Eased Fear of the Sea", {"political_power_gain": -0.08, "stability_factor": -0.28}, "generic_economic_increase",
       ("왕립군이 해안을 지키자 어부들의 두려움이 조금 덜어졌다.", "With the Royal Army on the coast, the fishermen's fear has eased a little."))
C.idea("fear_of_the_sea_calmed", "잦아든 바다의 공포", "Calmed Fear of the Sea", {"political_power_gain": -0.05, "stability_factor": -0.15}, "generic_economic_increase",
       ("왕관의 헌장이 사람들에게 돌아갈 곳이 있다는 믿음을 주었다.", "The Crown's charter has given people faith that they have somewhere to return to."))
C.idea("watchful_coast", "깨어 있는 해안", "The Watchful Coast", {"army_defence_factor": 0.05, "stability_factor": 0.03}, "generic_fortify_the_borders")
C.idea("inquisitor_state", "심판관의 나라", "State of the Inquisitors", {"stability_factor": 0.1, "army_org_factor": 0.05, "political_power_gain": 0.05},
       "generic_secret_police",
       ("심판소가 교단을 쉬지 않고 추적한다. 심해교단 세력이 매달 줄어들고, 심판관 토벌대를 보낼 수 있다.",
        "The Inquisition hunts the cult without rest. Its strength falls every month, and hunting parties can be sent out."))
C.idea("crown_restored", "왕관의 부활", "The Crown Restored", {"political_power_gain": 0.15, "production_speed_buildings_factor": 0.1}, "generic_central_management")
C.idea("sea_reconciliation", "바다와의 화해", "Reconciliation with the Sea", {"political_power_gain": 0.1, "army_org_factor": 0.05, "stability_factor": 0.05},
       "generic_economic_increase")
C.idea("inquisitor_corps", "심판관 정예대", "Elite Inquisitor Corps", {"army_attack_factor": 0.05, "army_org_factor": 0.05}, "professional_officer_corps_spirit")
C.idea("purified_coast", "정화된 해안", "The Purified Coast", {"monthly_population": 0.1, "production_speed_buildings_factor": 0.05}, "generic_morale_bonus")

# ------------------------------------------------------------------ 중점
f("root", "대침묵 이후", "After the Great Silence", cost=5, theme=False, reward=["add_political_power = 50", EV(1)],
  desc=("반세기 전, 바다가 이베리아를 삼켰다. 남은 것은 심판소와 텅 빈 해안 도시들이다.",
        "Half a century ago the sea swallowed Iberia. What remains is the Inquisition and empty coastal towns."))

# A. 심판소
f("inquisition_reform", "심판소 재편", "Inquisition Court Reform", pre=["root"], reward=[INQ("0.05")])
f("inquisitor_academy", "심판관 학교", "Inquisitor Academy", pre=["inquisition_reform"])
f("heresy_files", "이단 기록", "Heresy Files Archive", pre=["inquisition_reform"], reward=[INQ("0.03")])
f("inquisitor_guard", "심판관 근위대", "Inquisitor Guard", pre=["inquisitor_academy"])
f("purge_cults", "심해 숭배 단속", "Purge the Deep-Sea Cults", pre=["heresy_files"], theme=False, reward=[INQ("0.05"), THR(-5), CULT(-10), EV(21, 10)])
f("faith_laws", "신앙 법", "Faith Laws", pre=["purge_cults"], me=["tolerance"], reward=[INQ("0.05")])
f("tolerance", "관용령", "Edict of Tolerance", pre=["purge_cults"], me=["faith_laws"], reward=[CROWN("0.05")])
f("inquisitor_state", "심판관의 나라", "State of the Inquisitors", pre=[["faith_laws", "tolerance"], "inquisitor_guard"],
  me=["crown_restored", "sea_reconciliation"], cost=15, theme=False,
  reward=[FLAG("path_inq"), "add_ideas = TU_IBE_inquisitor_state", CULT(-15), EV(28)],
  desc=("심판소가 이베리아를 영원히 지킨다.", "The Inquisition guards Iberia forever."))
f("eternal_vigil", "영원한 경계", "Eternal Vigil Watch", pre=["inquisitor_state"])
f("inquisition_navy", "심판소 함대", "Inquisition Fleet", pre=["inquisitor_state"])
f("judgement_day", "심판의 날", "Day of Judgement Campaign", pre=["eternal_vigil", "inquisition_navy"], theme=False,
  reward=[THR(-10), "add_war_support = 0.1"])

# B. 왕관
f("crown_council", "왕실 회의", "Crown Council", pre=["root"], reward=[CROWN("0.05")])
f("royal_heir", "왕실의 후계자", "The Royal Heir", pre=["crown_council"], theme=False, reward=[CROWN("0.05"), EV(22)])
f("nobles_return", "귀족의 귀환", "Return of the Nobles", pre=["crown_council"], reward=[CROWN("0.05")])
# 왕실 완화는 깊이에 따라 나뉜다 (사양서 62 6절): 재정은 산업의 상흔을, 왕립군은 공포를 한 단계, 헌장은 한 단계 더 덜어 준다
f("royal_treasury", "왕실 재정", "Royal Treasury", pre=["nobles_return"],
  reward=[scar_steps(SCAR_TREASURY)])
f("royal_army", "왕립군", "Royal Army Regiments", pre=["royal_heir"],
  reward=["if = {\n\tlimit = { has_idea = TU_IBE_fear_of_the_sea }\n\tswap_ideas = { remove_idea = TU_IBE_fear_of_the_sea add_idea = TU_IBE_fear_of_the_sea_eased }\n}"])
f("crown_charter", "왕관 헌장", "Crown Charter", pre=["royal_treasury", "royal_army"],
  reward=[CROWN("0.05"), "if = {\n\tlimit = { has_idea = TU_IBE_fear_of_the_sea_eased }\n\tswap_ideas = { remove_idea = TU_IBE_fear_of_the_sea_eased add_idea = TU_IBE_fear_of_the_sea_calmed }\n}\n"
                         "else_if = {\n\tlimit = { has_idea = TU_IBE_fear_of_the_sea }\n\tswap_ideas = { remove_idea = TU_IBE_fear_of_the_sea add_idea = TU_IBE_fear_of_the_sea_calmed }\n}"])
f("crown_restored", "왕관의 부활", "The Crown Restored", pre=["crown_charter"], me=["inquisitor_state", "sea_reconciliation"],
  cost=15, theme=False,
  reward=[FLAG("path_crown"), "add_ideas = TU_IBE_crown_restored", EV(29)],
  desc=("왕이 다시 이베리아를 다스린다.", "A king rules Iberia again."))
f("royal_reconstruction", "왕실 재건 사업", "Royal Reconstruction Works", pre=["crown_restored"], econ=True)
f("royal_navy", "왕립 해군", "Royal Navy", pre=["crown_restored"])
f("golden_age", "새로운 황금기", "A New Golden Age", pre=["royal_reconstruction", "royal_navy"], theme=False,
  reward=["add_political_power = 100", "add_stability = 0.05"])

# C. 바다의 위협
f("coastal_watch", "해안 감시", "Coastal Watch", pre=["root"], theme=False, reward=[FLAG("coast"), THR(-3)],
  desc=("해안을 지켜보는 눈이 늘어난다. 등대를 되살리고, 순찰을 돌고, 숭배자를 단속할 수 있게 된다.",
        "More eyes watch the coast. Lighthouses can be restored, patrols sent out and worshippers hunted."))
f("sea_studies", "바다의 위협 연구", "Study of the Sea Threat", pre=["coastal_watch"], reward=[THR(-3)])
f("tide_charts", "조류 기록", "Tide Charts Records", pre=["coastal_watch"])
f("abyssal_rumours", "어비셜 헌터스의 소문", "Rumours of the Abyssal Hunters", pre=["sea_studies"], theme=False, reward=[EV(23, 15)])
f("coastal_forts", "해안 요새", "Coastal Fortress Line", pre=["tide_charts"], me=["fleet_rebuild"])
f("fleet_rebuild", "함대 재건", "Fleet Reconstruction", pre=["tide_charts"], me=["coastal_forts"])
f("watchful_coast", "깨어 있는 해안", "The Watchful Coast", pre=[["coastal_forts", "fleet_rebuild"]], theme=False,
  reward=["if = {\n\tlimit = { has_idea = TU_IBE_fear_of_the_sea }\n\tswap_ideas = { remove_idea = TU_IBE_fear_of_the_sea add_idea = TU_IBE_watchful_coast }\n}\n"
          "else_if = {\n\tlimit = { has_idea = TU_IBE_fear_of_the_sea_eased }\n\tswap_ideas = { remove_idea = TU_IBE_fear_of_the_sea_eased add_idea = TU_IBE_watchful_coast }\n}\n"
          "else_if = {\n\tlimit = { has_idea = TU_IBE_fear_of_the_sea_calmed }\n\tswap_ideas = { remove_idea = TU_IBE_fear_of_the_sea_calmed add_idea = TU_IBE_watchful_coast }\n}\n"
          "else = {\n\tadd_ideas = TU_IBE_watchful_coast\n}", THR(-5)])
f("deep_sea_plan", "심해 대비 계획", "Deep Sea Defence Plan", pre=["watchful_coast"], reward=[THR(-3)])
f("sea_reconciliation", "바다와의 화해", "Reconciliation with the Sea", pre=["abyssal_rumours", "deep_sea_plan"],
  me=["inquisitor_state", "crown_restored"], cost=15, theme=False, available=[AT_MOST("threat", 20), HAS("hunters_met")],
  reward=[FLAG("path_sea"), "add_ideas = TU_IBE_sea_reconciliation", scar_steps(SCAR_LEVELS, False), EV(30)],
  desc=("바다의 것들과 공존할 길을 찾는다. (위협 20 이하, 어비셜 헌터스와 만나야 함)",
        "Find a way to live alongside what lies in the sea. (Threat 20 or less, must have met the Abyssal Hunters)"))
f("aegir_contact", "에기르와의 접촉", "Contact with Aegir Envoys", pre=["sea_reconciliation"])
f("deep_sea_trade", "심해 교역", "Deep Sea Trade", pre=["aegir_contact"])

# D. 군사
f("mountain_infantry", "산악 보병", "Mountain Infantry Regiments", pre=["root"])
f("bayonet_drill", "총검술 훈련", "Bayonet Drill", pre=["mountain_infantry"])
f("mobile_doctrine", "기동전 교리", "Mobile Warfare Doctrine", pre=["bayonet_drill"], me=["trench_doctrine"])
f("trench_doctrine", "참호 방어", "Trench Defence", pre=["bayonet_drill"], me=["mobile_doctrine"])
f("artillery_rebuild", "포병 재건", "Artillery Rebuild", pre=["mountain_infantry"])
f("elite_inquisitors", "정예 심판관", "Elite Inquisitor Training", pre=[["mobile_doctrine", "trench_doctrine"], "artillery_rebuild"], theme=False,
  reward=["add_ideas = TU_IBE_inquisitor_corps", "army_experience = 40"])
f("rifle_workshops", "소총 공방", "Rifle Workshops", pre=["mountain_infantry"])
f("harpoon_guns", "작살포", "Harpoon Guns Artillery", pre=["rifle_workshops"])
f("anti_creature", "대괴물 전술", "Anti-Creature Tactics", pre=["harpoon_guns"], reward=[THR(-3)])
f("cavalry_patrols", "기병 순찰", "Cavalry Patrols", pre=["bayonet_drill"])
f("motor_pool", "차량 정비", "Motor Pool Motorised", pre=["cavalry_patrols"])
f("officer_corps", "장교단", "Officer Corps Training", pre=["elite_inquisitors"])
f("air_watch", "해안 비행 감시", "Coastal Air Watch", pre=["officer_corps"])

# E. 해군
f("naval_school", "해군 학교", "Naval Academy", pre=["fleet_rebuild"])
f("coastal_gunboats", "연안 포함", "Coastal Gunboat Fleet", pre=["naval_school"])
f("destroyers", "구축함 전대", "Destroyer Fleet", pre=["coastal_gunboats"])
f("iberian_navy", "이베리아 해군", "Iberian Navy", pre=["destroyers"], theme=False, reward=["add_ideas = TU_IBE_iberian_navy", "army_experience = 50"])
f("dockyards", "조선소 재건", "Dockyard Rebuild", pre=["naval_school"], econ="TU_build_civ_factory = yes")

# F. 경제
f("harbour_rebuild", "항구 재건", "Harbour Reconstruction", pre=["root"], econ="TU_build_civ_factory = yes")
f("road_network", "도로망 건설", "Road Network", pre=["harbour_rebuild"], econ="TU_build_infrastructure = yes")
f("industrial_district", "공업 지구", "Industrial District", pre=["harbour_rebuild"], econ=True)
f("civ_program", "민간 공장 계획", "Civilian Factory Program", pre=["industrial_district"], me=["arms_program"], econ=True)
f("arms_program", "군수 공장 계획", "Arms Factory Program", pre=["industrial_district"], me=["civ_program"], econ="TU_build_mil_factory = yes")
f("rail_network", "철도 연결", "Rail Network Expansion", pre=["road_network"], econ="TU_build_infrastructure = yes")
f("resettle_coast", "해안 재정착", "Resettle the Coast Housing", pre=["rail_network"], theme=False, available=[AT_MOST("threat", 50)],
  reward=["TU_build_civ_factory = yes", "add_manpower = 10000"], desc=("바다의 위협 50 이하.", "Sea threat 50 or less."), filt="FOCUS_FILTER_INDUSTRY")
f("purified_coast", "정화된 해안", "The Purified Coast", pre=["resettle_coast"], theme=False, available=[AT_MOST("threat", 30)],
  reward=["add_ideas = TU_IBE_purified_coast", scar_steps(SCAR_LEVELS, False)], desc=("바다의 위협 30 이하. 대침묵의 상흔을 없앤다.", "Sea threat 30 or less. Removes Scars of the Great Silence."))
f("fishing_guild", "어업 조합", "Fishing Guild Trade", pre=["harbour_rebuild"])
f("wine_trade", "포도주 교역", "Wine Trade", pre=["fishing_guild"])
f("industrial_revival", "이베리아 산업 부흥", "Iberian Industrialisation", pre=[["civ_program", "arms_program"], "rail_network"], econ=True)
f("research_slot", "왕립 해양 연구원", "Royal Oceanography Institute", pre=["industrial_revival", "sea_studies"], theme=False,
  reward=["add_research_slot = 1"], desc=("연구 슬롯 +1", "Research slot +1"))

# G. 외교
f("foreign_office", "외교부", "Foreign Office", pre=["root"])
f("laterano_schism", "라테라노와의 분열", "The Laterano Schism", pre=["foreign_office"], theme=False, reward=[EV(24)])
f("sargon_border", "사르곤 국경", "Sargon Border Watch", pre=["foreign_office"])
f("victoria_trade", "빅토리아 교역", "Victoria Trade Accord", pre=["sargon_border"])
f("rhodes_doctors", "로도스 아일랜드의 의사들", "Rhodes Island Doctors Relief", pre=["laterano_schism"])
f("coastal_league", "해안 연맹", "Coastal League Alliance", pre=["victoria_trade", "rhodes_doctors"], theme=False, reward=[FLAG("league")],
  desc=("'해안 연맹' 디시전이 열린다.", "Unlocks the Coastal League decisions."))

# 보강
for sid, ko, en, pre, econ in (
        ("confessors", "고해 신부", "Confessor Network Intelligence", "heresy_files", False),
        ("relic_vaults", "성유물 금고", "Relic Vaults Archive", "inquisitor_academy", False),
        ("silent_monks", "침묵의 수도사", "Silent Monks Propaganda", "faith_laws", False),
        ("tribunal_courts", "재판정", "Tribunal Courts Reform", "inquisitor_guard", False),
        ("noble_estates", "귀족 영지", "Noble Estates Farms", "nobles_return", True),
        ("crown_jewels", "왕관 보석", "Crown Jewels Treasury", "royal_treasury", False),
        ("royal_guard", "왕실 근위대", "Royal Guard Regiments", "royal_army", False),
        ("crown_propaganda", "왕관 선전", "Crown Propaganda", "crown_charter", False),
        ("lighthouse_keepers", "등대지기", "Lighthouse Keepers Watch", "coastal_watch", False),
        ("sea_wall", "방파제", "Sea Wall Fortifications", "coastal_forts", False),
        ("depth_charges", "폭뢰", "Depth Charge Navy", "fleet_rebuild", False),
        ("sea_samples", "심해 표본", "Deep Sea Specimens Research", "sea_studies", False),
        ("mountain_forts", "산악 요새", "Mountain Fortresses", "trench_doctrine", False),
        ("field_hospitals", "야전 병원", "Field Hospitals", "artillery_rebuild", False),
        ("supply_trains", "보급 열차", "Supply Trains Logistics", "motor_pool", False),
        ("light_tanks", "경전차", "Light Tank Units", "motor_pool", False),
        ("submarine_hunters", "대잠 전대", "Anti-Submarine Fleet", "destroyers", False),
        ("cork_forests", "코르크 숲", "Cork Forest Industry", "fishing_guild", True),
        ("copper_mines", "구리 광산", "Copper Mines", "industrial_district", True),
        ("power_plants", "발전소", "Power Plants", "rail_network", True),
        ("kazdel_refugees", "피난민 수용", "Refugee Shelters", "rhodes_doctors", False),
        ("minos_ties", "미노스 교류", "Minos Exchange", "foreign_office", False)):
    f(sid, ko, en, pre=[pre], econ=econ)

# ------------------------------------------------------------------ 디시전
cat_coast = C.category("coast", "해안", "The Coast",
                       ("[TU_IBE_GetDeepState]바다의 위협은 매달 오르고, 온전한 등대 하나마다 덜 오른다. 70 이상이면 해안 마을이 침식된다.\n"
                        "심해교단은 매달 자라며 세력이 클수록 위협을 더 빠르게 올린다. 전쟁 지지도가 높을수록 덜 자란다. 완전히 뿌리 뽑을 수는 없다.\n"
                        "등대는 매달 시테러에게 손상될 수 있다. 손상은 45일마다 1단계, 2단계, 붕괴 순으로 악화되며, 지도에서 등대마다 위협 수준과 손상 단계를 확인할 수 있다. 해안 요새와 수비대로 지켜라. "
                        "등대를 지키는 수비대는 가끔 습격을 받아 조직력과 병력을 잃고, 등대가 손상된 동안에는 습격이 잦아진다.\n"
                        "바다를 오래 눌러 두면 깊은 곳에 힘이 쌓이고, 언젠가 대해일로 터져 등대들을 한꺼번에 덮친다. 심해교단도 바다를 부른다.\n"
                        "등대 복원은 이 창을 연 채 지도의 해안 주에 뜨는 버튼으로 한다.\n"
                        "대해일을 견뎌 내고 등대 다섯 기를 온전히 지키면 해안 일지를 끝맺을 수 있다. 버려진 해안이 다섯 곳이 되면 해안은 다시 침묵한다.",
                        "[TU_IBE_GetDeepState]The sea threat rises every month, less for each intact lighthouse. At 70+ coastal towns are eroded.\n"
                        "The Deep Sea Cult grows every month, and the stronger it is the faster the threat climbs. High war support slows its growth. It can never be fully rooted out.\n"
                        "Lighthouses can be damaged by Sea Terrors each month. Damage worsens every 45 days from stage 1 to stage 2 to collapse. Check each lighthouse's threat and damage on the map and guard it with "
                        "coastal forts and garrisons. Lighthouse garrisons are sometimes ambushed and lose organisation and strength, more often while the lighthouse is damaged.\n"
                        "Keep the sea pressed down too long and strength gathers in the deep, until it breaks as a Great Tide over every lighthouse at once. The Deep Sea Cult calls the sea as well.\n"
                        "Restore lighthouses with the buttons on coastal states on the map while this window is open.\n"
                        "Weather a Great Tide and keep five lighthouses whole, and the Coastal Journal can be brought to its end. Let five coasts be abandoned, and the coast falls silent again."),
                       visible=[HAS("coast")], holder=JOURNAL)
# ------------------------------------------------------------------ 등대 (사양서 29·31)
# 주 대상 디시전: 디시전 탭을 열면 지도에서 해당 주 위에 버튼이 뜬다. 주 깃발:
#   TU_IBE_lighthouse 등대 있음 / TU_IBE_lh_building 복원 공사 중 / TU_IBE_lh_damaged 손상 / TU_IBE_lh_severe 손상 2단계
#   TU_IBE_lh_repairing 보수 중 / TU_IBE_lh_fort_building 요새 공사 중
# 주 변수: TU_IBE_lh_risk 월간 손상 확률(%) / TU_IBE_lh_fort 해안 요새 단계(0~3)
# 손상 확률 = 위협/4 x (1 - 0.15 x 요새) x 수비대 병력 보정 (LH_GARRISON), 최소 LH_MIN_RISK. 이샤믈라 루트는 0.
LH_FORT_MAX = 3
LH_STAGE_DAYS = 45          # 손상 1단계 -> 2단계 -> 붕괴 사이의 일수 (사양서 40)
LH_RESTORE_DAYS = 60        # 등대 복원 공사 일수
LH_FACTORIES = "num_of_civilian_factories_available_for_projects > 1"     # 공장 2개를 쓰는 디시전의 바닐라 조건
LH_MIN_RISK = 2             # 최소 월간 손상 확률 % (이샤믈라 루트만 0)
LH_RAID_DAMAGED_MULT = 3    # 등대가 손상된 동안 습격 확률 배율 (평소 = 손상 확률의 절반)
LH_PURGE_DAYS = 30          # 해안 토벌 작전 일수 (사양서 81)
LH_PURGE_END_MP = 20000     # 토벌이 끝날 때 남아 있어야 하는 병력 (LH_GARRISON 에 있는 값이어야 조건이 생긴다)
# 심해의 압력 (사양서 81): 위협이 PR_PIVOT 아래면 매달 (PR_PIVOT - 위협) / PR_DIV 쌓이고, PR_RELEASE_AT 이상이면 PR_RELEASE 씩 빠진다
PR_PIVOT, PR_DIV = 40, 4
PR_RELEASE_AT, PR_RELEASE = 60, 5
PR_VENT = 10                # 평소의 등대 손상 한 번마다 빠지는 압력
PR_WARN = 70                # 경고 이벤트
WAVE_THREAT = 15            # 대해일의 위협 증가
WAVE_BASE, WAVE_MIN = 60, 20    # 대해일 때 온전한 등대의 손상 확률 % (요새·수비대 보정 전), 최소값
PR_CULT_DIV = 25            # 심해교단 세력 ÷ 이 값만큼 매달 압력이 더 쌓인다 (위협과 상관없이, 사양서 81 4절)
WAVE_CULT = 10              # 대해일 뒤 교단 세력 증가 (해안 대피령이면 없음)
KINDLE_COST, KINDLE_MULT = 75, 0.5      # 등대 불 강화: 대해일 손상 확률 배율 (최소값에도 걸린다)
EVAC_COST, EVAC_STAB = 25, -0.05        # 해안 대피령: 수비대 습격과 교단 증가를 막는다
# (id, 한, 영, 색, 하한 %(이상), 상한 %(미만), 설명에 쓰는 구간 한/영). 숨은 루트(이샤믈라)의 0% 는 "매우 적음"에 들어간다 (화면에 언급하지 않음)
LH_BANDS = [
    ("vh", "매우 높음", "Very High", "R", 15, None, "15% 이상", "15% or more"),
    ("h", "높음", "High", "O", 9, 15, "9~15%", "9-15%"),
    ("m", "보통", "Moderate", "Y", 4, 9, "4~9%", "4-9%"),
    ("l", "낮음", "Low", "G", LH_MIN_RISK + 0.01, 4, "%d~4%%" % LH_MIN_RISK, "%d-4%%" % LH_MIN_RISK),
    ("vl", "매우 적음", "Very Low", "G", None, LH_MIN_RISK + 0.01, "%d%%" % LH_MIN_RISK, "%d%%" % LH_MIN_RISK),
]


def coastal_states():
    """지도에서 통행 가능한 해안 육지 주 -> 그 주의 해안 프로빈스 목록 (수비대·요새 조건을 주·프로빈스마다 펼치는 데 쓴다.
    지도를 다시 만들면 이 파일도 다시 돌린다)."""
    import re as _re
    from content_lib import MOD
    coast = set()
    for row in (MOD / "map" / "definition.csv").read_text(encoding="ascii").splitlines():
        p = row.split(";")
        if len(p) > 5 and p[4] == "land" and p[5] == "true":
            coast.add(int(p[0]))
    out = {}
    for fp in (MOD / "history" / "states").glob("*.txt"):
        t = fp.read_text(encoding="utf-8-sig")
        if _re.search(r"impassable\s*=\s*yes", t):
            continue
        ps = {int(x) for x in _re.search(r"provinces\s*=\s*\{([^}]*)\}", t).group(1).split()}
        if ps & coast:
            out[int(_re.search(r"\bid\s*=\s*(\d+)", t).group(1))] = sorted(ps & coast)
    return dict(sorted(out.items()))


# 수비대: 그 주에 있는 ROOT(이베리아) 사단의 실제 병력 (army_manpower_in_state, 현재 주를 PREV 로 넘긴다).
# 병력이 깎인 사단은 적게 세므로, 습격 피해를 보충할 때까지 방어 효과도 약해진다. 주마다 배치된 장비를 세는 조건은 없어 장비는 보지 않는다.
LH_GARRISON = [(40000, 0.45), (20000, 0.6), (10000, 0.8)]     # (병력 이상, 손상 확률 배율) 큰 것부터
LH_PURGE_MP = 30000
COAST = coastal_states()


def home_coast():
    """게임 시작 때 이베리아가 가진 해안 주. 침식은 일지를 누가 가졌든 여기서만 일어난다 (사양서 82)."""
    import re as _re
    from content_lib import MOD
    out = []
    for fp in (MOD / "history" / "states").glob("*.txt"):
        t = fp.read_text(encoding="utf-8-sig")
        sid = int(_re.search(r"\bid\s*=\s*(\d+)", t).group(1))
        if sid in COAST and _re.search(r"\bowner\s*=\s*IBE\b", t):
            out.append(sid)
    return sorted(out)


HOME_COAST = home_coast()
assert HOME_COAST, "이베리아 해안 주를 찾지 못했다"
C.triggers.append("TU_IBE_home_coast = {\n\tOR = {\n%s\n\t}\n}" % "\n".join("\t\tstate = %d" % s for s in HOME_COAST))
# 현재 주(THIS)의 병력을 본다: 주마다 조건을 나열하지 않고 PREV 로 자기 주를 넘긴다
for mp in sorted({m for m, _ in LH_GARRISON} | {LH_PURGE_MP}):
    C.triggers.append("TU_IBE_garrison_%dk = {\n\tROOT = { army_manpower_in_state = { state = PREV amount > %d } }\n}" % (mp // 1000, mp - 1))
# 습격 피해: 그 주의 사단 조직력 -30%, 내구도(병력·장비) -5%. 사단이 회복하면서 국가 인력·장비를 끌어다 채운다
C.effects.append("TU_IBE_raid_damage = {\n%s\n}" % "\n".join(
    "\tif = {\n\t\tlimit = { state = %d }\n\t\tROOT = { damage_units = { state = %d org_damage = 0.3 str_damage = 0.05 ratio = yes army = yes } }\n\t}"
    % (s, s) for s in COAST))

# 해안 요새: 그 주 해안 프로빈스들의 해안 요새 평균 단계 -> 주 변수 TU_IBE_lh_fort (0~3).
# 한 프로빈스에 도배해도 소용없게 프로빈스마다 LH_FORT_MAX 단계까지만 센다. HOI4 에는 프로빈스를 도는 스코프가 없어
# 프로빈스 번호를 지정하는 any_province_building_level 을 해안 프로빈스마다 펼친다.
C.effects.append("TU_IBE_lh_fort_measure = {\n\tset_variable = { TU_IBE_lh_fort = 0 }\n%s\n}" % "\n".join(
    "\t%sif = {\n\t\tlimit = { state = %d }\n%s\n\t\tdivide_variable = { TU_IBE_lh_fort = %d }\n\t}" % (
        "else_" if i else "", s, "\n".join(
            "\t\tif = { limit = { any_province_building_level = { province = { id = %d } building = coastal_bunker level > %d } } "
            "add_to_variable = { TU_IBE_lh_fort = 1 } }" % (p, lv) for p in ps for lv in range(LH_FORT_MAX)), len(ps))
    for i, (s, ps) in enumerate(COAST.items())))
# 해안 요새 파손: 그 주의 해안 프로빈스 하나를 골라 해안 요새에 피해 (수리는 건설 슬롯이 자동으로 한다)
C.effects.append("TU_IBE_lh_fort_decay = {\n%s\n}" % "\n".join(
    "\t%sif = {\n\t\tlimit = { state = %d }\n\t\trandom_list = {\n%s\n\t\t}\n\t}" % (
        "else_" if i else "", s, "\n".join(
            "\t\t\t1 = { damage_building = { type = coastal_bunker damage = 1 province = %d } }" % p for p in ps))
    for i, (s, ps) in enumerate(COAST.items())))

C.effects.append("""TU_IBE_lh_update_risk = {
	TU_IBE_lh_fort_measure = yes
	set_variable = { TU_IBE_lh_risk = ROOT.TU_IBE_threat }
	divide_variable = { TU_IBE_lh_risk = 4 }
	set_temp_variable = { tu_ibe_f = TU_IBE_lh_fort }
	multiply_temp_variable = { tu_ibe_f = -0.15 }
	add_to_temp_variable = { tu_ibe_f = 1 }
	multiply_variable = { TU_IBE_lh_risk = tu_ibe_f }
%s
	if = {
		limit = { ROOT = { has_country_flag = TU_IBE_towers } }
		multiply_variable = { TU_IBE_lh_risk = 0.8 }
	}
	if = {
		limit = { check_variable = { TU_IBE_lh_risk < %s } }
		set_variable = { TU_IBE_lh_risk = %s }
	}
	if = {
		limit = { ROOT = { has_country_flag = TU_IBE_ishar_route } }
		set_variable = { TU_IBE_lh_risk = 0 }
	}
}""" % ("\n".join(
    "\t%sif = {\n\t\tlimit = { TU_IBE_garrison_%dk = yes }\n\t\tmultiply_variable = { TU_IBE_lh_risk = %s }\n\t}"
    % ("else_" if i else "", mp // 1000, f) for i, (mp, f) in enumerate(LH_GARRISON)), LH_MIN_RISK, LH_MIN_RISK))
C.effects.append("""TU_IBE_lighthouse_monthly = {
	TU_IBE_lh_recount = yes
	every_owned_state = {
		limit = { has_state_flag = TU_IBE_lighthouse }
		TU_IBE_lh_update_risk = yes
		if = {
			limit = {
				NOT = { has_state_flag = TU_IBE_lh_damaged }
				NOT = { has_state_flag = TU_IBE_lh_repairing }
			}
			set_temp_variable_to_random = { var = tu_ibe_roll min = 0 max = 100 }
			if = {
				limit = { check_variable = { tu_ibe_roll < TU_IBE_lh_risk } }
				TU_IBE_lh_damage = yes
			}
		}
		# 주를 되찾은 등대의 미션을 다시 켠다. 이미 켜진 미션은 건드리지 않는다 (activate_targeted_decision 문서)
		if = {
			limit = {
				has_state_flag = TU_IBE_lh_damaged
				NOT = { has_state_flag = TU_IBE_lh_repairing }
				NOT = { has_state_flag = TU_IBE_lh_purging }
				is_owned_and_controlled_by = ROOT
			}
			if = {
				limit = { has_state_flag = TU_IBE_lh_severe }
				ROOT = { activate_targeted_decision = { target = PREV decision = TU_IBE_lh_stage2 } }
			}
			else = {
				ROOT = { activate_targeted_decision = { target = PREV decision = TU_IBE_lh_stage1 } }
			}
		}
		# 해안 요새 파손: 요새가 있으면 손상 확률과 같은 확률로 해안 프로빈스 하나의 요새에 피해
		if = {
			limit = { check_variable = { TU_IBE_lh_fort > 0 } }
			set_temp_variable_to_random = { var = tu_ibe_roll min = 0 max = 100 }
			if = {
				limit = { check_variable = { tu_ibe_roll < TU_IBE_lh_risk } }
				TU_IBE_lh_fort_decay = yes
			}
		}
		# 해안 수비대 습격 (병력 1만 이상, 상시): 확률 = 손상 확률의 절반, 등대가 손상된 동안은 그 3배. 그 주 사단에 피해
		if = {
			limit = { TU_IBE_garrison_10k = yes }
			set_temp_variable = { tu_ibe_raid = TU_IBE_lh_risk }
			if = {
				limit = { has_state_flag = TU_IBE_lh_damaged }
				multiply_temp_variable = { tu_ibe_raid = %s }
			}
			if = {
				limit = { ROOT = { has_country_flag = TU_IBE_ring } }
				multiply_temp_variable = { tu_ibe_raid = 0.5 }
			}
			set_temp_variable_to_random = { var = tu_ibe_roll min = 0 max = 200 }
			if = {
				limit = { check_variable = { tu_ibe_roll < tu_ibe_raid } }
				TU_IBE_raid_damage = yes
				save_event_target_as = tu_ibe_raid_state
				ROOT = { country_event = { id = tu_ibe_ev.52 } }
			}
		}
	}
}""" % LH_RAID_DAMAGED_MULT)
# 손상 진행은 미션이 맡는다 (사양서 43): 1단계 미션이 끝나면 2단계, 2단계 미션이 끝나면 붕괴.
# 패널의 숫자는 상태가 바뀔 때 직접 더하고 뺀다. 매달 한 번만 주를 돌며 다시 맞춘다.
# 디시전·미션 효과에서 주를 돌면 hidden_effect 안이어도 툴팁에 주 목록이 나온 일이 있어 쓰지 않는다
C.effects.append("""TU_IBE_lh_recount = {
	hidden_effect = {
		set_variable = { TU_IBE_lighthouses = 0 }
		set_variable = { TU_IBE_lh_damaged = 0 }
		set_variable = { TU_IBE_lh_severe = 0 }
		every_owned_state = {
			limit = { has_state_flag = TU_IBE_lighthouse }
			ROOT = { add_to_variable = { TU_IBE_lighthouses = 1 } }
			if = {
				limit = { has_state_flag = TU_IBE_lh_damaged }
				ROOT = { add_to_variable = { TU_IBE_lh_damaged = 1 } }
			}
			if = {
				limit = { has_state_flag = TU_IBE_lh_severe }
				ROOT = { add_to_variable = { TU_IBE_lh_severe = 1 } }
			}
		}
	}
}""")
# 손상이 사라질 때 나라 변수를 줄인다 (FROM 범위에서 깃발을 지우기 전에 부른다)
C.effects.append("""TU_IBE_lh_clear_damage = {
	if = {
		limit = { has_state_flag = TU_IBE_lh_severe }
		ROOT = { add_to_variable = { TU_IBE_lh_severe = -1 } }
	}
	ROOT = { add_to_variable = { TU_IBE_lh_damaged = -1 } }
	clr_state_flag = TU_IBE_lh_damaged
	clr_state_flag = TU_IBE_lh_severe
}""")
# _quiet 은 이벤트 없이 상태만 바꾼다 (대해일이 여러 등대를 한꺼번에 칠 때 이벤트 하나로 묶는다, 사양서 81)
C.effects.append("""TU_IBE_lh_damage_quiet = {
	set_state_flag = TU_IBE_lh_damaged
	clr_state_flag = TU_IBE_lh_severe
	ROOT = {
		activate_targeted_decision = { target = PREV decision = TU_IBE_lh_stage1 }
		add_to_variable = { TU_IBE_lh_damaged = 1 }
	}
}""")
# 평소의 손상은 깊은 곳의 압력을 조금 빼 준다 (사양서 81)
C.effects.append("""TU_IBE_lh_damage = {
	TU_IBE_lh_damage_quiet = yes
	save_event_target_as = tu_ibe_lh_state
	ROOT = {
		add_to_variable = { TU_IBE_pressure = -%d }
		clamp_variable = { var = TU_IBE_pressure min = 0 max = 100 }
		country_event = { id = tu_ibe_ev.50 }
	}
}""" % PR_VENT)
C.effects.append("""TU_IBE_lh_worsen_quiet = {
	set_state_flag = TU_IBE_lh_severe
	ROOT = {
		activate_targeted_decision = { target = PREV decision = TU_IBE_lh_stage2 }
		add_to_variable = { TU_IBE_lh_severe = 1 }
	}
}""")
C.effects.append("""TU_IBE_lh_worsen = {
	TU_IBE_lh_worsen_quiet = yes
	save_event_target_as = tu_ibe_lh_state
	ROOT = { country_event = { id = tu_ibe_ev.53 } }
}""")
C.effects.append("""TU_IBE_lh_collapse = {
	clr_state_flag = TU_IBE_lighthouse
	clr_state_flag = TU_IBE_lh_damaged
	clr_state_flag = TU_IBE_lh_severe
	save_event_target_as = tu_ibe_lh_state
	ROOT = {
		%s
		%s
		%s
		add_to_variable = { TU_IBE_lh_damaged = -1 }
		add_to_variable = { TU_IBE_lh_severe = -1 }
		country_event = { id = tu_ibe_ev.51 }
	}
}""" % (V("lighthouses", -1), THR(5), FLAG("lighthouse_fell")))

C.d(cat_coast, "restore_lighthouse", "등대 복원", "Restore a Lighthouse",
    ["FROM = { set_state_flag = { flag = TU_IBE_lh_building days = %d value = 1 } }" % (LH_RESTORE_DAYS + 10),
     # 왕실 공병 (사양서 86): 복원 대기 120 -> 60일
     "hidden_effect = {\n\tif = {\n\t\tlimit = { has_country_flag = TU_IBE_engineers }\n\t\tset_country_flag = { flag = TU_IBE_lighthouse_cooldown days = 60 value = 1 }\n\t}\n"
     "\telse = {\n\t\tset_country_flag = { flag = TU_IBE_lighthouse_cooldown days = 120 value = 1 }\n\t}\n}"],
    cost=35, once=False, state_target=True, map_only=True, days_remove=LH_RESTORE_DAYS,
    modifier={"civilian_factory_use": 2},
    remove_effect=["FROM = { clr_state_flag = TU_IBE_lh_building }", """if = {
	limit = {
		has_country_flag = TU_IBE_journal
		FROM = { is_owned_and_controlled_by = ROOT }
	}
	FROM = {
		set_state_flag = TU_IBE_lighthouse
		if = {
			limit = { infrastructure < 5 }
			add_building_construction = { type = infrastructure level = 1 instant_build = yes }
		}
		TU_IBE_lh_update_risk = yes
	}
	%s
	%s
}""" % (V("lighthouses", 1), THR(-2))],
    target=["is_coastal = yes", "is_owned_and_controlled_by = ROOT", "NOT = { has_state_flag = TU_IBE_lighthouse }"],
    available=[LH_FACTORIES, AT_MOST("lighthouses", 4), "NOT = { has_country_flag = TU_IBE_lighthouse_cooldown }",
               "FROM = { NOT = { has_state_flag = TU_IBE_lh_building } }"],
    desc=("이 해안 주의 등대를 복원한다: 정치력 35, %d일 동안 민간 공장 2개 사용. 공사가 끝나면 등대 +1 (최대 5), 위협 -2, 이 주의 기반시설 +1. 복원 사이 120일 (왕실 공병이 있으면 60일).\n복원한 등대는 시테러에게 손상될 수 있다. 해안 요새와 수비대로 위험을 줄인다." % LH_RESTORE_DAYS,
          "Restore this coastal state's lighthouse: 35 political power, 2 civilian factories for %d days. When work ends: lighthouse +1 (max 5), threat -2, +1 infrastructure here. 120 days between restorations (60 with the Royal Engineers).\nRestored lighthouses can be damaged by Sea Terrors. Coastal forts and garrisons lower the risk." % LH_RESTORE_DAYS),
    icon="GFX_decision_generic_construction")

# 위협 표시: 등대가 있는 주마다 위협 구간에 맞는 하나만 보인다 (누를 수 없음, 이름에 구간이 나온다).
# 기간이 있는 디시전(요새·보수)은 진행 중에 대상 조건이 거짓이 되면 취소될 수 있어, 매달 바뀌는 구간은 표시 전용으로 뗀다.
# 설명에는 계산식을 쓰지 않는다 (사양서 81): 무엇이 확률을 올리고 내리는지만 말로
LH_WHY = ("바다의 위협이 높을수록 오르고, 이 주의 해안 요새와 수비대가 많을수록 내려간다. 매달 다시 정해진다.",
          "It rises with the sea threat and falls with this state's coastal forts and garrison. It is reset every month.")
for bid, ko, en, col, lo, hi, rng_ko, rng_en in LH_BANDS:
    band = ["check_variable = { TU_IBE_lh_risk > %s }" % (lo - 0.001) if lo is not None else "",
            "check_variable = { TU_IBE_lh_risk < %s }" % hi if hi is not None else ""]
    C.d(cat_coast, "lh_threat_" + bid, "[FROM.GetName] 등대 — 시테러 위협: §%s%s§!" % (col, ko),
        "[FROM.GetName] Lighthouse — Sea Terror threat: §%s%s§!" % (col, en), [], cost=0, once=False, state_target=True,
        target=["is_owned_and_controlled_by = ROOT", "has_state_flag = TU_IBE_lighthouse",
                "NOT = { has_state_flag = TU_IBE_lh_damaged }"] + [b for b in band if b],
        available=["always = no"],
        desc=("이 등대의 월간 손상 확률: %s.\n%s" % (rng_ko, LH_WHY[0]), "This lighthouse's monthly damage chance: %s.\n%s" % (rng_en, LH_WHY[1])),
        icon="GFX_decision_generic_civil_support", ai=0)

C.d(cat_coast, "lh_fort", "[FROM.GetName] 등대 해안 요새 보강", "Fortify the [FROM.GetName] Lighthouse Coast",
    ["FROM = { set_state_flag = TU_IBE_lh_fort_building }"], cost=30, once=False, state_target=True, days_remove=45,
    modifier={"civilian_factory_use": 2},
    remove_effect=["""FROM = {
	clr_state_flag = TU_IBE_lh_fort_building
	add_building_construction = { type = coastal_bunker level = 1 province = { all_provinces = yes limit_to_coastal = yes } instant_build = yes }
	TU_IBE_lh_update_risk = yes
}"""],
    target=["is_owned_and_controlled_by = ROOT", "OR = { has_state_flag = TU_IBE_lighthouse has_state_flag = TU_IBE_lh_fort_building }"],
    available=[LH_FACTORIES, "FROM = { check_variable = { TU_IBE_lh_fort < %d } }" % LH_FORT_MAX,
               "FROM = { NOT = { has_state_flag = TU_IBE_lh_fort_building } }"],
    desc=("정치력 30, 45일 동안 민간 공장 2개 사용, 끝나면 이 주의 모든 해안 프로빈스에 해안 요새 +1.\n"
          "등대의 손상 확률은 이 주 해안 프로빈스들의 해안 요새 §Y평균§! 단계로 정해진다: 평균 1단계마다 -15%, 최대 3단계 "
          "(한 프로빈스는 3단계까지만 센다). 해안 요새는 시테러에게 가끔 파손되고, 파손된 요새는 건설로 수리된다.",
          "30 political power, 2 civilian factories for 45 days, then +1 coastal fort in every coastal province of this state.\n"
          "This lighthouse's damage chance depends on the §Yaverage§! coastal fort level across the state's coastal provinces: "
          "-15% per average level, up to 3 (each province counts at most 3 levels). Sea Terrors sometimes damage coastal forts, "
          "which are repaired through construction."),
    icon="GFX_decision_generic_fortification", ai=2)

# 손상 미션: 단계마다 45일. 시간이 다 되면 다음 단계로 간다. 보수를 시작하거나 주를 잃으면 취소된다
# 깃발 번역: 조건 툴팁에서 깃발 이름 대신 나온다
C.loc("TU_IBE_lighthouse", "복원된 등대", "Restored Lighthouse")
C.loc("TU_IBE_lh_damaged", "손상된 등대", "Damaged Lighthouse")
C.loc("TU_IBE_lh_severe", "손상 2단계", "Damage Stage 2")
C.loc("TU_IBE_lh_repairing", "등대 보수 중", "Lighthouse Under Repair")
C.loc("TU_IBE_lh_building", "등대 복원 공사 중", "Lighthouse Under Restoration")
C.loc("TU_IBE_lh_fort_building", "해안 요새 공사 중", "Coastal Fort Under Construction")
C.loc("TU_IBE_lh_worsen_tt", "이 등대가 §R손상 2단계§!로 악화됩니다.\n'등대 손상 악화' 사건 발생",
      "This lighthouse worsens to §Rdamage stage 2§!.\n'Lighthouse Damage Worsens' event occurs")
C.loc("TU_IBE_lh_collapse_tt", "이 등대가 무너집니다: 등대 §R-1§!, 바다의 위협 §R+5§!\n'등대 붕괴' 사건 발생",
      "This lighthouse collapses: lighthouses §R-1§!, sea threat §R+5§!\n'Lighthouse Collapsed' event occurs")
LH_STAGES = [
    ("lh_stage1", "§O손상 1단계§!", "§ODamage Stage 1§!", "NOT = { has_state_flag = TU_IBE_lh_severe }", "TU_IBE_lh_worsen",
     "악화", "worsens", "대응하지 않으면 손상 2단계로 악화된다.", "Without a response it worsens to stage 2."),
    ("lh_stage2", "§R손상 2단계§!", "§RDamage Stage 2§!", "has_state_flag = TU_IBE_lh_severe", "TU_IBE_lh_collapse",
     "붕괴", "collapses", "대응하지 않으면 등대가 무너진다 (등대 -1, 위협 +5).", "Without a response the lighthouse collapses (lighthouse -1, threat +5)."),
]
for sid, ko, en, cond, after, verb_ko, verb_en, why_ko, why_en in LH_STAGES:
    C.d(cat_coast, sid, "[FROM.GetName] 등대 %s: %s까지" % (ko, verb_ko),
        "[FROM.GetName] Lighthouse %s: until it %s" % (en, verb_en), [], cost=None, once=True, state_target=True,
        # fire_only_once = yes 가 꼭 있어야 한다. no 면 취소되거나 끝난 미션이 저절로 다시 켜져 45일에서 깜빡인다.
        # activate_targeted_decision 은 fire_only_once 를 무시하므로 다시 손상되면 효과로 또 켤 수 있다.
        # 대상 조건은 취소 조건의 정반대로 쓴다
        target=["is_owned_and_controlled_by = ROOT", "has_state_flag = TU_IBE_lh_damaged",
                "NOT = { has_state_flag = TU_IBE_lh_repairing }", "NOT = { has_state_flag = TU_IBE_lh_purging }", cond],
        # 조건은 그대로 보여 준다. 깃발 이름은 아래 번역 키로 읽을 수 있게 한다
        mission={"days": LH_STAGE_DAYS,
                 "cancel": ["FROM = {\n\tOR = {\n\t\tNOT = { is_owned_and_controlled_by = ROOT }\n\t\tNOT = { has_state_flag = TU_IBE_lh_damaged }\n"
                            "\t\thas_state_flag = TU_IBE_lh_repairing\n\t\thas_state_flag = TU_IBE_lh_purging\n\t\tNOT = { %s }\n\t}\n}" % cond],
                 "timeout": ["custom_effect_tooltip = %s_tt" % after,
                             "hidden_effect = {\n\tFROM = { %s = yes }\n}" % after]},
        desc=("시테러에게 손상된 등대. 손상된 등대는 바다의 위협을 막지 못한다. %s 보수하거나 수비대로 토벌하면 멈춘다." % why_ko,
              "A lighthouse damaged by Sea Terrors. It does not hold back the sea threat. %s Repairing it or clearing it with a garrison stops this." % why_en),
        icon="GFX_decision_generic_civil_support", ai=0)
C.d(cat_coast, "lh_repair", "[FROM.GetName] 등대 보수", "Repair the [FROM.GetName] Lighthouse",
    ["FROM = { set_state_flag = TU_IBE_lh_repairing }"], cost=15, once=False, state_target=True, days_remove=30,
    modifier={"civilian_factory_use": 2},
    remove_effect=["FROM = {\n\tTU_IBE_lh_clear_damage = yes\n\tclr_state_flag = TU_IBE_lh_repairing\n}"],
    target=["is_owned_and_controlled_by = ROOT", "has_state_flag = TU_IBE_lh_damaged"],     # 손상 깃발은 보수가 끝날 때 지운다
    available=[LH_FACTORIES, "FROM = { NOT = { has_state_flag = TU_IBE_lh_repairing } }", "FROM = { NOT = { has_state_flag = TU_IBE_lh_purging } }"],
    desc=("손상된 등대를 고친다: 정치력 15, 30일 동안 민간 공장 2개 사용. 보수를 시작하면 악화가 멈춘다.",
          "Fix the damaged lighthouse: 15 political power, 2 civilian factories for 30 days. Starting repairs stops it worsening."),
    icon="GFX_decision_generic_construction", ai=10)
C.loc("TU_IBE_lh_purge_tt", "이 주에 배치된 인력 §Y30,000§! 이상 (심판관 군단이 있으면 §Y20,000§!)", "§Y30,000§! or more manpower deployed in this state (§Y20,000§! with the Holy Legions)")
PURGE_READY = ("OR = {\n\t\tFROM = { TU_IBE_garrison_%dk = yes }\n\t\tAND = {\n\t\t\thas_country_flag = TU_IBE_legions\n\t\t\tFROM = { TU_IBE_garrison_20k = yes }\n\t\t}\n\t}"
               % (LH_PURGE_MP // 1000))      # 심판관 군단 (사양서 86)
# 해안 토벌 작전 (사양서 81): 기간이 있는 작전. 끝날 때 병력이 남아 있으면 성공, 모자라면 등대가 한 단계 악화된다.
# 주를 잃어 디시전이 끝나지 않아도 작전 깃발은 시간이 지나 저절로 지워진다
C.loc("TU_IBE_lh_purging", "해안 토벌 작전 중", "Coastal Clearing Under Way")
C.loc("TU_IBE_lh_purge_ok_tt", "토벌 성공: 등대의 손상이 사라지고 바다의 위협 §G-3§!, 육군 경험치 §G+2§!.\n싸움의 대가로 이 주의 사단이 습격 피해를 입는다.",
      "Clearing succeeds: the lighthouse damage is removed, sea threat §G-3§!, army experience §G+2§!.\nDivisions in this state take ambush losses in the fighting.")
C.loc("TU_IBE_lh_purge_fail_tt", "병력이 모자라 토벌이 실패한다: 등대가 §R한 단계 악화§!된다 (1단계는 2단계로, 2단계는 붕괴).",
      "Not enough troops remain and the clearing fails: the lighthouse §Rworsens one stage§! (stage 1 to 2, stage 2 collapses).")
C.d(cat_coast, "lh_purge", "[FROM.GetName] 해안 토벌", "Clear the [FROM.GetName] Coast",
    ["FROM = { set_state_flag = { flag = TU_IBE_lh_purging days = %d value = 1 } }" % (LH_PURGE_DAYS + 5)],
    cost=20, once=False, state_target=True, days_remove=LH_PURGE_DAYS,
    remove_effect=["""FROM = { clr_state_flag = TU_IBE_lh_purging }
if = {
	limit = { FROM = { is_owned_and_controlled_by = ROOT has_state_flag = TU_IBE_lh_damaged } }
	if = {
		limit = { FROM = { TU_IBE_garrison_%dk = yes } }
		custom_effect_tooltip = TU_IBE_lh_purge_ok_tt
		hidden_effect = {
			FROM = {
				TU_IBE_lh_clear_damage = yes
				TU_IBE_raid_damage = yes
			}
			%s
			if = {
				limit = { has_country_flag = TU_IBE_studies }
				%s
			}
			army_experience = 2
		}
	}
	else = {
		custom_effect_tooltip = TU_IBE_lh_purge_fail_tt
		hidden_effect = {
			FROM = {
				if = {
					limit = { has_state_flag = TU_IBE_lh_severe }
					TU_IBE_lh_collapse = yes
				}
				else = {
					TU_IBE_lh_worsen = yes
				}
			}
		}
	}
}""" % (LH_PURGE_END_MP // 1000, THR(-3), THR(-2))],
    target=["is_owned_and_controlled_by = ROOT", "has_state_flag = TU_IBE_lh_damaged", "NOT = { has_state_flag = TU_IBE_lh_repairing }"],
    available=["custom_trigger_tooltip = {\n\ttooltip = TU_IBE_lh_purge_tt\n\t%s\n}" % PURGE_READY,
               "FROM = { NOT = { has_state_flag = TU_IBE_lh_purging } }"],
    desc=("이 주에 병력 3만 이상이 있으면 %d일 동안 시테러를 몰아낸다. 작전 중에는 손상이 악화되지 않는다.\n"
          "끝날 때 이 주에 병력 %s만 이상이 남아 있으면 성공: 손상이 사라지고 위협 -3, 육군 경험치 +2, 이 주의 사단은 습격 피해를 입는다.\n"
          "병력이 모자라면 실패하고 등대가 한 단계 악화된다 (1단계는 2단계로, 2단계는 붕괴)." % (LH_PURGE_DAYS, LH_PURGE_END_MP // 10000),
          "With 30,000+ manpower in this state, spend %d days driving off the Sea Terrors. The damage does not worsen during the operation.\n"
          "If %s0,000+ manpower is still here when it ends, it succeeds: the damage is removed, threat -3, army experience +2, and divisions here take ambush losses.\n"
          "Otherwise it fails and the lighthouse worsens one stage (stage 1 to 2, stage 2 collapses)." % (LH_PURGE_DAYS, LH_PURGE_END_MP // 10000)),
    icon="GFX_decision_generic_military", ai=5)


# ---------- 침식 (사양서 82 2절): 위협이 높으면 해안 주가 실제로 무너지고, 거듭되면 핵심을 잃는다
ERODE_AT, ERODE_TWICE_AT = 70, 90   # 매달 한 곳 / 두 곳 + 버려진 해안
ERODE_CORE = 3                       # 한 주가 이만큼 침식되면 핵심 상실
RECLAIM_COST, RECLAIM_DAYS, RECLAIM_MAX_THREAT = 50, 90, 49
C.loc("TU_IBE_abandoned_coast", "버려진 해안", "Abandoned Coast")
C.loc("TU_IBE_abandoned", "버려진 해안", "Abandoned Coast")
C.effects.append("""TU_IBE_erode_state = {
	set_state_flag = { flag = TU_IBE_eroded_now days = 2 value = 1 }
	if = {
		limit = { infrastructure > 0 }
		damage_building = { type = infrastructure damage = 1 }
	}
	if = {
		limit = { industrial_complex > 0 }
		damage_building = { type = industrial_complex damage = 1 }
	}
	add_to_variable = { TU_IBE_erosion = 1 }
	save_event_target_as = tu_ibe_ero_state
	if = {
		limit = {
			is_core_of = IBE
			check_variable = { TU_IBE_erosion > %(core)s }
			OR = {
				ROOT = { NOT = { has_country_flag = TU_IBE_barriers } }
				check_variable = { TU_IBE_erosion > %(core2)s }
			}
		}
		remove_core_of = IBE
		set_state_flag = TU_IBE_abandoned
		set_variable = { TU_IBE_erosion = 0 }
		ROOT = { country_event = { id = tu_ibe_ev.61 } }
	}
	else = {
		ROOT = { country_event = { id = tu_ibe_ev.20 } }
	}
}""" % dict(core=ERODE_CORE - 0.01, core2=ERODE_CORE + 0.99))
C.effects.append("""TU_IBE_erosion_monthly = {
	if = {
		limit = { check_variable = { TU_IBE_threat > %(one)s } }
		random_owned_controlled_state = {
			limit = { TU_IBE_home_coast = yes }
			TU_IBE_erode_state = yes
		}
	}
	if = {
		limit = { check_variable = { TU_IBE_threat > %(two)s } }
		random_owned_controlled_state = {
			limit = {
				TU_IBE_home_coast = yes
				NOT = { has_state_flag = TU_IBE_eroded_now }
			}
			TU_IBE_erode_state = yes
		}
		every_owned_state = {
			limit = { TU_IBE_home_coast = yes }
			add_dynamic_modifier = { modifier = TU_IBE_abandoned_coast days = 32 }
		}
	}
}""" % dict(one=ERODE_AT - 0.01, two=ERODE_TWICE_AT - 0.01))
C.ev(61, ("잃어버린 해안", "The Lost Coast"),
     ("[tu_ibe_ero_state.GetName]의 마지막 주민들이 내륙으로 떠났다. 바다가 가져간 땅을 더는 사람의 땅이라 부를 수 없다.\n\n"
      "이 주는 더 이상 이베리아의 핵심 영토가 아니다. 바다의 위협이 %d 아래로 내려가면 '버려진 해안 되찾기'로 다시 사람을 들일 수 있다." % (RECLAIM_MAX_THREAT + 1),
      "The last inhabitants of [tu_ibe_ero_state.GetName] have left for the interior. The land the sea has taken can no longer be called a land of people.\n\n"
      "This state is no longer Iberian core territory. Once the sea threat drops below %d, 'Reclaim the Abandoned Coast' can resettle it." % (RECLAIM_MAX_THREAT + 1)),
     [("바다가 이겼다… 지금은.", "The sea has won... for now.", [], 1)], picture="GFX_report_event_generic_ruins")
C.d(cat_coast, "reclaim_coast", "[FROM.GetName] 버려진 해안 되찾기", "Reclaim the Abandoned [FROM.GetName] Coast",
    ["FROM = { set_state_flag = { flag = TU_IBE_reclaiming days = %d value = 1 } }" % (RECLAIM_DAYS + 5)],
    cost=RECLAIM_COST, once=False, state_target=True, days_remove=RECLAIM_DAYS, modifier={"civilian_factory_use": 1},
    remove_effect=["""FROM = { clr_state_flag = TU_IBE_reclaiming }
if = {
	limit = {
		has_country_flag = TU_IBE_journal
		FROM = { is_owned_and_controlled_by = ROOT }
	}
	FROM = {
		add_core_of = IBE
		clr_state_flag = TU_IBE_abandoned
	}
}"""],
    target=["is_owned_and_controlled_by = ROOT", "has_state_flag = TU_IBE_abandoned"],
    available=["OR = {\n\t%s\n\tAND = {\n\t\thas_country_flag = TU_IBE_engineers\n\t\t%s\n\t}\n}" % (AT_MOST("threat", RECLAIM_MAX_THREAT), AT_MOST("threat", 69)), "num_of_civilian_factories_available_for_projects > 0",
               "FROM = { NOT = { has_state_flag = TU_IBE_reclaiming } }"],
    desc=("바다에 내준 해안에 다시 사람을 들인다: %d일 동안 민간 공장 1개 사용. 끝나면 이 주가 다시 이베리아의 핵심 영토가 된다.\n바다의 위협이 %d 아래일 때만 시작할 수 있다 (왕실 공병이 있으면 70)." % (RECLAIM_DAYS, RECLAIM_MAX_THREAT + 1),
          "Resettle a coast lost to the sea: 1 civilian factory for %d days. When done, this state becomes Iberian core territory again.\nCan only start while the sea threat is below %d (70 with the Royal Engineers)." % (RECLAIM_DAYS, RECLAIM_MAX_THREAT + 1)),
    icon="GFX_decision_generic_construction", ai=4)

# ---------- 심해의 압력과 대해일 (사양서 81)
# 위협을 낮게 눌러 둘수록 압력이 쌓이고, 100이 되면 대해일이 등대를 한꺼번에 친다
C.effects.append("""TU_IBE_pressure_monthly = {
	if = {
		limit = { has_country_flag = TU_IBE_ishar_route }
		set_variable = { TU_IBE_pressure = 0 }
	}
	else = {
		if = {
			limit = { check_variable = { TU_IBE_threat < %(pivot)d } }
			set_temp_variable = { tu_ibe_pr = %(pivot)d }
			subtract_from_temp_variable = { tu_ibe_pr = TU_IBE_threat }
			divide_temp_variable = { tu_ibe_pr = %(div)d }
			if = {
				limit = { has_country_flag = TU_IBE_alarm }
				multiply_temp_variable = { tu_ibe_pr = 0.5 }
			}
			add_to_variable = { TU_IBE_pressure = tu_ibe_pr }
		}
		else_if = {
			limit = { check_variable = { TU_IBE_threat > %(rel_at)s } }
			add_to_variable = { TU_IBE_pressure = -%(rel)d }
		}
		# 교단이 바다를 부른다: 위협과 상관없이 세력 ÷ %(cdiv)d
		set_temp_variable = { tu_ibe_pc = TU_IBE_cult }
		divide_temp_variable = { tu_ibe_pc = %(cdiv)d }
		if = {
			limit = { has_country_flag = TU_IBE_alarm }
			multiply_temp_variable = { tu_ibe_pc = 0.5 }
		}
		add_to_variable = { TU_IBE_pressure = tu_ibe_pc }
		clamp_variable = { var = TU_IBE_pressure min = 0 max = 100 }
		if = {
			limit = {
				check_variable = { TU_IBE_pressure > %(warn)s }
				NOT = { has_country_flag = TU_IBE_wave_warned }
			}
			set_country_flag = TU_IBE_wave_warned
			country_event = { id = tu_ibe_ev.60 }
		}
		# 대해일 없이 압력이 빠지면 경고를 거둔다 (다음에 다시 70을 넘으면 또 경고한다). 해 둔 대비는 다음 대해일까지 남는다
		if = {
			limit = {
				check_variable = { TU_IBE_pressure < 50 }
				has_country_flag = TU_IBE_wave_warned
			}
			clr_country_flag = TU_IBE_wave_warned
		}
		if = {
			limit = { check_variable = { TU_IBE_pressure > 99.99 } }
			TU_IBE_great_wave = yes
		}
	}
}""" % dict(pivot=PR_PIVOT, div=PR_DIV, rel_at=PR_RELEASE_AT - 0.01, rel=PR_RELEASE, warn=PR_WARN - 0.01, cdiv=PR_CULT_DIV))
# 대해일 때 이 등대의 손상 확률 -> 임시 변수 tu_ibe_wr (요새·수비대 보정은 평소 손상 확률과 같다)
C.effects.append("""TU_IBE_lh_wave_risk = {
	set_temp_variable = { tu_ibe_wr = %d }
	set_temp_variable = { tu_ibe_f = TU_IBE_lh_fort }
	multiply_temp_variable = { tu_ibe_f = -0.15 }
	add_to_temp_variable = { tu_ibe_f = 1 }
	multiply_temp_variable = { tu_ibe_wr = tu_ibe_f }
%s
	if = {
		limit = { check_variable = { tu_ibe_wr < %d } }
		set_temp_variable = { tu_ibe_wr = %d }
	}
	if = {
		limit = { ROOT = { has_country_flag = TU_IBE_wall } }
		multiply_temp_variable = { tu_ibe_wr = 0.8 }
	}
	if = {
		limit = { ROOT = { has_country_flag = TU_IBE_wave_kindled } }
		multiply_temp_variable = { tu_ibe_wr = %s }
	}
}""" % (WAVE_BASE, "\n".join(
    "\t%sif = {\n\t\tlimit = { TU_IBE_garrison_%dk = yes }\n\t\tmultiply_temp_variable = { tu_ibe_wr = %s }\n\t}"
    % ("else_" if i else "", mp // 1000, f) for i, (mp, f) in enumerate(LH_GARRISON)), WAVE_MIN, WAVE_MIN, KINDLE_MULT))
C.effects.append("""TU_IBE_great_wave = {
	set_variable = { TU_IBE_pressure = 0 }
	set_country_flag = TU_IBE_wave_survived
	clr_country_flag = TU_IBE_wave_warned
	set_variable = { TU_IBE_wave_hit = 0 }
	set_variable = { TU_IBE_wave_worse = 0 }
	every_owned_state = {
		limit = { has_state_flag = TU_IBE_lighthouse }
		if = {
			limit = {
				NOT = { has_state_flag = TU_IBE_lh_damaged }
				NOT = { has_state_flag = TU_IBE_lh_repairing }
			}
			TU_IBE_lh_wave_risk = yes
			set_temp_variable_to_random = { var = tu_ibe_roll min = 0 max = 100 }
			if = {
				limit = { check_variable = { tu_ibe_roll < tu_ibe_wr } }
				TU_IBE_lh_damage_quiet = yes
				ROOT = { add_to_variable = { TU_IBE_wave_hit = 1 } }
			}
		}
		else_if = {
			limit = {
				has_state_flag = TU_IBE_lh_damaged
				NOT = { has_state_flag = TU_IBE_lh_severe }
				NOT = { has_state_flag = TU_IBE_lh_repairing }
				NOT = { has_state_flag = TU_IBE_lh_purging }
			}
			TU_IBE_lh_worsen_quiet = yes
			ROOT = { add_to_variable = { TU_IBE_wave_worse = 1 } }
		}
		if = {
			limit = {
				TU_IBE_garrison_10k = yes
				ROOT = { NOT = { has_country_flag = TU_IBE_wave_evacuated } }
			}
			TU_IBE_raid_damage = yes
		}
	}
	set_variable = { TU_IBE_wave_thr = %d }
	set_variable = { TU_IBE_wave_cult = %d }
	if = {
		limit = { has_country_flag = TU_IBE_plan }
		set_variable = { TU_IBE_wave_thr = %d }
		set_variable = { TU_IBE_wave_cult = %d }
	}
	if = {
		limit = { has_country_flag = TU_IBE_wave_evacuated }
		set_variable = { TU_IBE_wave_cult = 0 }
	}
	add_to_variable = { TU_IBE_threat = TU_IBE_wave_thr }
	clamp_variable = { var = TU_IBE_threat min = 0 max = 100 }
	add_to_variable = { TU_IBE_cult = TU_IBE_wave_cult }
	clamp_variable = { var = TU_IBE_cult min = %d max = 100 }
	clr_country_flag = TU_IBE_wave_kindled
	clr_country_flag = TU_IBE_wave_evacuated
	country_event = { id = tu_ibe_ev.59 }
}""" % (WAVE_THREAT, WAVE_CULT, (WAVE_THREAT + 1) // 2, WAVE_CULT // 2, MINV["cult"]))
C.ev(59, ("대해일", "The Great Tide"),
     ("오랫동안 잠잠하던 바다가 한밤중에 일어섰다. 검은 물결이 해안을 덮치고, 그 물결 속에서 셀 수 없는 그림자가 기어올랐다.\n\n"
      "새로 손상된 등대: §R[?TU_IBE_wave_hit|0]§!\n손상 2단계로 악화된 등대: §R[?TU_IBE_wave_worse|0]§!\n"
      "바다의 위협 §R+[?TU_IBE_wave_thr|0]§!, 심해교단 세력 §R+[?TU_IBE_wave_cult|0]§!. 해안 대피령을 내리지 않은 곳에서는 수비대도 습격을 받았다.",
      "After a long silence, the sea rose in the night. Black waves swept over the coast, and countless shadows crawled up out of them.\n\n"
      "Lighthouses newly damaged: §R[?TU_IBE_wave_hit|0]§!\nLighthouses worsened to stage 2: §R[?TU_IBE_wave_worse|0]§!\n"
      "Sea threat §R+[?TU_IBE_wave_thr|0]§!, Deep Sea Cult §R+[?TU_IBE_wave_cult|0]§!. Where the coast was not evacuated, garrisons were ambushed as well."),
     [("모든 손을 해안으로!", "Every hand to the coast!", [], 1)], picture="GFX_report_event_generic_ruins")
C.ev(60, ("폭풍 전야", "Before the Storm"),
     ("바다가 지나치게 조용하다. 어부들은 물고기가 사라졌다고 하고, 늙은 등대지기들은 이런 고요 뒤에는 늘 무언가가 온다고 말한다.\n\n"
      "깊은 곳의 압력이 차오르고 있다. 넘치면 대해일이 등대들을 한꺼번에 덮친다. 해안 요새와 수비대를 갖춰 두어라.\n"
      "해안 디시전에서 §Y등대 불 강화§!와 §Y해안 대피령§!으로 대비할 수 있다.",
      "The sea is far too quiet. Fishermen say the fish have vanished, and the old lighthouse keepers say something always follows a calm like this.\n\n"
      "Pressure is building in the deep. When it overflows, a great tide will strike every lighthouse at once. Prepare coastal forts and garrisons.\n"
      "The coastal decisions §YKindle the Lighthouses§! and §YEvacuate the Coast§! can prepare us."),
     [("경계를 늦추지 마라.", "Stay on guard.", [], 1)])
# 압력 표시 (사양서 81 2절): 디시전이 아니라 '해안' 분류 설명 맨 윗줄에 "심해: ○○" 한 줄로 보인다.
# 스크립트 로컬라이제이션이 구간에 맞는 문구를 고른다. 이샤믈라 루트에서는 빈 줄. 계산식은 화면에 쓰지 않는다
PR_BANDS = [("storm", "§R폭풍 전야§!", "§RBefore the Storm§!", "check_variable = { TU_IBE_pressure > %s }" % (PR_WARN - 0.01)),
            ("uneasy", "§Y불길한 고요§!", "§YOminous Calm§!", "check_variable = { TU_IBE_pressure > 39.99 }"),
            ("calm", "§G잠잠함§!", "§GCalm§!", "always = yes")]
C.loc("TU_IBE_deep_none", "", "")
for _b, _ko, _en, _ in PR_BANDS:
    C.loc("TU_IBE_deep_" + _b, "심해: %s\n\n" % _ko, "The Deep: %s\n\n" % _en)
DEEP_SLOC = "defined_text = {\n\tname = TU_IBE_GetDeepState\n\ttext = {\n\t\ttrigger = { has_country_flag = TU_IBE_ishar_route }\n\t\tlocalization_key = TU_IBE_deep_none\n\t}\n%s}\n" % "".join(
    "\ttext = {\n\t\ttrigger = { %s }\n\t\tlocalization_key = TU_IBE_deep_%s\n\t}\n" % (cond, b) for b, _, _, cond in PR_BANDS)
# 폭풍 전야 대비 (사양서 81 5절): 경고(압력 70)부터 대해일까지만 보인다. 대해일 한 번에 한 번씩, 대해일이 오면 깃발을 지운다
WAVE_PREP = ["NOT = { %s }" % HAS("ishar_route"), "has_country_flag = TU_IBE_wave_warned"]
C.loc("TU_IBE_wave_kindled", "등대 불 강화", "Lighthouses Kindled")
C.loc("TU_IBE_wave_evacuated", "해안 대피령", "Coast Evacuated")
C.d(cat_coast, "wave_kindle", "등대 불 강화", "Kindle the Lighthouses", ["set_country_flag = TU_IBE_wave_kindled"], cost=KINDLE_COST, once=False,
    visible=WAVE_PREP, available=["NOT = { has_country_flag = TU_IBE_wave_kindled }"],
    desc=("등대지기를 늘리고 기름을 쏟아부어 밤새 불을 밝힌다. 다음 대해일 때 등대마다 손상 확률이 §G절반§!이 된다 (최소값도 절반).",
          "More keepers and barrels of oil keep every light burning all night. At the next Great Tide each lighthouse's damage chance is §Ghalved§! (the minimum too)."),
    icon="GFX_decision_generic_civil_support", ai=3)
C.d(cat_coast, "wave_evacuate", "해안 대피령", "Evacuate the Coast", ["set_country_flag = TU_IBE_wave_evacuated", "add_stability = %s" % EVAC_STAB],
    cost=EVAC_COST, once=False, visible=WAVE_PREP, available=["NOT = { has_country_flag = TU_IBE_wave_evacuated }"],
    desc=("해안 마을 사람들과 수비대를 내륙으로 물린다 (안정도 %d%%). 다음 대해일 때 수비대가 습격을 받지 않고, 심해교단도 늘지 않는다." % round(EVAC_STAB * 100),
          "Pull the coastal villagers and garrisons inland (stability %d%%). At the next Great Tide garrisons are not ambushed and the Deep Sea Cult does not grow." % round(EVAC_STAB * 100)),
    icon="GFX_decision_generic_military", ai=2)

C.ev(50, ("등대 손상", "Lighthouse Damaged"),
     ("[tu_ibe_lh_state.GetName]의 등대가 시테러의 습격으로 손상되었다. 불빛이 꺼진 해안으로 무언가가 기어오르고 있다.\n\n"
      "손상 1단계다. %d일 안에 보수하거나 수비대로 토벌하지 않으면 손상 2단계로 악화되고, 다시 %d일이 지나면 무너진다." % (LH_STAGE_DAYS, LH_STAGE_DAYS),
      "The lighthouse at [tu_ibe_lh_state.GetName] has been damaged by a Sea Terror attack. Something is crawling up the darkened shore.\n\n"
      "This is damage stage 1. Unless it is repaired or cleared by a garrison within %d days it worsens to stage 2, and %d days after that it collapses." % (LH_STAGE_DAYS, LH_STAGE_DAYS)),
     [("보수를 서두르라.", "Hurry the repairs.", [], 1)])
CULT_TRIGGER = [JOURNAL, "NOT = { %s }" % HAS("ishar_route")]
C.idea("cult_unrest", "교단 소요", "Cult Unrest", {"stability_factor": -0.05, "political_power_gain": -0.1}, "generic_central_management",
       ("심해교단의 소요가 해안을 뒤흔듭니다.", "Cult unrest is shaking the coast."))
C.ev(54, ("퍼져 가는 포교", "The Preaching Spreads"),
     ("심해를 찬양하는 설교가 어촌마다 퍼지고 있다. 사람들은 밤마다 바다 쪽을 바라본다.",
      "Sermons praising the deep are spreading through the fishing towns. At night, people stare out to sea."),
     [("단속을 늘려라.", "Step up the crackdown.", ["add_stability = -0.02"], 1), ("두려움이 번지게 둘 수 없다.", "We cannot let fear spread.", ["add_war_support = -0.02"], 1)],
     trigger=CULT_TRIGGER + [AT_LEAST("cult", 40)], mtth=120, fire_once=False)
C.ev(55, ("등대 파괴 공작", "Lighthouse Sabotage"),
     ("교단의 신도들이 등대에 숨어들어 불을 꺼뜨렸다. 등대 하나가 손상되었다.",
      "Cultists slipped into a lighthouse and put out its light. A lighthouse has been damaged."),
     [("어떻게 들어온 거지?", "How did they get in?", ["""hidden_effect = {
	random_owned_state = {
		limit = {
			has_state_flag = TU_IBE_lighthouse
			NOT = { has_state_flag = TU_IBE_lh_damaged }
			NOT = { has_state_flag = TU_IBE_lh_repairing }
		}
		TU_IBE_lh_damage = yes
	}
}"""], 1)],
     trigger=CULT_TRIGGER + ["NOT = { %s }" % HAS("monks"), AT_LEAST("cult", 60), "any_owned_state = { has_state_flag = TU_IBE_lighthouse NOT = { has_state_flag = TU_IBE_lh_damaged } }"],
     mtth=150, fire_once=False)
C.ev(56, ("해안 봉기", "Coastal Uprising"),
     ("교단의 깃발이 해안 마을에 걸렸다. 신도들이 공공연히 무기를 들고 있다.",
      "Cult banners hang over the coastal towns. Worshippers openly carry arms."),
     [("질서를 되찾아야 한다.", "Order must be restored.", ["add_timed_idea = { idea = TU_IBE_cult_unrest days = 180 }", "add_stability = -0.03"], 1)],
     trigger=CULT_TRIGGER + [AT_LEAST("cult", 80), "NOT = { has_idea = TU_IBE_cult_unrest }"], mtth=120, fire_once=False)
C.ev(57, ("상흔이 아물다", "The Scars Heal"),
     ("공장 굴뚝에서 다시 연기가 오른다. 대침묵 이후 처음으로, 이베리아의 산업이 제 속도를 되찾았다.",
      "Smoke rises from the factory chimneys again. For the first time since the Great Silence, Iberia's industry has found its pace."),
     [("이제야 숨을 쉰다.", "At last we can breathe.", [], 1)])
C.ev(58, ("공포가 걷히다", "The Fear Lifts"),
     ("바다가 오래 잠잠하자 어부들이 다시 먼바다로 배를 띄운다. 해안 마을에 밤새 불이 켜져 있다.",
      "With the sea quiet for so long, the fishermen sail into deep water again. Lights burn all night in the coastal towns."),
     [("이 평온이 오래가길.", "May this calm last.", [], 1)])
C.ev(53, ("등대 손상 악화", "Lighthouse Damage Worsens"),
     ("[tu_ibe_lh_state.GetName]의 등대가 손상 2단계로 악화되었다. 등탑 곳곳이 갈라지고 불빛은 거의 보이지 않는다.\n\n"
      "%d일 안에 보수하거나 수비대로 토벌하지 않으면 등대는 무너진다." % LH_STAGE_DAYS,
      "The lighthouse at [tu_ibe_lh_state.GetName] has worsened to damage stage 2. The tower is cracking and its light can barely be seen.\n\n"
      "Unless it is repaired or cleared by a garrison within %d days, it will collapse." % LH_STAGE_DAYS),
     [("당장 사람을 보내라.", "Send people at once.", [], 1)])
C.ev(51, ("등대 붕괴", "Lighthouse Collapsed"),
     ("[tu_ibe_lh_state.GetName]의 등대가 끝내 무너졌다. 해안 마을 사람들은 다시 밤을 두려워하게 되었다.",
      "The lighthouse at [tu_ibe_lh_state.GetName] has finally collapsed. The coastal villagers fear the night once more."),
     [("다시 세울 것이다.", "We will raise it again.", [], 1)])
C.ev(52, ("해안 수비대 습격", "Coastal Garrison Ambushed"),
     ("[tu_ibe_raid_state.GetName] 해안을 지키던 수비대가 밤사이 시테러의 습격을 받았다. 놈들을 물리쳤지만 피해가 적지 않다.\n\n"
      "그 주에 있던 사단의 조직력이 30%, 내구도가 5% 줄었다.",
      "The garrison guarding the [tu_ibe_raid_state.GetName] coast was ambushed by Sea Terrors in the night. They were driven off, but not without losses.\n\n"
      "Divisions in that state lost 30% organisation and 5% strength."),
     [("전사자들을 기린다.", "Honour the fallen.",
       ["army_experience = 2", THR(-1)], 1)])
NOT_ISHAR = "NOT = { %s }" % HAS("ishar_route")
STUDIES = "if = {\n\tlimit = { has_country_flag = TU_IBE_studies }\n\t%s\n}" % THR(-2)     # 바다의 위협 연구 (사양서 84)
C.d(cat_coast, "cult_hunt", "심판관 토벌대", "Inquisitor Hunting Parties", [CULT(-12), "TU_IBE_cult_net = yes"], cost=40, once=False, days_re_enable=90,
    visible=[HAS("path_inq"), NOT_ISHAR], icon="GFX_decision_generic_police_action",
    desc=("심판관의 나라만이 보낼 수 있는 토벌대가 교단의 거점을 쫓습니다.",
          "Hunting parties that only the State of the Inquisitors can send chase the cult to its strongholds."))
C.d(cat_coast, "cult_inquiry", "이단 심문", "Heresy Inquiry", [CULT(-8), "TU_IBE_cult_net = yes", "if = {\n\tlimit = { has_country_flag = TU_IBE_tribunal }\n\tadd_political_power = 15\n}"], cost=35, once=False, days_re_enable=120,     # -5·50·180일 -> (사양서 84)
   
    visible=[NOT_ISHAR], icon="GFX_decision_generic_police_action",
    desc=("마을마다 심문관을 보내 숭배자를 찾습니다. 교단의 뿌리까지 닿지는 못합니다.",
          "Inquisitors go from village to village looking for worshippers. They cannot reach the cult's roots."))
C.d(cat_coast, "cult_raid", "지하실 급습", "Raid the Cellars", [CULT(-15), "TU_IBE_cult_net = yes"], cost=50, once=False, days_re_enable=240,
    visible=[NOT_ISHAR, "has_completed_focus = TU_IBE_elite_inquisitors"], icon="GFX_decision_generic_military",
    desc=("정예 심판관들이 교단의 집회 장소를 덮칩니다.", "Elite inquisitors storm the cult's meeting places."))
C.d(cat_coast, "cult_tribunal", "대심문", "The Grand Inquisition", [CULT(-30), "TU_IBE_cult_net = yes", "add_stability = -0.03"], cost=75, once=False, days_re_enable=365,
    visible=[NOT_ISHAR, "has_completed_focus = TU_IBE_judgement_day"], icon="GFX_decision_generic_operation",
    desc=("온 나라를 뒤져 교단의 지도자들을 끌어냅니다. 민심의 대가가 따릅니다.",
          "The whole country is turned over to drag out the cult's leaders, at a cost to public trust."))
# 누구나 쓰는 교단 대응 (사양서 84): 즉효(심문), 군대(거점 소탕), 공장(구호)
C.loc("TU_IBE_den_mp_tt", "이베리아 해안 주 한 곳에 배치된 인력 §Y20,000§! 이상", "§Y20,000§! or more manpower deployed in one Iberian coastal state")
C.loc("TU_IBE_den_ok_tt", "끝날 때도 병력이 남아 있으면: 심해교단 세력 §G-10§!, 육군 경험치 §G+3§!", "If the troops are still there at the end: Deep Sea Cult §G-10§!, army experience §G+3§!")
DEN_TROOPS = "any_owned_state = { TU_IBE_home_coast = yes TU_IBE_garrison_20k = yes }"
C.d(cat_coast, "cult_den_raid", "교단 거점 소탕", "Storm the Cult's Dens", ["add_manpower = -1000"], cost=20, once=False, days_remove=30, days_re_enable=90,
    visible=[NOT_ISHAR], icon="GFX_decision_generic_military", ai=8,
    available=["custom_trigger_tooltip = {\n\ttooltip = TU_IBE_den_mp_tt\n\t%s\n}" % DEN_TROOPS],
    remove_effect=["custom_effect_tooltip = TU_IBE_den_ok_tt\nhidden_effect = {\n\tif = {\n\t\tlimit = { %s }\n\t\t%s\n\t\tTU_IBE_cult_net = yes\n\t\tarmy_experience = 3\n\t}\n}" % (DEN_TROOPS, CULT(-10))],
    desc=("해안 수비대가 절벽의 동굴과 버려진 예배당을 하나씩 뒤집니다.", "Coastal garrisons clear the cliff caves and abandoned chapels one by one."))
C.d(cat_coast, "cult_relief", "해안 마을 구호", "Relief for the Coastal Towns", [], cost=25, once=False, days_remove=60, days_re_enable=120,
    modifier={"civilian_factory_use": 2}, visible=[NOT_ISHAR], available=[LH_FACTORIES], remove_effect=[CULT(-8), "if = {\n\tlimit = { has_country_flag = TU_IBE_tolerance }\n\t%s\n}" % CULT(-4), "TU_IBE_cult_net = yes", "add_stability = 0.02"],
    icon="GFX_decision_generic_civil_support", ai=5,
    desc=("배고픈 마을일수록 교단의 빵을 먼저 받습니다. 우리가 먼저 빵을 보냅니다.", "The hungriest towns are the first to take the cult's bread. We will send ours sooner."))
C.d(cat_coast, "specimen_show", "심해 표본 공개", "Display the Deep Sea Specimens", [CULT(-10), "TU_IBE_cult_net = yes", "add_war_support = 0.02"], cost=30, once=False, days_re_enable=180,
    visible=[NOT_ISHAR, HAS("samples")], icon="GFX_decision_generic_civil_support", ai=6,
    desc=("광장에 표본을 내놓습니다. 피를 흘리고 썩는 것은 신이 아닙니다.", "The specimens are shown in the square. What bleeds and rots is no god."))
C.d(cat_coast, "hunter_strike", "심해 둥지 급습", "Strike the Deep Nests", [CULT(-10), "TU_IBE_cult_net = yes", THR(-5), "add_manpower = -1000"], cost=40, once=False, days_re_enable=120,
    visible=[NOT_ISHAR, HAS("scouting")], icon="GFX_decision_generic_operation", ai=8,
    desc=("사냥꾼들이 표시해 둔 둥지로 내려갑니다. 그곳에는 교단의 제단도 있습니다.", "The hunters descend on the nests they marked. The cult keeps altars there too."))
C.d(cat_coast, "coast_sweep", "해안 일제 소탕", "Sweep the Coast", [THR(-15)], cost=50, once=False, days_re_enable=240,
    visible=["has_completed_focus = TU_IBE_anti_creature"], icon="GFX_decision_generic_naval",
    desc=("대괴물 전술을 익힌 부대가 해안을 따라 시테러를 몰아냅니다.", "Troops trained in anti-creature tactics drive the Sea Terrors along the coast."))
C.d(cat_coast, "deep_purge", "심해 대비 작전", "Deep Sea Defence Operation", [THR(-30)], cost=100, once=False, days_re_enable=365,
    visible=["has_completed_focus = TU_IBE_deep_sea_plan"], icon="GFX_decision_generic_operation",
    desc=("심해 대비 계획에 따라 해안 전체를 정리합니다.", "Clears the whole coast under the Deep Sea Defence Plan."))
C.d(cat_coast, "coastal_patrol", "해안 순찰", "Coastal Patrol", [THR(-4), STUDIES, "army_experience = 5"], cost=25, once=False, days_re_enable=120,     # 180 -> 120 (사양서 82)
    icon="GFX_decision_generic_naval")
C.d(cat_coast, "purification", "정화 작전", "Purification Operation", [THR(-8), "add_stability = -0.02", INQ("0.05")], cost=75, once=False,
    days_re_enable=365, icon="GFX_decision_generic_operation")
C.d(cat_coast, "evacuate_town", "해안 마을 소개", "Evacuate a Coastal Town", ["add_stability = 0.03", "add_manpower = -2000"], cost=25,
    once=False, days_re_enable=180, available=[AT_LEAST("threat", 50)])
C.d(cat_coast, "hunters_contact", "어비셜 헌터스 수소문", "Seek the Abyssal Hunters", [EV(25)], cost=75, once=True,
    visible=["has_completed_focus = TU_IBE_abyssal_rumours"], available=["NOT = { %s }" % HAS("hunters_met")])
C.d(cat_coast, "sea_research", "심해 연구 지원", "Fund Deep Sea Research",
    ["add_tech_bonus = { name = TU_IBE_sea_research bonus = 0.75 uses = 1 category = electronics }"],
    cost=50, once=False, days_re_enable=240, visible=["has_completed_focus = TU_IBE_sea_studies"])
# 세력 균형 줄다리기 디시전("심판소와 왕관" 분류)은 사양서 37에서 삭제. 심판관 모집은 해안 분류로.
C.d(cat_coast, "inquisitor_recruits", "심판관 모집", "Recruit Inquisitors",
    ["TU_IBE_inq_template = yes",
     "capital_scope = { create_unit = { division = \"division_template = \\\"TU_IBE_inquisitors\\\" start_experience_factor = 0.5 start_equipment_factor = 1\" owner = IBE count = 2 } }"],
    cost=75, once=False, days_re_enable=240, visible=["has_completed_focus = TU_IBE_inquisitor_guard"], icon="GFX_decision_generic_military")
C.effects.append("""TU_IBE_inq_template = {
	if = {
		limit = { NOT = { has_country_flag = TU_IBE_inq_template_done } }
		set_country_flag = TU_IBE_inq_template_done
		division_template = {
			name = "TU_IBE_inquisitors"
			is_locked = no
			priority = 2
			regiments = {
				infantry = { x = 0 y = 0 }
				infantry = { x = 0 y = 1 }
				infantry = { x = 1 y = 0 }
				infantry = { x = 1 y = 1 }
			}
		}
	}
}""")
cat_for = C.category("foreign", "해안 연맹", "Coastal League", icon="GFX_decision_category_generic_foreign_policy", visible=[HAS("league")])
C.d(cat_for, "found_league", "해안 연맹 결성", "Found the Coastal League", ["create_faction = TU_IBE_league"], cost=50, available=["is_in_faction = no"])
C.loc("TU_IBE_league", "해안 연맹", "Coastal League")
C.d(cat_for, "invite_league", "연맹 초청", "Invite to the League", ["add_to_faction = FROM"], cost=50, once=False, days_re_enable=90,
    visible=["is_faction_leader = yes"],
    target=["NOT = { tag = ROOT }", "is_in_faction = no", "NOT = { has_war_with = ROOT }", "OR = { tag = SAR tag = MIN tag = SIR tag = VIC }"])
C.d(cat_for, "share_warnings", "바다의 경고 공유", "Share Warnings of the Sea", ["add_political_power = 40", THR(-2)], cost=25, once=True)

# ------------------------------------------------------------------ 이벤트
C.ev(1, ("침묵한 해안", "The Silent Coast"),
     ("해안 도시의 창문은 모두 닫혀 있다. 심판관들은 오늘도 바다를 등지고 서서 사람들을 지켜본다.",
      "Every window in the coastal towns is shut. The inquisitors stand with their backs to the sea, watching the people."),
     [("바다를 경계하라.", "Watch the sea.", [THR(-3)], 1)], picture="GFX_report_event_generic_ruins")
C.ev(20, ("심해의 침식", "Erosion from the Deep"),
     ("[tu_ibe_ero_state.GetName]의 해안 마을 하나가 하룻밤 사이에 텅 비었다. 남은 것은 바다 냄새와 이상한 발자국뿐이다.\n\n"
      "마을의 건물이 부서졌다. 같은 해안이 %d번(조수 방벽이 있으면 한 번 더) 침식되면 그 땅은 더 이상 이베리아의 핵심 영토가 아니게 된다." % ERODE_CORE,
      "A coastal village in [tu_ibe_ero_state.GetName] emptied overnight. All that remains is the smell of the sea and strange footprints.\n\n"
      "The village's buildings were wrecked. If the same coast is eroded %d times (once more with tidal barriers), it will no longer be Iberian core territory." % ERODE_CORE),
     [("심판관을 보낸다.", "Send inquisitors.", ["add_stability = -0.03", INQ("0.05"), THR(-3)], 50),
      ("마을을 봉쇄한다.", "Seal off the village.", ["add_manpower = -3000", "add_stability = -0.02"], 50)],
     picture="GFX_report_event_generic_ruins")
C.ev(21, ("숭배자들의 지하실", "The Cultists' Cellar"),
     ("심판관들이 바다를 숭배하는 비밀 집회 장소를 찾아냈다.", "Inquisitors uncovered a secret meeting place of sea worshippers."),
     [("모두 체포한다.", "Arrest them all.", [INQ("0.05"), "add_stability = 0.02"], 60), ("감시만 한다.", "Only watch them.", [THR(5), "add_political_power = 25"], 40)])
C.ev(22, ("왕실의 후계자", "The Royal Heir"),
     ("오랫동안 숨어 지내던 왕가의 후계자가 모습을 드러냈다.", "The long-hidden heir of the royal house has stepped into the light."),
     [("왕관을 지지한다.", "Support the Crown.", ["add_political_power = 25"], 50), ("심판소의 판단을 따른다.", "Defer to the Inquisition.", ["add_stability = 0.02"], 50)])
C.ev(23, ("바닷가의 이방인", "Strangers by the Sea"),
     ("바닷가에서 이상한 차림의 사냥꾼들을 봤다는 보고가 들어왔다. 그들은 바다의 것들을 사냥한다고 한다.",
      "There are reports of oddly dressed hunters by the shore. They are said to hunt the things from the sea."),
     [("찾아본다.", "Look for them.", [], 1)])
C.ev(25, ("어비셜 헌터스", "The Abyssal Hunters"),
     ("에기르에서 온 어비셜 헌터스와 만났다. 그들은 바다에서 올라오는 것들과 싸워 왔다고 했다.",
      "We met the hunters from Aegir. They say they have fought the things rising from the sea for a long time."),
     [("협력한다.", "Cooperate.", [FLAG("hunters_met"), THR(-8)], 70), ("의심한다.", "Distrust them.", [FLAG("hunters_met"), INQ("0.05")], 30)])
C.ev(24, ("라테라노와의 분열", "The Laterano Schism"),
     ("라테라노 교회는 이베리아 심판소의 방식을 오래전부터 비판해 왔다. 라테라노의 사절이 대화를 청했다.",
      "The Laterano church has long criticised Iberia's Inquisition. A Laterano envoy asks for talks."),
     [("대화에 응한다.", "Agree to talk.", [CROWN("0.03"), "add_political_power = 25"], 50), ("거절한다.", "Refuse.", ["add_stability = 0.02"], 50)])
C.ev(26, ("밀려온 표류물", "Washed Ashore"), ("해변에 정체를 알 수 없는 생물의 사체가 밀려왔다.", "The carcass of an unknown creature washed ashore."),
     [("연구한다.", "Study it.", ["add_tech_bonus = { name = TU_IBE_carcass bonus = 0.5 uses = 1 category = electronics }"], 50),
      ("태워 버린다.", "Burn it.", [THR(-3), "add_stability = 0.02"], 50)],
     trigger=[JOURNAL, AT_LEAST("threat", 40)], mtth=200)
C.ev(27, ("어부들의 귀환", "The Fishermen Return"), ("위협이 줄자 어부들이 다시 먼바다로 나가기 시작했다.", "With the threat receding, fishermen are sailing out again."),
     [("좋은 징조다.", "A good omen.", ["add_stability = 0.03", "add_political_power = 25"], 1)],
     trigger=[JOURNAL, AT_MOST("threat", 25)], mtth=180)
C.ev(28, ("심판관의 나라", "State of the Inquisitors"), ("심판소가 이베리아의 모든 것을 맡았다.", "The Inquisition has taken charge of everything in Iberia."),
     [("경계를 늦추지 않는다.", "Never lower our guard.", [THR(-5)], 1)])
C.ev(29, ("왕관의 부활", "The Crown Restored"), ("대관식이 열렸다. 이베리아에 다시 왕이 섰다.", "A coronation was held. Iberia has a king again."),
     [("국왕 만세!", "Long live the king!", ["add_stability = 0.05"], 1)])
C.ev(30, ("바다와의 화해", "Reconciliation with the Sea"), ("이베리아는 바다를 두려워하는 대신 이해하기로 했다.", "Iberia has chosen to understand the sea rather than fear it."),
     [("바다를 향해.", "Toward the sea.", ["add_stability = 0.05"], 1)])
C.ev(31, ("심판관의 과잉 진압", "Inquisitorial Excess"), ("심판관들이 무고한 어민들을 이단으로 몰았다는 원성이 높다.", "There is outrage that inquisitors branded innocent fishermen heretics."),
     [("심판관을 문책한다.", "Discipline the inquisitors.", [CROWN("0.05"), "add_stability = 0.02"], 50), ("심판은 옳았다.", "The judgement was right.", [INQ("0.05"), "add_stability = -0.03"], 50)],
     trigger=["original_tag = IBE", "has_completed_focus = TU_IBE_faith_laws"], mtth=300)

# 추가 (목표 분량)
for sid, ko, en, pre, econ in (
        ("penitent_brigades", "참회 여단", "Penitent Brigade Regiments", "tribunal_courts", False),
        ("holy_ordnance", "축성 화포", "Holy Ordnance Artillery", "inquisition_navy", False),
        ("abbey_schools", "수도원 학교", "Abbey Schools Education", "relic_vaults", False),
        ("inquisition_spies", "심판소 밀정", "Inquisition Spies Network", "confessors", False),
        ("royal_court_music", "궁정 음악", "Royal Court Music Festival", "crown_propaganda", False),
        ("crown_lands", "왕실 영지 개간", "Crown Lands Farms", "noble_estates", True),
        ("royal_engineers", "왕실 공병", "Royal Engineers Construction", "royal_guard", False),
        ("royal_academy", "왕립 학술원", "Royal Academy of Sciences Research", "royal_reconstruction", False),
        ("watch_towers", "해안 망루", "Coastal Watchtowers", "lighthouse_keepers", False),
        ("tidal_barriers", "조수 방벽", "Tidal Barrier Fortifications", "sea_wall", False),
        ("sonar_research", "수중 음파 연구", "Sonar Research", "sea_samples", False),
        ("deep_charts", "심해 해도", "Deep Sea Charts Survey", "tide_charts", False),
        ("aegir_language", "에기르어 연구", "Aegir Language Studies", "aegir_contact", False),
        ("hunter_training", "사냥꾼 훈련", "Hunter Combat Training", "anti_creature", False),
        ("musket_drill", "사격 훈련", "Marksman Drill Training", "bayonet_drill", False),
        ("mountain_passes", "산길 요새", "Mountain Pass Forts", "mountain_forts", False),
        ("armoured_trains", "장갑 열차", "Armoured Trains", "supply_trains", False),
        ("medium_tanks", "중형 전차", "Medium Tank Units", "light_tanks", False),
        ("air_squadrons", "비행 중대", "Air Squadrons Fighter", "air_watch", False),
        ("naval_bombers", "해상 폭격기", "Naval Bombers", "air_squadrons", False),
        ("cruisers", "순양함 전대", "Cruiser Fleet", "destroyers", False),
        ("naval_bases", "해군 기지", "Naval Base Docks", "dockyards", True),
        ("steel_mills", "제철소", "Steel Mills", "copper_mines", True),
        ("textile_works", "직물 공장", "Textile Works", "cork_forests", True),
        ("olive_presses", "올리브 압착장", "Olive Press Industry", "wine_trade", True),
        ("canneries", "통조림 공장", "Fish Cannery Factories", "fishing_guild", True),
        ("laterano_reunion", "교회 재통합 협상", "Church Reunion Talks", "laterano_schism", False),
        ("columbia_investment", "컬럼비아 투자", "Columbian Investment Fund", "victoria_trade", False),
        ("sargon_caravans", "사르곤 대상 교역", "Sargon Caravan Trade", "sargon_border", False)):
    f(sid, ko, en, pre=[pre], econ=econ)
# (해변 방어 시설·철야 기도는 사양서 31에서 삭제: 위협을 깎는 반복 디시전이 너무 많아 등대 관리가 꺼졌다. 해안 요새 보강이 대신한다)
C.d(cat_coast, "hunter_aid", "사냥꾼 지원", "Aid the Hunters", [THR(-6), "add_political_power = -25"], cost=50, once=False,
    days_re_enable=365, visible=[HAS("hunters_met")])
C.ev(32, ("등대의 불빛", "The Lighthouse Shines"), ("복원된 등대에 불이 들어오자 마을 사람들이 몰려나와 박수를 쳤다.", "When the restored lighthouse was lit, villagers came out and cheered."),
     [("빛이 돌아왔다.", "The light is back.", ["add_stability = 0.03"], 1)],
     trigger=[JOURNAL, AT_LEAST("lighthouses", 3)], mtth=120)
C.ev(33, ("심판관 아이린", "Inquisitor Irene"), ("젊은 심판관 아이린이 해안 순찰에서 큰 공을 세웠다.", "The young inquisitor Irene distinguished herself on coastal patrol."),
     [("그녀를 승진시킨다.", "Promote her.", ["army_experience = 15", THR(-3)], 1)],
     trigger=["original_tag = IBE", "has_completed_focus = TU_IBE_inquisitor_academy"], mtth=300)
C.ev(34, ("귀족들의 불만", "Grumbling Nobles"), ("귀족들이 심판소의 간섭에 불만을 터뜨렸다.", "The nobles complain loudly about the Inquisition's meddling."),
     [("귀족 편을 든다.", "Side with the nobles.", [CROWN("0.05"), "add_stability = -0.02"], 50), ("무시한다.", "Ignore them.", ["add_stability = 0.01"], 50)],
     trigger=["original_tag = IBE", "has_completed_focus = TU_IBE_nobles_return"], mtth=300)

# ------------------------------------------------------------------ 리워크 (사양서 27): 해안 방어 · 심판관 군단 · 고원 · 경제 · 외교
f("coastal_ring", "해안 요새선", "Coastal Fortress Ring", pre=["lighthouse_keepers"])
f("anti_seaborn_weapons", "대해사 무기", "Anti-Seaborn Weapons", pre=["lighthouse_keepers"])
f("inquisitor_legions", "심판관 군단", "Holy Legions", pre=["inquisition_reform"])
f("heresy_tribunals", "이단 심문소", "Heresy Tribunals", pre=["inquisitor_legions"], reward=[INQ("0.05")])
f("highland_forts", "고원 요새", "Highland Fortresses", pre=["mountain_infantry"])
f("mountain_scouts", "산악 정찰대", "Mountain Scouts", pre=["mountain_infantry"])
f("salt_works", "염전", "Salt Works", pre=["harbour_rebuild"], econ=True)
f("coastal_rail", "해안 철도", "Coastal Railway", pre=["salt_works"])
f("cannery_plants", "어물 통조림 공장", "Fish Cannery Plants", pre=["salt_works"], econ=True)
f("laterano_accord", "라테라노 협약", "Laterano Accord", pre=["foreign_office"])

# ------------------------------------------------------------------ 어비셜 헌터스 루트 (사양서 24 개정): 끝에서 스카디가 지도자
C.idea("hunter_rule", "사냥꾼의 이베리아", "Iberia of the Hunters",
       {"army_attack_factor": 0.10, "army_org_factor": 0.10, "war_support_factor": 0.10, "stability_factor": -0.05},
       "generic_army_war_college", ("어비셜 헌터스가 이베리아를 이끈다. 그들은 바다를 알지만, 바다도 그들을 안다.",
                                    "The Abyssal Hunters lead Iberia. They know the sea, and the sea knows them."))
f("hunter_pact", "사냥꾼과의 맹약", "Pact with the Hunters", pre=["abyssal_rumours"], theme=False, available=[HAS("hunters_met")],
  reward=["add_political_power = 50", THR(-3)],
  desc=("어비셜 헌터스와 손을 잡는다. (어비셜 헌터스와 만난 뒤)", "Join hands with the Abyssal Hunters. (After meeting the hunters)"))
f("hunter_drill", "사냥꾼의 훈련", "Abyssal Hunter Drill", pre=["hunter_pact"])
f("hunter_blades", "사냥꾼의 대검", "Hunter Greatswords Weapons", pre=["hunter_pact"])
f("hunter_deep_scouting", "심해 정찰", "Deep Sea Scouting", pre=["hunter_drill"])
f("hunter_regiment", "어비셜 헌터스 연대", "Abyssal Hunter Regiment", pre=["hunter_drill", "hunter_blades"],
  reward=["add_manpower = 10000"])
f("hunter_skadi", "사냥꾼의 지도자", "A Leader Among the Hunters", pre=["hunter_regiment", "hunter_deep_scouting"], cost=15, theme=False,
  me=["inquisitor_state", "crown_restored", "sea_reconciliation"],
  reward=[FLAG("hunter_rule"), "add_ideas = TU_IBE_hunter_rule", "army_experience = 50", EV(42)],
  desc=("어비셜 헌터스 가운데 누가 이베리아를 이끌지 정한다. (이벤트로 지도자 선택)",
        "Decide which of the Abyssal Hunters will lead Iberia. (Leader chosen by event)"))


def LEAD(who, extra):
    """사냥꾼 지도자 세우기: 영입 → 지도자 → 깃발."""
    return ["if = { limit = { NOT = { has_character = TU_IBE_%s } } recruit_character = TU_IBE_%s }" % (who, who),
            "promote_character = {\n\tcharacter = TU_IBE_%s\n\tideology = despotism\n}" % who,
            FLAG("leader_%s" % who)] + extra


C.ev(42, ("누가 이베리아를 이끄는가", "Who Will Lead Iberia?"),
     ("사냥꾼들이 낡은 등대 아래에 모였다. 심판소는 물러났고, 이제 바다와 싸워 본 이들이 나라를 맡는다. "
      "하지만 사냥꾼들 사이에도 누가 앞장설지는 정해지지 않았다.",
      "The hunters gather beneath an old lighthouse. The Inquisition has stepped back, and those who have fought the sea "
      "will now hold the country. Yet even among the hunters, no one has decided who will lead."),
     [("스카디. 가장 강한 사냥꾼이 앞에 선다.", "Skadi. The strongest hunter stands in front.",
       LEAD("skadi", ["army_experience = 25", "add_war_support = 0.05"]), 40),
      ("글래디아. 사냥꾼들의 대장이 지휘한다.", "Gladiia. The captain of the hunters takes command.",
       LEAD("gladiia", ["add_political_power = 75", "add_stability = 0.03"]), 30),
      ("스펙터. 말 없는 칼날이 길을 연다.", "Specter. The silent blade clears the way.",
       LEAD("specter", ["army_experience = 50"]), 15),
      ("울피아누스. 돌아온 옛 대장이 해안을 지킨다.", "Ulpianus. The old captain returns to guard the coast.",
       LEAD("ulpianus", [THR(-8), "add_stability = 0.03"]), 15)],
     picture="GFX_report_event_generic_read_write")

# ------------------------------------------------------------------ 숨은 루트: 이샤믈라 (사양서 24 개정)
# 사냥꾼 지도자 이벤트(42)에서 스카디를 고르고, 스카디가 지도자인 상태에서 등대가 모두 무너지면 (한 번이라도 무너진 적이 있고 지금 0) "노랫소리" ->
# "조금은 빠져들어도 되겠지.." -> 15일 뒤 "하나가...되는거야..." -> 지도자 이샤믈라 + 숨은 갈래.
ISHAR = [HAS("ishar_route")]
C.ev(40, ("노랫소리", "A Song"),
     ("마지막 등대의 불빛이 꺼진 밤, 어디선가 노랫소리가 들려와..",
      "On the night the last lighthouse went dark, a song drifts in from somewhere.."),
     [("내 착각인것같다", "It must be my imagination", [], 0),     # AI 는 늘 두 번째를 고른다 (사람은 ai_chance 와 무관)
      ("조금은 빠져들어도 되겠지..", "Surely I can lose myself a little..", [FLAG("ishar_song_heard"), EV(41, 15)], 100)],
     picture="GFX_report_event_generic_read_write",
     trigger=["original_tag = IBE", "has_completed_focus = TU_IBE_hunter_skadi", HAS("leader_skadi"),
              "has_country_leader = { character = TU_IBE_skadi ruling_only = yes }",
              "OR = { is_ai = yes AND = { check_variable = { TU_IBE_lighthouses < 1 } %s } }" % HAS("lighthouse_fell"), "NOT = { %s }" % HAS("ishar_route")],
     mtth=20)
C.ev(41, ("하나", "One"),
     ("노래가 더 가까워졌다. 스카디의 목소리가 파도와 섞인다.\\n\\n\"하나가...되는거야...\"",
      "The song draws closer. Skadi's voice blends with the waves.\\n\\n\"We will...become one...\""),
     [("파도가 발목을 적신다.", "The tide washes over your feet.",
       [FLAG("ishar_route"),
        # 나쁜 엔딩(사양서 83) 뒤에 이 루트로 왔으면 닫힌 일지를 다시 연다 (교단이 매달 힘이 되는 처리가 일지로 돈다)
        "hidden_effect = { %s }" % FLAG("journal"), "if = {\n\tlimit = { has_idea = TU_IBE_silent_coast }\n\tremove_ideas = TU_IBE_silent_coast\n}",
        "recruit_character = TU_IBE_ishar_mla",
        "promote_character = {\n\tcharacter = TU_IBE_ishar_mla\n\tideology = despotism\n}",
        "remove_ideas = TU_IBE_hunter_rule",
        "set_variable = { TU_IBE_threat = 0 }", "add_ideas = TU_IBE_seaborn_kin", "mark_focus_tree_layout_dirty = yes"], 1)],
     picture="GFX_report_event_generic_read_write")
C.idea("seaborn_kin", "바다의 혈족", "Kin of the Sea",
       {"army_defence_factor": 0.05, "war_support_factor": 0.10,
        "stability_factor": -0.05}, "generic_morale_bonus",
       ("이샤믈라가 이베리아를 이끈다. 바다는 더 이상 위협이 아니라 고향이다.",
        "Ishar-mla leads Iberia. The sea is no longer a threat but a home."))
C.idea("tide_host", "밀물의 군세", "Host of the Tide",
       {"army_attack_factor": 0.12, "army_defence_factor": 0.08, "attrition": -0.10, "land_reinforce_rate": 0.03},
       "generic_army_war_college")
C.idea("deep_kingdom", "심해 왕국", "Kingdom of the Deep",
       {"army_defence_factor": 0.15, "conscription_factor": 0.10,
        "war_support_factor": 0.20, "attrition": -0.15, "political_power_factor": 0.10},
       "generic_morale_bonus", ("파도 아래에 왕국이 섰다. 이샤믈라의 혈족은 지치지 않는다.",
                                "A kingdom stands beneath the waves. Ishar-mla's kin never tire."))
C.idea("the_deep", "심해", "The Deep",
       {"army_defence_factor": 0.25, "conscription_factor": 0.20,
        "war_support_factor": 0.30, "stability_factor": 0.15, "political_power_factor": 0.20, "attrition": -0.25,
        "production_factory_max_efficiency_factor": 0.15, "industrial_capacity_factory": 0.15, "monthly_population": 0.20},
       "generic_morale_bonus", ("모든 것은 바다에서 왔고, 모든 것은 바다로 돌아간다. 이베리아라는 이름은 이제 파도 아래에 잠들었다.",
                                "All came from the sea, and all returns to it. The name Iberia now sleeps beneath the waves."))
f("ishar_call", "심해의 부름", "Call of the Deep", pre=["root"], cost=5, theme=False, allow_branch=ISHAR, available=ISHAR,
  reward=["add_political_power = 50", "set_variable = { TU_IBE_threat = 0 }"],
  desc=("이샤믈라가 바다 쪽을 가리킨다. 이베리아는 더 이상 바다를 두려워하지 않는다.",
        "Ishar-mla points to the sea. Iberia no longer fears it."))
f("ishar_song", "심해의 노래", "Song of the Deep", pre=["ishar_call"], allow_branch=ISHAR, theme=False,
  reward=["add_war_support = 0.10", "add_political_power = 75"])
f("ishar_hunters", "어비셜 헌터스의 침묵", "Silence of the Abyssal Hunters", pre=["ishar_call"], allow_branch=ISHAR, theme=False,
  reward=["add_manpower = 15000", "army_experience = 25"],
  desc=("사냥꾼들은 등을 돌리거나, 바다에 녹아든다.", "The hunters either turn away or dissolve into the sea."))
f("ishar_tide", "밀물의 군세", "Host of the Tide", pre=["ishar_song", "ishar_hunters"], allow_branch=ISHAR, theme=False, cost=10,
  reward=["add_ideas = TU_IBE_tide_host", "army_experience = 30"])
f("ishar_inquisition", "심판소 해체", "Dissolve the Inquisition", pre=["ishar_song"], allow_branch=ISHAR, theme=False,
  reward=["add_stability = 0.05", "add_political_power = 50"])
f("ishar_coast", "해안의 동화", "Assimilate the Coast", pre=["ishar_tide"], allow_branch=ISHAR, theme=False,
  reward=["TU_build_infrastructure = yes", "add_manpower = 10000"])
f("ishar_cathedral", "바다에 잠긴 대성당", "The Drowned Cathedral", pre=["ishar_inquisition", "ishar_coast"], allow_branch=ISHAR,
  theme=False, reward=["add_war_support = 0.05", "add_stability = 0.05"])
f("ishar_bloodline", "혈족의 확장", "Spread the Kinship", pre=["ishar_cathedral"], allow_branch=ISHAR, theme=False,
  reward=["add_manpower = 30000", "add_war_support = 0.05"],
  desc=("바닷가 마을들이 하나둘 혈족이 된다.", "One by one the coastal villages become kin."))
f("ishar_coral_cities", "산호의 도시", "Coral Cities", pre=["ishar_cathedral"], allow_branch=ISHAR, theme=False,
  reward=["TU_build_civ_factory = yes", "TU_build_civ_factory = yes", "TU_build_mil_factory = yes"])
f("ishar_abyss_arts", "심연의 아츠", "Arts of the Abyss", pre=["ishar_cathedral"], allow_branch=ISHAR, theme=False,
  reward=["add_tech_bonus = { name = TU_IBE_ishar_abyss_arts bonus = 1.0 uses = 2 category = tu_originium_tech category = infantry_weapons }"])
f("ishar_tidal_legion", "해일 군단", "Tidal Legions", pre=["ishar_bloodline"], allow_branch=ISHAR, theme=False, cost=10,
  reward=["army_experience = 50", "add_manpower = 20000",
          "add_doctrine_cost_reduction = { name = TU_IBE_ishar_tidal_legion cost_reduction = 0.5 uses = 2 category = land_doctrine }"])
f("ishar_drowned_crown", "잠긴 왕관", "The Drowned Crown", pre=["ishar_coral_cities", "ishar_abyss_arts"], allow_branch=ISHAR,
  theme=False, cost=10, reward=["add_political_power = 150", "add_stability = 0.10"],
  desc=("왕관은 바다 밑에서 다시 빛난다. 그것을 쓴 것은 왕이 아니다.", "The crown shines again beneath the sea. It is not a king who wears it."))
f("ishar_deep_kingdom", "심해 왕국 선포", "Proclaim the Kingdom of the Deep", pre=["ishar_tidal_legion", "ishar_drowned_crown"],
  allow_branch=ISHAR, theme=False, cost=15,
  reward=["swap_ideas = { remove_idea = TU_IBE_seaborn_kin add_idea = TU_IBE_deep_kingdom }", "add_war_support = 0.10"])
f("ishar_great_tide", "대해일", "The Great Tide", pre=["ishar_deep_kingdom"], allow_branch=ISHAR, theme=False, cost=10,
  reward=["""every_neighbor_country = {
	limit = { NOT = { is_in_faction_with = ROOT } }
	ROOT = { create_wargoal = { type = annex_everything target = PREV } }
}""", "army_experience = 50"],
  desc=("파도는 국경을 모른다. 이웃 나라 모두에 대한 병합 전쟁 명분을 얻는다.",
        "The tide knows no borders. Gain an annexation war goal against every neighbour."))
f("ishar_song_of_ishar", "이샤의 노래", "Song of Ishar", pre=["ishar_deep_kingdom"], allow_branch=ISHAR, theme=False, cost=10,
  reward=["add_stability = 0.10", "add_war_support = 0.10", "add_political_power = 100"])
f("ishar_finale", "심해", "The Deep", pre=["ishar_great_tide", "ishar_song_of_ishar"], allow_branch=ISHAR, theme=False, cost=20,
  me=["inquisitor_state", "crown_restored", "sea_reconciliation"],
  reward=["swap_ideas = { remove_idea = TU_IBE_deep_kingdom add_idea = TU_IBE_the_deep }", "army_experience = 100",
          "add_political_power = 200"],
  desc=("이베리아라는 이름은 파도 아래에 잠든다. 남은 것은 심해뿐이다. (국호 '심해', 나라 색 어두운 남색)",
        "The name Iberia sleeps beneath the waves. Only the Deep remains. (Name 'The Deep', dark navy colour)"))
for _f in C.focuses:     # 다른 결말과 서로 배타
    if _f["id"] in ("TU_IBE_inquisitor_state", "TU_IBE_crown_restored", "TU_IBE_sea_reconciliation"):
        _f["me"] += ["TU_IBE_ishar_finale", "TU_IBE_hunter_skadi"]


# 해안 갈래 중점의 정치력 (사양서 82 4절). 깨어 있는 해안은 해안 일지를 가진 동안 하루 정치력 보너스를 켠다
COAST_PP = {"coastal_watch": 75, "watchful_coast": 75, "abyssal_rumours": 50, "coastal_forts": 50}
WATCHFUL_DUTY_PP, KEEPERS_DUTY_PP = 0.15, 0.25      # 깨어 있는 해안 / 등대지기 (사양서 84). 둘을 더한 값이 좋은 엔딩의 국민정신으로 남는다
COAST_DUTY_PP = round(WATCHFUL_DUTY_PP + KEEPERS_DUTY_PP, 2)
C.loc("TU_IBE_coast_duty", "해안 일지: 등대지기의 후원", "Coastal Journal: Keepers' Patronage")
C.loc("TU_IBE_coast_duty_tt", "해안 일지를 가진 동안 하루 정치력 §G+%.2f§!" % WATCHFUL_DUTY_PP,
      "Daily political power §G+%.2f§! while holding the Coastal Journal" % WATCHFUL_DUTY_PP)

# ---------- 해안 감시 아래 중점의 효과 (사양서 84): '정치력 +60·산업 연구 보너스' 대신 바다와 싸우는 효과를 준다
# 해안 일지가 끝난 뒤(사양서 83)에 찍으면 쓸모가 없으므로 정치력 60을 대신 준다
KEEPERS_NOW = 75            # 등대지기: 바로 주는 정치력
C.loc("TU_IBE_keepers_duty_tt", "해안 일지를 가진 동안 하루 정치력 §G+%.2f§!" % KEEPERS_DUTY_PP, "Daily political power §G+%.2f§! while holding the Coastal Journal" % KEEPERS_DUTY_PP)


def TT(key, ko, en):
    C.loc("TU_IBE_%s_tt" % key, ko, en)
    return "custom_effect_tooltip = TU_IBE_%s_tt" % key


def JB(*lines):
    body = "\n".join(lines).replace("\n", "\n\t")
    return "if = {\n\tlimit = { %s }\n\t%s\n}\nelse = {\n\tadd_political_power = 60\n}" % (JOURNAL, body)


def HID(flag):
    return "hidden_effect = { set_country_flag = TU_IBE_%s }" % flag


def DUTY(pp, tt):
    """등대지기의 후원(하루 정치력)을 켜고 pp 만큼 올린다."""
    return ("custom_effect_tooltip = %s\nhidden_effect = {\n\tset_country_flag = TU_IBE_coast_pp\n\tadd_to_variable = { TU_IBE_duty_pp = %s }\n"
            "\tif = {\n\t\tlimit = { NOT = { has_dynamic_modifier = { modifier = TU_IBE_coast_duty } } }\n"
            "\t\tadd_dynamic_modifier = { modifier = TU_IBE_coast_duty }\n\t}\n}" % (tt, pp))


FORTS = "TU_build_coastal_forts_2 = yes"
COAST_REWARD = {
    "lighthouse_keepers": ([JB("add_political_power = %d" % KEEPERS_NOW, DUTY(KEEPERS_DUTY_PP, "TU_IBE_keepers_duty_tt"))],
        "등대지기들이 다시 모인다. 마을마다 기름과 빵을 모아 보낸다.", "The keepers gather again. Every village sends them oil and bread."),
    "watch_towers": ([JB(TT("towers", "등대의 월간 손상 확률 §G-20%§!", "Monthly lighthouse damage chance §G-20%§!"), HID("towers"))],
        "등대와 등대 사이에 망루를 세워 검은 그림자를 먼저 찾아낸다.", "Towers between the lighthouses spot the dark shapes first."),
    "coastal_ring": ([FORTS, JB(TT("ring", "해안 수비대가 습격받을 확률 §G-50%§!", "Chance of coastal garrisons being ambushed §G-50%§!"), HID("ring"))],
        "끊어진 요새들을 하나의 선으로 잇는다.", "The scattered forts are joined into a single line."),
    "sea_wall": ([FORTS, JB(TT("wall", "대해일 때 등대의 손상 확률 §G-20%§!", "Lighthouse damage chance during a Great Tide §G-20%§!"), HID("wall"))],
        "파도를 등대 앞에서 먼저 부순다.", "Break the waves before they reach the lights."),
    "tidal_barriers": ([FORTS, JB(TT("barriers", "해안 주가 핵심 지위를 잃기까지 견디는 침식 §G+1번§!", "Erosions a coastal state endures before losing its core status §G+1§!"), HID("barriers"))],
        "바다가 한 걸음 더 들어오려면 한 번 더 무너뜨려야 한다.", "To take one more step, the sea must break one more wall."),
    "tide_charts": ([JB("add_ideas = TU_IBE_tide_watch")],
        "밀물과 썰물을 날마다 적는다. 무엇이 언제 오는지 알면 두려움도 줄어든다.", "Every tide is written down. Knowing what comes and when makes it less frightening."),
    "deep_charts": ([JB("if = {\n\tlimit = { has_idea = TU_IBE_tide_watch }\n\tswap_ideas = { remove_idea = TU_IBE_tide_watch add_idea = TU_IBE_tide_watch_2 }\n}\nelse = {\n\tadd_ideas = TU_IBE_tide_watch_2\n}",
                        TT("charts", "바다의 위협 감소가 매달 §G1§!에서 §G2§!로 늘어난다.", "The monthly sea threat reduction rises from §G1§! to §G2§!."))],
        "조류 기록 위에 바다 밑의 길을 그려 넣는다.", "The paths beneath the sea are drawn over the tide records."),
    "sea_studies": ([THR(-3), JB(TT("studies", "해안 순찰과 해안 토벌이 바다의 위협을 §G2§! 더 낮춘다.", "Coastal Patrols and Coast Clearings lower the sea threat by §G2§! more."), HID("studies"))],
        "놈들이 어디로 올라오고 무엇을 피하는지 기록한다.", "Record where they come ashore, and what they avoid."),
    "sea_samples": ([JB(CULT(-5), HID("samples"))],
        "신이라 불리던 것을 해부대 위에 올린다.", "What some call a god is laid on the dissection table."),
    "deep_sea_plan": ([THR(-3), JB(TT("plan", "대해일이 올 때 바다의 위협과 심해교단 세력의 증가 §G절반§!\n심해의 압력이 조금 빠진다.",
                                     "Sea threat and Deep Sea Cult gains from a Great Tide §Ghalved§!\nSome of the pressure in the deep is released."),
                                  "hidden_effect = {\n\tset_country_flag = TU_IBE_plan\n\tadd_to_variable = { TU_IBE_pressure = -30 }\n\tclamp_variable = { var = TU_IBE_pressure min = 0 max = 100 }\n}")],
        "가장 나쁜 밤을 미리 적어 두고, 그날 할 일을 정한다.", "Write down the worst night in advance, and decide what to do when it comes."),
    "aegir_contact": ([JB(TT("alarm", "대해일이 §G절반§!의 속도로 다가온다.", "Great Tides build up at §Ghalf§! the speed."), HID("alarm"))],
        "바다 밑의 도시가 먼저 파도를 막고, 막지 못한 것은 알려 준다.", "The cities below meet the waves first, and send word of what they cannot stop."),
    "deep_sea_trade": (["add_ideas = TU_IBE_deep_trade"],
        "파도 아래에서 올라온 물건이 항구의 시장에 놓인다.", "Goods from beneath the waves are laid out in the harbour markets."),
    "aegir_language": (["add_tech_bonus = { name = TU_IBE_aegir_language bonus = 1.0 uses = 2 category = electronics category = tu_originium_tech }",
                        JB(TT("scripture", "심해교단의 월간 성장 §G-1§!", "Deep Sea Cult monthly growth §G-1§!"), HID("scripture"))],
        "교단이 성스러운 말이라 부르던 것은 오래된 항해 일지였다.", "What the cult calls holy words turns out to be an old ship's log."),
    "hunter_deep_scouting": ([JB(THR(-5), HID("scouting")), "army_experience = 25"],
        "사냥꾼들이 먼저 내려가 둥지의 위치를 표시하고 돌아온다.", "The hunters go down first, mark the nests and come back."),
}
C.idea("tide_watch", "해안 일지: 조류 관측", "Coastal Journal: Tide Watch", {"stability_weekly": 0.001, "custom_modifier_tooltip": "TU_IBE_tide_watch_mod"},
       "generic_fortify_the_borders", ("밀물과 썰물을 날마다 적는다.", "Every tide is written down."), anyone=True, extra="\t\t\tname = TU_IBE_tide_watch\n")
C.idea("tide_watch_2", "해안 일지: 조류 관측", "Coastal Journal: Tide Watch",
       {"stability_weekly": 0.001, "war_support_weekly": 0.001, "custom_modifier_tooltip": "TU_IBE_tide_watch_2_mod"},
       "generic_fortify_the_borders", ("조류 기록에 심해 해도가 더해졌다.", "The deep sea charts have been added to the tide records."), anyone=True,
       extra="\t\t\tname = TU_IBE_tide_watch\n")
C.loc("TU_IBE_tide_watch_mod", "바다의 위협: 매달 §G-1§!", "Sea Threat: §G-1§! per month")
C.loc("TU_IBE_tide_watch_2_mod", "바다의 위협: 매달 §G-2§!", "Sea Threat: §G-2§! per month")
C.idea("deep_trade", "심해 교역", "Deep Sea Trade", {"consumer_goods_factor": -0.05, "local_resources_factor": 0.1}, "generic_morale_bonus",
       ("에기르와의 교역이 항구를 다시 채운다.", "Trade with Aegir fills the harbours again."))
for _d in C.focuses:
    _name = _d["id"][len("TU_IBE_"):]
    if _name in COAST_REWARD:
        _rw, _ko, _en = COAST_REWARD.pop(_name)
        _d["reward"] = list(_rw)
        C.loc(_d["id"] + "_desc", _ko, _en)
assert not COAST_REWARD, COAST_REWARD.keys()

C.loc("TU_IBE_engineers", "왕실 공병", "Royal Engineers")
FEARS = ["TU_IBE_fear_of_the_sea", "TU_IBE_fear_of_the_sea_eased", "TU_IBE_fear_of_the_sea_calmed"]

# ---------- 심판소·왕실 갈래의 효과 (사양서 86): 심판소 = 교단을 잡고 민심을 잃는다 / 왕실 = 나라를 다시 세운다
def JO(*lines):
    """해안 일지가 있을 때만 보이고 걸리는 효과 (다른 보상이 이미 있는 중점용)."""
    return "if = {\n\tlimit = { %s }\n\t%s\n}" % (JOURNAL, "\n".join(lines).replace("\n", "\n\t"))


def SWAP_UP(ids, n):
    """단계 국민정신 ids 를 n 번째(0부터)로 올린다. 앞 단계가 없으면 새로 붙인다."""
    return ("if = {\n\tlimit = { has_idea = %s }\n\tswap_ideas = { remove_idea = %s add_idea = %s }\n}\nelse = {\n\tadd_ideas = %s\n}"
            % (ids[n - 1], ids[n - 1], ids[n], ids[n])) if n else "add_ideas = %s" % ids[0]


NET = ["TU_IBE_inq_net", "TU_IBE_inq_net_2", "TU_IBE_inq_net_3"]
for _i, (_mods, _ko, _en) in enumerate((
        ({"war_support_factor": 0.05}, "마을마다 이단의 이름이 적힌 장부가 있다.", "Every town has a ledger of heretics' names."),
        ({"war_support_factor": 0.05, "political_power_gain": 0.05}, "고해소에서 들은 말도 장부에 오른다.", "What is said in the confessional goes into the ledger too."),
        ({"war_support_factor": 0.1, "political_power_gain": 0.05, "stability_factor": -0.05}, "누가 밀정인지 아무도 모른다. 그래서 아무도 입을 열지 않는다.",
         "No one knows who the spies are, so no one speaks."))):
    C.idea(NET[_i][len("TU_IBE_"):], "심문망", "The Inquiry Network", dict(_mods, custom_modifier_tooltip="TU_IBE_inq_net_%d_mod" % (_i + 1)),
           "generic_secret_police", (_ko, _en), extra="\t\t\tname = TU_IBE_inq_net\n")
    C.loc("TU_IBE_inq_net_%d_mod" % (_i + 1), "교단 디시전이 심해교단 세력을 §G%d§! 더 깎는다" % (_i + 1), "Cult decisions reduce the Deep Sea Cult by §G%d§! more" % (_i + 1))
C.effects.append("TU_IBE_cult_net = {\n%s\n}" % "\n".join(
    "\t%sif = {\n\t\tlimit = { has_idea = %s }\n\t\t%s\n\t}" % ("else_" if _i else "", _n, CULT(-_i - 1)) for _i, _n in enumerate(NET)))

DOMAIN = ["TU_IBE_royal_domain", "TU_IBE_royal_domain_2", "TU_IBE_royal_domain_3"]
for _i, (_mods, _ko, _en) in enumerate((
        ({"political_power_gain": 0.05}, "돌아온 귀족들이 옛 땅의 세금을 다시 걷는다.", "The returning nobles collect the taxes of their old lands again."),
        ({"political_power_gain": 0.05, "consumer_goods_factor": -0.05}, "영지의 창고가 다시 찬다.", "The storehouses of the estates fill again."),
        ({"political_power_gain": 0.1, "consumer_goods_factor": -0.05, "monthly_population": 0.1}, "버려졌던 들판에 왕실의 이름으로 사람이 돌아온다.",
         "People return to abandoned fields in the Crown's name."))):
    C.idea(DOMAIN[_i][len("TU_IBE_"):], "왕실 직할지", "The Royal Domain", _mods, "generic_central_management", (_ko, _en), extra="\t\t\tname = TU_IBE_royal_domain\n")
C.idea("inquisitor_state_2", "심판관의 나라", "State of the Inquisitors",
       {"stability_factor": 0.1, "army_org_factor": 0.05, "political_power_gain": 0.1, "army_defence_factor": 0.05}, "generic_secret_police",
       ("심판소는 잠들지 않는다. 등불은 밤마다 바다를 향한다.", "The Inquisition does not sleep. Every night its lanterns face the sea."), extra="\t\t\tname = TU_IBE_inquisitor_state\n")
C.idea("crown_restored_2", "왕관의 부활", "The Crown Restored",
       {"political_power_gain": 0.2, "production_speed_buildings_factor": 0.15, "monthly_population": 0.1}, "generic_central_management",
       ("이베리아 사람들은 다시 내일을 이야기한다.", "The people of Iberia speak of tomorrow again."), extra="\t\t\tname = TU_IBE_crown_restored\n")
C.idea("royal_guard", "왕실 근위대", "The Royal Guard", {"army_core_defence_factor": 0.05, "army_org_factor": 0.05}, "professional_officer_corps_spirit",
       ("왕관 앞에서 맹세한 이들은 물러서지 않는다.", "Those sworn before the Crown do not fall back."))
C.idea("royal_academy", "왕립 학술원", "The Royal Academy", {"research_speed_factor": 0.05}, "generic_research_bonus",
       ("왕실이 후원하는 학자들이 돌아왔다.", "Scholars return under royal patronage."))

GUARD_UNITS = ("TU_IBE_inq_template = yes\ncapital_scope = { create_unit = { division = \"division_template = \\\"TU_IBE_inquisitors\\\" start_experience_factor = 0.5 "
               "start_equipment_factor = 1\" owner = IBE count = 2 } }")
UPGRADE = "if = {\n\tlimit = { has_idea = TU_IBE_%s }\n\tswap_ideas = { remove_idea = TU_IBE_%s add_idea = TU_IBE_%s_2 }\n}"
COURT_REWARD = {
    # 심판소
    "inquisition_reform": (["add_political_power = 50", JO(CULT(-5))],
        "흩어진 심판관들을 한 지붕 아래로 다시 부른다.", "Call the scattered inquisitors back under one roof."),
    "inquisitor_academy": (["every_army_leader = { add_defense = 1 }", "army_experience = 25"],
        "바다 앞에서 물러서지 않는 법부터 가르친다.", "The first lesson is how not to step back from the sea."),
    "inquisitor_guard": ([TT("guard_units", "심판관 사단 §G2개§!가 수도에 창설된다.", "§G2§! inquisitor divisions are raised in the capital."),
                          "hidden_effect = {\n\t%s\n}" % GUARD_UNITS.replace("\n", "\n\t")],
        "심판소의 문은 심판관이 지킨다.", "Inquisitors guard the doors of the Inquisition."),
    "heresy_files": ([SWAP_UP(NET, 0)], "의심은 기록될 때 비로소 증거가 된다.", "Suspicion becomes evidence once it is written down."),
    "confessors": ([SWAP_UP(NET, 1)], "사람들은 신부에게 이웃의 비밀까지 털어놓는다.", "People tell their priest their neighbours' secrets as well."),
    "inquisition_spies": ([SWAP_UP(NET, 2)], "교단의 기도 모임에도 우리 사람이 앉아 있다.", "We have someone sitting in the cult's own prayer meetings."),
    "faith_laws": (["add_war_support = 0.03", JO(TT("faith_laws_cult", "심해교단의 월간 성장 §G-1§!", "Deep Sea Cult monthly growth §G-1§!"))],
        "바다를 향한 기도는 법으로 금한다.", "Prayers to the sea are forbidden by law."),
    "tolerance": (["add_stability = 0.05", JO(TT("tolerance", "해안 마을 구호가 심해교단 세력을 §G4§! 더 깎는다.", "Relief for the Coastal Towns reduces the Deep Sea Cult by §G4§! more."), HID("tolerance"))],
        "돌아온 이웃을 벌하지 않는다. 돌아올 길이 있어야 돌아온다.", "Do not punish neighbours who come back. They need a way home."),
    "silent_monks": (["add_war_support = 0.05", JO(TT("monks", "§Y등대 파괴 공작§!이 더는 일어나지 않는다.", "§YLighthouse Sabotage§! no longer occurs."), HID("monks"))],
        "말없는 수도사들이 등대마다 한 명씩 머문다.", "One silent monk stays at every lighthouse."),
    "tribunal_courts": (["add_stability = 0.03", JO(TT("tribunal", "§Y이단 심문§!을 할 때마다 정치력 §G15§!를 돌려받는다.", "Each §YHeresy Inquiry§! refunds §G15§! political power."), HID("tribunal"))],
        "재판이 열리면 심문도 짧아진다.", "With courts in session, inquiries take less time."),
    "penitent_brigades": (["army_experience = 25", HID("penitents")],
        "죄를 씻고 싶은 자에게 창을 쥐여 준다.", "Those who wish to wash away their sins are handed a spear."),
    "inquisitor_legions": (["add_manpower = 10000", JO(TT("legions", "§Y해안 토벌§!을 시작하는 데 필요한 병력 §Y30,000§! -> §G20,000§!", "Manpower needed to start §YCoast Clearing§!: §Y30,000§! -> §G20,000§!"), HID("legions"))],
        "적은 수로도 해안을 되찾을 수 있는 군단을 만든다.", "Legions able to retake a shore with fewer hands."),
    "heresy_tribunals": (["add_political_power = 100", "add_stability = -0.03", JO(CULT(-5))],
        "이단의 재산은 심판소가 거둔다. 원성은 듣지 않는다.", "The Inquisition seizes heretics' property, and does not listen to the outcry."),
    "relic_vaults": ([HID("relics")], "대침묵 때 건져 낸 성유물이 아직 지하에 잠들어 있다.", "Relics saved from the Great Silence still sleep underground."),
    "abbey_schools": (["add_tech_bonus = { name = TU_IBE_abbey_schools bonus = 0.75 uses = 1 category = electronics category = tu_originium_tech }",
                       JO(TT("abbey", "심해교단의 월간 성장 §G-0.5§!", "Deep Sea Cult monthly growth §G-0.5§!"), HID("abbey"))],
        "글을 읽는 아이는 바다의 설교를 의심할 줄 안다.", "A child who can read knows to doubt the sermons of the sea."),
    "holy_ordnance": (["add_tech_bonus = { name = TU_IBE_holy_ordnance bonus = 1.0 uses = 2 category = artillery }", "TU_build_mil_factory = yes"],
        "포신마다 기도문을 새긴다.", "A prayer is engraved on every barrel."),
    "eternal_vigil": ([UPGRADE % (("inquisitor_state",) * 3)], "등불을 든 자들은 교대할 뿐, 떠나지 않는다.", "Those who hold the lanterns change shifts, but never leave."),
    # 왕실
    "crown_council": (["add_political_power = 50", HID("council")], "오래 비어 있던 회의실에 촛불이 켜진다.", "Candles are lit in the long-empty council chamber."),
    "nobles_return": ([SWAP_UP(DOMAIN, 0)], "이름만 남았던 가문들이 돌아온다.", "Houses that were only names return."),
    "noble_estates": ([SWAP_UP(DOMAIN, 1), "TU_build_civ_factory = yes"], "빈 저택에 다시 연기가 오른다.", "Smoke rises from the empty manors again."),
    "crown_lands": ([SWAP_UP(DOMAIN, 2), "TU_build_civ_factory = yes"], "주인 없는 땅은 왕실이 일군다.", "The Crown works the land no one owns."),
    "crown_jewels": (["add_war_support = 0.03", HID("jewels")], "대침묵에도 잃지 않은 보석이다. 쓸 데는 많다.", "Jewels that even the Great Silence did not take. There are many uses for them."),
    "royal_guard": (["add_ideas = TU_IBE_royal_guard", "add_manpower = 10000"], "왕관을 지키는 방패를 다시 세운다.", "Raise again the shield that guards the Crown."),
    "royal_engineers": (["add_tech_bonus = { name = TU_IBE_royal_engineers bonus = 0.75 uses = 1 category = construction_tech }",
                         JO(TT("engineers", "등대 복원 사이의 대기 §Y120일§! -> §G60일§!\n버려진 해안 되찾기를 바다의 위협 §Y50§! 미만이 아니라 §G70§! 미만에서 시작할 수 있다.",
                               "Wait between lighthouse restorations §Y120§! -> §G60§! days\nReclaiming an abandoned coast can begin below §G70§! sea threat instead of §Y50§!."), HID("engineers"))],
        "무너진 등대를 세우던 손으로 도시를 다시 짓는다.", "The hands that raise fallen lighthouses rebuild the towns too."),
    "crown_propaganda": (["add_war_support = 0.05", JO(TT("propaganda", "전쟁 지지도가 심해교단의 성장을 억제하는 힘 §G+50%§!", "War support's suppression of Deep Sea Cult growth §G+50%§!"), HID("propaganda"))],
        "왕의 목소리가 바다의 노래보다 크게 들리게 한다.", "Let the Crown's voice be heard over the song of the sea."),
    "royal_court_music": (["if = {\n\tlimit = {\n\t\tOR = {\n%s\n\t\t}\n\t}\n%s\n}\nelse = {\n\tadd_stability = 0.05\n}" % (
        "\n".join("\t\t\thas_idea = %s" % i for i in FEARS),
        "\n".join("\tif = {\n\t\tlimit = { has_idea = %s }\n\t\tremove_ideas = %s\n\t}" % (i, i) for i in FEARS))],
        "창을 열고 연주한다. 파도 소리는 이제 반주일 뿐이다.", "They play with the windows open. The waves are only accompaniment now."),
    "royal_reconstruction": (["TU_build_civ_factory = yes", "TU_build_civ_factory = yes", "TU_build_infrastructure = yes"],
        "왕실의 금고를 열어 거리를 다시 놓는다.", "The royal coffers are opened to lay the streets anew."),
    "royal_academy": (["add_ideas = TU_IBE_royal_academy"], "왕실의 이름으로 학자들을 부른다.", "Scholars are summoned in the Crown's name."),
    "golden_age": ([UPGRADE % (("crown_restored",) * 3), "add_political_power = 100", "add_stability = 0.05"],
        "대침묵을 모르는 아이들이 자라 거리를 채운다.", "Children who never knew the Great Silence fill the streets."),
}
for _d in C.focuses:
    _name = _d["id"][len("TU_IBE_"):]
    if _name in COURT_REWARD:
        _rw, _ko, _en = COURT_REWARD.pop(_name)
        _d["reward"] = list(_rw)
        C.loc(_d["id"] + "_desc", _ko, _en)
assert not COURT_REWARD, COURT_REWARD.keys()

# '심판소와 왕실' 디시전: 해안 일지와 상관없이 쓰는 두 갈래의 디시전
cat_court = C.category("court", "심판소와 왕실", "Inquisition and Crown",
                       ("심판소의 등불과 왕실의 촛불이 이베리아를 나눠 비춘다.", "The Inquisition's lanterns and the Crown's candles share the light of Iberia."),
                       visible=["OR = {\n%s\n}" % "\n".join("\t" + HAS(x) for x in ("relics", "penitents", "council", "jewels"))])
C.d(cat_court, "relic_procession", "성유물 행렬", "Procession of Relics", ["add_stability = 0.05", JO(CULT(-5))], cost=50, once=False, days_re_enable=240,
    visible=[HAS("relics"), NOT_ISHAR], ai=5,
    desc=("성유물을 앞세우고 마을을 돈다. 사람들은 오랜만에 고개를 든다.", "The relics are carried from town to town. For once, people lift their heads."))
C.d(cat_court, "raise_penitents", "참회자 징집", "Conscript the Penitent", [CULT(-10), "add_manpower = 8000", "add_stability = -0.02"], cost=40, once=False, days_re_enable=180,
    visible=[HAS("penitents"), JOURNAL, NOT_ISHAR], available=[AT_LEAST("cult", 20)], icon="GFX_decision_generic_military", ai=6,
    desc=("붙잡은 신도들에게 벌 대신 전선을 준다.", "Captured worshippers are given the front line instead of a sentence."))
C.d(cat_court, "royal_audience", "왕실 알현", "Royal Audience", ["add_stability = 0.03", "add_war_support = 0.02"], cost=35, once=False, days_re_enable=180,
    visible=[HAS("council")], ai=3,
    desc=("왕실이 문을 열고 사람들의 말을 듣는다.", "The Crown opens its doors and listens."))
C.d(cat_court, "sell_jewels", "왕관 보석 매각", "Sell the Crown Jewels", ["TU_build_civ_factory = yes", "TU_build_civ_factory = yes", "add_stability = -0.05"], cost=25, once=True,
    visible=[HAS("jewels")], ai=2,
    desc=("보석을 팔아 공장을 짓는다. 귀족들은 용서하지 않을 것이다.", "Sell the jewels to build factories. The nobles will not forgive it."))

for _d in C.focuses:
    _name = _d["id"][len("TU_IBE_"):]
    if _name in COAST_PP:
        _d["reward"].insert(0, "add_political_power = %d" % COAST_PP[_name])
    if _name == "watchful_coast":
        _d["reward"].append(JB(DUTY(WATCHFUL_DUTY_PP, "TU_IBE_coast_duty_tt")))

# ---------- 합병 승계 (사양서 82 5절): 해안 일지를 가진 나라가 합병되면 합병국(ROOT)이 물려받는다 (FROM = 합병된 나라)
C.effects.append("""TU_IBE_journal_inherit = {
	if = {
		limit = {
			FROM = { has_country_flag = TU_IBE_journal }
			NOT = { has_country_flag = TU_IBE_journal }
		}
		set_country_flag = TU_IBE_journal
		set_country_flag = TU_IBE_coast
		set_variable = { TU_IBE_threat = FROM.TU_IBE_threat }
		set_variable = { TU_IBE_cult = FROM.TU_IBE_cult }
		set_variable = { TU_IBE_pressure = FROM.TU_IBE_pressure }
		set_variable = { TU_IBE_duty_pp = FROM.TU_IBE_duty_pp }
		set_variable = { TU_IBE_calm_months = 0 }
%s
		if = {
			limit = { FROM = { has_idea = TU_IBE_tide_watch } }
			add_ideas = TU_IBE_tide_watch
		}
		if = {
			limit = { FROM = { has_idea = TU_IBE_tide_watch_2 } }
			add_ideas = TU_IBE_tide_watch_2
		}
		if = {
			limit = { has_country_flag = TU_IBE_coast_pp }
			add_dynamic_modifier = { modifier = TU_IBE_coast_duty }
		}
		# 합병된 나라의 진행 중이던 공사·보수·작전은 디시전과 함께 사라졌으니 주 깃발도 걷는다
		every_state = {
			limit = {
				OR = {
					has_state_flag = TU_IBE_lh_repairing
					has_state_flag = TU_IBE_lh_fort_building
					has_state_flag = TU_IBE_lh_building
					has_state_flag = TU_IBE_lh_purging
					has_state_flag = TU_IBE_reclaiming
				}
			}
			clr_state_flag = TU_IBE_lh_repairing
			clr_state_flag = TU_IBE_lh_fort_building
			clr_state_flag = TU_IBE_lh_building
			clr_state_flag = TU_IBE_lh_purging
			clr_state_flag = TU_IBE_reclaiming
		}
		TU_IBE_lh_recount = yes
		TU_IBE_cult_modifiers = yes
		country_event = { id = tu_ibe_ev.62 }
	}
	# 일지는 하나뿐이다: 합병된 나라에서 지운다 (나중에 독립해도 두 나라에서 같이 돌지 않게)
	FROM = {
		if = {
			limit = { has_dynamic_modifier = { modifier = TU_IBE_coast_duty } }
			remove_dynamic_modifier = { modifier = TU_IBE_coast_duty }
		}
		TU_IBE_tide_watch_end = yes
		clr_country_flag = TU_IBE_journal
		clr_country_flag = TU_IBE_coast_pp
		clr_country_flag = TU_IBE_wave_warned
		clr_country_flag = TU_IBE_wave_kindled
		clr_country_flag = TU_IBE_wave_evacuated
	}
}""" % "\n".join(
    "\t\tif = {\n\t\t\tlimit = { FROM = { has_country_flag = %s } }\n\t\t\tset_country_flag = %s\n\t\t}" % (fl, fl)
    for fl in ("TU_IBE_coast_pp", "TU_IBE_wave_survived", "TU_IBE_towers", "TU_IBE_ring", "TU_IBE_wall", "TU_IBE_barriers", "TU_IBE_studies", "TU_IBE_samples",
               "TU_IBE_plan", "TU_IBE_alarm", "TU_IBE_scripture", "TU_IBE_scouting", "TU_IBE_wave_warned", "TU_IBE_wave_kindled", "TU_IBE_wave_evacuated")))
C.on_actions.append("""on_annex = {
	effect = {
		TU_IBE_journal_inherit = yes
	}
}""")
C.ev(62, ("바다의 짐", "The Burden of the Sea"),
     ("이베리아의 해안이 이제 우리 것이다. 그리고 그 해안을 노리는 바다도.\n\n"
      "등대와 바다의 위협, 심해교단을 다루는 §Y해안§! 디시전 분류를 물려받았다. 방치하면 이베리아의 해안이 침식되고, 끝내 사람이 살 수 없는 땅이 된다.",
      "Iberia's coast is ours now, and so is the sea that hungers for it.\n\n"
      "We have inherited the §YCoast§! decision category for lighthouses, the sea threat and the Deep Sea Cult. Neglected, Iberia's coast erodes until no one can live there."),
     [("등대를 지켜라.", "Keep the lights burning.", [], 1)])

# ---------- 해안의 엔딩 (사양서 83, 임시): 좋은 엔딩 '일지의 마지막 장'(디시전) / 나쁜 엔딩 '다시 침묵한 해안'(자동)
# 어느 쪽이든 일지 깃발을 지워 매달 처리·해안 분류·반복 이벤트를 끝낸다. 이샤믈라 루트는 자기 결말이 따로 있어 해당 없음
END_COST, END_DAYS, END_FACTORIES = 150, 120, 3
END_LIGHTS, END_THREAT, END_CULT = 5, 20, 20
SILENT_STATES = 5           # 버려진 본토 해안 주가 이만큼 되면 나쁜 엔딩
C.loc("TU_IBE_wave_survived", "대해일을 견뎌 냄", "Weathered a Great Tide")
C.loc("TU_IBE_journal", "해안 일지", "Coastal Journal")
C.idea("keepers_legacy", "등대지기의 유산", "The Keepers' Legacy", {"political_power_gain": COAST_DUTY_PP, "stability_factor": 0.05},
       "generic_morale_bonus", ("해안 일지의 마지막 장은 닫혔지만, 등대의 불은 꺼지지 않는다.",
                                "The last page of the Coastal Journal is closed, but the lights have not gone out."), anyone=True)
C.idea("silent_coast", "다시 침묵한 해안", "The Coast Falls Silent Again", {"stability_factor": -0.1, "monthly_population": -0.1},
       "generic_army_problems", ("불 밝힌 등대는 이제 하나도 없다. 사람들은 다시 바다를 등지고 잠든다.",
                                 "Not one lighthouse still burns. People sleep with their backs to the sea again."), anyone=True)
C.effects.append("TU_IBE_tide_watch_end = {\n%s\n}" % "\n".join(
    "\tif = {\n\t\tlimit = { has_idea = %s }\n\t\tremove_ideas = %s\n\t}" % (i, i) for i in ("TU_IBE_tide_watch", "TU_IBE_tide_watch_2")))
C.effects.append("""TU_IBE_journal_close = {
	clr_country_flag = TU_IBE_journal
	clr_country_flag = TU_IBE_coast_pp
	clr_country_flag = TU_IBE_wave_warned
	clr_country_flag = TU_IBE_wave_kindled
	clr_country_flag = TU_IBE_wave_evacuated
	set_variable = { TU_IBE_pressure = 0 }
	TU_IBE_tide_watch_end = yes
%s
	every_owned_state = {
		limit = { TU_IBE_home_coast = yes }
		set_variable = { TU_IBE_erosion = 0 }
		if = {
			limit = { has_dynamic_modifier = { modifier = TU_IBE_abandoned_coast } }
			remove_dynamic_modifier = { modifier = TU_IBE_abandoned_coast }
		}
	}
}""" % "\n".join("\tif = {\n\t\tlimit = { has_dynamic_modifier = { modifier = %s } }\n\t\tremove_dynamic_modifier = { modifier = %s }\n\t}" % (m, m)
                 for m in ("TU_IBE_coast_duty", "TU_IBE_cult_bane", "TU_IBE_cult_boon")))
# 좋은 엔딩: 위협·교단을 가라앉히고, 버려진 본토 해안의 핵심을 되돌리고, 바다의 공포를 걷는다 (공포는 매달 처리가 걷던 것이라 여기서 끝낸다)
C.effects.append("""TU_IBE_ending_good = {
	set_country_flag = TU_IBE_ending_good
	set_variable = { TU_IBE_threat = 0 }
	set_variable = { TU_IBE_cult = %d }
	TU_IBE_journal_close = yes
	every_owned_state = {
		limit = {
			TU_IBE_home_coast = yes
			has_state_flag = TU_IBE_abandoned
		}
		add_core_of = IBE
		clr_state_flag = TU_IBE_abandoned
		clr_state_flag = TU_IBE_reclaiming
	}
%s
	country_event = { id = tu_ibe_ev.63 }
}""" % (MINV["cult"], "\n".join("\tif = {\n\t\tlimit = { has_idea = %s }\n\t\tremove_ideas = %s\n\t}" % (i, i) for i in (
    "TU_IBE_fear_of_the_sea", "TU_IBE_fear_of_the_sea_eased", "TU_IBE_fear_of_the_sea_calmed"))))
# 나쁜 엔딩: 남은 등대가 모두 꺼진다. 깃발 TU_IBE_silent_coast 는 나중에 '두 번째 대침묵'을 잇는 데 쓴다.
# lighthouse_fell 을 세워, 나중에 스카디가 지도자가 되면 이샤믈라 루트가 열릴 수 있게 한다
C.effects.append("""TU_IBE_ending_silent = {
	set_country_flag = TU_IBE_silent_coast
	set_country_flag = TU_IBE_lighthouse_fell
	TU_IBE_journal_close = yes
	every_owned_state = {
		limit = {
			OR = {
				has_state_flag = TU_IBE_lighthouse
				has_state_flag = TU_IBE_lh_building
				has_state_flag = TU_IBE_lh_fort_building
				has_state_flag = TU_IBE_reclaiming
			}
		}
		clr_state_flag = TU_IBE_lighthouse
		clr_state_flag = TU_IBE_lh_damaged
		clr_state_flag = TU_IBE_lh_severe
		clr_state_flag = TU_IBE_lh_repairing
		clr_state_flag = TU_IBE_lh_purging
		clr_state_flag = TU_IBE_lh_building
		clr_state_flag = TU_IBE_lh_fort_building
		clr_state_flag = TU_IBE_reclaiming
	}
	set_variable = { TU_IBE_lighthouses = 0 }
	set_variable = { TU_IBE_lh_damaged = 0 }
	set_variable = { TU_IBE_lh_severe = 0 }
	country_event = { id = tu_ibe_ev.64 }
}""")
# 매달 침식 뒤에 본다. 스카디가 이끄는 동안은 이샤믈라 루트가 끊기지 않게 막는다
C.effects.append("""TU_IBE_ending_check = {
	set_variable = { TU_IBE_lost_coast = 0 }
	every_owned_state = {
		limit = {
			TU_IBE_home_coast = yes
			has_state_flag = TU_IBE_abandoned
		}
		ROOT = { add_to_variable = { TU_IBE_lost_coast = 1 } }
	}
	if = {
		limit = {
			check_variable = { TU_IBE_lost_coast > %s }
			NOT = { has_country_flag = TU_IBE_ishar_route }
			NOT = {
				AND = {
					has_country_flag = TU_IBE_leader_skadi
					has_country_leader = { character = TU_IBE_skadi ruling_only = yes }
				}
			}
		}
		TU_IBE_ending_silent = yes
	}
}""" % (SILENT_STATES - 0.01))
C.triggers.append("TU_IBE_all_lights_burn = {\n\tcheck_variable = { TU_IBE_lighthouses > %s }\n\tcheck_variable = { TU_IBE_lh_damaged < 1 }\n}" % (END_LIGHTS - 0.01))
C.loc("TU_IBE_end_tide_tt", "대해일을 한 번 이상 견뎌 냈다", "Has weathered at least one Great Tide")
C.loc("TU_IBE_end_lights_tt", "손상되지 않은 등대 §Y%d§!기" % END_LIGHTS, "§Y%d§! undamaged lighthouses" % END_LIGHTS)
C.loc("TU_IBE_end_threat_tt", "바다의 위협 §Y%d§! 이하" % END_THREAT, "Sea Threat §Y%d§! or less" % END_THREAT)
C.loc("TU_IBE_end_cult_tt", "심해교단 세력 §Y%d§! 이하" % END_CULT, "Deep Sea Cult §Y%d§! or less" % END_CULT)
C.loc("TU_IBE_end_ok_tt", "손상되지 않은 등대 %d기가 남아 있으면 §G해안 일지가 끝난다§!: 바다의 위협, 심해교단, 대해일, 침식이 모두 멈추고 '해안' 디시전이 닫힌다.\n"
      "버려진 해안이 다시 이베리아의 핵심 영토가 되고, 바다의 공포가 걷힌다." % END_LIGHTS,
      "If %d undamaged lighthouses remain, §Gthe Coastal Journal ends§!: the sea threat, the Deep Sea Cult, the Great Tides and the erosion all stop, and the Coast decisions close.\n"
      "Abandoned coasts become Iberian core territory again, and the Fear of the Sea lifts." % END_LIGHTS)
C.loc("TU_IBE_end_fail_tt", "등대가 모자라면 실패한다. 다시 시도할 수 있다.", "With fewer lighthouses it fails. It can be attempted again.")


def END_TT(key, cond):
    return "custom_trigger_tooltip = {\n\ttooltip = TU_IBE_end_%s_tt\n\t%s\n}" % (key, cond)


C.d(cat_coast, "last_page", "일지의 마지막 장", "The Last Page of the Journal", [], cost=END_COST, once=False, days_remove=END_DAYS,
    modifier={"civilian_factory_use": END_FACTORIES}, visible=["NOT = { %s }" % HAS("ishar_route")],
    available=[END_TT("tide", HAS("wave_survived")), END_TT("lights", "TU_IBE_all_lights_burn = yes"),
               END_TT("threat", AT_MOST("threat", END_THREAT)), END_TT("cult", AT_MOST("cult", END_CULT)),
               "num_of_civilian_factories_available_for_projects > %d" % (END_FACTORIES - 1)],
    remove_effect=["""custom_effect_tooltip = TU_IBE_end_ok_tt
custom_effect_tooltip = TU_IBE_end_fail_tt
hidden_effect = {
	if = {
		limit = {
			%s
			NOT = { %s }
		}
		if = {
			limit = { TU_IBE_all_lights_burn = yes }
			TU_IBE_ending_good = yes
		}
		else = {
			country_event = { id = tu_ibe_ev.65 }
		}
	}
}""" % (JOURNAL, HAS("ishar_route"))],
    desc=("등대마다 사람과 기름을 채우고 %d일 밤을 지샌다. 마지막 밤까지 불이 하나도 꺼지지 않으면, 해안은 사람의 것으로 돌아온다.\n그동안에도 바다는 가만히 있지 않는다." % END_DAYS,
          "Crew and fuel every lighthouse and keep watch for %d nights. If not one light has gone out by the last, the coast belongs to people again.\nThe sea will not stay idle in the meantime." % END_DAYS),
    icon="GFX_decision_generic_civil_support", ai=50)
C.ev(63, ("일지의 마지막 장", "The Last Page"),
     ("마지막 밤이 지나고 등대 다섯 기의 불빛이 아침 해 속으로 사라졌다. 꺼진 것이 아니라, 더는 필요하지 않았다.\n\n[TU_IBE_GetCoastEnding]\n\n늙은 등대지기가 해안 일지의 마지막 장에 한 줄을 적고 책을 덮었다. \"바다, 잔잔함.\"",
      "The last night passed, and the light of five lighthouses faded into the morning sun. They had not gone out. They were simply no longer needed.\n\n[TU_IBE_GetCoastEnding]\n\nAn old keeper wrote one line on the last page of the Coastal Journal and closed it. \"Sea, calm.\""),
     [("불은 켜 두어라.", "Leave the lights on.", ["add_ideas = TU_IBE_keepers_legacy"], 1)])
C.ev(64, ("다시 침묵한 해안", "The Coast Falls Silent Again"),
     ("마을이 하나씩 비더니, 어느 밤 해안에는 불빛이 하나도 남지 않았다. 등대지기들은 돌아오지 않았고, 파도 소리만 내륙까지 들려온다.\n\n"
      "해안 일지는 중간에서 끊겨 있다. 마지막 장에는 물에 번진 글씨로 이렇게만 적혀 있다. \"그때와 같다.\"",
      "The towns emptied one by one, until one night not a single light was left on the coast. The keepers never came back, and the sound of the waves carries far inland.\n\n"
      "The Coastal Journal breaks off halfway. On its last page, in water-stained letters, it says only: \"It is the same as before.\""),
     [("바다를 등져라.", "Turn your backs to the sea.", ["add_ideas = TU_IBE_silent_coast"], 1)], picture="GFX_report_event_generic_ruins")
C.ev(65, ("꺼진 불빛", "A Light Goes Out"),
     ("마지막 밤을 채우지 못했다. 불 꺼진 등대 앞에서 사람들은 말없이 발길을 돌렸다.\n\n등대를 고치고 바다를 다시 잠재우면 한 번 더 시도할 수 있다.",
      "We did not last the final night. People turned away from the darkened lighthouse without a word.\n\nOnce the lights are mended and the sea is quiet again, we can try once more."),
     [("일지는 아직 끝나지 않았다.", "The journal is not finished yet.", [], 1)], picture="GFX_report_event_generic_ruins")
# 엔딩 본문의 루트별 문단 (스크립트 로컬라이제이션이 고른다)
END_ROUTES = [
    ("inq", "path_inq", "심판관들은 처음으로 바다를 등지지 않고 섰다. 심판은 끝나지 않았지만, 이제 해안 사람들은 그들을 두려워하지 않고 빵을 건넨다.",
     "For the first time the inquisitors stood facing the sea. Their vigil is not over, but the people of the coast no longer fear them. They bring them bread."),
    ("crown", "path_crown", "왕은 궁정을 이끌고 바닷가 마을에서 아침을 맞았다. 대침묵 이후 왕관이 파도 소리를 들은 것은 처음이다.",
     "The monarch led the court to a seaside village to greet the morning. No crown had heard the waves since the Great Silence."),
    ("sea", "path_sea", "바다는 물러난 것이 아니라 기다려 주었다. 어부들은 첫 그물을 던지기 전에 바다를 향해 고개를 숙인다.",
     "The sea did not retreat. It chose to wait. Before casting the first net, the fishermen bow to the water."),
    ("hunter", "hunter_rule", "사냥꾼들은 축하 자리에 끼지 않고 절벽에 나란히 앉아 수평선을 보았다. 쫓을 것이 없는 아침은 그들에게도 처음이다.",
     "The hunters kept away from the celebrations and sat together on the cliff, watching the horizon. A morning with nothing to hunt is new to them as well."),
    ("other", None, "해안 사람들은 오랫동안 잠가 두었던 창문을 하나씩 열었다. 바닷바람이 들어와도 아무도 창을 닫지 않았다.",
     "One by one the people of the coast opened windows that had been barred for years. The sea wind came in, and no one shut it out."),
]
for _k, _fl, _ko, _en in END_ROUTES:
    C.loc("TU_IBE_coast_end_" + _k, _ko, _en)
END_SLOC = "\ndefined_text = {\n\tname = TU_IBE_GetCoastEnding\n%s}\n" % "".join(
    "\ttext = {\n\t\ttrigger = { %s }\n\t\tlocalization_key = TU_IBE_coast_end_%s\n\t}\n" % (HAS(_fl) if _fl else "always = yes", _k)
    for _k, _fl, _, _ in END_ROUTES)

# 상흔 완화(산업 중점마다 한 단계), 열리는 디시전은 바닐라 표시(unlock_decision_tooltip)로 보여 준다 (사양서 62 6절)
UNLOCKS = {
    "coastal_watch": ["restore_lighthouse", "lh_fort", "lh_repair", "lh_purge", "coastal_patrol", "purification", "evacuate_town", "cult_inquiry", "cult_den_raid", "cult_relief"],
    "sea_samples": ["specimen_show"], "hunter_deep_scouting": ["hunter_strike"],
    "sea_studies": ["sea_research"], "abyssal_rumours": ["hunters_contact"], "inquisitor_guard": ["inquisitor_recruits"],
    "elite_inquisitors": ["cult_raid"], "judgement_day": ["cult_tribunal"], "anti_creature": ["coast_sweep"],
    "deep_sea_plan": ["deep_purge"], "inquisitor_state": ["cult_hunt"],
    "relic_vaults": ["relic_procession"], "penitent_brigades": ["raise_penitents"], "crown_council": ["royal_audience"], "crown_jewels": ["sell_jewels"],
}
for _d in C.focuses:
    _name = _d["id"][len("TU_IBE_"):]
    if _name in SCAR_INDUSTRY:
        _d["reward"].append(scar_steps(1))
    for _u in UNLOCKS.get(_name, []):
        _d["reward"].append("unlock_decision_tooltip = TU_IBE_%s" % _u)

# ------------------------------------------------------------------ AI 는 늘 숨은 루트(이샤믈라 / 심해 왕국)로 간다
# 사냥꾼 루트의 중점 사슬을 최우선으로 삼고, 그 루트와 겹칠 수 없는 중점은 고르지 않는다. 지도자는 스카디, 노랫소리 이벤트는 AI 에게는 등대와 상관없이 뜬다.
_FOC = {x["id"]: x for x in C.focuses}
_EXCL = set(_FOC["TU_IBE_hunter_skadi"]["me"])
_chain = set()


def _walk(fid):
    if fid in _chain:
        return
    _chain.add(fid)
    for grp in _FOC[fid]["pre"]:
        pick = next((g for g in grp if g not in _EXCL), grp[0])
        _walk(pick)


_walk("TU_IBE_hunter_skadi")
for _fid in _chain:
    _FOC[_fid]["ai"] = 50
for _fid in _EXCL:
    _FOC[_fid]["ai"] = 0
for _cat in C.decisions.values():
    for _dd in _cat:
        if _dd["id"] == "TU_IBE_hunters_contact":
            _dd["ai"] = 100
for _e in C.events:
    if _e["id"] == "tu_ibe_ev.42":
        _e["options"] = [(o[0], o[1], o[2], 100 if "TU_IBE_skadi" in str(o[2]) else 0) for o in _e["options"]]

if __name__ == "__main__":
    C.write()
    from content_lib import MOD
    _sl = MOD / "common" / "scripted_localisation"
    _sl.mkdir(exist_ok=True)
    (_sl / "tu_ibe_scripted_localisation.txt").write_text(
        "# Generated by tools/focusgen/content/ibe.py - do not edit by hand.\n" + DEEP_SLOC + END_SLOC, encoding="utf-8", newline="\n")
