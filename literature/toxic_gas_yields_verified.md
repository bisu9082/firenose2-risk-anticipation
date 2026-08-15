# firenose2 — 독성가스 수율 문헌 데이터 (검증본)
수집일: 2026-06-29 | 용도: JHM 후속작 speciation 프로파일 (측정 CO/CO2 + 문헌 speciation 하이브리드)
원칙: 모든 수치는 아래 검증된 문헌의 실측값만. 추정치 기재 금지. "측정(NIST FCD) vs 문헌(아래)" 본문에서 명확 구분.

## A. CrossRef 검증 완료 문헌 (7편)

| # | 키 | 논문 | 출처 | DOI | 내용 |
|---|-----|------|------|-----|------|
| 1 | stec2011insulation | Assessment of the fire toxicity of building insulation materials (Stec & Hull) | Energy and Buildings, 2011 | 10.1016/j.enbuild.2010.10.015 | 단열재(PIR/PUR/EPS/PF/유리섬유) CO·HCN 수율, ISO 19700 |
| 2 | hull2008hcl | Hydrogen Chloride in Fires (Hull, Stec, Paul) | Fire Safety Science 9, 2008 | 10.3801/iafss.fss.9-665 | PVC(uPVC/케이블) HCl·CO 수율 vs phi, HCl 독성 임계 정리 |
| 3 | purser2008hcn | HCN yields and fate of fuel nitrogen... ISO 19700 tube furnace and large-scale fires (Purser & Purser) | Fire Safety Science 9, 2008 | 10.3801/iafss.fss.9-1117 | 질소함유 10물질 HCN 수율 vs phi, 대규모 화재 비교 |
| 4 | stec2008tubefurnace | Characterisation of the steady state tube furnace (ISO TS 19700) (Stec, Hull, Lebek) | Polymer Degradation and Stability, 2008 | 10.1016/j.polymdegradstab.2008.02.020 | LDPE/PP/PVC/Nylon/PS 독성 수율 벤치마크 |
| 5 | handlovicova2026complex | Assessment of smoke toxicity of complex products using ISO/TS 19700 (Handlovicova, Stec, Hull) | Fire Safety Journal, 2026 | 10.1016/j.firesaf.2026.104818 | 복합 실제품 smoke toxicity — 최신, JHM 후속작 시의성 근거 |
| 6 | fullana2004aldehyde | Volatile aldehyde emissions from heated cooking oils (Fullana, Carbonell-Barrachina, Sidhu) | J Sci Food Agric, 2004 | 10.1002/jsfa.1904 | 식용유 가열 시 acrolein 등 알데히드 방출 (식당 시나리오) |
| 7 | katragadda2010aldehyde | Emissions of volatile aldehydes from heated cooking oils (Katragadda et al.) | Food Chemistry, 2010 | 10.1016/j.foodchem.2009.09.070 | 유종별·온도별 알데히드 방출 정량 |

## B. 원문에서 추출한 실측 수율 수치 (purser2008hcn, PDF 원문 확보 /tmp/hcn.pdf)
- 전체 물질·조건에서 tube-furnace HCN 수율 최대 **0.11 g/g** (850°C, 10% O2)
- phi=2.0(환기부족)에서 HCN ~**0.078 g/g** (질소함유 재료 상위군; plywood 제외)
- 고수율군 HCN recovery(질소 정규화) **0.16–0.2**, 저수율군은 그 이하 (sigmoid vs phi)
- **MDF**: 대규모 ISO 9705 평균 HCN **0.0023 g/g** (phi~1.5), tube-furnace 예측 0.0027 g/g(air)–0.004(N2-air) → 스케일 일치성 근거
- FR fabric은 non-FR 대비 phi 0.5에서 HCN **13배** (FR이 산화 억제→독성 증가)
- well-ventilated(phi<1)에서는 HCN 수율 매우 낮음 → **환기조건(phi)이 지배 변수**

