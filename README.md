# Two-step nucleation · Master equation → 3D CA & KMC

GST-225의 비정질(A)에서 준안정 cubic(B)이 생기고 안정 trigonal(C)로 바뀌는 과정을 계산한다. 마스터 방정식은 온도 이력에 따른 핵의 출현을, 3D 격자는 핵의 성장과 충돌을 추적한다.

## GST-225 · WF99

[**실행 노트북**](kmc/wf99/GST225_Growth_Probability_WF_KMC.ipynb) · [**GST 입력 JSON**](kmc/wf99/gst225_parameters.json) · [실행 방법과 모델 구조](kmc/wf99/README.md) · [검산 및 시드별 결과](kmc/wf99/checks/README.md)

핵이 임계 크기를 넘으면 등록한다. **어느 크기부터 계면을 움직일지**는 경로별 성장확률로 정하고, **얼마나 빨리 움직일지**는 Wilson–Frenkel 식으로 계산한다. WF99의 99%는 현재 온도에서 핵이 1원자로 줄기 전에 600원자에 먼저 도달할 확률의 기준이다.

[**수식 보드 · A4 3장**](kmc/wf99/board/GST225_equation_board_WF99_A4_3_borderless.pdf) · [교체용 3쪽](kmc/wf99/board/GST225_equation_board_WF99_A4_page3.pdf) · [한 장짜리 전체 보드](kmc/wf99/board/GST225_equation_board_WF99_EN.pdf) · [수식 번호와 코드 셀 대조표](kmc/wf99/board/README.md)

[![WF99 구조도 3쪽. 핵 등록부터 성장확률, 계면속도, KMC 사건과 상분율까지](kmc/wf99/board/WF99_page3.png)](kmc/wf99/board/GST225_equation_board_WF99_A4_page3.pdf)

