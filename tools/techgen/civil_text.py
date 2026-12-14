"""산업, 통신, 오리지늄, 의학 및 화물 운송 연구의 한·영 이름과 설명."""

CIVIL_TEXT = {
    # 이동도시 산업
    "basic_machine_tools": (
        "오리론 공작 기계", "Oriron Machine Tools",
        "광산촌 공방과 이동도시 공장에 같은 규격의 오리론 부품을 주문한다. 먼 황야에서도 생산 설비를 제때 고칠 수 있다.",
        "Mine workshops and city factories now take orders for the same Oriron parts. Even out on the wastes, a broken machine need not idle for weeks."),
    "improved_machine_tools": (
        "장치 정밀 가공", "Precision Devices",
        "도시가 움직일 때도 장치의 치수가 일정하도록 공작대마다 진동을 줄인다.",
        "Isolating each bench from the vibration of the city keeps the dimensions of each Device consistent on the move."),
    "advanced_machine_tools": (
        "아츠 제어 공작대", "Arts Machine Tools",
        "기능공이 아츠로 여러 공작대의 작업 속도를 맞춘다. 작업장마다 달랐던 생산량이 고르게 늘어난다.",
        "Artificers use Arts to keep the benches working at the same pace, bringing slower workshops up to the output of the best."),
    "assembly_line_production": (
        "구획 연동 생산선", "Linked Plate Lines",
        "도시 구획이 다시 맞물리는 순간 옆 공장의 반제품이 다음 공정으로 넘어간다.",
        "The moment two city plates dock, unfinished goods can pass directly from one factory to the next."),
    "concentrated_industry": (
        "중앙 공업 구획", "Factory Districts",
        "주 동력로 가까이에 공장을 모아 생산량을 높인다. 구획별로 공방을 분산하는 노선과 양립할 수 없다.",
        "Group factories around the main reactor to raise output. This choice rules out a network of independent workshops."),
    "concentrated_industry2": (
        "복층 생산 구획", "Factory Decks",
        "한 구획의 위아래 층을 통째로 생산에 할당한다. 오리론 주물은 승강기 한 번이면 조립 공장에 닿는다.",
        "Entire decks of a city plate are given over to production. A single lift ride takes Oriron castings to the assembly hall."),
    "dispersed_industry": (
        "독립 구획 공방", "Plate Workshops",
        "구획마다 공방을 두면 주문이 바뀌어도 숙련공과 설비를 활용할 수 있다. 중앙 공업 구획과 양립할 수 없다.",
        "Independent workshops retain skilled crews and tooling when orders change. This choice rules out a central factory district."),
    "dispersed_industry2": (
        "순회 공방망", "Roving Workshops",
        "주문을 따라 도시를 오가는 공방이 도면과 숙련공을 함께 싣고 간다. 새 제품의 초도 생산이 빨라진다.",
        "Roving workshops carry both plans and skilled crews between cities. New orders spend less time waiting for a line to get up to speed."),
    "construction1": (
        "오리론 골조", "Oriron Frames",
        "도시의 정박 기간은 짧다. 미리 치수를 맞춘 오리론 골조가 도착하면 현장에서는 곧장 조립에 들어간다.",
        "A city may stop only briefly. Oriron frames arrive cut to a common gauge so construction can start the day it docks."),
    "construction2": (
        "조립식 거주구", "Modular Housing",
        "이주민이 도착하기 전에 주거 모듈을 만들어 둔다. 파손된 부분은 한 채씩 갈아 끼운다.",
        "Housing modules are ready before settlers arrive. Crews can replace a damaged dwelling without rebuilding a whole block."),
    "construction3": (
        "구획 연결교", "Plate Bridges",
        "서로 다른 도시에서 만든 구획도 같은 연결교를 쓴다. 옆 구획의 작업반과 자재가 공사장에 빨리 닿는다.",
        "Common bridges link plates built in different cities, letting work gangs and materials cross straight to the site."),
    "construction4": (
        "분리식 산업 구획", "Detachable Plates",
        "수리가 길어지는 산업 구획은 정박지에 남겨 두고 대체 구획을 연결한다.",
        "A damaged industrial plate can stay behind for overhaul while a spare takes its place in the city convoy."),
    "construction5": (
        "도시 재조립 공정", "City Reassembly",
        "재앙을 피해 흩어진 구획이 각지의 정박지에서 동시에 보수를 마친 뒤 새 경로에서 합류한다.",
        "After a Catastrophe scatters a city, its plates undergo repairs at separate berths and rejoin on a new course."),
    "excavation1": (
        "황야 광맥 지도", "Wastes Surveys",
        "광부와 재앙 메신저가 남긴 지형 기록을 겹쳐 다음 정박지 부근의 유망한 광맥을 찾는다.",
        "Surveyors compare miners’ charts with the records of Catastrophe Messengers to find promising seams near the next stop."),
    "excavation2": (
        "이동식 선광장", "Mobile Ore Mills",
        "림 빌리튼의 광산촌처럼 선광장을 채굴지와 함께 옮긴다. 수송대는 쓸모 있는 광석만 실어 나른다.",
        "Following the example of Rim Billiton’s mining towns, mills travel with the diggers. Caravans carry only the valuable ore."),
    "excavation3": (
        "심층 광맥 탐사", "Deep Prospecting",
        "각 광구에서 보내온 아츠 측정 기록을 대조해 지표에서 놓친 오리론과 망간 광맥을 찾아낸다.",
        "Comparing Arts readings from neighbouring concessions reveals Oriron and manganese seams missed by surface surveys."),
    "fuel_silos": (
        "도시 연료 비축고", "City Fuel Reserves",
        "정제소와 멀어져도 다음 정박지까지 갈 수 있도록 이동도시 곳곳에 연료 비축고를 마련한다.",
        "Fuel reserves distributed through the city keep it moving between distant refineries and the next berth."),
    "fuel_refining": (
        "오리지늄 연료 정제", "Originium Fuel",
        "산지마다 다른 오리지늄 품질을 정제소에서 고르게 맞춘다. 같은 양의 원료로 더 많은 연료를 얻는다.",
        "Refineries adjust for differences between Originium deposits and recover more usable fuel from every shipment."),
    "synth_oil_experiments": (
        "아케톤 합성 공장", "Aketon Synthesis",
        "아케톤 가공 공장에 합성 설비를 더해 연료와 섬유 소재를 함께 생산한다.",
        "Aketon plants expand their synthesis lines to produce fuel and fibre feedstock alongside their usual chemical products."),
    "rubber_processing": (
        "폴리에스테르 회수", "Polyester Recovery",
        "폐광의 운반대와 버려진 천막에서 폴리에스테르를 거두듯 각 광구의 폐자재를 다시 생산에 투입한다.",
        "The crews that salvage polyester from old mine belts and tents now recover useful materials from waste across every concession."),

    # 통신·연산·도시 방재
    "electronic_mechanical_engineering": (
        "도시 전력 규격", "City Power Standards",
        "이동도시를 옮겨 다니는 연구진이 정박할 때마다 실험실을 다시 꾸미는 수고를 덜어 준다.",
        "With a common power standard, travelling researchers can unpack their instruments at any berth and get straight to work."),
    "radio": (
        "황야 무선국", "Wastes Radio",
        "황야를 가로지르는 대열이 이동도시와 연락하며 바뀐 집결지를 공유한다.",
        "Caravans crossing the wastes stay in touch with moving cities and pass on changes to their rendezvous."),
    "improved_radio": (
        "아츠 중계국", "Arts Relays",
        "도시 사이의 긴 공백을 아츠 중계국이 잇는다. 길을 바꾼 대열에도 새 소식이 닿는다.",
        "Arts relays bridge the long gaps between cities. Dispatches can catch up even with columns that have changed course."),
    "advanced_radio": (
        "도시 간 통신망", "Intercity Network",
        "한 도시가 재앙을 피해 항로를 바꾸면 주변 도시의 통신국이 그 도시 몫의 연락을 넘겨받는다.",
        "If a city diverts around a Catastrophe, neighbouring stations take over its traffic until it returns to the network."),
    "mechanical_computing": (
        "항로 연산 장치", "Route Calculators",
        "이동도시의 항로 계산에 쓰이던 장치를 연구소에 들인다. 긴 관측 기록도 하루 안에 대조할 수 있다.",
        "The calculators that plot city routes find a place in the laboratory. A day now suffices to compare months of observations."),
    "computing_machine": (
        "오리지늄 연산기", "Originium Computing",
        "오리지늄 회로에 반복 계산을 맡기면 연구원들은 관측값에서 벗어난 결과에 집중할 수 있다.",
        "Originium circuits take over repetitive calculations, leaving researchers free to investigate surprising results."),
    "improved_computing_machine": (
        "분산 연산망", "Shared Computing",
        "각 구획의 연산기가 남는 시간을 다른 연구소에 빌려준다. 밤에도 도시 어딘가에서 계산이 이어진다.",
        "Plate laboratories lend one another their spare computing time. Somewhere in the city the work continues through the night."),
    "radio_detection": (
        "아츠 관측소", "Arts Observatories",
        "도시 외곽의 관측소가 하늘을 오가는 드론과 비행선의 위치를 관제실에 전한다.",
        "Observatories on the outer plates report the positions of passing drones and airships to the city’s traffic office."),
    "centimetric_radar": (
        "광역 관측망", "Regional Skywatch",
        "각 도시의 관측 기록을 같은 지도에 표시하면 도시와 도시 사이를 지나는 비행선도 항로를 잃지 않는다.",
        "Cities plot sightings on a shared chart, helping airships stay on course even in the gaps between cities."),
    "basic_encryption": (
        "메신저 전신 부호", "Courier Codes",
        "도시를 떠나는 메신저에게 새 전신 부호표를 지급한다. 화물 명세와 환자 인계서는 수신처에서만 읽을 수 있다.",
        "Couriers leave the city with fresh codes so cargo manifests and patient records can be read only at their destination."),
    "improved_encryption": (
        "아츠 인장", "Arts Seals",
        "인계서에 발신자의 아츠 인장을 남겨 여러 중계소를 거친 뒤에도 원본임을 확인할 수 있다.",
        "A sender’s Arts seal authenticates a dispatch even after it has passed through a dozen relay offices."),
    "basic_decryption": (
        "전신 해독실", "Cipher Offices",
        "도시마다 제각각인 전신 부호를 대조할 전담 해독실을 세운다.",
        "A dedicated office compares the many telegraph codes used across Terra’s moving cities."),
    "improved_decryption": (
        "부호 대조 연산기", "Cipher Engines",
        "연산기에 쌓인 방대한 전신 기록 덕에 해독실이 처음 보는 부호의 뜻도 빨리 알아낸다.",
        "A computing archive of old telegrams gives the cipher office a head start when it encounters an unfamiliar code."),
    "basic_fortification_tech": (
        "정박지 토목", "Berth Earthworks",
        "황야 한가운데서 도시가 오래 머물려면 정박지 일대에 견고한 방호 시설을 갖춰야 한다.",
        "A city that lingers in the open wastes needs permanent shelter for the settlements around its berth."),
    "land_fort_tech_1": (
        "외곽 방호 구획", "Outer Wards",
        "정박지 바깥의 거주민도 도시 외곽의 방호 구획을 이용할 수 있도록 수용 공간을 늘린다.",
        "Expanded outer wards offer shelter to the people who live beyond the city’s berths."),
    "land_fort_tech_2": (
        "오리론 방벽", "Oriron Ramparts",
        "폐기된 도시 구획에서 회수한 오리론으로 정박지의 낡은 방벽을 보강한다.",
        "Oriron reclaimed from retired plates gives the old walls around the city berths a second life."),
    "coastal_fort_tech_1": (
        "해안 방벽", "Coastal Barriers",
        "대침묵 이후에도 해안을 떠나지 않은 정착촌들이 등대 주변에 방벽을 세운다.",
        "Settlements that stayed on the coast after the Great Silence raise barriers around the lighthouses."),

    # 오리지늄 공학과 아츠
    "tu_ori_refining_1": (
        "오리지늄 정제", "Originium Refining",
        "이동도시의 동력과 연구소의 시약이 같은 정제소에서 나온다. 주마다 2단계까지 건설할 수 있다. 광석병 위험으로 단계마다 안정도가 0.4%p 낮아진다.",
        "One refinery supplies both city engines and laboratories. Build up to 2 levels per state. Oripathy risk costs 0.4 percentage points of stability per level."),
    "tu_ori_refining_2": (
        "고순도 정제", "High-Purity Refining",
        "아츠 유닛에 들어갈 결정까지 한 정제소에서 가려낸다. 주마다 오리지늄 정제소를 4단계까지 확장할 수 있다.",
        "The refinery can now sort crystals fine enough for Arts Units. The limit rises to 4 refinery levels per state."),
    "tu_ori_refining_3": (
        "정제 산업 단지", "Refinery Complexes",
        "광산 철도와 동력 구획 사이에 정제소를 모은다. 주마다 6단계까지 확장할 수 있어 노동자의 분진 노출 관리가 더욱 중요해진다.",
        "A refinery complex links the mine railway to the power district. Each state can host 6 levels, making dust protection all the more important."),
    "tu_ori_engines": (
        "동력 장치 표준화", "Standard Drives",
        "도시의 공용 규격에 맞춘 오리지늄 엔진을 보급한다. 황야의 차량도 정박지의 연료를 낭비 없이 쓸 수 있다.",
        "Common standards for Originium engines let wasteland vehicles make better use of fuel from any city berth."),
    "tu_ori_engines_2": (
        "구획 보조 동력로", "Auxiliary Reactors",
        "도시가 주행을 시작하면 공장의 불부터 꺼지곤 했다. 보조 동력로가 이제 그 시간에도 생산선을 돌린다.",
        "The factory lights used to go out as the city got under way. Auxiliary reactors now keep the lines running through departure."),
    "tu_ori_mobile_cities": (
        "이동도시 통합 제어", "City Drive Control",
        "동력 배분을 한 곳에서 조정한다. ‘육상함·이동도시’에서 기동과 보급에 유리한 도시 주행, 건설과 생산에 유리한 도시 정박을 전환할 수 있다.",
        "Central dispatch allocates city power. In Landships and Mobile Cities, switch between cruising for movement and supply or anchoring for construction and output."),
    "tu_landship_1": (
        "육상함 설계", "Landship Design",
        "도시를 따라 황야를 횡단하는 경육상함의 설계를 표준화한다. 육상함 취역 디시전으로 누적 2개 전대까지 편성할 수 있다.",
        "Standard plans let light landships follow a city across the wastes. Commission up to 2 landship squadrons in total by decision."),
    "tu_landship_2": (
        "중육상함", "Heavy Landships",
        "중육상함 전대를 취역할 수 있다. 누적 한도는 4개 전대다. 로도스 아일랜드를 제외한 국가는 평시에 이동도시를 이전해 수도를 옮길 수 있다.",
        "Commission heavy landships, raising the total limit to 4 squadrons. In peacetime, all countries except Rhodes Island can relocate their capital by decision."),
    "tu_landship_3": (
        "이동도시급 육상함", "City-Class Landships",
        "공장과 거주구를 품은 거대 육상함이 전대의 기함을 맡는다. 육상함 취역 한도가 누적 6개 전대로 늘어난다.",
        "A landship with workshops and residential decks leads each squadron. The cumulative commissioning limit rises to 6 squadrons."),
    "tu_arts_theory": (
        "아츠 적성 연구", "Arts Aptitude",
        "같은 오리지늄 아츠 유닛을 건네도 사람마다 다른 현상이 일어난다. 시전자의 적성과 유닛의 상성을 연구한다.",
        "The same Originium Arts Unit produces different results in different hands. Researchers study how to match a unit to its user’s aptitude."),
    "tu_arts_units": (
        "스플래시 캐스터", "Splash Casters",
        "넓은 범위에 아츠를 펼치는 캐스터를 독립 대대로 편성한다. 코어 캐스터와 같은 아츠 유닛에 야전 지원 장비를 더해 지급한다.",
        "Casters who project Arts over a wide area form a dedicated battalion. They draw the same Arts Units as Core Casters, plus field support equipment."),
    "tu_arts_amplifier": (
        "아츠 증폭기", "Arts Amplifiers",
        "라이타니엔 악단의 합주에서 착안한 증폭기를 보급한다. 스플래시 캐스터와 함께 작전하는 보병과 포격사수도 혜택을 받는다.",
        "An amplifier inspired by Leithanien ensembles benefits Splash Casters as well as infantry and Artillerymen."),
    "tu_ori_weapons": (
        "아츠 공동 교습", "Joint Arts Classes",
        "포격사수와 코어 캐스터의 교실을 하나로 합친다. 서로 다른 학파가 같은 현상을 어떻게 기록하는지 비교하는 것이 첫 수업이다.",
        "Artillerymen and Core Casters share a classroom. Their first assignment compares how different schools record the same Arts phenomenon."),
    "tu_ori_weapons_2": (
        "아츠 협동 시전", "Ensemble Casting",
        "합주단에서 지휘자의 박자를 따르듯 포격사수와 코어 캐스터가 한 조가 되어 아츠를 펼친다.",
        "Artillerymen and Core Casters practise their Arts as an ensemble, following a common beat like musicians before a conductor."),

    # 광석병과 재앙
    "tu_oripathy_research": (
        "광석병 검진", "Oripathy Screening",
        "오리지늄에 노출된 사람의 몸에 결정이 자란다. 광석병은 아직 완치할 수 없지만 정기 검진으로 진행 상황을 살필 수 있다.",
        "Originium exposure can leave crystals growing inside the body. Oripathy has no known cure, but regular examinations can track its progress."),
    "tu_suppressants": (
        "광석병 억제제", "Oripathy Suppressants",
        "로도스 아일랜드의 육상함이 떠난 뒤에도 환자에게 약이 닿도록 각 도시에서 억제제를 생산한다. 꾸준한 투약은 병의 진행을 늦춘다.",
        "Local production keeps patients supplied after Rhodes Island departs. Regular access to suppressants slows the progression of Oripathy."),
    "tu_infected_care": (
        "감염자 연계 진료", "Continuity of Care",
        "거주 구획을 옮겨도 처방이 끊기지 않도록 환자와 함께 진료 기록을 보낸다. 다음 도시의 진료소가 그 기록을 이어 쓴다.",
        "Medical records travel with the Infected when they change districts. The next clinic can continue each prescription without interruption."),
    "tu_oripathy_relief": (
        "광석병 완화 의료", "Palliative Care",
        "통증을 덜고 일상생활을 이어 갈 수 있도록 환자마다 돌봄 계획을 세운다. 일터로 돌아가려는 감염자도 지원한다.",
        "Individual care plans ease pain and help patients stay active in their communities. The Infected who wish to return to work receive support."),
    "tu_field_arts_medicine": (
        "야전 치유 아츠", "Field Healing Arts",
        "정박지에서 멀리 떨어진 곳에서도 치유 아츠를 쓸 수 있도록 구호대에 메딕을 배치한다.",
        "Medics join relief columns so that healing Arts can reach people far from the next berth."),
    "tu_combat_medics": (
        "전선 메딕 교대제", "Medic Rotations",
        "여러 구획에서 온 메딕이 교대로 야전 진료소를 지킨다. 대열이 쉬어 가는 동안에도 진료소의 등불은 꺼지지 않는다.",
        "Medics from several plates take turns staffing the field clinic. Its lights stay on even when the column rests."),
    "tu_mobile_clinics": (
        "순회 진료 육상함", "Clinic Landships",
        "수술실과 병상을 갖춘 소형 육상함이 야전 진료소를 순회한다. 멀티 타겟 메딕 중대가 돌보는 부상병의 복귀율이 높아진다.",
        "Small landships with wards and operating rooms call at field clinics. More casualties in the care of Multi-target Medics can return to service."),
    "tu_dust_protection": (
        "오리지늄 분진 방호", "Dust Protection",
        "채굴장과 정제소에서 일하는 사람들에게 보호구와 갈아입을 작업복을 지급한다. 광석병 위험에 따른 사회 불안을 덜어 준다.",
        "Miners and refinery crews receive protective gear and changes of work clothes. Reducing exposure to Originium dust eases public anxiety."),
    "tu_mine_clinics": (
        "광산촌 상설 진료소", "Mine Town Clinics",
        "광산이 도시의 항로에서 벗어나도 진료소는 문을 연다. 증상이 나타난 광부는 다음 도시가 오기 전에 진료를 받을 수 있다.",
        "The clinic stays open after the city leaves. Miners who develop symptoms can seek care before another city passes through."),
    "tu_catastrophe_messengers": (
        "재앙 메신저", "Catastrophe Messengers",
        "메신저가 황야에서 돌아오면 가장 먼저 도시의 항로표를 펼친다. 예상 경로에 놓인 작은 개척촌까지 소식을 전한다.",
        "Messengers returning from the wastes first unroll the city’s route chart. Word must reach even the smallest settlements in a Catastrophe’s path."),
    "tu_catastrophe_forecast": (
        "재앙 공동 예보망", "Shared Forecasts",
        "여러 도시가 메신저의 관측 기록을 모아 재앙의 예상 경로를 그린다. 현장에 미리 보낸 복구반이 피해를 수습한다.",
        "Cities pool the observations of Catastrophe Messengers to chart the likely path of a disaster. Repair crews can set out before it strikes."),
    "tu_catastrophe_shelter": (
        "정착촌 대피소", "Settlement Shelters",
        "도시가 먼저 떠난 뒤에도 황야에 남는 사람이 있다. 정착촌의 지하 대피소에 주민과 공장 설비가 들어갈 자리를 마련한다.",
        "Some people stay after the city moves on. Underground shelters in the settlements have room for families and essential factory equipment."),
    "tu_emergency_routes": (
        "이동도시 우회로", "City Diversions",
        "도시가 재앙의 경로에서 벗어나는 동안 물자를 실은 차량도 새 집결지에 도착할 수 있도록 우회로를 정비한다.",
        "Maintained diversions let supply columns reach the new rendezvous when a city changes course to avoid a Catastrophe."),
    "tu_section_transfer": (
        "구획별 분산 이전", "Phased Relocation",
        "거주 구획을 차례로 옮겨 새 정박지의 혼잡을 줄인다. 기반시설 건설이 빨라지고 중육상함으로 해금하는 ‘이동도시 이전’ 시 정치력 50을 돌려받는다.",
        "Moving plates in stages speeds up infrastructure work. Relocate the Mobile City, unlocked by Heavy Landships, now refunds 50 political power."),

    # 항공 화물
    "tu_cargo_rigging": (
        "표준 화물 곤돌라", "Cargo Gondolas",
        "도시마다 달랐던 곤돌라 규격을 통일한다. ‘화물 비행선 개조’로 수송 비행선 5대에서 화물 비행선 12대를 확보한다.",
        "Standard gondolas fit the docks of every city. Refit Cargo Airships now yields 12 cargo airships from 5 transports."),
    "tu_airship_mooring": (
        "이동식 계류탑", "Mobile Mooring Masts",
        "도시가 출발한 뒤에도 남아 있는 계류탑에서 보급대를 다시 만난다. 수송 비행선은 다음 정박지까지 돌아갈 필요가 없다.",
        "Mobile masts stay behind to meet the supply column after a city leaves. Transports can unload without a detour to the next berth."),
}
