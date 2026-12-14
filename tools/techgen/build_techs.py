#!/usr/bin/env python3
"""테라 연구 트리 + 오리지늄 시스템 생성기 (사양서 19·20·21·81).

사용법:  python -I tools/techgen/build_techs.py

바닐라 기술 파일은 descriptor.mod 의 replace_path="common/technologies" 로 모두 지우고, 여기서 새 트리를 쓴다.
- 장비·부대를 여는 기술은 바닐라 기술 id 를 다시 쓴다 (아이콘이 저절로 붙음). 이름·설명은 replace 로컬라이제이션으로 바꾼다.
- 테라 고유 기술(라테라노 총기, 오리지늄 공학, 광석병 의학)은 새 id. 아이콘은 interface/tu_technologies.gfx 에서 병종 그림을 공유한다.
- 연도는 테라력: 시대 E0~E6 = 1090, 1097, 1100, 1103, 1106, 1109, 1112 (게임 시작 1097).
  (예전에는 바닐라 1936년 기술이 그대로 남아 1097년 시작 기준 '839년 앞선 연구' 벌칙이 붙었다.)
- 해군 기술은 없다. 옛 해군 탭 두 개(mtgnavalfolder, mtgnavalsupportfolder)는 '오리지늄·아츠'·'광석병·재앙 대응' 탭이 된다.
- 총기는 라테라노만: 라테라노 총기 갈래는 allow_branch = { original_tag = LAT }. 다른 나라 보병 장구는 석궁·도검·아츠 장구.

만드는 파일
    common/technologies/tu_<폴더>.txt, common/technology_tags/00_technology.txt (바닐라 같은 이름 덮어쓰기)
    common/buildings/tu_buildings.txt (오리지늄 정제소)
    interface/tu_technologies.gfx
    localisation/{korean,english}/tu_techs_l_*.yml, localisation/{korean,english}/replace/tu_techs_replace_l_*.yml
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_techgui
from civil_text import CIVIL_TEXT
from field_text import FIELD_TEXT

TEXT = {**FIELD_TEXT, **CIVIL_TEXT}
REPO = Path(__file__).resolve().parents[2]
MOD = REPO / "terra_universalis"

ERA = {0: (1090, 0), 1: (1097, 2), 2: (1100, 4), 3: (1103, 6), 4: (1106, 8), 5: (1109, 10), 6: (1112, 12)}
TECHS = []          # dict 목록
NEW_ICON = {}       # 새 기술 id -> 세부 병종 아이콘 (사양서 74)


def T(tid, folder, x, era, *, cost=1.5, leads=(), eq=(), sub=(), bld=None, mods=None, unit=None, cats=(),
      ab=None, ai=1, xor=(), icon=None, vanilla=True):
    ko, en, ko_desc, en_desc = TEXT[tid]
    TECHS.append(dict(id=tid, folder=folder, x=x, era=era, ko=ko, en=en, cost=cost, leads=list(leads), eq=list(eq),
                      sub=list(sub), bld=bld, mods=mods or {}, unit=unit or {}, cats=list(cats), ab=ab, ai=ai,
                      desc=(ko_desc, en_desc), xor=list(xor), vanilla=vanilla))
    if icon:
        NEW_ICON[tid] = "gfx/interface/tu_units/%s_medium.tga" % icon


INF = "infantry_folder"
SUP = "support_folder"
ART = "artillery_folder"
ARM = "armour_folder"
AIR = "air_techs_folder"
IND = "industry_folder"
ELE = "electronics_folder"
ORI = "mtgnavalfolder"
MED = "mtgnavalsupportfolder"
INFW = ("infantry_weapons",)

# ======================================================================== 보병 장구
T("infantry_weapons", INF, 0, 0, leads=["infantry_weapons1"],
  eq=["infantry_equipment_0"], sub=["infantry"], cats=INFW, ai=10)
T("infantry_weapons1", INF, 0, 1, leads=["infantry_weapons2"],
  eq=["infantry_equipment_1"], cats=INFW, ai=10)
T("infantry_weapons2", INF, 0, 2, leads=["improved_infantry_weapons"],
  unit={"category_all_infantry": {"soft_attack": 0.05}}, cats=INFW, ai=5)
T("improved_infantry_weapons", INF, 0, 3, cost=2,
  leads=["improved_infantry_weapons_2"], eq=["infantry_equipment_2"], cats=INFW, ai=8)
T("improved_infantry_weapons_2", INF, 0, 4, cost=2,
  leads=["advanced_infantry_weapons"], unit={"category_all_infantry": {"soft_attack": 0.05}}, cats=INFW, ai=4)
T("advanced_infantry_weapons", INF, 0, 5, cost=2.5,
  leads=["advanced_infantry_weapons2"], eq=["infantry_equipment_3"], cats=INFW, ai=8)
T("advanced_infantry_weapons2", INF, 0, 6, cost=2.5,
  unit={"category_all_infantry": {"soft_attack": 0.05, "defense": 0.05}}, cats=INFW, ai=3)
# 라테라노 총기 (라테라노 전용)
LAT = "original_tag = LAT"
T("tu_lat_firearms_1", INF, 4, 1, leads=["tu_lat_firearms_2"], ab=LAT, vanilla=False,
  unit={"category_all_infantry": {"soft_attack": 0.10}}, cats=INFW + ("tu_lat_firearms_tech",), ai=20, icon="marksman")
T("tu_lat_firearms_2", INF, 4, 3, cost=2, leads=["tu_lat_firearms_3"], ab=LAT,
  vanilla=False, unit={"category_all_infantry": {"soft_attack": 0.10, "hard_attack": 0.05}},
  cats=INFW + ("tu_lat_firearms_tech",), ai=15, icon="artificer")
T("tu_lat_firearms_3", INF, 4, 5, cost=2.5, leads=["tu_lat_firearms_4"], ab=LAT,
  vanilla=False, unit={"category_all_infantry": {"soft_attack": 0.10, "breakthrough": 0.10}},
  cats=INFW + ("tu_lat_firearms_tech",), ai=10, icon="marksman")
T("tu_lat_firearms_4", INF, 4, 6, cost=3, ab=LAT, vanilla=False,
  unit={"category_all_infantry": {"soft_attack": 0.10, "hard_attack": 0.10}},
  cats=INFW + ("tu_lat_firearms_tech",), ai=8, icon="standard_bearer")
# 기동 보병
T("tech_trucks", INF, 1, 1, leads=["motorised_infantry"], eq=["motorized_equipment_0"],
  sub=["mot_anti_tank_brigade", "mot_artillery_brigade", "mot_anti_air_brigade"], cats=["motorized_equipment"], ai=5)
T("motorised_infantry", INF, 1, 2, leads=["mechanised_infantry"],
  eq=["motorized_equipment_1"], sub=["motorized"], cats=["motorized_equipment"], ai=5)
T("mechanised_infantry", INF, 1, 4, cost=2, leads=["mechanised_infantry2"],
  eq=["mechanized_equipment_1"], sub=["mechanized"], cats=["motorized_equipment", "cat_mechanized_equipment"], ai=4)
T("mechanised_infantry2", INF, 1, 5, cost=2.5,
  leads=["mechanised_infantry3"], eq=["mechanized_equipment_2"], cats=["motorized_equipment", "cat_mechanized_equipment"], ai=3)
T("mechanised_infantry3", INF, 1, 6, cost=3, eq=["mechanized_equipment_3"],
  cats=["motorized_equipment", "cat_mechanized_equipment"], ai=2)
# 특수 보병
T("tech_mountaineers", INF, 2, 1, leads=["tech_mountaineers2"], sub=["mountaineers"],
  cats=["infantry_tech", "mountaineers_tech"], ai=2)
T("tech_mountaineers2", INF, 2, 3, cost=2, leads=["tech_mountaineers3"],
  unit={"mountaineers": {"soft_attack": 0.10, "defense": 0.05}}, cats=["infantry_tech", "mountaineers_tech"], ai=1)
T("tech_mountaineers3", INF, 2, 5, cost=2.5,
  unit={"mountaineers": {"soft_attack": 0.10, "breakthrough": 0.10}}, cats=["infantry_tech", "mountaineers_tech"], ai=1)
T("paratroopers", INF, 3, 3, cost=2, leads=["paratroopers2"], sub=["paratrooper"],
  cats=["infantry_tech", "para_tech"], ai=1)
T("paratroopers2", INF, 3, 5, cost=2.5, unit={"paratrooper": {"soft_attack": 0.10, "defense": 0.10}},
  cats=["infantry_tech", "para_tech"], ai=1)

# ======================================================================== 지원
T("tech_support", SUP, 3, 0, eq=["support_equipment_1"], cats=["support_tech"], ai=10,
  leads=["tech_engineers", "tech_recon", "tech_military_police", "tech_field_hospital", "tech_maintenance_company",
         "tech_logistics_company", "tech_signal_company"])
for x, base, sub, category, era0, upgrades in (
        (0, "tech_engineers", "engineer", "engineers_tech", 1, [{"entrenchment": 0.5}, {"entrenchment": 0.5}]),
        (1, "tech_recon", "recon", "recon_tech", 1, [{"recon": 1}, {"recon": 1}]),
        (2, "tech_military_police", "military_police", "military_police_tech", 1, [{"suppression": 0.25}]),
        (3, "tech_field_hospital", "field_hospital", "hospital_tech", 1, [{"max_organisation": 2}, {"max_organisation": 2}]),
        (4, "tech_maintenance_company", "maintenance_company", "maintenance_company_tech", 2, [{"max_organisation": 2}]),
        (5, "tech_logistics_company", "logistics_company", "logistics_tech", 2, [{"max_organisation": 2}]),
        (6, "tech_signal_company", "signal_company", "signal_company_tech", 2, [{"max_organisation": 2}])):
    ids = [base] + [base + str(i + 2) for i in range(len(upgrades))]
    categories = ["support_tech", category]
    T(base, SUP, x, era0, cost=1.25, leads=ids[1:2], sub=[sub] + (["mot_recon"] if sub == "recon" else []),
      cats=categories, ai=4)
    for i, stats in enumerate(upgrades):
        T(ids[i + 1], SUP, x, era0 + 2 * (i + 1), cost=1.5 + 0.5 * i, leads=ids[i + 2:i + 3],
          unit={sub: stats}, cats=categories, ai=2)
T("basic_train", SUP, 7, 0, leads=["wartime_train"], eq=["train_equipment_1"],
  cats=["train_tech"], ai=2)
T("wartime_train", SUP, 7, 3, cost=2, eq=["train_equipment_2"], cats=["train_tech"], ai=2)

# ======================================================================== 포병·공성
ARTC = ["artillery"]
T("gw_artillery", ART, 1, 0, leads=["interwar_artillery"], eq=["artillery_equipment_1"],
  sub=["artillery_brigade", "artillery"], cats=ARTC, ai=5)
T("interwar_artillery", ART, 1, 1, leads=["artillery1", "interwar_antiair"],
  unit={"artillery_brigade": {"soft_attack": 0.10}, "artillery": {"soft_attack": 0.10}}, cats=ARTC, ai=4)
T("artillery1", ART, 1, 2, cost=2, leads=["artillery2"], eq=["artillery_equipment_2"],
  cats=ARTC, ai=4)
T("artillery2", ART, 1, 3, cost=2, leads=["artillery4", "rocket_artillery"],
  unit={"artillery_brigade": {"soft_attack": 0.10}, "artillery": {"soft_attack": 0.10}}, cats=ARTC, ai=3)
T("artillery4", ART, 1, 4, cost=2.5, leads=["artillery5"], eq=["artillery_equipment_3"],
  cats=ARTC, ai=3)
T("artillery5", ART, 1, 5, cost=2.5,
  unit={"artillery_brigade": {"soft_attack": 0.10}, "artillery": {"soft_attack": 0.10}}, cats=ARTC, ai=2)
T("interwar_antiair", ART, 0, 2, leads=["antiair2"], eq=["anti_air_equipment_1"],
  sub=["anti_air_brigade", "anti_air"], bld=("anti_air_building", 5), cats=["artillery", "cat_anti_air"], ai=3)
T("antiair2", ART, 0, 4, cost=2, leads=["antiair5"], eq=["anti_air_equipment_2"],
  cats=["artillery", "cat_anti_air"], ai=2)
T("antiair5", ART, 0, 6, cost=2.5, eq=["anti_air_equipment_3"], cats=["artillery", "cat_anti_air"], ai=2)
T("rocket_artillery", ART, 2, 4, cost=2, leads=["rocket_artillery4"], eq=["rocket_artillery_equipment_1"],
  sub=["rocket_artillery_brigade", "rocket_artillery"], cats=["artillery", "mot_rockets"], ai=2)
T("rocket_artillery4", ART, 2, 6, cost=2.5, eq=["rocket_artillery_equipment_2"],
  cats=["artillery", "mot_rockets"], ai=2)

# ======================================================================== 장갑 차량
T("gwtank", ARM, 0, 1, leads=["basic_light_tank", "basic_medium_tank"], eq=["gw_tank_equipment"],
  sub=["light_armor"], cats=["armor", "cat_light_armor"], ai=3)
T("basic_light_tank", ARM, 0, 2, cost=2, leads=["improved_light_tank"],
  eq=["light_tank_equipment_1"], sub=["light_armor"], cats=["armor", "cat_light_armor"], ai=3)
T("improved_light_tank", ARM, 0, 4, cost=2.5, leads=["advanced_light_tank"],
  eq=["light_tank_equipment_2"], cats=["armor", "cat_light_armor"], ai=2)
T("advanced_light_tank", ARM, 0, 6, cost=3, eq=["light_tank_equipment_3"],
  cats=["armor", "cat_light_armor"], ai=2)
T("basic_medium_tank", ARM, 1, 3, cost=2.5, leads=["improved_medium_tank", "basic_heavy_tank"],
  eq=["medium_tank_equipment_1"], sub=["medium_armor"], cats=["armor", "cat_medium_armor"], ai=3)
T("improved_medium_tank", ARM, 1, 5, cost=3, leads=["advanced_medium_tank"],
  eq=["medium_tank_equipment_2"], cats=["armor", "cat_medium_armor"], ai=2)
T("advanced_medium_tank", ARM, 1, 6, cost=3.5, eq=["medium_tank_equipment_3"],
  cats=["armor", "cat_medium_armor"], ai=2)
T("basic_heavy_tank", ARM, 2, 4, cost=3, leads=["improved_heavy_tank"], eq=["heavy_tank_equipment_1"],
  sub=["heavy_armor"], cats=["armor", "cat_heavy_armor"], ai=1)
T("improved_heavy_tank", ARM, 2, 6, cost=3.5, eq=["heavy_tank_equipment_2"],
  cats=["armor", "cat_heavy_armor"], ai=1)

# ======================================================================== 항공 (드론·비행선)
T("early_fighter", AIR, 0, 1, leads=["fighter1", "CAS1"], eq=["fighter_equipment_0"],
  cats=["air_equipment", "light_fighter"], ai=3)
T("fighter1", AIR, 0, 2, cost=2, leads=["fighter2"], eq=["fighter_equipment_1"],
  cats=["air_equipment", "light_fighter"], ai=3)
T("fighter2", AIR, 0, 4, cost=2.5, leads=["fighter3"], eq=["fighter_equipment_2"],
  cats=["air_equipment", "light_fighter"], ai=2)
T("fighter3", AIR, 0, 6, cost=3, eq=["fighter_equipment_3"],
  cats=["air_equipment", "light_fighter"], ai=2)
T("CAS1", AIR, 1, 3, cost=2, leads=["CAS2"], eq=["CAS_equipment_1"],
  cats=["air_equipment", "cas_bomber"], ai=2)
T("CAS2", AIR, 1, 5, cost=2.5, eq=["CAS_equipment_2"], cats=["air_equipment", "cas_bomber"], ai=2)
T("early_bomber", AIR, 2, 1, leads=["tactical_bomber1", "strategic_bomber1"],
  eq=["tac_bomber_equipment_0"], cats=["air_equipment", "tactical_bomber"], ai=2)
T("tactical_bomber1", AIR, 2, 3, cost=2, leads=["tactical_bomber2"], eq=["tac_bomber_equipment_1"],
  cats=["air_equipment", "tactical_bomber"], ai=2)
T("tactical_bomber2", AIR, 2, 5, cost=2.5, eq=["tac_bomber_equipment_2"],
  cats=["air_equipment", "tactical_bomber"], ai=2)
T("strategic_bomber1", AIR, 3, 4, cost=3, leads=["strategic_bomber2"],
  eq=["strat_bomber_equipment_1"], cats=["air_equipment", "cat_strategic_bomber"], ai=1)
T("strategic_bomber2", AIR, 3, 6, cost=3.5, eq=["strat_bomber_equipment_2"],
  cats=["air_equipment", "cat_strategic_bomber"], ai=1)
T("early_transport_plane", AIR, 4, 0, leads=["improved_transport_plane", "tu_cargo_rigging"],
  eq=["transport_plane_equipment_1"], cats=["air_equipment"], ai=1)
T("improved_transport_plane", AIR, 4, 5, cost=2.5, eq=["transport_plane_equipment_2"],
  cats=["air_equipment"], ai=1)

# 군용 수송 비행선과 무역용 화물 비행선은 별도 장비다. 개조 수량은 tools/air_trade.py 참조.
T("tu_cargo_rigging", AIR, 5, 2, leads=["tu_airship_mooring"], cats=["air_equipment", "industry"],
  ai=4, vanilla=False, icon="merchant")
T("tu_airship_mooring", AIR, 5, 4, cost=2, mods={"supply_consumption_factor": -0.03},
  cats=["air_equipment", "logistics_tech"], ai=3, vanilla=False, icon="artificer")

# ======================================================================== 산업
for i, (tid, era, leads) in enumerate((
        ("basic_machine_tools", 1, ["improved_machine_tools", "concentrated_industry", "dispersed_industry"]),
        ("improved_machine_tools", 2, ["advanced_machine_tools"]),
        ("advanced_machine_tools", 3, ["assembly_line_production"]),
        ("assembly_line_production", 5, []))):
    T(tid, IND, 0, era, cost=1.5 + 0.5 * i, leads=leads, mods={"production_factory_max_efficiency_factor": 0.10},
      cats=["industry", "cat_production"], ai=20)
T("concentrated_industry", IND, 1, 2, cost=2, leads=["concentrated_industry2"],
  xor=["dispersed_industry"], mods={"industrial_capacity_factory": 0.10}, cats=["industry", "concentrated_industry_category"], ai=10)
T("concentrated_industry2", IND, 1, 4, cost=2.5, xor=["dispersed_industry2"],
  mods={"industrial_capacity_factory": 0.10}, cats=["industry", "concentrated_industry_category"], ai=8)
T("dispersed_industry", IND, 2, 2, cost=2, leads=["dispersed_industry2"],
  xor=["concentrated_industry"], mods={"industrial_capacity_factory": 0.05, "line_change_production_efficiency_factor": 0.15},
  cats=["industry", "dispersed_industry_category"], ai=10)
T("dispersed_industry2", IND, 2, 4, cost=2.5, xor=["concentrated_industry2"],
  mods={"industrial_capacity_factory": 0.05, "line_change_production_efficiency_factor": 0.15},
  cats=["industry", "dispersed_industry_category"], ai=8)
for i, era in enumerate((1, 2, 3, 4, 5)):
    T("construction%d" % (i + 1), IND, 3, era,
      cost=1.5 + 0.25 * i, leads=["construction%d" % (i + 2)] if i < 4 else [],
      mods={"production_speed_buildings_factor": 0.10, "industry_repair_factor": 0.05}, cats=["industry", "construction_tech"], ai=10)
for i, era in enumerate((1, 3, 5)):
    T("excavation%d" % (i + 1), IND, 4, era,
      cost=1.5 + 0.5 * i, leads=["excavation%d" % (i + 2)] if i < 2 else [], mods={"local_resources_factor": 0.05},
      cats=["industry", "excavation_tech"], ai=5)
T("fuel_silos", IND, 5, 1, leads=["fuel_refining"], bld=("fuel_silo", 5), cats=["industry"], ai=3)
T("fuel_refining", IND, 5, 3, cost=2, leads=["synth_oil_experiments"], mods={"fuel_gain_factor": 0.10},
  cats=["industry"], ai=3)
T("synth_oil_experiments", IND, 5, 4, cost=2.5, leads=["rubber_processing"], bld=("synthetic_refinery", 3),
  cats=["industry", "synth_resources", "cat_synth_oil"], ai=3)
T("rubber_processing", IND, 5, 6, cost=2.5, mods={"local_resources_factor": 0.03},
  cats=["industry", "synth_resources", "cat_synth_rubber"], ai=2)

# ======================================================================== 전자·아츠 공학
T("electronic_mechanical_engineering", ELE, 1, 1, leads=["radio", "mechanical_computing"],
  mods={"research_speed_factor": 0.03}, cats=["electronics"], ai=10)
T("radio", ELE, 1, 2, cost=2, leads=["improved_radio", "radio_detection"],
  mods={"coordination_bonus": 0.05, "land_reinforce_rate": 0.02}, cats=["electronics"], ai=4)
T("improved_radio", ELE, 1, 4, cost=2.5, leads=["advanced_radio"],
  mods={"coordination_bonus": 0.05, "land_reinforce_rate": 0.02}, cats=["electronics"], ai=3)
T("advanced_radio", ELE, 1, 6, cost=3, mods={"coordination_bonus": 0.05, "land_reinforce_rate": 0.02},
  cats=["electronics"], ai=2)
T("mechanical_computing", ELE, 2, 2, cost=2, leads=["computing_machine", "basic_encryption", "basic_decryption"],
  mods={"research_speed_factor": 0.03}, cats=["electronics", "computing_tech"], ai=8)
T("computing_machine", ELE, 2, 4, cost=2.5, leads=["improved_computing_machine"],
  mods={"research_speed_factor": 0.03}, cats=["electronics", "computing_tech"], ai=6)
T("improved_computing_machine", ELE, 2, 6, cost=3, mods={"research_speed_factor": 0.04},
  cats=["electronics", "computing_tech"], ai=4)
T("radio_detection", ELE, 0, 3, cost=2, leads=["centimetric_radar"], bld=("radar_station", 6),
  mods={"coordination_bonus": 0.03}, cats=["electronics", "radar_tech"], ai=2)
T("centimetric_radar", ELE, 0, 5, cost=2.5, mods={"coordination_bonus": 0.05},
  cats=["electronics", "radar_tech"], ai=2)
T("basic_encryption", ELE, 3, 3, cost=2, leads=["improved_encryption"], mods={"encryption": 1},
  cats=["electronics", "encryption_tech"], ai=1)
T("improved_encryption", ELE, 3, 5, cost=2.5, mods={"encryption": 1}, cats=["electronics", "encryption_tech"], ai=1)
T("basic_decryption", ELE, 4, 3, cost=2, leads=["improved_decryption"], mods={"decryption": 1},
  cats=["electronics", "decryption_tech"], ai=1)
T("improved_decryption", ELE, 4, 5, cost=2.5, mods={"decryption": 1}, cats=["electronics", "decryption_tech"], ai=1)
T("basic_fortification_tech", ELE, 5, 1, leads=["land_fort_tech_1", "coastal_fort_tech_1"],
  mods={"bunker_max_level_terrain_limit": 1}, cats=["construction_tech", "cat_fortification"], ai=3)
T("land_fort_tech_1", ELE, 5, 3, cost=2, leads=["land_fort_tech_2"], mods={"bunker_max_level_terrain_limit": 1},
  cats=["construction_tech", "cat_fortification"], ai=2)
T("land_fort_tech_2", ELE, 5, 5, cost=2.5, mods={"bunker_max_level_terrain_limit": 1},
  cats=["construction_tech", "cat_fortification"], ai=2)
T("coastal_fort_tech_1", ELE, 6, 3, cost=2, mods={"coastal_bunker_max_level_terrain_limit": 1},
  cats=["construction_tech", "cat_fortification"], ai=2)

# ======================================================================== 오리지늄 공학 (옛 해군 탭)
ORIC = ["tu_originium_tech"]
T("tu_ori_refining_1", ORI, 0, 1, leads=["tu_ori_refining_2", "tu_ori_engines", "tu_landship_1"],
  bld=("originium_refinery", 2), cats=ORIC + ["industry"], ai=15, vanilla=False, icon="artificer")
T("tu_ori_refining_2", ORI, 0, 3, cost=2, leads=["tu_ori_refining_3"],
  bld=("originium_refinery", 4), cats=ORIC + ["industry"], ai=10, vanilla=False, icon="artificer")
T("tu_ori_refining_3", ORI, 0, 5, cost=2.5, bld=("originium_refinery", 6),
  cats=ORIC + ["industry"], ai=8, vanilla=False, icon="artificer")
T("tu_ori_engines", ORI, 1, 2, cost=2, leads=["tu_ori_engines_2"],
  mods={"fuel_gain_factor": 0.15, "army_fuel_consumption_factor": -0.05}, cats=ORIC, ai=6, vanilla=False, icon="pioneer")
T("tu_ori_engines_2", ORI, 1, 3, cost=2.5, leads=["tu_ori_mobile_cities"],
  mods={"industrial_capacity_factory": 0.05}, cats=ORIC + ["industry"], ai=6, vanilla=False, icon="artificer")
T("tu_ori_mobile_cities", ORI, 1, 4, cost=3,
  mods={"production_speed_infrastructure_factor": 0.20, "production_speed_rail_way_factor": 0.20}, cats=ORIC, ai=4,
  vanilla=False, icon="standard_bearer")

# 육상함 취역과 도시 동력 제어는 독립적으로 연구할 수 있다.
T("tu_landship_1", ORI, 2, 2, cost=2, leads=["tu_landship_2"], cats=ORIC, ai=6, vanilla=False, icon="protector")
T("tu_landship_2", ORI, 2, 4, cost=2.5, leads=["tu_landship_3"], cats=ORIC, ai=5, vanilla=False,
  mods={"army_fuel_consumption_factor": -0.05}, icon="juggernaut")
T("tu_landship_3", ORI, 2, 6, cost=3, cats=ORIC, ai=4, vanilla=False,
  mods={"army_fuel_consumption_factor": -0.05}, icon="fortress")

# 코어·스플래시 캐스터는 같은 장비를 쓴다. 공통 아츠 유닛을 먼저 열어야 대대 편성이 가능하다.
T("tu_arts_theory", ORI, 3, 1, leads=["interwar_antitank", "tu_ori_weapons"], mods={"research_speed_factor": 0.02},
  cats=ORIC + ["electronics"], ai=8, vanilla=False, icon="core_caster")
T("tu_ori_weapons", ORI, 3, 3, cost=2, leads=["tu_ori_weapons_2"],
  unit={"artillery_brigade": {"soft_attack": 0.10}, "anti_tank_brigade": {"hard_attack": 0.10}},
  cats=ORIC + ["artillery"], ai=4, vanilla=False, icon="artilleryman")
T("tu_ori_weapons_2", ORI, 3, 5, cost=2.5,
  unit={"artillery_brigade": {"soft_attack": 0.10}, "anti_tank_brigade": {"hard_attack": 0.10}},
  cats=ORIC + ["artillery"], ai=3, vanilla=False, icon="core_caster")
CASTER = ORIC + ["artillery", "cat_anti_tank"]
T("interwar_antitank", ORI, 4, 2, leads=["antitank2", "tu_arts_units"], eq=["anti_tank_equipment_1"],
  sub=["anti_tank_brigade", "anti_tank"], cats=CASTER, ai=4)
T("antitank2", ORI, 4, 4, cost=2, leads=["antitank5"], eq=["anti_tank_equipment_2"], cats=CASTER, ai=2)
T("antitank5", ORI, 4, 6, cost=2.5, eq=["anti_tank_equipment_3"], cats=CASTER, ai=2)
T("tu_arts_units", ORI, 5, 3, cost=2, leads=["tu_arts_amplifier"], sub=["tu_arts_caster"],
  unit={"category_all_infantry": {"soft_attack": 0.05}}, cats=ORIC, ai=6, vanilla=False, icon="splash_caster")
T("tu_arts_amplifier", ORI, 5, 5, cost=2.5,
  unit={"category_all_infantry": {"soft_attack": 0.05}, "artillery_brigade": {"soft_attack": 0.05},
        "tu_arts_caster": {"soft_attack": 0.05}}, cats=ORIC, ai=4, vanilla=False, icon="splash_caster")

# ======================================================================== 광석병과 재앙
MEDC = ["tu_oripathy_tech"]
T("tu_oripathy_research", MED, 0, 0, leads=["tu_suppressants", "tu_field_arts_medicine", "tu_dust_protection"],
  mods={"stability_factor": 0.02}, cats=MEDC, ai=8, vanilla=False, icon="multi_target_medic")
T("tu_suppressants", MED, 0, 2, cost=2, leads=["tu_infected_care"],
  mods={"stability_factor": 0.03, "monthly_population": 0.05}, cats=MEDC, ai=6, vanilla=False, icon="multi_target_medic")
T("tu_infected_care", MED, 0, 4, cost=2.5, leads=["tu_oripathy_relief"],
  mods={"stability_factor": 0.03, "monthly_population": 0.10}, cats=MEDC, ai=4, vanilla=False, icon="multi_target_medic")
T("tu_oripathy_relief", MED, 0, 6, cost=3, mods={"stability_factor": 0.04, "conscription_factor": 0.03},
  cats=MEDC, ai=3, vanilla=False, icon="multi_target_medic")
T("tu_field_arts_medicine", MED, 1, 1, cost=2, leads=["tu_combat_medics"],
  mods={"land_reinforce_rate": 0.02}, cats=MEDC + ["hospital_tech"], ai=4, vanilla=False, icon="multi_target_medic")
T("tu_combat_medics", MED, 1, 3, cost=2.5, leads=["tu_mobile_clinics"], mods={"army_morale_factor": 0.05},
  cats=MEDC + ["hospital_tech"], ai=3, vanilla=False, icon="multi_target_medic")
T("tu_mobile_clinics", MED, 1, 5, cost=2.5, unit={"field_hospital": {"casualty_trickleback": 0.05}},
  cats=MEDC + ["hospital_tech"], ai=3, vanilla=False, icon="multi_target_medic")
T("tu_dust_protection", MED, 2, 1, leads=["tu_mine_clinics"], mods={"stability_factor": 0.01},
  cats=MEDC + ["excavation_tech"], ai=5, vanilla=False, icon="protector")
T("tu_mine_clinics", MED, 2, 3, cost=2, mods={"stability_factor": 0.01, "monthly_population": 0.03},
  cats=MEDC + ["excavation_tech"], ai=4, vanilla=False, icon="multi_target_medic")
T("tu_catastrophe_messengers", MED, 3, 1, leads=["tu_catastrophe_forecast"], mods={"industry_repair_factor": 0.05},
  cats=MEDC + ["electronics"], ai=5, vanilla=False, icon="agent")
T("tu_catastrophe_forecast", MED, 3, 2, cost=2, leads=["tu_catastrophe_shelter", "tu_emergency_routes"],
  mods={"industry_repair_factor": 0.10, "production_speed_buildings_factor": 0.05}, cats=MEDC + ["electronics"],
  ai=4, vanilla=False, icon="tactician")
T("tu_catastrophe_shelter", MED, 3, 4, cost=2.5, mods={"stability_factor": 0.03, "industry_air_damage_factor": -0.10},
  cats=MEDC + ["construction_tech"], ai=3, vanilla=False, icon="fortress")
T("tu_emergency_routes", MED, 4, 3, cost=2, leads=["tu_section_transfer"], mods={"supply_consumption_factor": -0.02},
  cats=MEDC + ["logistics_tech"], ai=3, vanilla=False, icon="pioneer")
T("tu_section_transfer", MED, 4, 5, cost=2.5, mods={"production_speed_infrastructure_factor": 0.10},
  cats=MEDC + ["construction_tech"], ai=2, vanilla=False, icon="standard_bearer")


# ======================================================================== 쓰기
def unit_block(unit):
    out = []
    for u, stats in unit.items():
        out.append("\t\t%s = {\n%s\n\t\t}" % (u, "\n".join("\t\t\t%s = %s" % kv for kv in stats.items())))
    return out


def tech_text(t):
    year, row = ERA[t["era"]]
    L = []
    if t["ab"]:
        L.append("\t\tallow_branch = {\n\t\t\t%s\n\t\t}" % t["ab"])
    if t["eq"]:
        L.append("\t\tenable_equipments = {\n%s\n\t\t}" % "\n".join("\t\t\t" + e for e in t["eq"]))
    if t["sub"]:
        L.append("\t\tenable_subunits = {\n%s\n\t\t}" % "\n".join("\t\t\t" + s for s in t["sub"]))
    if t["bld"]:
        L.append("\t\tenable_building = {\n\t\t\tbuilding = %s\n\t\t\tlevel = %d\n\t\t}" % t["bld"])
    for k, v in t["mods"].items():
        L.append("\t\t%s = %s" % (k, v))
    L += unit_block(t["unit"])
    if t["xor"]:
        L.append("\t\txor = { %s }" % " ".join(t["xor"]))
    for n in t["leads"]:
        L.append("\t\tpath = {\n\t\t\tleads_to_tech = %s\n\t\t\tresearch_cost_coeff = 1\n\t\t}" % n)
    L.append("\t\tresearch_cost = %s" % t["cost"])
    L.append("\t\tstart_year = %d" % year)
    L.append("\t\tfolder = {\n\t\t\tname = %s\n\t\t\tposition = { x = %d y = %d }\n\t\t}" % (t["folder"], t["x"], row))
    L.append("\t\tcategories = {\n%s\n\t\t}" % "\n".join("\t\t\t" + c for c in t["cats"]))
    L.append("\t\tai_will_do = {\n\t\t\tfactor = %s\n\t\t}" % t["ai"])
    return "\t%s = {\n%s\n\t}\n" % (t["id"], "\n\n".join(L))


FILES = {INF: "infantry", SUP: "support", ART: "artillery", ARM: "armour", AIR: "air", IND: "industry", ELE: "electronics",
         ORI: "originium", MED: "oripathy"}
FOLDERS = {
    INF: ("가드·뱅가드", "Guards and Vanguards"),
    SUP: ("지원·수송", "Support and Transport"),
    ART: ("스나이퍼·공성", "Snipers and Siege"),
    ARM: ("디펜더 장갑차", "Defender Armour"),
    AIR: ("드론·비행선", "Drones and Airships"),
    IND: ("이동도시 산업", "Mobile City Industry"),
    ELE: ("통신·도시 방재", "Signals and Civil Defence"),
    ORI: ("오리지늄·아츠", "Originium and Arts"),
    MED: ("광석병·재앙 대응", "Oripathy and Catastrophes"),
}
# 화면의 왼쪽부터 차례로. 여러 분기를 여는 첫 기술과 개별 열의 이름은 다를 수 있다.
COLUMNS = {
    INF: [("가드 장구", "Guard Kit"), ("뱅가드 수송", "Vanguard Transport"), ("소드마스터", "Swordmasters"),
          ("처형자", "Executors"), ("라테라노 전용", "Laterano Only")],
    SUP: [("함정술사", "Trapmasters"), ("뱅가드 정찰", "Vanguard Scouts"), ("매복자", "Ambushers"),
          ("메딕", "Medics"), ("기능공", "Artificers"), ("상인", "Merchants"), ("음유시인", "Bards"), ("철도", "Railways")],
    ART: [("명사수", "Marksmen"), ("포격사수", "Artillerymen"), ("블래스트 캐스터", "Blast Casters")],
    ARM: [("프로텍터", "Protectors"), ("저거너트", "Juggernauts"), ("포트리스", "Fortresses")],
    AIR: [("초계·요격", "Interception"), ("지상 지원", "Ground Support"), ("전술 비행선", "Tactical Airships"),
          ("대형 비행선", "Heavy Airships"), ("병력 수송", "Air Transport"), ("항공 화물", "Air Cargo")],
    IND: [("공작 기계", "Machine Tools"), ("집중 생산", "Central Industry"), ("분산 생산", "Local Workshops"),
          ("구획 건설", "Plate Construction"), ("자원 채굴", "Mining"), ("연료·소재", "Fuel and Materials")],
    ELE: [("공역 관측", "Skywatch"), ("도시 통신", "City Signals"), ("연산 장치", "Computing"), ("전신 부호", "Ciphers"),
          ("해독", "Codebreaking"), ("정박지 방호", "Berth Defences"), ("해안 방호", "Coastal Defences")],
    ORI: [("오리지늄 정제", "Refining"), ("도시 동력", "City Power"), ("육상함", "Landships"),
          ("아츠 이론·실습", "Arts Studies"), ("코어 캐스터", "Core Casters"), ("스플래시 캐스터", "Splash Casters")],
    MED: [("광석병 관리", "Oripathy Care"), ("야전 의료", "Field Medicine"), ("광산 보건", "Mine Health"),
          ("재앙 예보·대피", "Disaster Relief"), ("도시 이전", "City Relocation")],
}

CATEGORIES_EXTRA = ["tu_originium_tech", "tu_oripathy_tech", "tu_lat_firearms_tech"]
# 바닐라 기술 분류 (다른 파일·모디파이어가 이름으로 부를 수 있어 모두 남긴다)
CATEGORIES_VANILLA = """light_air medium_air heavy_air armor cat_light_armor cat_medium_armor cat_heavy_armor artillery cat_anti_tank
cat_anti_air naval_air infantry_weapons motorized_equipment cat_mechanized_equipment naval_equipment rocketry nuclear industry
electronics cat_fortification land_doctrine air_doctrine naval_doctrine jet_technology light_fighter cat_heavy_fighter
tactical_bomber cat_strategic_bomber naval_bomber cas_bomber ship_modules_tech dd_tech ca_tech cv_tech bc_tech bb_tech ss_tech
tp_tech synth_resources encryption_tech decryption_tech computing_tech radar_tech infantry_tech marine_tech construction_tech
excavation_tech air_equipment night_vision mot_rockets support_tech para_tech engineers_tech recon_tech mountaineers_tech
rangers_tech_cat military_police_tech hospital_tech logistics_tech signal_company_tech maintenance_company_tech naval_mines
concentrated_industry_category dispersed_industry_category asw_tech naval_minesweeping naval_minelaying cat_scout_plane
train_tech cat_production cat_synth_rubber cat_synth_oil cat_armored_cars cat_special_forces_generic cat_torpedoes""".split()


EQUIPMENT_TYPES = [
    ("infantry_equipment", "가드 장구", "Guard Kit"),
    ("motorized_equipment", "황야 차량", "Wasteland Vehicles"),
    ("mechanized_equipment", "장갑 수송차", "Armoured Carriers"),
    ("support_equipment", "야전 지원 장비", "Field Support Kit"),
    ("train_equipment", "기관차", "Locomotives"),
    ("artillery_equipment", "포격사수 장비", "Artilleryman Gear"),
    ("anti_air_equipment", "명사수 장비", "Marksman Gear"),
    ("anti_tank_equipment", "캐스터 아츠 유닛", "Caster Arts Units"),
    ("rocket_artillery_equipment", "블래스트 캐스터 장비", "Blast Caster Gear"),
    ("light_tank_equipment", "프로텍터 장갑차", "Protector Armour"),
    ("medium_tank_equipment", "저거너트 장갑차", "Juggernaut Armour"),
    ("heavy_tank_equipment", "포트리스 장갑차", "Fortress Armour"),
    ("fighter_equipment", "초계·요격 드론", "Patrol and Interceptor Drones"),
    ("CAS_equipment", "지원 드론", "Support Drones"),
    ("tac_bomber_equipment", "전술 비행선", "Tactical Airships"),
    ("strat_bomber_equipment", "대형 폭격 비행선", "Heavy Bomber Airships"),
    ("transport_plane_equipment", "수송 비행선", "Transport Airships"),
]

# 일반 중점의 연구 보상은 tools/vanilla_cleanup.py의 연구 분류와 맞춘다.
RESEARCH_LABELS = [
    ("infantry_folder_desc", "가드와 뱅가드의 장구, 산악대와 강하대, 라테라노 전용 수호총을 연구한다.",
     "Develop Guard kit, Vanguard transport, mountain and airborne units, and Laterano’s patron firearm tradition."),
    ("support_folder_desc", "전문 지원 중대를 편성하고 정박지 사이에 철도 보급망을 잇는다.",
     "Organise specialist support companies and supply city berths by rail."),
    ("artillery_folder_desc", "포격사수와 명사수, 블래스트 캐스터의 장비를 개발한다.",
     "Develop equipment for Artillerymen, Marksmen and Blast Casters."),
    ("armour_folder_desc", "프로텍터부터 포트리스까지 디펜더의 장갑차를 개발한다.",
     "Develop the vehicles of the Protector, Juggernaut and Fortress branches of the Defenders."),
    ("air_techs_folder_desc", "드론과 비행선을 개발하고 도시 간 화물 운송을 개선한다.",
     "Develop drones and airships and expand intercity freight services."),
    ("industry_folder_desc", "공업 구획과 독립 공방 중 생산 방식을 선택하고 건설과 자원 채굴을 개선한다.",
     "Choose between industrial districts and local workshops and improve construction and mining."),
    ("electronics_folder_desc", "황야에 통신망을 잇고 연산 장치와 정박지 방호 시설을 개발한다.",
     "Link cities across the wastes, develop computers and improve shelters at city berths."),
    ("mtgnavalfolder_desc", "오리지늄을 정제하고 도시 동력과 육상함, 캐스터의 아츠 유닛을 개발한다.",
     "Refine Originium, develop city drives and landships, and equip Casters with Arts Units."),
    ("mtgnavalsupportfolder_desc", "광석병을 관리하고 메딕과 광산촌을 지원한다. 재앙에 대비해 대피소와 도시 우회로를 마련한다.",
     "Manage Oripathy, support Medics and mining towns, and prepare shelters and alternate routes for Catastrophes."),
    ("special_forces", "산악·강하 부대", "Mountain and Airborne Corps"),
    ("special_forces_desc", "산악 소드마스터와 비행선 강하대를 양성한다.", "Train mountain Swordmasters and airship drop units."),
    ("special_forces_bonus", "산악·강하 훈련", "Mountain and Airborne Training"),
    ("fighter_focus", "드론 편대 육성", "Drone Squadrons"),
    ("fighter_focus_desc", "도시 상공을 지키는 초계대와 황야의 지상 지원대를 확충한다.", "Expand city patrols and drone support for columns in the wastes."),
    ("fighter_bonus", "드론 연구", "Drone Research"),
    ("rocket_effort", "아츠와 항공 기술", "Arts and Aviation"),
    ("rocket_effort_desc", "블래스트 캐스터와 항공 연구소가 아츠 로켓과 항공 장비 연구를 함께 진행한다.",
     "Blast Casters and aviation laboratories share research on Arts rockets and aircraft."),
    ("jet_rocket_bonus", "아츠 로켓·항공 연구", "Arts Rockets and Aviation"),
    ("nuclear_effort", "오리지늄 공학 연구소", "Originium Institute"),
    ("nuclear_effort_desc", "이동도시의 동력 기술자와 아츠 연구자를 한 연구소에 모은다.",
     "Bring mobile city power engineers and Arts scholars together in one institute."),
    ("nuclear_bonus", "오리지늄 공학 연구", "Originium Engineering Research"),
    ("cat_anti_tank", "코어 캐스터", "Core Casters"),
    ("cat_anti_air", "명사수", "Marksmen"),
    ("mot_rockets", "아츠 로켓", "Arts Rockets"),
    ("light_fighter", "초계·요격 드론", "Patrol and Interceptor Drones"),
    ("cas_bomber", "지원 드론", "Support Drones"),
    ("tactical_bomber", "전술 비행선", "Tactical Airships"),
    ("cat_strategic_bomber", "대형 폭격 비행선", "Heavy Bomber Airships"),
    ("cat_synth_rubber", "폴리에스테르 가공", "Polyester Processing"),
    ("cat_synth_oil", "아케톤 합성", "Aketon Synthesis"),
]


def write_loc(path, lang, items):
    assert len(items) == len(dict(items)), ("duplicate localisation", path)
    path.parent.mkdir(parents=True, exist_ok=True)
    body = "l_%s:\n" % lang + "".join(' %s:0 "%s"\n' % (k, v.replace('"', '\\"')) for k, v in items)
    path.write_bytes(("\ufeff" + body).encode("utf-8"))


def main():
    ids = [t["id"] for t in TECHS]
    assert len(ids) == len(set(ids)), "duplicate tech id"
    by_id = {t["id"]: t for t in TECHS}
    assert set(TEXT) == set(ids), "unused or missing tech text"
    assert set(FILES) == set(FOLDERS) == set(COLUMNS)
    assert set(NEW_ICON) == {t["id"] for t in TECHS if not t["vanilla"]}
    seen = {}
    for t in TECHS:
        assert all(TEXT[t["id"]]), ("empty localisation", t["id"])
        for n in t["leads"]:
            child = by_id[n]
            assert child["folder"] == t["folder"] and child["era"] > t["era"], ("invalid path", t["id"], n)
        for n in t["xor"]:
            assert t["id"] in by_id[n]["xor"] and by_id[n]["folder"] == t["folder"], ("invalid xor", t["id"], n)
        key = (t["folder"], t["x"], ERA[t["era"]][1])
        assert key not in seen, ("position clash", t["id"], seen.get(key))
        seen[key] = t["id"]
        for c in t["cats"]:
            assert c in CATEGORIES_VANILLA or c in CATEGORIES_EXTRA, (t["id"], c)

    # 화면과 HTML에서 같은 열 번호를 사용하고 게임용 좌표만 3칸 간격으로 늘린다.
    col_names = {}
    for folder, titles in COLUMNS.items():
        columns = {t["x"] for t in TECHS if t["folder"] == folder}
        assert columns == set(range(len(titles))), ("column titles", folder)
        for i, title in enumerate(titles):
            col_names[folder, i] = title
    layout = [dict(t, x=t["x"] * build_techgui.COL) for t in TECHS]
    all_folders = list(FILES) + ["nsb_armour_folder", "bba_air_techs_folder"]
    gui_ko, gui_en = build_techgui.build(layout, ERA, list(FILES), all_folders, col_names)

    tdir = MOD / "common" / "technologies"
    tdir.mkdir(parents=True, exist_ok=True)
    for folder, name in FILES.items():
        body = "".join(tech_text(t) for t in layout if t["folder"] == folder)
        (tdir / ("tu_%s.txt" % name)).write_text(
            "# Generated by tools/techgen/build_techs.py. Do not edit by hand.\ntechnologies = {\n\n%s}\n" % body, encoding="utf-8")

    tags = MOD / "common" / "technology_tags"
    tags.mkdir(parents=True, exist_ok=True)
    (tags / "00_technology.txt").write_text("""# Terra Universalis: replaces the vanilla file of the same name (tools/techgen/build_techs.py).
