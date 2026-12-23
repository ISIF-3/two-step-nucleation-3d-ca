# GST-225 · Spatial WF99 수식 보드

[**모델과 결과 · A4 가로 5쪽**](GST225_spatial_WF99_A4_5_with_results.pdf) · [수식 보드 · A4 가로 3쪽](GST225_spatial_WF99_A4_3_borderless.pdf) · [연속 포스터](GST225_spatial_WF99_poster.pdf) · [노트북](../GST225_Kato_Spatial_WF99.ipynb) · [검증 보고서](../validation/README.md) · [3D 재생](kato_3d.gif)

**핵이 등록된 시각, 성장 법칙이 바뀐 시각, 실험과 비교할 시각**을 따로 기록한다. 예를 들어 450 K에서 cubic 내부에 독립적으로 생긴 trigonal 핵은 임계 크기 132원자를 넘으면 등록 후보가 된다. 자리가 있어 등록되면 바로 상분율에 반영된다. 201원자에서 계면 성장으로 인계될 때 이미 차지한 부피는 그대로 유지된다. 시료 전체의 trigonal 분율이 1%에 도달하는 시각은 이 두 사건과 별도로 계산한다.

## 보드와 계산 코드

아래 번호는 [실행 노트북](../GST225_Kato_Spatial_WF99.ipynb)에 표시된 절 번호다. A는 amorphous, B는 cubic, C는 trigonal이다.

| 보드 | 읽을 내용 | 노트북 |
|---|---|---|
| [1쪽](sheet-1.png) · 01–06 | 문헌의 두 단계 핵생성 모형, 형성 일과 클러스터 상태 | 2–4절의 이론 배경 |
| [2쪽](sheet-2.png) · 07–08 | 경로별 순유량, 상세평형과 비정상 핵생성률 | 4–5절의 이론 배경 |
| [2쪽](sheet-2.png) · 09–14 | GST 입력, 열이력, 임계 경계를 처음 넘는 핵, 먼저 생성된 B 안의 독립 C | 1–6절, 9절 |
| [3쪽](sheet-3.png) · 15–16 | 사용 가능한 부피에서 등록 위치 선택, 부분 점유, 이웃 접촉과 수축 | 7절, 10–14절 |
| [3쪽](sheet-3.png) · 17–19 | 성장확률, Wilson–Frenkel 순속도, 사건 선택과 시간 갱신 | 7–8절, 10–15절 |
| [3쪽](sheet-3.png) · 20–21 | 복셀별 부피 보존, 전체 상분율, 첫 통과와 2초 판독 | 16–20절 |
| [4쪽](sheet-4.png) · Kato | 3D 성장, 핵별 이력, 검출 온도와 시드 차이 | 18–23절, [시드별 결과](../results/2e972c0b8668/seed_onsets.csv) |
| [5쪽](sheet-5.png) · Li·Luong | 계단식 승온, 부피·온도 간격·검출 문턱과 열이력의 영향 | [검증 코드](../validation/reproduce.sh), [전체 결과표](../validation/summary/) |

01–08은 [기존 화이트보드](../../wf99/board/README.md)의 문헌 유도 과정이다. 07a에는 수증기·물·얼음 예시가 포함돼 있다. 실제 GST 계산은 09부터 시작하며 각 상의 원자 부피와 세 계면에너지를 구분한다. 08의 순유량과 13의 최초 진입률은 구분해서 읽어야 한다.

[![공간 제약, 인계, 계면 사건과 검출에 대한 수식 보드](sheet-3.png)](GST225_spatial_WF99_A4_3_borderless.pdf)

## 공간 점유와 성장

