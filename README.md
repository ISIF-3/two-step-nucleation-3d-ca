# Two-step nucleation · Master equation → 3D CA

가상 A → B → C 계에서 준안정상 B가 얼마나 형성되고 냉각·보관 후 얼마나 남는지 계산한다. **계산 파일은 노트북 하나, 사용자가 바꾸는 입력은 JSON 하나**다. 저장소에서 노트북을 열면 실제 실행한 수식·코드·그림을 셀 순서대로 볼 수 있다. [모델 노트북](Two_Step_Nucleation_3D_CA.ipynb) · [입력 파라미터](parameters.json)

## 바로 실행하기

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

## 실제 실행 결과

450 K에서 100초 유지한 두 계산이다. 노란색 B와 청록색 C가 함께 있는 절단면은 한 변 164.735 nm 박스에서 얻었다. 표의 비율은 전체 박스에 남은 B의 부피분율이다.

| 열이력 | 유지 종료 B | 냉각 종료 B | 298.15 K · 24시간 후 B |
|---|---:|---:|---:|
| 등온 | 68.36% | 55.24% | 53.65% |
| 승온 후 유지 | 65.60% | 52.26% | 50.69% |

![등온과 승온 계산으로 얻은 3D 조직](example-results/microstructure.png)

[등온 GIF](example-results/isothermal.gif) · [승온 GIF](example-results/ramp.gif) · [상분율–시간 그림](example-results/phase_fractions.png) · [A/B/C 분율 CSV](example-results/stage_summary.csv) · [핵별 위치·사건 CSV](example-results/nucleus_events.csv)

기존 256³ 기준 궤적과 대조했을 때 등온 262개 시점과 승온 441개 시점의 시간 및 A/B/C 분율이 모두 일치했다. 독립 노트북은 두 궤적을 처음부터 계산한다.

계산 경로도 직접 확인할 수 있다. [형성 일](example-results/formation_work.png) · [미등록 클러스터 수밀도](example-results/unregistered_density.png) · [임계 통과율과 경계 이동](example-results/first_passage_rates.png) · [경로별 출현량 CSV](example-results/route_flux_history.csv)

이 실행에서 등온은 4.5분, 승온 후 유지는 4.6분이 걸렸다. ME 두 개와 3D CA의 벽시계 시간이며 실행 환경·조건·시드에 따라 달라진다. Python 3.11, NumPy 2.4.6, SciPy 1.17.1, Matplotlib 3.9.4, Pillow 12.3.0에서 검증했다. [단계별 실측 시간](example-results/runtime_s.json)

## 수식에서 공간 조직까지

| 노트북에서 읽는 순서 | 계산한 값 | 다음 단계에서 쓰이는 곳 |
|---|---|---|
| 형성 자유에너지 | 전체 크기 i, 코어 크기 n에 대한 W(i,n,T), 경로별 임계크기 | 한 원자의 부착과 상세평형 이탈 빈도. 복합핵의 완전 젖음 가정으로 σ_AC = σ_AB + σ_BC |
| 열이력과 2D master equation | 실제 T(t)에서 미등록 핵의 수밀도 Zᵘ를 강성 4차 Runge–Kutta로 전파 | 최초 임계 통과를 B, 직접 C, C 코어를 품은 혼합핵으로 분류. 온도로 임계선이 이동하는 기여도 개별 기록 |
| B에서 독립적으로 생기는 C | B가 생긴 시각부터의 열이력으로 B 내부 C의 최초 출현량 계산 | 그 시점에 남아 있는 B 부피에 적용. 먼저 생긴 코어는 같은 ID로 추적 |
| 3D CA | 가용 모상 부피 × 경로별 출현률을 시간 적분해 핵 위치·종류를 표본화 | 임계 초과부터 원자 단위로 추적. 계면별 정수 임계크기의 2배에서 공간 성장으로 인계 |
| 공간 성장과 관측 | 같은 ME의 부착·이탈 빈도와 유한한 반지름 변화에서 U(R,T) 계산 | 계면 전진·후퇴와 겹침을 처리한 각 시점의 A/B/C 부피분율, 3D 절단면 및 GIF |

A의 ME 셀에서 미등록 수밀도와 경로별 최초 출현률을 먼저 확인할 수 있다. 뒤의 등온 CA 셀과 승온 CA 셀은 각각 독립적으로 실행 가능해, 같은 ME 결과에 다른 공간 난수 시드를 적용할 수 있다.

원 모델의 형성 일과 전이식은 Kashchiev와 Auer–Kashchiev의 두 단계 핵생성 모형에 근거한다. 이 노트북이 사용하는 흡수 경계의 최초 통과율은 CA에서 핵 하나를 한 번 등록하기 위해 정의한 관측량이다. [Kashchiev (2020)](https://doi.org/10.1016/j.jcrysgro.2019.125300) · [Auer & Kashchiev (2022)](https://doi.org/10.1016/j.jcrysgro.2021.126469)

## 온도·시간 지도

`sweep.enabled`를 `true`로 바꾸면 지정한 온도 × 유지 시간 × σ_BC 배율 × D_B 배율 × 시드 × 열이력의 조합을 계산한다. 기본 입력의 전체 스윕은 54개 궤적이다. `results/sweep/`에 세 단계의 A/B/C 분율을 시드별로 저장하고, 지정한 시드들의 B 평균으로 유지 종료·보관 종료 지도를 그린다. 두 지도의 시간축은 모두 목표 온도에서의 **유지 시간**이다. B가 적게 남았을 때는 같은 행의 A와 C를 함께 보면 미변태와 안정상 전환을 구분할 수 있다.


### 계산한 지도 예시

기준 대비 D_B(T)를 전 온도에서 3배로 둔 예시다. 열이력마다 425·450 K와 10·100초의 네 조건을 실제로 계산했다. 표는 24시간 보관 종료 시점의 결과다. 두 지도에서 계산점 사이의 색은 보간값이므로 포획 경계의 위치는 더 촘촘한 스윕과 시드 반복으로 평가할 수 있다.

| 목표 온도 | 유지 시간 | 등온 보관 후 B | 승온 후 유지 보관 후 B |
|---:|---:|---:|---:|
| 425 K | 10 s | >99.99% | 100.00% |
| 425 K | 100 s | 94.75% | 97.56% |
| 450 K | 10 s | 97.02% | 90.04% |
| 450 K | 100 s | <0.01% | <0.01% |

[등온 지도](example-sweep/B_fraction_isothermal_sigma1.0_D3.0.png) · [승온 지도](example-sweep/B_fraction_ramp_sigma1.0_D3.0.png) · [실제 계산점 CSV](example-sweep/fractions_by_seed.csv) · [이 예시의 전체 입력 사본](example-sweep/parameters_used.json)