| 계산 목적 | 계산 파일 | 결과 |
|---|---|---|
| **WF99**로 핵의 성장과 cubic 출현 확인 | [64³ 기본 실행](kmc/wf99/README.md) | [첫 cubic 1%와 16³ 전체 승온](kmc/wf99/checks/README.md) |
| 기존 GST-225 KMC와 시간 분할 CA 비교 | [32³ 비교 노트북](kmc/Two_Step_Nucleation_KMC_3D_CA.ipynb) | [등온·승온 후 유지 지도](kmc/map/README.md) |
| 가상 물질의 A → B → C 성장 보기 | [32³ WF99 계산](example-results/kmc/README.md) | [등온·승온 GIF](#virtual-kmc) |
| 가상 물질로 준안정상 포획 조건 탐색 | [256³ CA 노트북](Two_Step_Nucleation_3D_CA.ipynb) | [물성 및 열이력 스윕](sweep-study/README.md) |

## 기존 GST-225 · KMC와 시간 분할 CA 비교

[**GST-225 잔류 지도와 비교 결과**](kmc/map/README.md) · [시드별 비교 그림](kmc/map/gst225_kmc_ca_seed_composition.png) · [재현 코드](kmc/map/reproduce.py)

![GST-225 300–600 K 잔류 지도](kmc/map/gst225_kmc_ca_map_means.png)

[모델 구조와 수식](kmc/README.md) · [실행 노트북](kmc/Two_Step_Nucleation_KMC_3D_CA.ipynb) · [GST 물성 및 설정](kmc/gst225_parameters.json) · [두 열이력의 시드별 비교](kmc/pilot/readout_by_seed.csv)

위 지도는 임계 원자 수의 2배에서 공간 성장을 시작하고 원자 부착·이탈에 따른 반지름 변화로 속도를 계산한 기록이다. 이 결과를 재현할 때는 `kmc/`의 노트북과 같은 경로의 JSON을 함께 사용한다.

<a id="virtual-kmc"></a>

## 가상 물질 · 3D KMC로 본 두 단계 성장

**600 K에서 모상 A가 금색 준안정상 B로 바뀐 뒤, B 안에서 청록색 안정상 C가 자란다.** 왼쪽은 상자 내부, 가운데는 새로 자라는 상, 오른쪽은 같은 순간의 전체 상분율이다.

### 등온 · 600 K

![가상 물질의 600 K 등온 KMC 성장과 상분율](example-results/kmc/isothermal.gif)

### 60초 승온 · 300 → 600 K 도달 후 유지

![가상 물질을 60초간 가열한 뒤 600 K에서 관측한 KMC 성장과 상분율](example-results/kmc/ramp_hold.gif)

위쪽 시계는 열처리 시작부터의 실제 계산 시간이다. 두 성장 구간을 각각 확대해 A→B는 µs, B→C는 ms로 표시했다. 두 GIF 모두 **32³ · 20.6 nm · 시드 225**의 WF99 결과다. 기존 256³ CA와 한 칸의 크기를 같게 두었다. 450 K에서는 두 열이력 모두 16개 시드에서 A가 유지돼, 전환이 보이는 600 K를 골랐다.

[계산 조건과 재현 코드](example-results/kmc/README.md) · [등온 프레임 CSV](example-results/kmc/isothermal.csv) · [승온 프레임 CSV](example-results/kmc/ramp_hold.csv) · [450·550·600 K 결과](example-results/kmc/stage_fractions.csv)

## 가상 물질 · 시간 분할 CA

가상 A → B → C 계에서 준안정상 B가 얼마나 형성되고 냉각·보관 후 얼마나 남는지 계산한다. **계산 파일은 노트북 하나, 사용자가 바꾸는 입력은 JSON 하나**다. 저장소에서 노트북을 열면 실제 실행한 수식·코드·그림을 셀 순서대로 볼 수 있다. [모델 노트북](Two_Step_Nucleation_3D_CA.ipynb) · [입력 파라미터](parameters.json)

## 가상 물질 CA · 스윕 결과 바로 보기

| 보고 싶은 결과 | 그림과 원자료 |
|---|---|
| 같은 450 K·100초에서 물성에 따라 B가 얼마나 남는가 | [σ_BC와 D_B의 5×5 지도](sweep-study/parameter_space_450K.png) |
| A가 B로 변한 뒤 B가 남는가, C가 자라는가 | [등온·승온의 세 경로](sweep-study/phase_paths_450K.png) · [A/B/C 시간 이력 CSV](sweep-study/path_history_450K.csv) |
| 물성이 고정되면 어느 온도·유지 시간에서 B가 남는가 | [B 잔류 대표 물성](sweep-study/retention_temperature_time.png) · [C 전환 대표 물성](sweep-study/conversion_temperature_time.png) |
| 각 점의 분율, 핵 이력과 재계산 설정 | [기존 스윕 202개 해설](sweep-study/README.md) · [원본별 계산점 CSV](sweep-study/case_summary.csv) |

## 가상 물질 CA · 바로 실행하기

Python 3.11 이상의 환경에서 아래 명령으로 노트북을 연다. 같은 폴더에 있는 `parameters.json`을 수정한 뒤 **Kernel → Restart Kernel and Run All Cells**를 선택한다. 실행할 때마다 `results/`에 현재 입력 사본, 시간 이력, 핵별 위치와 ID, 그림, GIF를 저장한다. 보존할 이전 실행은 별도 폴더로 옮길 수 있다.

```bash
git clone https://github.com/ISIF-3/two-step-nucleation-3d-ca.git
cd two-step-nucleation-3d-ca
python -m pip install jupyterlab ipykernel numpy scipy matplotlib pillow
python -m jupyterlab Two_Step_Nucleation_3D_CA.ipynb
```

| 입력 | 기준 계산 | 바꿀 수 있는 항목 |
|---|---|---|
| 물성 | 450 K에서 Δμ_AB = 70, Δμ_BC = 66.5 meV/atom, σ_AB = 120, σ_BC = 108 mJ/m², D_A = 10⁻¹⁷, D_B = 10⁻²⁰ m²/s | 온도별 표 또는 기준값·기울기/활성화에너지, 상별 원자 부피, 점프 길이, 분기 확률 |
| 등온 | 새 A를 450 K에서 100 s 유지 | 목표 온도, 유지 시간 |
| 승온 후 유지 | 새 A를 300 → 450 K까지 60 s 승온 후 100 s 유지 | 시작 온도, 승온 시간 |
| 두 조건의 후속 열이력 | 60 s 동안 298.15 K로 냉각 후 같은 온도에서 24 h 보관 | 냉각 시간, 보관 온도와 시간 |
| 수치·공간 | M = 600, 256³ 주기 격자, 한 변 164.735 nm, seed 225 | ME 허용오차, 열이력 해상도, 복셀 부피, 격자 크기, 시드, 성장 인계 배율 |

온도 표는 해당 물성 키에 `{"T_K":[298,450,600],"values":[...]}` 형식으로 넣는다. 에너지 차이와 계면에너지는 T에 선형, D는 log D를 T에 선형 보간한다. D에 기준값과 활성화에너지를 넣으면 Arrhenius 식을 사용한다. 기준 박스의 한 복셀은 266.463 Å³이고, 예전에 선택한 육방 단위격자의 **부피**만 길이 척도로 사용한다. 물성과 열이력으로 특정 실험을 피팅하려면 계면에너지와 확산계수 등의 물리적 가정을 검토해야 한다.

## 가상 물질 CA · 실제 실행 결과

450 K에서 100초 유지한 두 계산이다. 노란색 B와 청록색 C가 함께 있는 절단면은 한 변 164.735 nm 박스에서 얻었다. 표의 비율은 전체 박스에 남은 B의 부피분율이다.

| 열이력 | 유지 종료 B | 냉각 종료 B | 298.15 K · 24시간 후 B |
|---|---:|---:|---:|
| 등온 | 68.36% | 55.24% | 53.65% |
| 승온 후 유지 | 65.60% | 52.26% | 50.69% |

![등온과 승온 계산으로 얻은 3D 조직](example-results/microstructure.png)

[등온 GIF](example-results/isothermal.gif) · [승온 GIF](example-results/ramp.gif) · [상분율–시간 그림](example-results/phase_fractions.png) · [A/B/C 분율 CSV](example-results/stage_summary.csv) · [핵별 위치·사건 CSV](example-results/nucleus_events.csv)

기존 256³ 기준 궤적과 대조했을 때 등온 262개 시점과 승온 441개 시점의 시간 및 A/B/C 분율이 모두 일치했다. 독립 노트북은 두 궤적을 처음부터 계산한다.

계산 경로도 직접 확인할 수 있다. [형성 일](example-results/formation_work.png) · [미등록 클러스터 수밀도](example-results/unregistered_density.png) · [임계 통과율과 경계 이동](example-results/first_passage_rates.png) · [경로별 출현량 CSV](example-results/route_flux_history.csv)

최적화한 버전으로 실행했을 때 등온은 110.5초, 승온 후 유지는 123.2초가 걸렸다. ME 두 개와 3D CA의 벽시계 시간이며 실행 환경·조건·시드에 따라 달라진다. Python 3.11, NumPy 2.4.6, SciPy 1.17.1, Matplotlib 3.9.4, Pillow 12.3.0에서 검증했다. [단계별 실측 시간](example-results/runtime_s.json)

## 가상 물질 CA · 수식에서 공간 조직까지

| 노트북에서 읽는 순서 | 계산한 값 | 다음 단계에서 쓰이는 곳 |
|---|---|---|
| 형성 자유에너지 | 전체 크기 i, 코어 크기 n에 대한 W(i,n,T), 경로별 임계크기 | 한 원자의 부착과 상세평형 이탈 빈도. 복합핵의 완전 젖음 가정으로 σ_AC = σ_AB + σ_BC |
| 열이력과 2D master equation | 실제 T(t)에서 미등록 핵의 수밀도 Zᵘ를 강성 4차 Runge–Kutta로 전파 | 최초 임계 통과를 B, 직접 C, C 코어를 품은 혼합핵으로 분류. 온도로 임계선이 이동하는 기여도 개별 기록 |
| B에서 독립적으로 생기는 C | B가 생긴 시각부터의 열이력으로 B 내부 C의 최초 출현량 계산 | 그 시점에 남아 있는 B 부피에 적용. 먼저 생긴 코어는 같은 ID로 추적 |
| 3D CA | 가용 모상 부피 × 경로별 출현률을 시간 적분해 핵 위치·종류를 표본화 | 임계 초과부터 원자 단위로 추적. 계면별 정수 임계크기의 2배에서 공간 성장으로 인계 |
| 공간 성장과 관측 | 같은 ME의 부착·이탈 빈도와 유한한 반지름 변화에서 U(R,T) 계산 | 계면 전진·후퇴와 겹침을 처리한 각 시점의 A/B/C 부피분율, 3D 절단면 및 GIF |

A의 ME 셀에서 미등록 수밀도와 경로별 최초 출현률을 먼저 확인할 수 있다. 뒤의 등온 CA 셀과 승온 CA 셀은 각각 독립적으로 실행 가능해, 같은 ME 결과에 다른 공간 난수 시드를 적용할 수 있다.

원 모델의 형성 일과 전이식은 Kashchiev와 Auer–Kashchiev의 두 단계 핵생성 모형에 근거한다. 이 노트북이 사용하는 흡수 경계의 최초 통과율은 CA에서 핵 하나를 한 번 등록하기 위해 정의한 관측량이다. [Kashchiev (2020)](https://doi.org/10.1016/j.jcrysgro.2019.125300) · [Auer & Kashchiev (2022)](https://doi.org/10.1016/j.jcrysgro.2021.126469)

## 가상 물질 CA · 온도·시간 지도

`sweep.enabled`를 `true`로 바꾸면 지정한 온도 × 유지 시간 × σ_BC 배율 × D_B 배율 × 시드 × 열이력의 조합을 계산한다. 기본 입력의 전체 스윕은 54개 궤적이다. 같은 물성·열이력에서 여러 시드를 지정하면 A와 B의 ME를 한 번 계산해 각 시드의 3D CA가 공유한다. `results/sweep/`에 세 단계의 A/B/C 분율을 시드별로 저장하고, 지정한 시드들의 B 평균으로 유지 종료·보관 종료 지도를 그린다. 두 지도의 시간축은 모두 목표 온도에서의 **유지 시간**이다. B가 적게 남았을 때는 같은 행의 A와 C를 함께 보면 미변태와 안정상 전환을 구분할 수 있다.


### 계산한 지도 예시

기준 대비 D_B(T)를 전 온도에서 3배로 둔 예시다. 열이력마다 425·450 K와 10·100초의 네 조건을 실제로 계산했다. 표는 24시간 보관 종료 시점의 결과다. 두 지도에서 계산점 사이의 색은 보간값이므로 포획 경계의 위치는 더 촘촘한 스윕과 시드 반복으로 평가할 수 있다.

| 목표 온도 | 유지 시간 | 등온 보관 후 B | 승온 후 유지 보관 후 B |
|---:|---:|---:|---:|
| 425 K | 10 s | >99.99% | 100.00% |
| 425 K | 100 s | 94.75% | 97.56% |
| 450 K | 10 s | 97.02% | 90.04% |
| 450 K | 100 s | <0.01% | <0.01% |

[등온 지도](example-sweep/B_fraction_isothermal_sigma1.0_D3.0.png) · [승온 지도](example-sweep/B_fraction_ramp_sigma1.0_D3.0.png) · [실제 계산점 CSV](example-sweep/fractions_by_seed.csv) · [이 예시의 전체 입력 사본](example-sweep/parameters_used.json)


## 가상 물질 CA · 코드 구조와 실행 시간

Archify로 노트북의 계산 경로를 추적했다. A에서의 최초 임계 통과와 새 B 내부의 독립 C 핵생성이 어디서 합쳐지는지, CA가 상분율·조직을 어떻게 기록하는지 확인할 수 있다. 정적 분석 보고서는 코드 셀 39개의 함수와 호출 관계를 담고 있다. 분기가 가장 많은 `InterfaceGrowth._grow`는 여러 계면이 같은 복셀에 도달했을 때 전환될 부피를 결정한다. GitHub에서는 SVG를 바로 볼 수 있고, 대화형 HTML은 내려받아 브라우저에서 연다. [구조도 SVG](architecture/model-flow.svg) · [대화형 구조도 HTML](architecture/model-flow.html) · [코드 구조 분석 HTML](architecture/code-analysis.html)

Ponytail 검토와 실행 프로파일에서 시간이 집중된 복셀 경계 갱신을 단순화했다. 바뀐 복셀에 닿는 면을 정렬해 중복을 없애고, 여러 상이 섞인 복셀을 찾을 때 후보가 적은 쪽을 조사한다. 분율만 필요한 스윕에서는 단면 복사를 생략하고, 물성과 열이력이 같은 시드들은 ME 결과를 공유한다.

| 등온 조건 | 버전별 측정 횟수 | 공간 CA 시간 (이전 → 최적화) | ME 포함 계산 시간 (이전 → 최적화) |
|---|---:|---:|---:|
| 425 K / 10 s | 2 | 46.6 → 25.3 s | 55.4 → 33.4 s |
| 450 K / 10 s | 1 | 70.1 → 36.3 s | 81.3 → 47.4 s |

이 비교는 σ_BC(450 K) = 108 mJ/m², D_B 배율 3, M = 600, 256³ 복셀, 시드 225에서 같은 CPU 코어·BLAS 1스레드로 측정했다. 425 K는 두 실행의 중앙값, 450 K는 한 번의 관측값이다. 각 조건의 모든 시점의 상분율, 핵 ID·좌표·사건 이력, 중앙 단면과 3D 캡처가 이전 버전과 일치했다. 기준 450 K·100초의 등온 262개·승온 441개 시점에서도 전체 상분율·핵 이력 및 GIF 파일이 일치했다. [반복별 실측 시간과 결과 해시](architecture/benchmarks.csv)