## C. 원문에서 추출한 독성 임계·정성 결과 (hull2008hcl, PDF 원문 확보 /tmp/hcl.pdf)
- HCl 인체: **100 ppm에서 호흡 고통**, ISO 13571 incapacitation 기준 **1000 ppm**; 영장류 940–2780 ppm 악영향
- uPVC: **well-ventilated에서도 일관되게 높은 CO 수율** (Cl의 산화 억제 효과)
- 가소화 PVC 케이블(~20% Cl): under-ventilated에서 CO 수율 증가; PVC cable CO > uPVC(순수)보다 높은 경우 보고
- Cl 존재가 CO·유기자극물 수율을 끌어올림 → **PVC류 = HCl+CO 복합 위해**

## D. 시나리오 매핑 골격 (본문 Table 예정)
| 시나리오 | 대표 가연물 | 주요 독성가스 (근거) |
|----------|------------|---------------------|
| 식당/주방 | 식용유, 목재 가구, PVC 바닥 | acrolein/알데히드(fullana2004, katragadda2010), CO, HCl |
| 상점/사무 | 직물·매트리스(PUR), MDF 가구, 전선 | HCN(purser2008hcn: PUR·nylon), CO, HCl(케이블) |
| 산업시설 | 케이블 트레이(PVC), 단열재(PIR/PUR), 고분자 원료 | HCl(hull2008hcl), HCN(stec2011insulation: PIR/PUR), CO |
| (우리 측정) | NIST FCD 4클래스 | CO·CO2·HRR·Ksmoke 시간분해 실측 + FED |

## E. 남은 수집 항목
- stec2011insulation 본문 수율표 수치(PIR/PUR/EPS별 CO·HCN g/g) — 원문 접근 필요 [수집 예정]
- stec2008tubefurnace 본문 수치(LDPE/PP/PVC/Nylon/PS별) — 원문 접근 필요 [수집 예정]
- handlovicova2026complex 수치 — 원문 접근 필요 [수집 예정]
- ISO 19706(화재가스 위협 분류)·SFPE Purser 챕터 — 표준·핸드북 인용 확정 [수집 예정]

---
## F. stec2011insulation 원문 추출 수치 (PDF 확보: stec2011.pdf, CLOK 오픈 리포지토리 저자판)

### F-1. 가스별 독성 기준치 (Table 3; IC50; LC50, 30-min) ★FED/위해환산 계수 세트
| 가스 | IC50 (ppm) | LC50 (ppm) |
|------|-----------|-----------|
| CO | — | 5700 |
| HCN | — | 165 |
| HCl | 1000 | 3800 |
| HBr | 1000 | 3800 |
| NO2 | 170 | 250 |
| SO2 | 150 | 1400 |
| Acrolein | 30 | 150 |
| Formaldehyde | 250 | 750 |
| HF | 500 | 2900 |
- 수율-환기 방향성(Table 3): CO·HCN은 환기부족 시 증가 / CO2는 환기와 함께 증가 / HCl·HBr·HF는 조건 무관

### F-2. 소재별 LC50 (Table 8, g/m³; 낮을수록 독함) ★소재 위해 랭킹 정량
| 소재 | Smouldering | Well-Vent (φ~0.7) | Under-Vent (φ~1.2-1.3) | Under-Vent (φ~1.8-2.0) |
|------|------------|-------------------|------------------------|------------------------|
| Glass wool | 163.6 (825°C) / 129.5 (850°C) | — | — | — |
| Stone wool | 388.1 (825°C) / 172.1 (850°C) | — | — | — |
| Phenolic foam | 186.3 | 43.3 (0.64) | 22.3 (1.29) | 21.0 (1.84) |
| EPS | 5648.5 | 28.4 (0.80) | 27.9 (1.16) | 27.6 (1.75) |
| PUR | 337.2 | 15.7 (0.69) | 10.3 (1.24) | 11.4 (2.00) |
| PIR | 498.4 | 16.5 (0.75) | 10.7 (1.34) | 8.3 (1.97) |
- 매핑 앵커 검증: 본문 "8 g of PIR or 11 g of PUR ... would make 1 m³ of air toxic" = PIR 8.3 / PUR 11.4 일치 ✓; "EPS barely smoulders" = 5648.5 ✓; GW/SW 2온도 구조 = Table 7 일치 ✓
- **위해 랭킹(UV 심화)**: PIR(8.3) > PUR(11.4) > PhF(21.0) > EPS(27.6) ≫ 광물면(불연)
- 인용 문장: "1 kg PIR(UV 연소)이 100 m³ 방을 치사농도로 만든다"