- **열이력**　각 온도 구간의 중간 온도에서 전이율을 구한다. 비등온 ME는 ESDIRK4(3)로 아직 등록되지 않은 분포를 다음 구간으로 넘긴다. 원자 이동으로 임계 경계를 넘은 경우와 온도 변화로 경계가 이동한 경우를 구분한다. B 내부의 독립 C는 해당 B가 생긴 시각부터 이력을 적용한다.
- **충돌과 수축**　핵마다 점유분을 기록한다. 성장할 때는 연결된 빈 공간에서 원자 한 단계에 필요한 부피를 확보할 수 있는지 확인한다. 공간이 부족하면 그 시도를 기각하고 다음 시도에서 다시 확인한다. 수축 시 해당 핵의 점유분만 반환하며 남아 있는 핵의 ID를 유지한다.
- **성장 인계**　[ter Horst와 Kashchiev의 성장확률](https://doi.org/10.1063/1.1585020)을 현재 온도에서 각 경로에 1차원으로 적용했다. 고립된 핵이 단량체가 되기 전에 상한 M에 도달할 확률을 계산한다. 99%는 이 모델에서 채택한 인계 기준이다. 공간 제약이 있는 실제 핵의 생존율은 달라질 수 있다. 혼합핵에서는 껍질 인계가 코어보다 먼저다.
- **계면 이동**　[GST 성장속도 연구](https://www.nature.com/articles/s41524-024-01217-6#Fig6)의 Wilson–Frenkel 형태를 세 계면에 적용했다. 순속도의 부호로 이동 방향을 정한다. 여섯 이웃과의 접촉, 사용 가능한 부피, 원자 이동과 핵생성을 함께 고려한다. KMC가 후보 사건을 기각해도 경과한 시간은 누적된다. 특히 고체 B→C 계면의 속도는 추가 검증이 필요하다.

### 450 K의 원자 수

| 경로 | 임계 크기 | 99% 성장 인계 크기 |
|---|---:|---:|
| A → B | 10 | 23 |
| A → C | 38 | 58 |
| 혼합핵 내부 C 코어 | 104 | 163 |
| B 내부의 독립 C | 132 | 201 |

[450 K 확률 곡선](P_grow_450K.csv) · [온도별 값](../results/2e972c0b8668/thermal_inputs.csv) · [실행 입력](../gst225_parameters.json)

기준 계산은 M = 600, 주기 경계 64³, 복셀 한 변 0.6435 nm, 시료 한 변 약 41.18 nm다. B–C와 A–C 계면에너지는 각각 55, 140 mJ/m²이며 직접 A→C 경로의 분기 계수는 0.5다. 비정질 쪽 부착 빈도에는 Kato의 0.6 K/s 첫 cubic 검출에 맞춘 배율 5 × 10⁻⁶을 한 번 적용한다. 입력 확산계수 표에는 이 배율을 곱하지 않는다.

## 실험 비교

[![Kato 연속 승온 12회, 시료 단면과 검출 온도](sheet-4.png)](sheet-4.png)

[검출 온도](../results/2e972c0b8668/summary.csv) · [정확한 사건 시각과 판독 시각](../results/2e972c0b8668/clocks.csv) · [3D 영상](kato_3d.mp4) · [3D 프레임 기록](kato_3d.csv) · [핵 단면 영상](../results/2e972c0b8668/kato_spatial.mp4) · [검출 문턱 대조](../results/2e972c0b8668/threshold_sensitivity.csv)

[![외부 실험과 민감도 검증](sheet-5.png)](sheet-5.png)

[Li·Luong 단계별 결과](../validation/summary/step_timing.csv) · [같은 최종 유지 조건](../validation/summary/matched_dwell.csv) · [Mio·Wu 참고 계산과 열이력의 한계](../validation/README.md) · [전체 검산](../validation/summary/audit.csv)

## 다시 만들기

4쪽은 저장된 [3D 성장 그림](kato_3d_stages.png)을 사용한다. 그림부터 재생성하려면 [3D 렌더링](../README.md#3d-kmc)을 먼저 실행한다. 보드를 만들려면 이 폴더에서 다음 명령을 실행한다. [생성 코드](build_board.py)는 노트북의 물성과 성장확률 함수로 450 K의 네 경로를 다시 계산하고 저장된 값과 대조한다. 이어서 저장소에 포함된 원본 수식 PDF와 결과 그림을 읽어 보드 PDF 3종과 페이지별 PNG 5장을 만든다. 기본 글꼴은 Segoe UI이며 없으면 DejaVu Sans를 사용한다.

```bash
python3 -m pip install numpy scipy matplotlib pillow "PyMuPDF>=1.24.3"
python3 build_board.py
```

[1쪽 원본](sheet-1.png) · [2쪽 원본](sheet-2.png) · [3쪽 원본](sheet-3.png) · [4쪽 원본](sheet-4.png) · [5쪽 원본](sheet-5.png)