# No naval research: the two old naval folders hold Originium Engineering and Oripathy Medicine.

technology_categories = {
%s
}

technology_folders = {
	infantry_folder = { ledger = army }
	support_folder = { ledger = army }
	armour_folder = { ledger = army }
	nsb_armour_folder = {
		ledger = army
		available = { always = no }
	}
	artillery_folder = { ledger = army }
	mtgnavalfolder = { ledger = civilian }
	mtgnavalsupportfolder = { ledger = civilian }
	air_techs_folder = { ledger = air }
	bba_air_techs_folder = {
		ledger = air
		available = { always = no }
	}
	electronics_folder = { ledger = civilian }
	industry_folder = { ledger = civilian }
	land_doctrine_folder = {
		ledger = army
		doctrine = yes
	}
	naval_doctrine_folder = {
		ledger = navy
		doctrine = yes
	}
	air_doctrine_folder = {
		ledger = air
		doctrine = yes
	}
	special_forces_doctrine_folder = {
		available = {
			OR = {
				has_dlc = "Arms Against Tyranny"
				has_dlc = "No Compromise, No Surrender"
			}
		}
		ledger = hidden
		doctrine = yes
	}
}
""" % "\n".join("\t" + c for c in CATEGORIES_VANILLA + CATEGORIES_EXTRA), encoding="utf-8")

    bdir = MOD / "common" / "buildings"
    bdir.mkdir(parents=True, exist_ok=True)
    (bdir / "tu_buildings.txt").write_text("""# Terra Universalis buildings (tools/techgen/build_techs.py). Added next to the vanilla buildings.