### F-3. GW/SW 강제가열 수율 (Table 7, mg/g; flaming 없음)
| 가스 | GW 825°C | SW 850°C |
|------|---------|---------|
| CO2 | 192.873 | 52.885 |
| CO | 0.378 | 0.647 |
| HCN | 0.971 | 0.426 |
| NO2 | 0.193 | 0.663 |
| HCl | 0.469 | 0.875 |
| HBr | ND | ND |

### F-4. 정성 확정 (본문)
- PUR·PIR: well-vent와 under-vent **양쪽에서 HCN 수율 유의** / EPS·PhF: HCN 검출한계 부근
- 폼 CO 수율: 환기부족으로 갈수록 증가 (Fig 6), CO2 수율은 φ~0.75에서 최대 후 감소 (Fig 5)
- 폼별 flaming CO·HCN 수율 수치는 Figure 5-8 그래프로만 제공 → 필요 시 그림 digitize 또는 표값은 LC50(Table 8)로 대체 사용

## G. 수집 상태 갱신 (2026-06-29 2차)
- ✅ 독성 기준치 세트(9종 가스 IC50/LC50) — F-1로 해결
- ✅ 소재별 위해 정량(LC50 g/m³, 환기조건별) — F-2로 해결 (수율표 대신 위해 랭킹 직접 사용 가능)
- ✅ HCN 수율(purser2008hcn) + GW/SW 수율(F-3) + PVC HCl 정성(hull2008hcl)
- ⏳ 잔여: acrolein 정량 방출(katragadda2010 원문), stec2008 폴리머(LDPE/PP/PVC/Nylon/PS) 수율 수치 — 있으면 좋으나 없어도 스토리 성립

---
## H. 3차 수집 (2026-06-29 계속)

### H-1. 추가 검증 문헌 (8번째)
| 키 | 논문 | DOI | 내용 |
|-----|------|-----|------|
| stec2008fivelab | A Comparison of Toxic Product Yields Obtained From Five Laboratories Using the Steady State Tube Furnace (Stec, Hull, Purser, Blomqvist, Lebek) | 10.3801/iafss.fss.9-653 | 5개 실험실 재현성 비교 (LDPE/PP/PVC/Nylon/PS), 방법론 신뢰성 근거. 원문 PDF 확보 |

### H-2. PVC HCl 정량 (stec2008fivelab 원문 추출)
- **PVC HCl 이론수율 0.585 g/g**, 실험에서 "대부분의 염소가 HCl로 방출됨" 확인
- HCl은 CO→CO2 전환(주요 발열단계)을 억제 → PVC의 높은 CO 수율 메커니즘 (hull2008hcl과 일치)
- ISO 표준 세트 인용 확보: ISO 13571(escape time)·19700(tube furnace)·19701(sampling)·19702(FTIR)·19703(yield calc)

### H-3. 데이터 충분성 최종 평가
| 필요 항목 | 상태 | 근거 |
|----------|------|------|
| 가스별 독성 기준치(FED 환산) | ✅ 완료 | Table 3: 9종 IC50/LC50 (CO 5700, HCN 165, Acrolein 30;150 등) |
| 소재별 위해 정량 | ✅ 완료 | Table 8: 6개 소재 × 4조건 LC50 g/m³ (PIR 8.3 최악) |
| HCN 수율 | ✅ 완료 | purser2008hcn: max 0.11 g/g, φ의존 sigmoid, 10물질 |
| HCl 수율 | ✅ 완료 | PVC 이론 0.585 g/g + 대부분 방출 |
| CO/CO2/HRR 시간분해 | ✅ 완료 | 우리 NIST FCD 실측 (160+20) |
| acrolein 방출 정량 | △ 부분 | IC50/LC50 확보(30;150ppm), 방출량은 fullana/katragadda 인용으로 서술 (수치 표는 선택) |
| 폴리머(LDPE/PP/PS 등) 수율 수치 | △ 부분 | stec2008fivelab 그림 기반 — 필요 시 digitize, LC50 랭킹으로 대체 가능 |
**판정: JHM speciation-프로파일 figure를 실수치로 구성하기에 충분. (acrolein 방출량·폴리머 세부수율은 있으면 좋음 수준)**

