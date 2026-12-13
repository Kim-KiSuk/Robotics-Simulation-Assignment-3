# RB-Y1 T1~T10 평가 영상

[연구 개요](../README.md) · [평가 기록 2,000건](../results/episodes.csv) · [조건별 집계](../results/summary.json)

각 과업에서 네 모델을 같은 공개 시드 50개로 평가했다. 평가기가 조건별로 처음 저장한 성공과 실패 영상을 모았다. 총 **76개**이며 각 링크의 숫자는 공개 시드다. T6는 네 모델 모두 50회 전부 성공했다.

**같은 배치를 비교하려면** 각 표에서 시드 `100000`이 적힌 영상을 선택한다. T3와 T4에서는 베이스라인이 실패한 배치에서 최종 모델이 성공했다. T7과 T10에서는 두 모델이 이 배치에서 모두 실패했다. 서로 다른 시드의 영상은 동작 예시로 볼 수 있다.

[T1](#t1) · [T2](#t2) · [T3](#t3) · [T4](#t4) · [T5](#t5) · [T6](#t6) · [T7](#t7) · [T8](#t8) · [T9](#t9) · [T10](#t10)

<a id="t1"></a>

## T1 · 검은 그릇을 접시로 옮기기

| 조건 | 성공 횟수 | 성공 영상 | 실패 영상과 단계 |
|---|---:|---|---|
| ① 베이스라인 | 30/50 | [100000 · 성공](../artifacts/media/baseline/T1_success_seed100000.mp4) | [100001 · 파지](../artifacts/media/baseline/T1_failure_seed100001.mp4) |
| ② 비전 인코더 학습 | 35/50 | [100000 · 성공](../artifacts/media/vision/T1_success_seed100000.mp4) | [100002 · 파지](../artifacts/media/vision/T1_failure_seed100002.mp4) |
| ③ TCP 손실 추가 | 39/50 | [100000 · 성공](../artifacts/media/tcp/T1_success_seed100000.mp4) | [100001 · 파지](../artifacts/media/tcp/T1_failure_seed100001.mp4) |
| ④ 최종 모델 | 49/50 | [100000 · 성공](../artifacts/media/final/T1_success_seed100000.mp4) | [100023 · 운반](../artifacts/media/final/T1_failure_seed100023.mp4) |

<a id="t2"></a>

## T2 · 상자 위 그릇을 접시로 옮기기

| 조건 | 성공 횟수 | 성공 영상 | 실패 영상과 단계 |
|---|---:|---|---|
| ① 베이스라인 | 29/50 | [100000 · 성공](../artifacts/media/baseline/T2_success_seed100000.mp4) | [100001 · 파지](../artifacts/media/baseline/T2_failure_seed100001.mp4) |
| ② 비전 인코더 학습 | 41/50 | [100000 · 성공](../artifacts/media/vision/T2_success_seed100000.mp4) | [100001 · 시간 초과](../artifacts/media/vision/T2_failure_seed100001.mp4) |
| ③ TCP 손실 추가 | 29/50 | [100003 · 성공](../artifacts/media/tcp/T2_success_seed100003.mp4) | [100000 · 파지](../artifacts/media/tcp/T2_failure_seed100000.mp4) |
| ④ 최종 모델 | 48/50 | [100000 · 성공](../artifacts/media/final/T2_success_seed100000.mp4) | [100014 · 시간 초과](../artifacts/media/final/T2_failure_seed100014.mp4) |

<a id="t3"></a>

## T3 · 케첩 병을 바구니에 넣기

| 조건 | 성공 횟수 | 성공 영상 | 실패 영상과 단계 |
|---|---:|---|---|
| ① 베이스라인 | 12/50 | [100008 · 성공](../artifacts/media/baseline/T3_success_seed100008.mp4) | [100000 · 파지](../artifacts/media/baseline.mp4) |
| ② 비전 인코더 학습 | 14/50 | [100003 · 성공](../artifacts/media/vision/T3_success_seed100003.mp4) | [100000 · 파지](../artifacts/media/vision/T3_failure_seed100000.mp4) |
| ③ TCP 손실 추가 | 19/50 | [100005 · 성공](../artifacts/media/tcp/T3_success_seed100005.mp4) | [100000 · 파지](../artifacts/media/tcp/T3_failure_seed100000.mp4) |
| ④ 최종 모델 | 35/50 | [100000 · 성공](../artifacts/media/final.mp4) | [100002 · 파지](../artifacts/media/final/T3_failure_seed100002.mp4) |

<a id="t4"></a>

## T4 · 맨 위 서랍 열기

| 조건 | 성공 횟수 | 성공 영상 | 실패 영상과 단계 |
|---|---:|---|---|
| ① 베이스라인 | 30/50 | [100001 · 성공](../artifacts/media/baseline/T4_success_seed100001.mp4) | [100000 · 배치·조작](../artifacts/media/baseline/T4_failure_seed100000.mp4) |
| ② 비전 인코더 학습 | 49/50 | [100000 · 성공](../artifacts/media/vision/T4_success_seed100000.mp4) | [100023 · 배치·조작](../artifacts/media/vision/T4_failure_seed100023.mp4) |
| ③ TCP 손실 추가 | 43/50 | [100000 · 성공](../artifacts/media/tcp/T4_success_seed100000.mp4) | [100004 · 배치·조작](../artifacts/media/tcp/T4_failure_seed100004.mp4) |
| ④ 최종 모델 | 47/50 | [100000 · 성공](../artifacts/media/final/T4_success_seed100000.mp4) | [100009 · 시간 초과](../artifacts/media/final/T4_failure_seed100009.mp4) |

<a id="t5"></a>

## T5 · 전자레인지 문 열기

| 조건 | 성공 횟수 | 성공 영상 | 실패 영상과 단계 |
|---|---:|---|---|
| ① 베이스라인 | 46/50 | [100000 · 성공](../artifacts/media/baseline/T5_success_seed100000.mp4) | [100007 · 배치·조작](../artifacts/media/baseline/T5_failure_seed100007.mp4) |
| ② 비전 인코더 학습 | 45/50 | [100000 · 성공](../artifacts/media/vision/T5_success_seed100000.mp4) | [100008 · 시간 초과](../artifacts/media/vision/T5_failure_seed100008.mp4) |
| ③ TCP 손실 추가 | 46/50 | [100000 · 성공](../artifacts/media/tcp/T5_success_seed100000.mp4) | [100005 · 배치·조작](../artifacts/media/tcp/T5_failure_seed100005.mp4) |
| ④ 최종 모델 | 45/50 | [100000 · 성공](../artifacts/media/final/T5_success_seed100000.mp4) | [100001 · 배치·조작](../artifacts/media/final/T5_failure_seed100001.mp4) |

<a id="t6"></a>

## T6 · 가스레인지 켜기

| 조건 | 성공 횟수 | 성공 영상 | 실패 영상과 단계 |
|---|---:|---|---|
| ① 베이스라인 | 50/50 | [100000 · 성공](../artifacts/media/baseline/T6_success_seed100000.mp4) | 실패 없음 |
| ② 비전 인코더 학습 | 50/50 | [100000 · 성공](../artifacts/media/vision/T6_success_seed100000.mp4) | 실패 없음 |
| ③ TCP 손실 추가 | 50/50 | [100000 · 성공](../artifacts/media/tcp/T6_success_seed100000.mp4) | 실패 없음 |
| ④ 최종 모델 | 50/50 | [100000 · 성공](../artifacts/media/final/T6_success_seed100000.mp4) | 실패 없음 |

<a id="t7"></a>

## T7 · 서랍을 열고 그릇 넣기

| 조건 | 성공 횟수 | 성공 영상 | 실패 영상과 단계 |
|---|---:|---|---|
| ① 베이스라인 | 8/50 | [100005 · 성공](../artifacts/media/baseline/T7_success_seed100005.mp4) | [100000 · 배치·조작](../artifacts/media/baseline/T7_failure_seed100000.mp4) |
| ② 비전 인코더 학습 | 2/50 | [100014 · 성공](../artifacts/media/vision/T7_success_seed100014.mp4) | [100000 · 배치·조작](../artifacts/media/vision/T7_failure_seed100000.mp4) |
| ③ TCP 손실 추가 | 6/50 | [100005 · 성공](../artifacts/media/tcp/T7_success_seed100005.mp4) | [100000 · 파지](../artifacts/media/tcp/T7_failure_seed100000.mp4) |
| ④ 최종 모델 | 10/50 | [100001 · 성공](../artifacts/media/final/T7_success_seed100001.mp4) | [100000 · 배치·조작](../artifacts/media/T7_failure.mp4) |

<a id="t8"></a>

## T8 · 그릇 쌓기

| 조건 | 성공 횟수 | 성공 영상 | 실패 영상과 단계 |
|---|---:|---|---|
| ① 베이스라인 | 40/50 | [100000 · 성공](../artifacts/media/baseline/T8_success_seed100000.mp4) | [100006 · 운반](../artifacts/media/baseline/T8_failure_seed100006.mp4) |
| ② 비전 인코더 학습 | 48/50 | [100000 · 성공](../artifacts/media/vision/T8_success_seed100000.mp4) | [100009 · 파지](../artifacts/media/vision/T8_failure_seed100009.mp4) |
| ③ TCP 손실 추가 | 46/50 | [100001 · 성공](../artifacts/media/tcp/T8_success_seed100001.mp4) | [100000 · 파지](../artifacts/media/tcp/T8_failure_seed100000.mp4) |
| ④ 최종 모델 | 48/50 | [100000 · 성공](../artifacts/media/final/T8_success_seed100000.mp4) | [100011 · 시간 초과](../artifacts/media/final/T8_failure_seed100011.mp4) |

<a id="t9"></a>

## T9 · 그릇을 넣고 아래 서랍 닫기

| 조건 | 성공 횟수 | 성공 영상 | 실패 영상과 단계 |
|---|---:|---|---|
| ① 베이스라인 | 24/50 | [100000 · 성공](../artifacts/media/baseline/T9_success_seed100000.mp4) | [100001 · 파지](../artifacts/media/baseline/T9_failure_seed100001.mp4) |
| ② 비전 인코더 학습 | 20/50 | [100001 · 성공](../artifacts/media/vision/T9_success_seed100001.mp4) | [100000 · 배치·조작](../artifacts/media/vision/T9_failure_seed100000.mp4) |
| ③ TCP 손실 추가 | 28/50 | [100000 · 성공](../artifacts/media/tcp/T9_success_seed100000.mp4) | [100001 · 파지](../artifacts/media/tcp/T9_failure_seed100001.mp4) |
| ④ 최종 모델 | 38/50 | [100000 · 성공](../artifacts/media/final/T9_success_seed100000.mp4) | [100004 · 배치·조작](../artifacts/media/final/T9_failure_seed100004.mp4) |

<a id="t10"></a>

## T10 · 두 물체를 바구니에 넣기

| 조건 | 성공 횟수 | 성공 영상 | 실패 영상과 단계 |
|---|---:|---|---|
| ① 베이스라인 | 12/50 | [100005 · 성공](../artifacts/media/baseline/T10_success_seed100005.mp4) | [100000 · 파지](../artifacts/media/baseline/T10_failure_seed100000.mp4) |
| ② 비전 인코더 학습 | 35/50 | [100001 · 성공](../artifacts/media/vision/T10_success_seed100001.mp4) | [100000 · 파지](../artifacts/media/vision/T10_failure_seed100000.mp4) |
| ③ TCP 손실 추가 | 15/50 | [100002 · 성공](../artifacts/media/tcp/T10_success_seed100002.mp4) | [100000 · 운반](../artifacts/media/tcp/T10_failure_seed100000.mp4) |
| ④ 최종 모델 | 42/50 | [100001 · 성공](../artifacts/media/final/T10_success_seed100001.mp4) | [100000 · 파지](../artifacts/media/final/T10_failure_seed100000.mp4) |