# Originium Refinery: replaces the dockyard as the 'third industry'. Every level helps research and industry
# but raises oripathy risk (stability). Unlocked by the Originium Engineering techs.

buildings = {
	originium_refinery = {
		base_cost = 7200
		icon_frame = 10
		value = 4
		show_on_map = 0
		hide_if_missing_tech = yes
		infrastructure_construction_effect = yes
		show_modifier = yes

		country_modifiers = {
			modifiers = {
				research_speed_factor = 0.004
				industrial_capacity_factory = 0.004
				fuel_gain_from_states = 1.0
				stability_factor = -0.004
			}
		}

		level_cap = {
			shares_slots = yes
			state_max = 6
		}
	}
}
""", encoding="utf-8")

    gfx = ["# Generated by tools/techgen/build_techs.py: research icons share the mod unit sprites.", "spriteTypes = {"]
    for tid, tex in NEW_ICON.items():
        assert (MOD / tex).is_file(), (tid, tex)
        for suffix in ("_medium", ""):
            gfx.append('\tspriteType = {\n\t\tname = "GFX_%s%s"\n\t\ttexturefile = "%s"\n\t\tnoOfFrames = 2\n\t}' % (tid, suffix, tex))
    gfx.append("}")
    (MOD / "interface" / "tu_technologies.gfx").write_text("\n".join(gfx) + "\n", encoding="utf-8")

    new_ko, new_en, rep_ko, rep_en = [], [], [], []
    for t in TECHS:
        ko, en = (rep_ko, rep_en) if t["vanilla"] else (new_ko, new_en)
        ko.extend([(t["id"], t["ko"]), (t["id"] + "_desc", t["desc"][0])])
        en.extend([(t["id"], t["en"]), (t["id"] + "_desc", t["desc"][1])])
        # 생산·보급·연구에서 같은 장비를 같은 이름으로 표시한다.
        for eq in t["eq"]:
            for target, name, desc in ((rep_ko, t["ko"], t["desc"][0]), (rep_en, t["en"], t["desc"][1])):
                target.extend([(eq, name), (eq + "_short", name), (eq + "_desc", desc)])

    new_ko += [("originium_refinery", "오리지늄 정제소"), ("originium_refinery_plural", "오리지늄 정제소"),
               ("originium_refinery_desc", "오리지늄을 정제해 연료와 연구 자원을 만든다. 단계마다 연구 속도 +0.4%, 공장 생산 +0.4%, 연료 +1, §R안정도 -0.4%§! (광석병 위험)."),
               ("tu_originium_tech", "오리지늄 공학"), ("tu_oripathy_tech", "광석병·재앙 대응"), ("tu_lat_firearms_tech", "라테라노 총기")]
    new_en += [("originium_refinery", "Originium Refinery"), ("originium_refinery_plural", "Originium Refineries"),
               ("originium_refinery_desc", "Refines Originium into fuel and research material. Each level grants +0.4% research speed, +0.4% factory output, +1 fuel and §R-0.4% stability§! from Oripathy risk."),
               ("tu_originium_tech", "Originium Engineering"), ("tu_oripathy_tech", "Oripathy and Catastrophes"), ("tu_lat_firearms_tech", "Laterano Firearms")]
    for key, (ko_name, en_name) in FOLDERS.items():
        rep_ko.append((key, ko_name))
        rep_en.append((key, en_name))
    for key, ko_name, en_name in EQUIPMENT_TYPES:
        for target, name in ((rep_ko, ko_name), (rep_en, en_name)):
            target.extend([(key, name), (key + "_short", name)])
    for key, ko_name, en_name in RESEARCH_LABELS:
        rep_ko.append((key, ko_name))
        rep_en.append((key, en_name))
    new_ko += gui_ko
    new_en += gui_en
    write_loc(MOD / "localisation/korean/tu_techs_l_korean.yml", "korean", new_ko)
    write_loc(MOD / "localisation/english/tu_techs_l_english.yml", "english", new_en)
    write_loc(MOD / "localisation/korean/replace/tu_techs_replace_l_korean.yml", "korean", rep_ko)
    write_loc(MOD / "localisation/english/replace/tu_techs_replace_l_english.yml", "english", rep_en)

    for p in list(tdir.glob("*.txt")) + [tags / "00_technology.txt", bdir / "tu_buildings.txt", MOD / "interface/tu_technologies.gfx",
                                         MOD / "interface/countrytechtreeview.gui"]:
        s = p.read_text(encoding="utf-8")
        assert s.count("{") == s.count("}"), p
        assert all(ord(c) < 128 for c in s), p
    print("TECHS %d (new %d) in %d folders, icons %d" % (len(TECHS), sum(not t["vanilla"] for t in TECHS), len(FILES), len(NEW_ICON)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