### H-4. 보존 원문 PDF (data/literature_yields/)
purser2008_HCN_fss9-1117.pdf / hull2008_HCl_fss9-665.pdf / stec2011_insulation_EnB.pdf / stec2008_fivelab_fss9-653.pdf

---
## I. 4차 수집 (2026-06-29 심화) — 신흥위험·검증·물질조성

### I-1. 추가 검증 문헌 (9~12번째)
| 키 | 논문 | DOI | 내용 |
|-----|------|-----|------|
| larsson2017hf | Toxic fluoride gas emissions from lithium-ion battery fires (Larsson, Andersson, Blomqvist, Mellander) | 10.1038/s41598-017-09784-z | ★정량: **HF 20–200 mg/Wh, POF3 15–22 mg/Wh** (상용 7종, 2개 독립측정 검증). CC-BY. Sci Rep 2017 |
| lyon2016jhm | Energetics of lithium ion battery failure (Lyon & Walters) | 10.1016/j.jhazmat.2016.06.047 | **JHM 2016** — 타깃저널 선행 인용 |
| hynynen2023ev | Analysis of combustion gases from large-scale electric vehicle fire tests (Hynynen, Willstrand, Blomqvist) | 10.1016/j.firesaf.2023.103829 | 대규모 EV 화재 가스 (HF 등), FSJ 2023 |
| blomqvist2001largescale | Characterization of the combustion products in large-scale fire tests: comparison... (Blomqvist & Lönnermark) | 10.1002/fam.761 | 대규모 vs 소규모 비교 — 스케일 타당성 방어 |

### I-2. purser2008hcn Table 1 — 물질 조성·질소함량 (시나리오 매핑용 실측)
| 물질 | N (%) | 비고 |
|------|-------|------|
| CMHR polyurethane foam-FR | 8.22 | 가구·매트리스 (상점/주거) |
| PIR rigid foam | 6.15 | 단열재 (산업/건축) |
| Polyamide 6 (PA6) | 12.4 | 섬유·부품 (상점/산업) |
| MDF board | 3.69 | 가구 (상점/주거) |
| MDF-FR board | 6.73 | FR로 N 증가 |
| Acrylic/wool/polyester 혼방직물 | 16.7 | 의류·커튼 (상점) — 최고 질소 |
- 함의: **질소함량이 HCN 잠재수율의 1차 결정자** (혼방직물 > PA6 > PU > PIR > MDF)

### I-3. 정성 확보 (fivelab 결론 + katragadda 요약)
- fivelab: CO/CO2/HCN/HCl/NOx 수율의 실험실간 재현성 양호. **PVC·FR 폴리머는 well-vent에서도 CO 수율 높음**(할로겐 효과) — ISO 19706도 명시
- katragadda2010(정성): 식용유 가열 시 **acrolein은 180°C부터 형성**, **발연점 초과 시 방출 자릿수(order of magnitude) 급증** — 식당 화재 초기독성 근거
- larsson2017hf 맥락: HF는 물분무 소화 시에도 발생 — ESS/EV 시설 대응 함의

### I-4. 최종 인벤토리 (검증 DOI 12편 + 원문 PDF 4편)
- 스크리닝/ML: firenose(자기인용)
- 수율·독성: stec2011insulation, hull2008hcl, purser2008hcn, stec2008tubefurnace, stec2008fivelab, handlovicova2026complex
- 신흥위험(EV/ESS): larsson2017hf, lyon2016jhm(JHM), hynynen2023ev
- 스케일 검증: blomqvist2001largescale
- 식당: fullana2004aldehyde, katragadda2010aldehyde
- 표준: ISO 13571, 19700~19703, 19706 (fivelab 참고문헌 경유 확보)

**충분성 재판정: 시나리오(식당/상점/산업/EV·ESS) × 독성가스(CO/HCN/HCl/acrolein/HF) × 위해기준(IC50/LC50/LC50 g/m³) 전부 실수치·실인용으로 구성 가능. JHM 후속작 데이터 기반 완비.**
