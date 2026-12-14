"""병종·장비 연구의 한국어 이름, 영어 이름, 한국어 설명, 영어 설명 (사양서 73의 편제명 기준)."""

FIELD_TEXT = {
    # 가드와 공통 장구
    "infantry_weapons": (
        "석궁과 도검", "Crossbows and Blades",
        "황야의 호위대부터 이동도시의 수비대까지 석궁과 도검은 테라 어디서나 구할 수 있다. 드레드노트 가드에게도 익숙한 장구다.",
        "From caravan escorts to city garrisons, crossbows and blades are familiar sights across Terra. Dreadnought Guards know them well.",
    ),
    "infantry_weapons1": (
        "가드 제식 장구", "Standard Guard Kit",
        "도시마다 다른 공방 규격을 통일한다. 이제 가드는 어느 정박지에서든 자기 몸에 맞는 장구를 지급받는다.",
        "City workshops adopt a common set of sizes. Guards can now draw a fitting set of kit at any anchorage.",
    ),
    "infantry_weapons2": (
        "오리론 장구 보급", "Oriron Field Gear",
        "광산촌과 맺은 장기 계약 덕에 수도의 근위대만 입던 오리론 장구가 변방의 가드에게도 돌아간다.",
        "Long contracts with mining towns bring the same Oriron gear worn by the capital guard to frontier units.",
    ),
    "improved_infantry_weapons": (
        "황야 원정 장구", "Wasteland Expedition Kit",
        "이동도시가 항로를 바꾸면 다음 보급까지 며칠이 더 걸린다. 원정대의 장구도 긴 황야 생활에 맞춘다.",
        "A change in a city's course can add days to the wait for supplies. Expedition kit reflects the demands of a longer stay in the wastes.",
    ),
    "improved_infantry_weapons_2": (
        "아츠 보조 장구", "Arts-Assisted Gear",
        "캐스터와 가드가 각자 쓰던 아츠 유닛을 함께 시험한다. 가드의 적성에 맞는 장구를 고르는 일도 공방의 새 임무다.",
        "Casters and Guards hold joint trials of their Arts Units. Workshops now match each Guard to gear suited to their Arts aptitude.",
    ),
    "advanced_infantry_weapons": (
        "오리지늄 합금 장구", "Originium Alloy Kit",
        "이동도시의 대형 공방이 오리지늄 합금 장구의 생산을 맡는다. 수작업 주문이 밀리던 시절보다 더 많은 부대에 보급한다.",
        "Large workshops aboard mobile cities take over production of Originium alloy kit, supplying more units than the old artisan shops could serve.",
    ),
    "advanced_infantry_weapons2": (
        "정예 가드 양성", "Veteran Guard Cadres",
        "각지의 가드가 수도 교도대에 모인다. 광산촌과 도시 갑판에서 쌓은 경험이 다음 기수의 교재가 된다.",
        "Veteran Guards gather at the capital's academy. Their accounts of service in mining towns and on city decks shape the next class.",
    ),
    # 라테라노 전용 연구
    "tu_lat_firearms_1": (
        "산크타의 수호총", "Sankta Patron Firearms",
        "산크타에게 수호총은 신앙과 책임의 상징이다. 이 전통을 바탕으로 한 총기 연구는 라테라노에서만 진행한다.",
        "To the Sankta, a patron firearm embodies faith and duty. Only Laterano can pursue this research tradition.",
    ),
    "tu_lat_firearms_2": (
        "성도 총기 공방", "Holy City Workshops",
        "성도 곳곳의 공방이 교황청의 주문을 함께 맡는다. 공증인 사무소의 장부에는 공방마다 전해 오는 장인의 인장이 늘어선다.",
        "Workshops across the Holy City share the Lateran Curia's commissions. Each guild leaves its own seal in the notaries' ledger.",
    ),
    "tu_lat_firearms_3": (
        "산크타 사수대 전통", "Sankta Marksman Corps",
        "각 교구의 사수대가 한자리에 모여 복무 기록을 나눈다. 성도 밖에서 돌아온 대원들의 증언도 교육 과정에 담는다.",
        "Marksmen from the parishes pool their service records. Accounts from Sankta returning from abroad join the academy curriculum.",
    ),
    "tu_lat_firearms_4": (
        "수호총 계승 의례", "Rite of Inheritance",
        "성당의 종이 울리는 동안 새 주인이 선대의 이름을 낭독한다. 수호총과 함께 그 이름에 담긴 의무도 이어받는다.",
        "As the cathedral bells ring, each new bearer recites the names of those who came before and accepts the duties that pass with the patron firearm.",
    ),
    # 뱅가드·산악·강하
    "tech_trucks": (
        "황야 화물차", "Wasteland Haulers",
        "이동도시가 떠난 뒤에도 광산과 정박지 사이에는 짐이 쌓인다. 황야 화물차가 물자와 기동 대대의 장비를 실어 나른다.",
        "Freight piles up between mines and anchorages long after a city departs. Wasteland haulers carry supplies and equipment for mobile battalions.",
    ),
    "motorised_infantry": (
        "뱅가드 기동차", "Vanguard Runners",
        "다음 정박지에 먼저 도착한 척후병들이 뒤따르는 이들을 맞는다. 황야를 누비는 기동차는 이들의 두 번째 숙소다.",
        "Vanguard Pioneers ride ahead to greet the column at its next anchorage. On the long crossing, their vehicles double as quarters.",
    ),
    "mechanised_infantry": (
        "기수 장갑 수송차", "Standard Bearer Carriers",
        "뱅가드 기수의 깃발이 수송차 위에 오른다. 모래먼지 속에서도 대원들은 자기 부대의 문장을 알아본다.",
        "Vanguard Standard Bearers fly their colours above the carriers. Even in clouds of dust, each crew can pick out its own crest.",
    ),
    "mechanised_infantry2": (
        "오리지늄 동력 수송차", "Originium Carriers",
        "오리지늄 동력 수송차가 장거리 운행을 맡는다. 외딴 개척촌에서도 뱅가드의 깃발을 볼 날이 잦아진다.",
        "Originium carriers take over the long routes. Even the remotest frontier settlements see Vanguard colours more often.",
    ),
    "mechanised_infantry3": (
        "도시 간 고속 수송차", "Intercity Carriers",
        "서로 다른 항로를 달리는 두 도시 사이를 오간다. 기수 대대가 부두에 닿을 때쯤이면 도시의 주소는 또 바뀌어 있다.",
        "The carriers shuttle between cities on separate courses. By the time the Standard Bearers reach the docks, the city's address has changed again.",
    ),
    "tech_mountaineers": (
        "산악 소드마스터", "Alpine Swordmasters",
        "이동도시가 넘을 수 없는 산길은 현지 출신 가드의 몫이다. 산악 지대에 소드마스터 대대를 편성한다.",
        "Local Guards travel the passes beyond the reach of mobile cities. Their ranks form the core of our mountain Swordmaster battalions.",
    ),
    "tech_mountaineers2": (
        "설산 순환 근무", "Winter Mountain Duty",
        "눈으로 고갯길이 닫히기 전에 소드마스터들이 산촌으로 들어간다. 긴 겨울을 주민과 함께 보내며 설산에 익숙해진다.",
        "Swordmasters reach the villages before snow closes the passes. A winter among the residents teaches them the rhythms of the mountains.",
    ),
    "tech_mountaineers3": (
        "쉐라그 산악 교범", "Kjerag Alpine Manual",
        "쉐라그의 짐꾼들이 세대를 거쳐 기억해 온 고갯길과 계절의 징후를 산악대의 교범에 담는다.",
        "The mountain corps records the lore of Kjerag's porters, whose families have read the passes and the seasons for generations.",
    ),
    "paratroopers": (
        "비행선 강하대", "Airship Drop Corps",
        "지상 교통이 끊긴 도시 구획에도 수송 비행선은 닿을 수 있다. 강하 임무를 전담할 처형자 대대를 편성한다.",
        "Transport airships can reach city plates cut off from ground traffic. Specialist Executors form a battalion dedicated to airborne duty.",
    ),
    "paratroopers2": (
        "처형자 신속 재배치", "Executor Redeployment",
        "귀환한 처형자들이 다음 임무에 바로 합류할 수 있도록 각 도시의 비행선 부두에 공용 대기소를 둔다.",
        "Shared quarters at city airship terminals let returning Executors join their next assignment on short notice.",
    ),
    # 지원 중대와 철도
    "tech_support": (
        "야전 지원 장비", "Field Support Kit",
        "약품 가방부터 휴대용 단말까지, 도시의 공방에서 나온 지원 장비를 황야로 떠나는 부대에 지급한다.",
        "City workshops supply the units leaving for the wastes with everything from medical satchels to portable terminals.",
    ),
    "tech_engineers": (
        "함정술사 공병대", "Trapmaster Engineers",
        "도시 하층부의 복잡한 구조에 익숙한 함정술사들이 공병 임무를 맡는다. 정박지에 머무는 동안에는 야영지를 꾸린다.",
        "Trapmasters familiar with a city's intricate lower decks take on engineering duties. At each anchorage, they lay out the camp.",
    ),
    "tech_engineers2": (
        "황야 주둔지", "Wasteland Camps",
        "도시가 먼 곳으로 떠난 뒤에도 남아야 하는 부대가 있다. 함정술사들이 계절을 넘길 주둔지를 마련한다.",
        "Some units stay behind when the city leaves. Trapmasters establish camps fit to last through a change of seasons.",
    ),
    "tech_engineers3": (
        "상설 주둔 구획", "Garrison Plates",
        "이동도시 외곽의 한 구획을 통째로 주둔지로 지정한다. 함정술사들은 도시가 옮겨 갈 때마다 새 부지를 구할 수고를 던다.",
        "The city sets aside an entire outer plate for the garrison. Trapmasters can keep the same quarters when the city moves.",
    ),
    "tech_recon": (
        "뱅가드 정찰대", "Vanguard Scouts",
        "에이전트는 길을 걸으며, 전술가는 차를 타고 황야를 살핀다. 두 중대의 보고를 한 장의 지도에 모은다.",
        "Agents travel on foot and Tacticians cross the wastes by vehicle. A single map brings together the reports of both Vanguard companies.",
    ),
    "tech_recon2": (
        "황야 측량 수첩", "Survey Journals",
        "어제의 도로가 오늘은 도시가 남긴 바퀴 자국에 파묻혀 있다. 정찰대가 지나는 길마다 측량 수첩을 갱신한다.",
        "Yesterday's road lies buried in the tracks of a passing city. Scouts update their survey journals with every crossing.",
    ),
    "tech_recon3": (
        "아츠 지형 기록", "Arts Cartography",
        "아츠로 남긴 지형의 흔적을 측량 기록에 덧붙인다. 오래된 지도에서도 계곡의 깊이와 고원의 윤곽이 되살아난다.",
        "Scouts add impressions preserved by Arts to their surveys. Even old maps now convey the depth of a ravine or the contours of a plateau.",
    ),
    "tech_military_police": (
        "매복자 순찰대", "Ambusher Patrols",
        "새로 편입한 구획의 순찰을 매복자 중대에 맡긴다. 도시가 정박할 때마다 달라지는 거리의 사정을 익힌다.",
        "Specialist Ambushers patrol newly administered plates and learn the changing rhythms of the streets at each port of call.",
    ),
    "tech_military_police2": (
        "구획 간 치안 협약", "Interplate Patrol Pact",
        "구획이 다른 도시로 넘어갈 때도 주민의 신고와 민원이 사라지지 않도록 각 순찰대가 기록을 이어받는다.",
        "Patrols pass on their casebooks when a plate changes cities, so residents' reports and grievances travel with them.",
    ),
    "tech_field_hospital": (
        "멀티 타겟 메딕", "Multi-target Medics",
        "황야에서 가장 가까운 병원은 이미 수십 리 밖으로 떠났을지도 모른다. 여러 부상자를 함께 돌볼 메딕 중대를 편성한다.",
        "The nearest hospital may already be miles away on a moving city. A company of Multi-target Medics can care for several casualties at once.",
    ),
    "tech_field_hospital2": (
        "치유 아츠 실습", "Healing Arts Residency",
        "야전 메딕이 이동도시의 병원에서 교대로 실습한다. 서로 다른 아츠 적성을 지닌 동료들이 한 조로 일하는 법을 익힌다.",
        "Field Medics rotate through hospitals aboard mobile cities, learning to work in teams with widely different Arts aptitudes.",
    ),
    "tech_field_hospital3": (
        "도시 간 환자 이송망", "Intercity Patient Care",
        "도시의 항로가 갈라지기 전에 다음 병원에 환자의 진료 기록을 보낸다. 메딕 중대가 떠난 뒤에도 치료가 이어진다.",
        "Before city routes diverge, Medics send their notes to the next hospital. Patients receive continuous care after the company departs.",
    ),
    "tech_maintenance_company": (
        "기능공 이동 공방", "Artificer Workshops",
        "서포터 기능공들이 도시의 공방을 떠나 부대에 합류한다. 황야 한복판에서도 작은 공방 하나가 문을 연다.",
        "Supporter Artificers leave the city to join their units. Even in the heart of the wastes, a small workshop opens for business.",
    ),
    "tech_maintenance_company2": (
        "공방 장부 통일", "Workshop Registers",
        "오리지늄 장치마다 다른 공방 표기를 하나로 정리한다. 어느 도시에서 온 기능공이든 동료의 작업 기록을 읽을 수 있다.",
        "A shared register replaces local names for Originium devices. Artificers from any city can now read one another's workshop notes.",
    ),
    "tech_logistics_company": (
        "상인 보급망", "Merchant Supply Network",
        "이동도시의 시장과 황야의 대상단을 모두 아는 상인들이 보급을 맡는다. 부대가 머무는 곳마다 거래처를 찾는다.",
        "Merchants with contacts in city markets and wasteland caravans take charge of supply. Wherever the unit stops, they know whom to call.",
    ),
    "tech_logistics_company2": (
        "정박지 공동 창고", "Anchorage Depots",
        "도시가 떠나도 상인들이 함께 빌린 창고는 남는다. 뒤늦게 도착한 보급대도 약속한 물자를 인수한다.",
        "Warehouses leased by the Merchants remain after the city leaves. Even a late column can collect its consignment.",
    ),
    "tech_signal_company": (
        "음유시인 연락대", "Bard Signal Corps",
        "여러 도시에서 모인 대원들이 같은 가락을 기억한다. 서포터 음유시인들은 그 선율을 부대의 호출음으로 삼는다.",
        "Recruits from distant cities recognise the same tune. Supporter Bards adopt its opening notes as the company's call.",
    ),
    "tech_signal_company2": (
        "아츠 합주 통신", "Arts Ensembles",
        "각 중대의 음유시인이 아츠로 짧은 악절을 주고받는다. 멀리 떨어진 동료의 응답은 합주의 다음 소절이 된다.",
        "Bards exchange short musical phrases through Arts. A reply from a distant company becomes the next bar of the ensemble piece.",
    ),
    "basic_train": (
        "광산 증기 기관차", "Mine Steam Locomotives",
        "오리론 광석을 나르던 기관차가 정박지까지 운행한다. 도시가 떠나면 종착역에는 빈 화차와 다음 도착 시간표가 남는다.",
        "Steam engines once confined to Oriron mines now run to city anchorages. When a city moves on, empty wagons await its scheduled return.",
    ),
    "wartime_train": (
        "오리지늄 기관차", "Originium Locomotives",
        "오리지늄 기관차가 먼 정박지 사이의 정기 운행을 맡는다. 사방으로 흩어진 도시들이 철도 시간표 한 장에 모인다.",
        "Originium locomotives take over scheduled runs between distant anchorages. A single timetable brings scattered cities together.",
    ),
    # 스나이퍼와 캐스터
    "gw_artillery": (
        "포격사수용 노포", "Artilleryman Ballistae",
        "이동도시 성벽에서 복무하던 포격사수들이 노포와 함께 야전으로 나간다. 대대와 지원 중대에 이들을 배치한다.",
        "Sniper Artillerymen leave the city walls with their ballistae to serve in field battalions and support companies.",
    ),
    "interwar_artillery": (
        "포격사수 교도대", "Artilleryman Academy",
        "도시마다 흩어져 있던 스나이퍼 교관을 한자리에 모은다. 이곳에서 포격사수와 명사수, 캐스터들이 서로의 역할을 배운다.",
        "Sniper instructors from scattered cities gather at a common academy. Artillerymen, Marksmen and Casters learn about one another's roles.",
    ),
    "artillery1": (
        "오리지늄 공성포", "Originium Siege Guns",
        "공성포를 다루는 포격사수와 오리지늄 공방의 직공이 같은 부대에 이름을 올린다. 도시의 장인 전통이 야전까지 이어진다.",
        "Artillerymen and Originium guild artisans now appear on the same rolls, carrying a city craft tradition into the field.",
    ),
    "artillery2": (
        "아츠 관측반", "Arts Observers",
        "스나이퍼와 캐스터가 관측 일지를 함께 쓴다. 같은 날의 하늘을 그린 두 장의 그림은 종종 전혀 다른 빛깔이다.",
        "Snipers and Casters keep a joint observation journal. Their sketches of the same day's sky often show quite different colours.",
    ),
    "artillery4": (
        "육상함급 공성포", "Landship Siege Guns",
        "육상함 조선대에서 쓰던 거대한 기중기가 공성포 공방 위로 움직인다. 도시 한 구획이 이 주문에 매달린다.",
        "Giant cranes from the landship yards swing over the siege workshops. The commission keeps an entire city plate busy.",
    ),
    "artillery5": (
        "포격사수 아츠 합동반", "Joint Arts Cadres",
        "관측반에서 시작한 교류가 정규 교육 과정으로 자리 잡는다. 포격사수 교도대의 강단에 캐스터가 선다.",
        "Exchanges that began among observers become a regular part of training. Casters now lecture at the Artilleryman Academy.",
    ),
    "interwar_antitank": (
        "코어 캐스터 아츠 유닛", "Core Caster Arts Units",
        "개인 공방에 주문하던 아츠 유닛을 부대 단위로 보급한다. 코어 캐스터를 전선 대대와 지원 중대에 편성한다.",
        "Arts Units once commissioned by individual Casters become standard issue. Core Casters can now serve in line battalions and support companies.",
    ),
    "antitank2": (
        "공명형 아츠 유닛", "Resonant Arts Units",
        "시전자의 아츠와 공명하는 유닛을 공방에서 선보인다. 같은 모델도 캐스터마다 고유한 울림을 낸다.",
        "The workshops unveil Arts Units that resonate with their owners. The same model sings a different note for each Caster.",
    ),
    "antitank5": (
        "복합형 아츠 유닛", "Composite Arts Units",
        "여러 학파의 아츠를 한 유닛에 담으려는 오랜 연구가 결실을 맺는다. 코어 캐스터들이 가장 먼저 새 모델을 받는다.",
        "Years of work bring several schools of Arts together in one unit. Core Casters receive the first models.",
    ),
    "interwar_antiair": (
        "명사수 대공 노포", "Marksman Sky Ballistae",
        "도시 상공을 오가는 비행선이 늘면서 하늘을 맡을 명사수의 수요도 커진다. 부대와 도시 방공 시설에 노포를 보급한다.",
        "Busy airship lanes bring a growing demand for Marksmen. Sky ballistae enter service with field units and city air defences.",
    ),
    "antiair2": (
        "명사수 대드론 장비", "Anti-Drone Gear",
        "드론이 하늘을 채우자 명사수들이 새 장비를 신청한다. 수도의 공방에는 변방 구획의 주문까지 밀려든다.",
        "As drones fill the skies, Marksmen put in requests for new gear. Orders reach the capital's workshops from the outermost plates.",
    ),
    "antiair5": (
        "아츠 방공 장비", "Arts Air Defence Gear",
        "도시 방공대에 파견된 캐스터들이 명사수와 함께 아츠 장비의 첫 인수식에 참석한다.",
        "Casters seconded to the city air guard stand beside the Marksmen as the first shipment of Arts equipment arrives.",
    ),
    "rocket_artillery": (
        "아츠 로켓", "Arts Rockets",
        "아츠 로켓을 담당하는 블래스트 캐스터들이 독립 대대로 편성된다. 지원 중대에도 같은 장비를 지급한다.",
        "Blast Casters responsible for Arts rockets form a battalion of their own. Support companies receive the same equipment.",
    ),
    "rocket_artillery4": (
        "공명형 아츠 로켓", "Resonant Arts Rockets",
        "블래스트 캐스터들이 공명형 장비를 인수한다. 시연이 끝나고도 한동안 갑판에 아츠의 잔향이 맴돈다.",
        "Blast Casters take delivery of the resonant models. An echo of their Arts lingers over the deck long after the demonstration.",
    ),
    # 디펜더
    "gwtank": (
        "증기 장갑차", "Steam Armour",
        "빅토리아의 공업 도시에서 흔히 들리는 증기 기관 소리가 프로텍터 대대의 차고에서도 울린다.",
        "The familiar hiss of Victoria's industrial districts now fills the garages of Defender Protector battalions.",
    ),
    "basic_light_tank": (
        "프로텍터 경장갑차", "Protector Light Armour",
        "도시 외곽의 순환로를 달리던 경장갑차가 프로텍터의 제식 차량으로 채택된다.",
        "Light vehicles once seen on the city's outer ring roads enter general service with the Protectors.",
    ),
    "improved_light_tank": (
        "오리지늄 경장갑차", "Originium Light Armour",
        "오리지늄 동력 차량을 배정받은 프로텍터들이 이동도시를 따라 장거리 호위 임무에 나선다.",
        "With their new Originium vehicles, Protectors join mobile cities on long escort journeys across the wastes.",
    ),
    "advanced_light_tank": (
        "프로텍터 고속 장갑차", "Protector Courser",
        "도시 간 경주에서 이름을 알린 공방이 프로텍터의 주문을 받는다. 새 차량에는 황야를 달리는 경주차의 별명이 붙었다.",
        "A workshop famed for intercity racing wins a Protector contract. The new vehicles inherit the nickname of a wasteland racer.",
    ),
    "basic_medium_tank": (
        "저거너트 장갑차", "Juggernaut Armour",
        "오리론 장갑을 두른 차량과 함께 저거너트 대대가 출범한다. 대대의 문장에는 도시의 성벽을 새긴다.",
        "A new Juggernaut battalion takes delivery of its Oriron-clad vehicles. The city ramparts appear on its crest.",
    ),
    "improved_medium_tank": (
        "우르수스식 장갑차", "Ursus Armour",
        "북방의 긴 겨울을 견딘 우르수스식 차량이 저거너트 사이에서 명성을 얻는다. 다른 도시의 공방도 이 양식을 받아들인다.",
        "Vehicles from Ursus earn a reputation among Juggernauts for enduring the northern winter. Workshops abroad adopt the style.",
    ),
    "advanced_medium_tank": (
        "이동도시 호위 장갑차", "City Escort Armour",
        "도시가 구획별로 흩어져 황야를 건널 때 저거너트의 호위 차량은 마지막 주거 구획까지 함께 간다.",
        "When a city crosses the wastes in separate plates, Juggernaut escorts stay with the last residential district to leave.",
    ),
    "basic_heavy_tank": (
        "포트리스 중장갑차", "Fortress Heavy Armour",
        "대형 차량 전용 부두가 열리며 포트리스 대대가 도시 수비대에 합류한다. 디펜더 가운데 가장 무거운 장비를 맡는다.",
        "New heavy vehicle docks welcome a Fortress battalion to the city garrison. Its crews take charge of the heaviest equipment in Defender service.",
    ),
    "improved_heavy_tank": (
        "육상 요새차", "Land Fortress",
        "황야에 늘어선 육상 요새차를 본 주민들은 작은 도시 하나가 이사 온 줄 알았다. 포트리스 대대는 그 별명을 기꺼이 받아들였다.",
        "Settlers mistook the row of land fortresses for a small city pulling in. The Fortress battalion was happy to keep the nickname.",
    ),
    # 드론과 비행선
    "early_fighter": (
        "초계 드론", "Patrol Drones",
        "이동도시의 항로를 따라 초계 드론이 떠오른다. 도시 상공의 경비가 드론 부대의 첫 임무다.",
        "Patrol drones take to the air along a mobile city's route. Guarding the skies above the city is the drone corps' first assignment.",
    ),
    "fighter1": (
        "요격 드론", "Interceptor Drones",
        "도시마다 제각각이던 초계대에 요격 드론을 정식 배치한다. 이웃 구획의 편대도 같은 기종을 쓰게 된다.",
        "Interceptor drones enter regular service with city patrols. Squadrons on neighbouring plates now fly the same model.",
    ),
    "fighter2": (
        "오리지늄 동력 드론", "Originium Drones",
        "컬럼비아 박람회에 출품된 오리지늄 동력 드론이 양산에 들어간다. 전시장에 모였던 인파가 이제는 진수 부두에 몰린다.",
        "An Originium drone from a Columbian exhibition enters production. The crowds that packed the exhibition hall now gather at the launch docks.",
    ),
    "fighter3": (
        "아츠 제어 드론", "Arts-Controlled Drones",
        "드론 편대의 복무 명부에 캐스터의 이름이 오른다. 이들이 펼치는 아츠의 빛이 야간 비행을 알린다.",
        "Casters join the drone squadron rolls. The glow of their Arts heralds the start of the night flights.",
    ),
    "CAS1": (
        "지상 지원 드론", "Ground Support Drones",
        "황야로 나가는 지상 부대에 드론 편대를 배속한다. 도시의 불빛이 보이지 않는 곳에서도 공중 지원을 받는다.",
        "Drone squadrons accompany units into the wastes, extending air support well beyond the glow of the city.",
    ),
    "CAS2": (
        "육상함 지원 드론", "Landship Support Drones",
        "육상함과 함께 황야를 건너도록 설계한 지원 드론이다. 편대마다 모항으로 삼은 함선의 문장을 달고 다닌다.",
        "These support drones travel with landships across the wastes. Each squadron wears the crest of its home vessel.",
    ),
    "early_bomber": (
        "폭격 비행선", "Bomber Airships",
        "상선이 드나들던 비행선 부두 한쪽에 군용 정박지가 들어선다. 첫 폭격 비행선이 도시 위에 긴 그림자를 드리운다.",
        "A military berth opens beside the merchant docks. The first bomber airship casts a long shadow across the city.",
    ),
    "tactical_bomber1": (
        "전술 비행선", "Tactical Airships",
        "도시 간 정기선을 타던 숙련된 항해사들이 전술 비행선에 승선한다. 항로가 매일 달라지는 테라의 하늘에 익숙한 이들이다.",
        "Veterans of the intercity lines join tactical airship crews. They know Terra's skies, where the routes change by the day.",
    ),
    "tactical_bomber2": (
        "빅토리아식 비행선", "Victorian Airships",
        "빅토리아의 공업 구획에서 시작된 비행선 양식이 각국으로 퍼진다. 긴 항해를 마친 승무원들은 넉넉한 선실을 먼저 이야기한다.",
        "An airship style from Victoria's industrial plates spreads abroad. After a long voyage, crews speak fondly of its roomy cabins.",
    ),
    "strategic_bomber1": (
        "대형 폭격 비행선", "Heavy Bomber Airships",
        "기존 부두에 다 들어오지 않는 대형 폭격 비행선을 위해 두 구획의 항만 관리국이 처음으로 공동 운항표를 짠다.",
        "Heavy bomber airships outgrow the old berths. For the first time, port offices on two plates draw up a joint schedule.",
    ),
    "strategic_bomber2": (
        "공중 요새 비행선", "Flying Fortresses",
        "교대하는 승무원과 공방, 의무실을 품은 비행선이 하늘을 가른다. 갑판에서 올려다보면 도시 구획 하나가 떠 있는 듯하다.",
        "An airship carrying relief crews, workshops and an infirmary passes overhead. From the city deck it looks like a plate set afloat.",
    ),
    "early_transport_plane": (
        "수송 비행선", "Transport Airships",
        "군용 수송 비행선이 병력과 보급품을 나른다. ‘화물 비행선 개조’ 디시전으로 수송 비행선 5대를 무역용 화물 비행선 10대로 바꿀 수 있다.",
        "Military transport airships carry troops and supplies. The Refit Cargo Airships decision converts 5 transport airships into 10 cargo airships for trade.",
    ),
    "improved_transport_plane": (
        "대형 수송 비행선", "Heavy Air Transports",
        "철로가 끊긴 개척지와 이동도시를 잇는 대형 수송 비행선이다. 보급품을 내려놓고 돌아오는 길에는 부상자와 피란민이 오른다.",
        "Heavy transports connect mobile cities to settlements cut off from the railway. After unloading supplies, they carry casualties and evacuees home.",
    ),
}
