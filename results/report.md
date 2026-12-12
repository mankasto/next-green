# Project 4 simulation results

Runs in Rounds 1-3 (seeds 0-9): 540; collisions 0, teleports 0, unserved measured vehicles 0.

## Round 1, hypothesis test (beta = 1 vs beta = 0)

- S2: p95 ratio 1.183 [1.111, 1.275] (target <= 0.9), mean ratio 1.156 [1.128, 1.189] (target <= 1.1) -> misses target
- S3: p95 ratio 1.218 [1.127, 1.326] (target <= 0.9), mean ratio 1.129 [1.108, 1.149] (target <= 1.1) -> misses target
- The hypothesis is not supported.

## Round 2, stage-wise AW-PF (beta = 1 vs beta = 0)

Same workload formula, cycle length and green bounds; each stage's green is decided when the stage starts, with every stage weight measured just before its own green.

- S2: p95 ratio 0.998 [0.992, 1.002] (target <= 0.9), mean ratio 1.013 [1.009, 1.017] (target <= 1.1) -> misses target
- S3: p95 ratio 0.987 [0.968, 1.001] (target <= 0.9), mean ratio 1.013 [1.007, 1.018] (target <= 1.1) -> misses target
- Against the same thresholds: missed.

## Round 3, higher demand

The same three patterns with every arrival rate multiplied by a demand factor; the cycle still follows the Webster rule (base 80 s, capped at 120 s). 'Waited longer than one red' is the share of vehicles whose stopped wait exceeds their stage's mean red time, so they were left over by at least one green.

### Demand x1.3 (S1H, S2H, S3H; Webster cycle 102 s)

- S2H: p95 ratio 0.982 [0.951, 1.005] (target <= 0.9), mean ratio 1.014 [1.009, 1.019] (target <= 1.1) -> misses target
- S3H: p95 ratio 0.967 [0.932, 1.000] (target <= 0.9), mean ratio 1.017 [1.009, 1.027] (target <= 1.1) -> misses target
- Against the same thresholds: missed.

### Demand x1.5 (S1HH, S2HH, S3HH; Webster cycle 120 s)

- S2HH: p95 ratio 0.973 [0.950, 0.999] (target <= 0.9), mean ratio 1.011 [1.002, 1.020] (target <= 1.1) -> misses target
- S3HH: p95 ratio 0.904 [0.869, 0.937] (target <= 0.9), mean ratio 1.020 [1.004, 1.035] (target <= 1.1) -> misses target
- Against the same thresholds: missed.

## Round 4, replication on seeds 10-19

| Scenario | Seeds | p95 ratio | Seeds lower | Mean ratio |
|---|---|---|---|---|
| S1HH | 10-19 | 0.973 [0.965, 0.981] | 10/10 | 1.017 [1.007, 1.026] |
| S1HH | all 20 | 0.970 [0.955, 0.983] | 18/20 | 1.013 [1.006, 1.021] |
| S2HH | 10-19 | 0.942 [0.900, 0.980] | 9/10 | 1.006 [0.993, 1.016] |
| S2HH | all 20 | 0.957 [0.931, 0.981] | 16/20 | 1.008 [1.000, 1.015] |
| S3HH | 10-19 | 0.891 [0.820, 0.962] | 8/10 | 1.028 [1.021, 1.035] |
| S3HH | all 20 | 0.898 [0.859, 0.936] | 18/20 | 1.024 [1.015, 1.032] |

- S3HH effect replicated under the rule (p95 interval entirely below 1.00 and mean ratio <= 1.10).
- S2HH: p95 ratio 0.942 [0.900, 0.980] (target <= 0.9), mean ratio 1.006 [0.993, 1.016] (target <= 1.1) -> misses target
- S3HH: p95 ratio 0.891 [0.820, 0.962] (target <= 0.9), mean ratio 1.028 [1.021, 1.035] (target <= 1.1) -> meets target
- Against the same thresholds: missed.

## Cycle-length control (stage-wise beta = 1 / beta = 0)

| Scenario | Demand | Cycle | p95 ratio | Seeds lower | Mean ratio |
|---|---|---|---|---|---|
| S1 | x1.0 | 80 s | 0.998 [0.990, 1.006] | 5/10 | 1.010 |
| S1 | x1.0 | 120 s | 1.000 [0.989, 1.010] | 4/10 | 1.015 |
| S1 | x1.3 | 102 s | 0.979 [0.968, 0.990] | 9/10 | 1.009 |
| S1 | x1.3 | 120 s | 0.987 [0.974, 0.999] | 7/10 | 1.012 |
| S1 | x1.5 | 120 s | 0.967 [0.940, 0.991] | 8/10 | 1.010 |
| S2 | x1.0 | 80 s | 0.998 [0.992, 1.002] | 4/10 | 1.013 |
| S2 | x1.0 | 120 s | 0.992 [0.982, 1.003] | 7/10 | 1.020 |
| S2 | x1.3 | 102 s | 0.982 [0.951, 1.005] | 7/10 | 1.014 |
| S2 | x1.3 | 120 s | 0.974 [0.961, 0.987] | 8/10 | 1.020 |
| S2 | x1.5 | 120 s | 0.973 [0.950, 0.999] | 7/10 | 1.011 |
| S3 | x1.0 | 80 s | 0.987 [0.968, 1.001] | 5/10 | 1.013 |
| S3 | x1.0 | 120 s | 1.012 [1.002, 1.023] | 2/10 | 1.020 |
| S3 | x1.3 | 102 s | 0.967 [0.932, 1.000] | 7/10 | 1.017 |
| S3 | x1.3 | 120 s | 0.976 [0.949, 0.996] | 7/10 | 1.020 |
| S3 | x1.5 | 120 s | 0.904 [0.869, 0.937] | 10/10 | 1.020 |

## Theory against simulation (per-cycle AW-PF, beta = 1 / beta = 0)

| Metric | Scenario | Point queue, own greens | Point queue, SUMO greens | SUMO |
|---|---|---|---|---|
| worst_p95_s | S1 | 1.045 | 1.196 | 1.242 |
| worst_p95_s | S2 | 1.066 | 1.226 | 1.183 |
| worst_p95_s | S3 | 1.029 | 1.146 | 1.218 |
| mean_wait_s | S1 | 1.034 | 1.109 | 1.138 |
| mean_wait_s | S2 | 1.050 | 1.129 | 1.156 |
| mean_wait_s | S3 | 1.040 | 1.091 | 1.129 |

## Means over 10 seeds (95 % bootstrap interval)

### S1

| Method | Mean stopped wait (s) | Worst-movement p95 wait (s) | Maximum lane queue (veh) | Waited longer than one red (%) | Mean insertion delay (s) |
|---|---|---|---|---|---|
| Webster | 24.8 [24.5, 25.2] | 81.4 [74.5, 88.3] | 15.3 [14.3, 16.3] | 1.36 | 0.29 |
| Actuated | 28.7 [28.0, 29.5] | 91.5 [88.2, 95.1] | 18.3 [17.1, 19.6] | 3.51 | 0.29 |
| AW-PF β = 0 | 29.1 [28.0, 30.2] | 101.5 [93.9, 109.0] | 21.0 [19.3, 22.7] | 5.75 | 0.29 |
| AW-PF β = 1 | 33.1 [31.7, 34.5] | 126.1 [115.0, 136.8] | 24.4 [22.2, 26.4] | 9.97 | 0.29 |
| AW-PF β = 2 | 35.7 [34.5, 36.8] | 139.8 [130.5, 148.4] | 26.3 [24.3, 28.0] | 12.69 | 0.29 |
| Stage-wise β = 0 | 24.1 [23.8, 24.3] | 66.6 [65.8, 67.4] | 15.0 [14.1, 15.9] | 1.18 | 0.29 |
| Stage-wise β = 1 | 24.3 [24.1, 24.6] | 66.5 [65.3, 67.7] | 15.5 [14.5, 16.6] | 1.40 | 0.29 |
| Stage-wise β = 2 | 24.6 [24.4, 24.8] | 67.1 [65.6, 68.4] | 15.7 [14.6, 17.1] | 1.68 | 0.29 |

Most frequent worst movement: Webster S_L, Actuated W_L, AW-PF β = 0 E_R, AW-PF β = 1 E_R, AW-PF β = 2 E_R, Stage-wise β = 0 E_L, Stage-wise β = 1 E_L, Stage-wise β = 2 E_L

### S2

| Method | Mean stopped wait (s) | Worst-movement p95 wait (s) | Maximum lane queue (veh) | Waited longer than one red (%) | Mean insertion delay (s) |
|---|---|---|---|---|---|
| Webster | 24.4 [23.8, 25.0] | 86.3 [74.0, 101.1] | 17.3 [15.8, 19.1] | 1.68 | 0.30 |
| Actuated | 27.8 [27.1, 28.5] | 94.7 [89.8, 99.8] | 19.0 [18.0, 20.2] | 3.30 | 0.30 |
| AW-PF β = 0 | 30.4 [28.8, 32.1] | 98.6 [83.4, 115.6] | 26.3 [23.4, 29.5] | 6.91 | 0.30 |
| AW-PF β = 1 | 35.2 [33.4, 37.1] | 116.7 [104.3, 130.1] | 31.3 [28.6, 34.0] | 12.18 | 0.30 |
| AW-PF β = 2 | 40.1 [38.7, 41.7] | 136.3 [129.6, 143.0] | 34.6 [32.3, 36.8] | 18.29 | 0.30 |
| Stage-wise β = 0 | 23.8 [23.6, 24.1] | 66.2 [65.9, 66.6] | 17.1 [15.8, 18.4] | 0.98 | 0.30 |
| Stage-wise β = 1 | 24.2 [23.9, 24.5] | 66.1 [65.6, 66.6] | 17.5 [16.1, 19.0] | 1.25 | 0.30 |
| Stage-wise β = 2 | 24.4 [24.2, 24.7] | 65.9 [65.4, 66.3] | 17.5 [16.1, 19.0] | 1.42 | 0.30 |

Most frequent worst movement: Webster S_L, Actuated N_L, AW-PF β = 0 E_R, AW-PF β = 1 E_R, AW-PF β = 2 W_R, Stage-wise β = 0 N_L, Stage-wise β = 1 S_L, Stage-wise β = 2 S_L

### S3

| Method | Mean stopped wait (s) | Worst-movement p95 wait (s) | Maximum lane queue (veh) | Waited longer than one red (%) | Mean insertion delay (s) |
|---|---|---|---|---|---|
| Webster | 34.1 [32.4, 35.9] | 161.3 [139.1, 184.8] | 26.7 [23.6, 29.8] | 10.70 | 0.30 |
| Actuated | 27.6 [27.1, 28.2] | 100.3 [96.7, 104.2] | 20.6 [19.2, 22.1] | 3.81 | 0.30 |
| AW-PF β = 0 | 26.6 [26.2, 27.1] | 100.5 [88.2, 112.8] | 22.9 [19.8, 26.4] | 3.91 | 0.30 |
| AW-PF β = 1 | 30.0 [29.4, 30.6] | 122.3 [113.5, 131.3] | 26.5 [23.6, 29.7] | 7.38 | 0.30 |
| AW-PF β = 2 | 33.2 [32.2, 34.3] | 143.2 [136.1, 149.2] | 30.2 [27.7, 32.8] | 10.59 | 0.30 |
| Stage-wise β = 0 | 23.5 [23.2, 23.9] | 68.3 [66.7, 70.3] | 16.9 [16.0, 17.9] | 1.48 | 0.30 |
| Stage-wise β = 1 | 23.8 [23.5, 24.2] | 67.4 [65.9, 69.4] | 17.3 [16.3, 18.4] | 1.60 | 0.30 |
| Stage-wise β = 2 | 24.2 [23.8, 24.6] | 68.1 [66.4, 70.2] | 17.8 [16.8, 18.9] | 1.72 | 0.30 |

Most frequent worst movement: Webster N_L_second, Actuated E_L_second, AW-PF β = 0 W_R_first, AW-PF β = 1 W_R_first, AW-PF β = 2 W_R_first, Stage-wise β = 0 E_L_second, Stage-wise β = 1 E_L_second, Stage-wise β = 2 E_L_second

### S1H

| Method | Mean stopped wait (s) | Worst-movement p95 wait (s) | Maximum lane queue (veh) | Waited longer than one red (%) | Mean insertion delay (s) |
|---|---|---|---|---|---|
| Webster | 38.6 [36.9, 40.5] | 151.4 [126.4, 184.9] | 27.0 [24.2, 30.2] | 5.66 | 0.31 |
| Actuated | 49.3 [48.0, 50.6] | 144.4 [141.8, 147.3] | 31.5 [30.0, 33.1] | 3.20 | 0.31 |
| Stage-wise β = 0 | 34.6 [33.8, 35.4] | 88.7 [87.2, 90.2] | 24.0 [22.7, 25.2] | 2.96 | 0.31 |
| Stage-wise β = 1 | 34.9 [34.1, 35.7] | 86.8 [85.1, 88.7] | 24.1 [23.0, 25.1] | 3.09 | 0.31 |
| Stage-wise β = 2 | 35.4 [34.6, 36.3] | 87.7 [85.8, 89.8] | 24.5 [23.1, 25.8] | 3.57 | 0.31 |

Most frequent worst movement: Webster E_L, Actuated E_L, Stage-wise β = 0 W_L, Stage-wise β = 1 E_L, Stage-wise β = 2 E_L

### S2H

| Method | Mean stopped wait (s) | Worst-movement p95 wait (s) | Maximum lane queue (veh) | Waited longer than one red (%) | Mean insertion delay (s) |
|---|---|---|---|---|---|
| Webster | 35.7 [34.2, 37.2] | 188.3 [153.8, 244.7] | 29.1 [25.8, 33.8] | 4.89 | 0.33 |
| Actuated | 42.8 [41.8, 43.8] | 132.7 [128.9, 136.2] | 33.4 [31.3, 35.9] | 3.04 | 0.33 |
| Stage-wise β = 0 | 32.9 [32.0, 33.8] | 89.3 [87.4, 92.3] | 28.1 [26.9, 29.5] | 2.78 | 0.33 |
| Stage-wise β = 1 | 33.4 [32.4, 34.3] | 87.7 [86.6, 88.8] | 29.7 [28.2, 31.2] | 3.07 | 0.33 |
| Stage-wise β = 2 | 33.8 [32.8, 34.8] | 86.9 [86.0, 87.9] | 30.0 [28.4, 31.7] | 3.48 | 0.33 |

Most frequent worst movement: Webster N_L, Actuated N_L, Stage-wise β = 0 S_L, Stage-wise β = 1 S_L, Stage-wise β = 2 S_L

### S3H

| Method | Mean stopped wait (s) | Worst-movement p95 wait (s) | Maximum lane queue (veh) | Waited longer than one red (%) | Mean insertion delay (s) |
|---|---|---|---|---|---|
| Webster | 94.3 [90.1, 98.2] | 390.8 [367.2, 414.4] | 60.6 [60.0, 61.6] | 43.23 | 0.32 |
| Actuated | 43.2 [42.1, 44.3] | 134.7 [130.6, 138.6] | 31.9 [30.2, 33.8] | 3.09 | 0.32 |
| Stage-wise β = 0 | 34.1 [33.4, 34.8] | 96.3 [92.6, 100.3] | 27.7 [25.7, 29.6] | 3.92 | 0.32 |
| Stage-wise β = 1 | 34.7 [33.9, 35.5] | 93.2 [90.4, 96.1] | 28.3 [26.3, 30.6] | 3.92 | 0.32 |
| Stage-wise β = 2 | 35.2 [34.4, 35.9] | 92.9 [90.8, 95.0] | 28.5 [26.5, 30.7] | 4.14 | 0.32 |

Most frequent worst movement: Webster N_L_second, Actuated S_L_first, Stage-wise β = 0 E_L_second, Stage-wise β = 1 E_L_second, Stage-wise β = 2 W_L_second

### S1HH

| Method | Mean stopped wait (s) | Worst-movement p95 wait (s) | Maximum lane queue (veh) | Waited longer than one red (%) | Mean insertion delay (s) |
|---|---|---|---|---|---|
| Webster | 55.9 [53.0, 58.9] | 183.8 [176.9, 191.2] | 41.5 [37.0, 45.9] | 14.07 | 0.32 |
| Actuated | 64.3 [62.6, 66.2] | 164.6 [158.5, 172.4] | 42.2 [38.9, 46.0] | 2.60 | 0.32 |
| Stage-wise β = 0 | 51.1 [48.3, 54.2] | 127.5 [118.9, 137.1] | 34.7 [32.6, 37.2] | 10.41 | 0.32 |
| Stage-wise β = 1 | 51.6 [49.2, 54.3] | 123.2 [115.0, 132.7] | 35.1 [33.0, 37.7] | 10.95 | 0.32 |
| Stage-wise β = 2 | 52.7 [50.1, 55.7] | 125.3 [117.2, 135.5] | 35.7 [33.2, 38.4] | 12.16 | 0.32 |

Most frequent worst movement: Webster N_L, Actuated W_L, Stage-wise β = 0 N_L, Stage-wise β = 1 W_L, Stage-wise β = 2 W_L

### S2HH

| Method | Mean stopped wait (s) | Worst-movement p95 wait (s) | Maximum lane queue (veh) | Waited longer than one red (%) | Mean insertion delay (s) |
|---|---|---|---|---|---|
| Webster | 52.4 [48.9, 56.5] | 210.3 [184.5, 241.2] | 43.9 [39.4, 48.6] | 12.28 | 0.34 |
| Actuated | 75.1 [68.8, 82.0] | 241.7 [204.5, 280.8] | 80.2 [67.2, 92.9] | 16.40 | 0.34 |
| Stage-wise β = 0 | 47.7 [44.9, 51.1] | 125.2 [114.2, 139.1] | 42.6 [38.6, 46.9] | 9.43 | 0.34 |
| Stage-wise β = 1 | 48.2 [45.4, 51.6] | 121.9 [111.6, 134.2] | 43.9 [39.8, 48.1] | 9.95 | 0.34 |
| Stage-wise β = 2 | 48.9 [45.9, 52.3] | 120.8 [110.6, 132.8] | 44.5 [40.2, 49.0] | 10.74 | 0.34 |

Most frequent worst movement: Webster N_R, Actuated E_R, Stage-wise β = 0 N_L, Stage-wise β = 1 N_L, Stage-wise β = 2 S_L

### S3HH

| Method | Mean stopped wait (s) | Worst-movement p95 wait (s) | Maximum lane queue (veh) | Waited longer than one red (%) | Mean insertion delay (s) |
|---|---|---|---|---|---|
| Webster | 176.0 [165.6, 187.3] | 530.7 [491.8, 577.7] | 74.5 [73.3, 76.4] | 65.43 | 2.91 |
| Actuated | 73.1 [67.6, 79.4] | 232.9 [207.8, 259.2] | 73.1 [65.6, 80.1] | 12.45 | 0.34 |
| Stage-wise β = 0 | 50.1 [48.0, 52.2] | 154.8 [138.6, 173.1] | 42.3 [39.2, 45.1] | 11.55 | 0.34 |
| Stage-wise β = 1 | 51.1 [48.8, 53.6] | 139.9 [126.4, 153.8] | 44.0 [40.4, 47.5] | 12.48 | 0.34 |
| Stage-wise β = 2 | 52.4 [49.6, 55.5] | 142.7 [129.7, 157.2] | 45.0 [41.2, 48.5] | 13.63 | 0.34 |

Most frequent worst movement: Webster E_L_first, Actuated N_R_second, Stage-wise β = 0 W_L_second, Stage-wise β = 1 W_L_second, Stage-wise β = 2 W_L_second

## Python point-queue model (same demand and allocator, no car-following)

| Scenario | p95 ratio beta1/beta0 | mean ratio beta1/beta0 | AW-PF beta0 p95 (s) | Webster p95 (s) |
|---|---|---|---|---|
| S1 | 1.045 | 1.034 | 89.3 | 110.8 |
| S2 | 1.066 | 1.050 | 82.4 | 109.3 |
| S3 | 1.029 | 1.040 | 91.1 | 206.6 |

Waits in this model are total queueing delay at the stop line, so absolute values are not comparable with SUMO stopped time; the direction of the beta effect is.

## Ratios (point [95 % interval], seeds where the first method is lower)

| Scenario | Comparison | Metric | Ratio | Seeds lower |
|---|---|---|---|---|
| S1 | awpf_beta1 / awpf_beta0 | worst_p95_s | 1.242 [1.178, 1.310] | 0/10 |
| S1 | awpf_beta1 / awpf_beta0 | mean_wait_s | 1.138 [1.123, 1.153] | 0/10 |
| S1 | awpf_beta1 / awpf_beta0 | max_queue_veh | 1.162 [1.119, 1.215] | 0/10 |
| S1 | awpf_beta1 / awpf_beta0 | worst_p95_with_delay_s | 1.243 [1.177, 1.312] | 0/10 |
| S1 | awpf_beta1 / awpf_beta0 | mean_wait_with_delay_s | 1.137 [1.121, 1.151] | 0/10 |
| S1 | awpf_beta2 / awpf_beta0 | worst_p95_s | 1.377 [1.299, 1.464] | 0/10 |
| S1 | awpf_beta2 / awpf_beta0 | mean_wait_s | 1.229 [1.200, 1.262] | 0/10 |
| S1 | awpf_beta2 / awpf_beta0 | max_queue_veh | 1.252 [1.193, 1.322] | 0/10 |
| S1 | awpf_beta2 / awpf_beta0 | worst_p95_with_delay_s | 1.375 [1.299, 1.463] | 0/10 |
| S1 | awpf_beta2 / awpf_beta0 | mean_wait_with_delay_s | 1.226 [1.198, 1.259] | 0/10 |
| S1 | awpf_beta1 / webster | worst_p95_s | 1.550 [1.343, 1.784] | 0/10 |
| S1 | awpf_beta1 / webster | mean_wait_s | 1.334 [1.287, 1.387] | 0/10 |
| S1 | awpf_beta1 / webster | max_queue_veh | 1.595 [1.471, 1.726] | 0/10 |
| S1 | awpf_beta1 / webster | worst_p95_with_delay_s | 1.551 [1.343, 1.785] | 0/10 |
| S1 | awpf_beta1 / webster | mean_wait_with_delay_s | 1.330 [1.284, 1.383] | 0/10 |
| S1 | awpf_beta1 / actuated | worst_p95_s | 1.378 [1.286, 1.470] | 0/10 |
| S1 | awpf_beta1 / actuated | mean_wait_s | 1.153 [1.117, 1.198] | 0/10 |
| S1 | awpf_beta1 / actuated | max_queue_veh | 1.333 [1.210, 1.460] | 0/10 |
| S1 | awpf_beta1 / actuated | worst_p95_with_delay_s | 1.379 [1.287, 1.474] | 0/10 |
| S1 | awpf_beta1 / actuated | mean_wait_with_delay_s | 1.151 [1.116, 1.196] | 0/10 |
| S1 | awpf_beta0 / webster | worst_p95_s | 1.248 [1.084, 1.430] | 3/10 |
| S1 | awpf_beta0 / webster | mean_wait_s | 1.172 [1.136, 1.212] | 0/10 |
| S1 | awpf_beta0 / webster | max_queue_veh | 1.373 [1.279, 1.476] | 0/10 |
| S1 | awpf_beta0 / webster | worst_p95_with_delay_s | 1.248 [1.085, 1.429] | 3/10 |
| S1 | awpf_beta0 / webster | mean_wait_with_delay_s | 1.170 [1.135, 1.209] | 0/10 |
| S1 | awpf_stage_beta1 / awpf_stage_beta0 | worst_p95_s | 0.998 [0.990, 1.006] | 5/10 |
| S1 | awpf_stage_beta1 / awpf_stage_beta0 | mean_wait_s | 1.010 [1.008, 1.013] | 0/10 |
| S1 | awpf_stage_beta1 / awpf_stage_beta0 | max_queue_veh | 1.033 [1.000, 1.072] | 1/10 |
| S1 | awpf_stage_beta1 / awpf_stage_beta0 | worst_p95_with_delay_s | 0.997 [0.990, 1.005] | 6/10 |
| S1 | awpf_stage_beta1 / awpf_stage_beta0 | mean_wait_with_delay_s | 1.010 [1.007, 1.013] | 0/10 |
| S1 | awpf_stage_beta2 / awpf_stage_beta0 | worst_p95_s | 1.007 [0.996, 1.018] | 4/10 |
| S1 | awpf_stage_beta2 / awpf_stage_beta0 | mean_wait_s | 1.021 [1.017, 1.026] | 0/10 |
| S1 | awpf_stage_beta2 / awpf_stage_beta0 | max_queue_veh | 1.047 [0.994, 1.105] | 2/10 |
| S1 | awpf_stage_beta2 / awpf_stage_beta0 | worst_p95_with_delay_s | 1.006 [0.994, 1.017] | 4/10 |
| S1 | awpf_stage_beta2 / awpf_stage_beta0 | mean_wait_with_delay_s | 1.021 [1.017, 1.025] | 0/10 |
| S1 | awpf_stage_beta0 / awpf_beta0 | worst_p95_s | 0.656 [0.609, 0.711] | 10/10 |
| S1 | awpf_stage_beta0 / awpf_beta0 | mean_wait_s | 0.829 [0.801, 0.855] | 10/10 |
| S1 | awpf_stage_beta0 / awpf_beta0 | max_queue_veh | 0.714 [0.639, 0.799] | 10/10 |
| S1 | awpf_stage_beta0 / awpf_beta0 | worst_p95_with_delay_s | 0.657 [0.610, 0.712] | 10/10 |
| S1 | awpf_stage_beta0 / awpf_beta0 | mean_wait_with_delay_s | 0.830 [0.803, 0.856] | 10/10 |
| S1 | awpf_stage_beta0 / webster | worst_p95_s | 0.818 [0.758, 0.890] | 9/10 |
| S1 | awpf_stage_beta0 / webster | mean_wait_s | 0.971 [0.962, 0.979] | 10/10 |
| S1 | awpf_stage_beta0 / webster | max_queue_veh | 0.980 [0.920, 1.035] | 3/10 |
| S1 | awpf_stage_beta0 / webster | worst_p95_with_delay_s | 0.820 [0.759, 0.892] | 10/10 |
| S1 | awpf_stage_beta0 / webster | mean_wait_with_delay_s | 0.971 [0.963, 0.980] | 10/10 |
| S1 | awpf_stage_beta1 / webster | worst_p95_s | 0.817 [0.756, 0.888] | 9/10 |
| S1 | awpf_stage_beta1 / webster | mean_wait_s | 0.981 [0.971, 0.991] | 9/10 |
| S1 | awpf_stage_beta1 / webster | max_queue_veh | 1.013 [0.932, 1.097] | 3/10 |
| S1 | awpf_stage_beta1 / webster | worst_p95_with_delay_s | 0.818 [0.758, 0.888] | 10/10 |
| S1 | awpf_stage_beta1 / webster | mean_wait_with_delay_s | 0.981 [0.971, 0.991] | 9/10 |
| S1 | awpf_stage_beta1 / actuated | worst_p95_s | 0.726 [0.701, 0.751] | 10/10 |
| S1 | awpf_stage_beta1 / actuated | mean_wait_s | 0.848 [0.828, 0.868] | 10/10 |
| S1 | awpf_stage_beta1 / actuated | max_queue_veh | 0.847 [0.766, 0.936] | 8/10 |
| S1 | awpf_stage_beta1 / actuated | worst_p95_with_delay_s | 0.727 [0.701, 0.752] | 10/10 |
| S1 | awpf_stage_beta1 / actuated | mean_wait_with_delay_s | 0.849 [0.830, 0.870] | 10/10 |
| S2 | awpf_beta1 / awpf_beta0 | worst_p95_s | 1.183 [1.111, 1.275] | 0/10 |
| S2 | awpf_beta1 / awpf_beta0 | mean_wait_s | 1.156 [1.128, 1.189] | 0/10 |
| S2 | awpf_beta1 / awpf_beta0 | max_queue_veh | 1.190 [1.100, 1.323] | 0/10 |
| S2 | awpf_beta1 / awpf_beta0 | worst_p95_with_delay_s | 1.181 [1.108, 1.273] | 0/10 |
| S2 | awpf_beta1 / awpf_beta0 | mean_wait_with_delay_s | 1.155 [1.127, 1.188] | 0/10 |
| S2 | awpf_beta2 / awpf_beta0 | worst_p95_s | 1.382 [1.230, 1.576] | 0/10 |
| S2 | awpf_beta2 / awpf_beta0 | mean_wait_s | 1.319 [1.263, 1.376] | 0/10 |
| S2 | awpf_beta2 / awpf_beta0 | max_queue_veh | 1.316 [1.187, 1.482] | 0/10 |
| S2 | awpf_beta2 / awpf_beta0 | worst_p95_with_delay_s | 1.379 [1.227, 1.572] | 0/10 |
| S2 | awpf_beta2 / awpf_beta0 | mean_wait_with_delay_s | 1.316 [1.261, 1.372] | 0/10 |
| S2 | awpf_beta1 / webster | worst_p95_s | 1.352 [1.229, 1.455] | 0/10 |
| S2 | awpf_beta1 / webster | mean_wait_s | 1.442 [1.398, 1.502] | 0/10 |
| S2 | awpf_beta1 / webster | max_queue_veh | 1.809 [1.632, 2.012] | 0/10 |
| S2 | awpf_beta1 / webster | worst_p95_with_delay_s | 1.351 [1.230, 1.453] | 0/10 |
| S2 | awpf_beta1 / webster | mean_wait_with_delay_s | 1.437 [1.393, 1.496] | 0/10 |
| S2 | awpf_beta1 / actuated | worst_p95_s | 1.232 [1.147, 1.318] | 0/10 |
| S2 | awpf_beta1 / actuated | mean_wait_s | 1.266 [1.219, 1.321] | 0/10 |
| S2 | awpf_beta1 / actuated | max_queue_veh | 1.647 [1.485, 1.819] | 0/10 |
| S2 | awpf_beta1 / actuated | worst_p95_with_delay_s | 1.231 [1.147, 1.318] | 0/10 |
| S2 | awpf_beta1 / actuated | mean_wait_with_delay_s | 1.263 [1.217, 1.317] | 0/10 |
| S2 | awpf_beta0 / webster | worst_p95_s | 1.142 [1.019, 1.261] | 2/10 |
| S2 | awpf_beta0 / webster | mean_wait_s | 1.247 [1.207, 1.286] | 0/10 |
| S2 | awpf_beta0 / webster | max_queue_veh | 1.520 [1.383, 1.698] | 0/10 |
| S2 | awpf_beta0 / webster | worst_p95_with_delay_s | 1.144 [1.019, 1.264] | 2/10 |
| S2 | awpf_beta0 / webster | mean_wait_with_delay_s | 1.244 [1.204, 1.283] | 0/10 |
| S2 | awpf_stage_beta1 / awpf_stage_beta0 | worst_p95_s | 0.998 [0.992, 1.002] | 4/10 |
| S2 | awpf_stage_beta1 / awpf_stage_beta0 | mean_wait_s | 1.013 [1.009, 1.017] | 0/10 |
| S2 | awpf_stage_beta1 / awpf_stage_beta0 | max_queue_veh | 1.023 [1.000, 1.049] | 0/10 |
| S2 | awpf_stage_beta1 / awpf_stage_beta0 | worst_p95_with_delay_s | 0.998 [0.992, 1.003] | 4/10 |
| S2 | awpf_stage_beta1 / awpf_stage_beta0 | mean_wait_with_delay_s | 1.013 [1.009, 1.017] | 0/10 |
| S2 | awpf_stage_beta2 / awpf_stage_beta0 | worst_p95_s | 0.995 [0.990, 0.999] | 7/10 |
| S2 | awpf_stage_beta2 / awpf_stage_beta0 | mean_wait_s | 1.025 [1.019, 1.031] | 0/10 |
| S2 | awpf_stage_beta2 / awpf_stage_beta0 | max_queue_veh | 1.023 [1.000, 1.049] | 0/10 |
| S2 | awpf_stage_beta2 / awpf_stage_beta0 | worst_p95_with_delay_s | 0.995 [0.991, 0.998] | 7/10 |
| S2 | awpf_stage_beta2 / awpf_stage_beta0 | mean_wait_with_delay_s | 1.024 [1.018, 1.030] | 0/10 |
| S2 | awpf_stage_beta0 / awpf_beta0 | worst_p95_s | 0.671 [0.572, 0.794] | 9/10 |
| S2 | awpf_stage_beta0 / awpf_beta0 | mean_wait_s | 0.784 [0.750, 0.822] | 10/10 |
| S2 | awpf_stage_beta0 / awpf_beta0 | max_queue_veh | 0.650 [0.581, 0.722] | 10/10 |
| S2 | awpf_stage_beta0 / awpf_beta0 | worst_p95_with_delay_s | 0.671 [0.572, 0.793] | 9/10 |
| S2 | awpf_stage_beta0 / awpf_beta0 | mean_wait_with_delay_s | 0.786 [0.752, 0.824] | 10/10 |
| S2 | awpf_stage_beta0 / webster | worst_p95_s | 0.767 [0.655, 0.895] | 9/10 |
| S2 | awpf_stage_beta0 / webster | mean_wait_s | 0.978 [0.961, 0.997] | 7/10 |
| S2 | awpf_stage_beta0 / webster | max_queue_veh | 0.988 [0.919, 1.053] | 2/10 |
| S2 | awpf_stage_beta0 / webster | worst_p95_with_delay_s | 0.768 [0.655, 0.895] | 9/10 |
| S2 | awpf_stage_beta0 / webster | mean_wait_with_delay_s | 0.978 [0.961, 0.997] | 7/10 |
| S2 | awpf_stage_beta1 / webster | worst_p95_s | 0.765 [0.655, 0.892] | 10/10 |
| S2 | awpf_stage_beta1 / webster | mean_wait_s | 0.991 [0.974, 1.009] | 6/10 |
| S2 | awpf_stage_beta1 / webster | max_queue_veh | 1.012 [0.947, 1.073] | 2/10 |
| S2 | awpf_stage_beta1 / webster | worst_p95_with_delay_s | 0.766 [0.656, 0.892] | 10/10 |
| S2 | awpf_stage_beta1 / webster | mean_wait_with_delay_s | 0.991 [0.974, 1.009] | 6/10 |
| S2 | awpf_stage_beta1 / actuated | worst_p95_s | 0.697 [0.662, 0.736] | 10/10 |
| S2 | awpf_stage_beta1 / actuated | mean_wait_s | 0.870 [0.852, 0.887] | 10/10 |
| S2 | awpf_stage_beta1 / actuated | max_queue_veh | 0.921 [0.825, 1.016] | 7/10 |
| S2 | awpf_stage_beta1 / actuated | worst_p95_with_delay_s | 0.698 [0.662, 0.737] | 10/10 |
| S2 | awpf_stage_beta1 / actuated | mean_wait_with_delay_s | 0.871 [0.854, 0.888] | 10/10 |
| S3 | awpf_beta1 / awpf_beta0 | worst_p95_s | 1.218 [1.127, 1.326] | 0/10 |
| S3 | awpf_beta1 / awpf_beta0 | mean_wait_s | 1.129 [1.108, 1.149] | 0/10 |
| S3 | awpf_beta1 / awpf_beta0 | max_queue_veh | 1.157 [1.109, 1.211] | 0/10 |
| S3 | awpf_beta1 / awpf_beta0 | worst_p95_with_delay_s | 1.218 [1.127, 1.327] | 0/10 |
| S3 | awpf_beta1 / awpf_beta0 | mean_wait_with_delay_s | 1.127 [1.107, 1.148] | 0/10 |
| S3 | awpf_beta2 / awpf_beta0 | worst_p95_s | 1.425 [1.251, 1.647] | 0/10 |
| S3 | awpf_beta2 / awpf_beta0 | mean_wait_s | 1.246 [1.210, 1.284] | 0/10 |
| S3 | awpf_beta2 / awpf_beta0 | max_queue_veh | 1.319 [1.210, 1.443] | 0/10 |
| S3 | awpf_beta2 / awpf_beta0 | worst_p95_with_delay_s | 1.424 [1.251, 1.645] | 0/10 |
| S3 | awpf_beta2 / awpf_beta0 | mean_wait_with_delay_s | 1.244 [1.208, 1.281] | 0/10 |
| S3 | awpf_beta1 / webster | worst_p95_s | 0.759 [0.635, 0.909] | 8/10 |
| S3 | awpf_beta1 / webster | mean_wait_s | 0.880 [0.842, 0.920] | 10/10 |
| S3 | awpf_beta1 / webster | max_queue_veh | 0.993 [0.913, 1.070] | 4/10 |
| S3 | awpf_beta1 / webster | worst_p95_with_delay_s | 0.758 [0.636, 0.908] | 8/10 |
| S3 | awpf_beta1 / webster | mean_wait_with_delay_s | 0.881 [0.843, 0.921] | 10/10 |
| S3 | awpf_beta1 / actuated | worst_p95_s | 1.220 [1.120, 1.329] | 1/10 |
| S3 | awpf_beta1 / actuated | mean_wait_s | 1.087 [1.066, 1.107] | 0/10 |
| S3 | awpf_beta1 / actuated | max_queue_veh | 1.286 [1.126, 1.495] | 1/10 |
| S3 | awpf_beta1 / actuated | worst_p95_with_delay_s | 1.219 [1.119, 1.327] | 1/10 |
| S3 | awpf_beta1 / actuated | mean_wait_with_delay_s | 1.086 [1.065, 1.106] | 0/10 |
| S3 | awpf_beta0 / webster | worst_p95_s | 0.623 [0.496, 0.761] | 10/10 |
| S3 | awpf_beta0 / webster | mean_wait_s | 0.780 [0.748, 0.815] | 10/10 |
| S3 | awpf_beta0 / webster | max_queue_veh | 0.858 [0.758, 0.956] | 8/10 |
| S3 | awpf_beta0 / webster | worst_p95_with_delay_s | 0.623 [0.496, 0.760] | 10/10 |
| S3 | awpf_beta0 / webster | mean_wait_with_delay_s | 0.781 [0.750, 0.817] | 10/10 |
| S3 | awpf_stage_beta1 / awpf_stage_beta0 | worst_p95_s | 0.987 [0.968, 1.001] | 5/10 |
| S3 | awpf_stage_beta1 / awpf_stage_beta0 | mean_wait_s | 1.013 [1.007, 1.018] | 1/10 |
| S3 | awpf_stage_beta1 / awpf_stage_beta0 | max_queue_veh | 1.024 [1.006, 1.041] | 0/10 |
| S3 | awpf_stage_beta1 / awpf_stage_beta0 | worst_p95_with_delay_s | 0.986 [0.968, 1.001] | 4/10 |
| S3 | awpf_stage_beta1 / awpf_stage_beta0 | mean_wait_with_delay_s | 1.012 [1.007, 1.018] | 1/10 |
| S3 | awpf_stage_beta2 / awpf_stage_beta0 | worst_p95_s | 0.996 [0.976, 1.015] | 5/10 |
| S3 | awpf_stage_beta2 / awpf_stage_beta0 | mean_wait_s | 1.028 [1.019, 1.035] | 0/10 |
| S3 | awpf_stage_beta2 / awpf_stage_beta0 | max_queue_veh | 1.053 [1.029, 1.081] | 0/10 |
| S3 | awpf_stage_beta2 / awpf_stage_beta0 | worst_p95_with_delay_s | 0.996 [0.975, 1.015] | 4/10 |
| S3 | awpf_stage_beta2 / awpf_stage_beta0 | mean_wait_with_delay_s | 1.027 [1.019, 1.035] | 0/10 |
| S3 | awpf_stage_beta0 / awpf_beta0 | worst_p95_s | 0.680 [0.604, 0.774] | 10/10 |
| S3 | awpf_stage_beta0 / awpf_beta0 | mean_wait_s | 0.884 [0.869, 0.900] | 10/10 |
| S3 | awpf_stage_beta0 / awpf_beta0 | max_queue_veh | 0.738 [0.652, 0.848] | 9/10 |
| S3 | awpf_stage_beta0 / awpf_beta0 | worst_p95_with_delay_s | 0.682 [0.607, 0.775] | 10/10 |
| S3 | awpf_stage_beta0 / awpf_beta0 | mean_wait_with_delay_s | 0.886 [0.871, 0.901] | 10/10 |
| S3 | awpf_stage_beta0 / webster | worst_p95_s | 0.424 [0.364, 0.496] | 10/10 |
| S3 | awpf_stage_beta0 / webster | mean_wait_s | 0.689 [0.659, 0.723] | 10/10 |
| S3 | awpf_stage_beta0 / webster | max_queue_veh | 0.633 [0.575, 0.702] | 10/10 |
| S3 | awpf_stage_beta0 / webster | worst_p95_with_delay_s | 0.425 [0.365, 0.497] | 10/10 |
| S3 | awpf_stage_beta0 / webster | mean_wait_with_delay_s | 0.692 [0.661, 0.725] | 10/10 |
| S3 | awpf_stage_beta1 / webster | worst_p95_s | 0.418 [0.362, 0.485] | 10/10 |
| S3 | awpf_stage_beta1 / webster | mean_wait_s | 0.698 [0.666, 0.733] | 10/10 |
| S3 | awpf_stage_beta1 / webster | max_queue_veh | 0.648 [0.589, 0.716] | 10/10 |
| S3 | awpf_stage_beta1 / webster | worst_p95_with_delay_s | 0.419 [0.364, 0.485] | 10/10 |
| S3 | awpf_stage_beta1 / webster | mean_wait_with_delay_s | 0.701 [0.669, 0.736] | 10/10 |
| S3 | awpf_stage_beta1 / actuated | worst_p95_s | 0.673 [0.643, 0.704] | 10/10 |
| S3 | awpf_stage_beta1 / actuated | mean_wait_s | 0.862 [0.849, 0.876] | 10/10 |
| S3 | awpf_stage_beta1 / actuated | max_queue_veh | 0.840 [0.785, 0.902] | 9/10 |
| S3 | awpf_stage_beta1 / actuated | worst_p95_with_delay_s | 0.674 [0.645, 0.705] | 10/10 |
| S3 | awpf_stage_beta1 / actuated | mean_wait_with_delay_s | 0.864 [0.851, 0.878] | 10/10 |
| S1H | awpf_stage_beta1 / awpf_stage_beta0 | worst_p95_s | 0.979 [0.968, 0.990] | 9/10 |
| S1H | awpf_stage_beta1 / awpf_stage_beta0 | mean_wait_s | 1.009 [1.005, 1.012] | 1/10 |
| S1H | awpf_stage_beta1 / awpf_stage_beta0 | max_queue_veh | 1.004 [0.976, 1.034] | 3/10 |
| S1H | awpf_stage_beta1 / awpf_stage_beta0 | worst_p95_with_delay_s | 0.979 [0.968, 0.990] | 9/10 |
| S1H | awpf_stage_beta1 / awpf_stage_beta0 | mean_wait_with_delay_s | 1.009 [1.005, 1.012] | 1/10 |
| S1H | awpf_stage_beta2 / awpf_stage_beta0 | worst_p95_s | 0.989 [0.974, 1.002] | 7/10 |
| S1H | awpf_stage_beta2 / awpf_stage_beta0 | mean_wait_s | 1.023 [1.017, 1.029] | 0/10 |
| S1H | awpf_stage_beta2 / awpf_stage_beta0 | max_queue_veh | 1.021 [0.959, 1.081] | 3/10 |
| S1H | awpf_stage_beta2 / awpf_stage_beta0 | worst_p95_with_delay_s | 0.990 [0.975, 1.002] | 7/10 |
| S1H | awpf_stage_beta2 / awpf_stage_beta0 | mean_wait_with_delay_s | 1.023 [1.016, 1.028] | 0/10 |
| S1H | awpf_stage_beta0 / webster | worst_p95_s | 0.586 [0.480, 0.698] | 10/10 |
| S1H | awpf_stage_beta0 / webster | mean_wait_s | 0.898 [0.866, 0.922] | 10/10 |
| S1H | awpf_stage_beta0 / webster | max_queue_veh | 0.889 [0.791, 0.996] | 6/10 |
| S1H | awpf_stage_beta0 / webster | worst_p95_with_delay_s | 0.586 [0.481, 0.699] | 10/10 |
| S1H | awpf_stage_beta0 / webster | mean_wait_with_delay_s | 0.898 [0.867, 0.923] | 10/10 |
| S1H | awpf_stage_beta1 / webster | worst_p95_s | 0.573 [0.472, 0.685] | 10/10 |
| S1H | awpf_stage_beta1 / webster | mean_wait_s | 0.906 [0.875, 0.928] | 10/10 |
| S1H | awpf_stage_beta1 / webster | max_queue_veh | 0.893 [0.805, 0.988] | 7/10 |
| S1H | awpf_stage_beta1 / webster | worst_p95_with_delay_s | 0.574 [0.472, 0.685] | 10/10 |
| S1H | awpf_stage_beta1 / webster | mean_wait_with_delay_s | 0.906 [0.876, 0.929] | 10/10 |
| S1H | awpf_stage_beta1 / actuated | worst_p95_s | 0.601 [0.592, 0.613] | 10/10 |
| S1H | awpf_stage_beta1 / actuated | mean_wait_s | 0.708 [0.693, 0.721] | 10/10 |
| S1H | awpf_stage_beta1 / actuated | max_queue_veh | 0.765 [0.719, 0.811] | 10/10 |
| S1H | awpf_stage_beta1 / actuated | worst_p95_with_delay_s | 0.601 [0.592, 0.613] | 10/10 |
| S1H | awpf_stage_beta1 / actuated | mean_wait_with_delay_s | 0.710 [0.695, 0.723] | 10/10 |
| S2H | awpf_stage_beta1 / awpf_stage_beta0 | worst_p95_s | 0.982 [0.951, 1.005] | 7/10 |
| S2H | awpf_stage_beta1 / awpf_stage_beta0 | mean_wait_s | 1.014 [1.009, 1.019] | 0/10 |
| S2H | awpf_stage_beta1 / awpf_stage_beta0 | max_queue_veh | 1.057 [1.029, 1.085] | 0/10 |
| S2H | awpf_stage_beta1 / awpf_stage_beta0 | worst_p95_with_delay_s | 0.983 [0.952, 1.006] | 7/10 |
| S2H | awpf_stage_beta1 / awpf_stage_beta0 | mean_wait_with_delay_s | 1.013 [1.009, 1.018] | 0/10 |
| S2H | awpf_stage_beta2 / awpf_stage_beta0 | worst_p95_s | 0.973 [0.938, 0.997] | 8/10 |
| S2H | awpf_stage_beta2 / awpf_stage_beta0 | mean_wait_s | 1.027 [1.021, 1.034] | 0/10 |
| S2H | awpf_stage_beta2 / awpf_stage_beta0 | max_queue_veh | 1.068 [1.043, 1.093] | 0/10 |
| S2H | awpf_stage_beta2 / awpf_stage_beta0 | worst_p95_with_delay_s | 0.974 [0.938, 0.998] | 8/10 |
| S2H | awpf_stage_beta2 / awpf_stage_beta0 | mean_wait_with_delay_s | 1.027 [1.021, 1.034] | 0/10 |
| S2H | awpf_stage_beta0 / webster | worst_p95_s | 0.474 [0.365, 0.579] | 10/10 |
| S2H | awpf_stage_beta0 / webster | mean_wait_s | 0.923 [0.889, 0.951] | 10/10 |
| S2H | awpf_stage_beta0 / webster | max_queue_veh | 0.966 [0.866, 1.058] | 4/10 |
| S2H | awpf_stage_beta0 / webster | worst_p95_with_delay_s | 0.475 [0.366, 0.579] | 10/10 |
| S2H | awpf_stage_beta0 / webster | mean_wait_with_delay_s | 0.924 [0.890, 0.952] | 10/10 |
| S2H | awpf_stage_beta1 / webster | worst_p95_s | 0.466 [0.359, 0.570] | 10/10 |
| S2H | awpf_stage_beta1 / webster | mean_wait_s | 0.935 [0.903, 0.963] | 10/10 |
| S2H | awpf_stage_beta1 / webster | max_queue_veh | 1.021 [0.900, 1.133] | 2/10 |
| S2H | awpf_stage_beta1 / webster | worst_p95_with_delay_s | 0.466 [0.360, 0.571] | 10/10 |
| S2H | awpf_stage_beta1 / webster | mean_wait_with_delay_s | 0.936 [0.904, 0.964] | 10/10 |
| S2H | awpf_stage_beta1 / actuated | worst_p95_s | 0.661 [0.640, 0.685] | 10/10 |
| S2H | awpf_stage_beta1 / actuated | mean_wait_s | 0.780 [0.756, 0.805] | 10/10 |
| S2H | awpf_stage_beta1 / actuated | max_queue_veh | 0.889 [0.826, 0.955] | 7/10 |
| S2H | awpf_stage_beta1 / actuated | worst_p95_with_delay_s | 0.662 [0.641, 0.686] | 10/10 |
| S2H | awpf_stage_beta1 / actuated | mean_wait_with_delay_s | 0.782 [0.758, 0.807] | 10/10 |
| S3H | awpf_stage_beta1 / awpf_stage_beta0 | worst_p95_s | 0.967 [0.932, 1.000] | 7/10 |
| S3H | awpf_stage_beta1 / awpf_stage_beta0 | mean_wait_s | 1.017 [1.009, 1.027] | 0/10 |
| S3H | awpf_stage_beta1 / awpf_stage_beta0 | max_queue_veh | 1.022 [0.982, 1.061] | 3/10 |
| S3H | awpf_stage_beta1 / awpf_stage_beta0 | worst_p95_with_delay_s | 0.967 [0.932, 0.999] | 7/10 |
| S3H | awpf_stage_beta1 / awpf_stage_beta0 | mean_wait_with_delay_s | 1.017 [1.009, 1.027] | 0/10 |
| S3H | awpf_stage_beta2 / awpf_stage_beta0 | worst_p95_s | 0.965 [0.930, 0.998] | 8/10 |
| S3H | awpf_stage_beta2 / awpf_stage_beta0 | mean_wait_s | 1.032 [1.022, 1.041] | 0/10 |
| S3H | awpf_stage_beta2 / awpf_stage_beta0 | max_queue_veh | 1.029 [0.982, 1.072] | 3/10 |
| S3H | awpf_stage_beta2 / awpf_stage_beta0 | worst_p95_with_delay_s | 0.965 [0.931, 0.997] | 8/10 |
| S3H | awpf_stage_beta2 / awpf_stage_beta0 | mean_wait_with_delay_s | 1.032 [1.022, 1.041] | 0/10 |
| S3H | awpf_stage_beta0 / webster | worst_p95_s | 0.246 [0.232, 0.264] | 10/10 |
| S3H | awpf_stage_beta0 / webster | mean_wait_s | 0.361 [0.348, 0.376] | 10/10 |
| S3H | awpf_stage_beta0 / webster | max_queue_veh | 0.457 [0.425, 0.488] | 10/10 |
| S3H | awpf_stage_beta0 / webster | worst_p95_with_delay_s | 0.247 [0.233, 0.265] | 10/10 |
| S3H | awpf_stage_beta0 / webster | mean_wait_with_delay_s | 0.363 [0.350, 0.378] | 10/10 |
| S3H | awpf_stage_beta1 / webster | worst_p95_s | 0.238 [0.223, 0.256] | 10/10 |
| S3H | awpf_stage_beta1 / webster | mean_wait_s | 0.368 [0.354, 0.382] | 10/10 |
| S3H | awpf_stage_beta1 / webster | max_queue_veh | 0.467 [0.433, 0.507] | 10/10 |
| S3H | awpf_stage_beta1 / webster | worst_p95_with_delay_s | 0.239 [0.223, 0.256] | 10/10 |
| S3H | awpf_stage_beta1 / webster | mean_wait_with_delay_s | 0.370 [0.356, 0.384] | 10/10 |
| S3H | awpf_stage_beta1 / actuated | worst_p95_s | 0.692 [0.657, 0.730] | 10/10 |
| S3H | awpf_stage_beta1 / actuated | mean_wait_s | 0.803 [0.790, 0.817] | 10/10 |
| S3H | awpf_stage_beta1 / actuated | max_queue_veh | 0.887 [0.840, 0.933] | 9/10 |
| S3H | awpf_stage_beta1 / actuated | worst_p95_with_delay_s | 0.693 [0.658, 0.732] | 10/10 |
| S3H | awpf_stage_beta1 / actuated | mean_wait_with_delay_s | 0.805 [0.791, 0.818] | 10/10 |
| S1HH | awpf_stage_beta1 / awpf_stage_beta0 | worst_p95_s | 0.967 [0.940, 0.991] | 8/10 |
| S1HH | awpf_stage_beta1 / awpf_stage_beta0 | mean_wait_s | 1.010 [0.999, 1.020] | 2/10 |
| S1HH | awpf_stage_beta1 / awpf_stage_beta0 | max_queue_veh | 1.012 [0.989, 1.033] | 2/10 |
| S1HH | awpf_stage_beta1 / awpf_stage_beta0 | worst_p95_with_delay_s | 0.967 [0.941, 0.991] | 8/10 |
| S1HH | awpf_stage_beta1 / awpf_stage_beta0 | mean_wait_with_delay_s | 1.010 [0.999, 1.020] | 2/10 |
| S1HH | awpf_stage_beta2 / awpf_stage_beta0 | worst_p95_s | 0.983 [0.943, 1.024] | 5/10 |
| S1HH | awpf_stage_beta2 / awpf_stage_beta0 | mean_wait_s | 1.032 [1.017, 1.044] | 1/10 |
| S1HH | awpf_stage_beta2 / awpf_stage_beta0 | max_queue_veh | 1.029 [1.003, 1.056] | 2/10 |
| S1HH | awpf_stage_beta2 / awpf_stage_beta0 | worst_p95_with_delay_s | 0.984 [0.945, 1.023] | 5/10 |
| S1HH | awpf_stage_beta2 / awpf_stage_beta0 | mean_wait_with_delay_s | 1.032 [1.017, 1.044] | 1/10 |
| S1HH | awpf_stage_beta0 / webster | worst_p95_s | 0.694 [0.652, 0.737] | 10/10 |
| S1HH | awpf_stage_beta0 / webster | mean_wait_s | 0.913 [0.882, 0.949] | 9/10 |
| S1HH | awpf_stage_beta0 / webster | max_queue_veh | 0.836 [0.764, 0.916] | 9/10 |
| S1HH | awpf_stage_beta0 / webster | worst_p95_with_delay_s | 0.694 [0.652, 0.737] | 10/10 |
| S1HH | awpf_stage_beta0 / webster | mean_wait_with_delay_s | 0.914 [0.883, 0.949] | 9/10 |
| S1HH | awpf_stage_beta1 / webster | worst_p95_s | 0.671 [0.633, 0.707] | 10/10 |
| S1HH | awpf_stage_beta1 / webster | mean_wait_s | 0.922 [0.895, 0.953] | 9/10 |
| S1HH | awpf_stage_beta1 / webster | max_queue_veh | 0.846 [0.761, 0.936] | 8/10 |
| S1HH | awpf_stage_beta1 / webster | worst_p95_with_delay_s | 0.671 [0.633, 0.708] | 10/10 |
| S1HH | awpf_stage_beta1 / webster | mean_wait_with_delay_s | 0.923 [0.895, 0.953] | 9/10 |
| S1HH | awpf_stage_beta1 / actuated | worst_p95_s | 0.749 [0.702, 0.806] | 10/10 |
| S1HH | awpf_stage_beta1 / actuated | mean_wait_s | 0.802 [0.777, 0.830] | 10/10 |
| S1HH | awpf_stage_beta1 / actuated | max_queue_veh | 0.832 [0.769, 0.890] | 10/10 |
| S1HH | awpf_stage_beta1 / actuated | worst_p95_with_delay_s | 0.749 [0.703, 0.806] | 10/10 |
| S1HH | awpf_stage_beta1 / actuated | mean_wait_with_delay_s | 0.803 [0.778, 0.831] | 10/10 |
| S2HH | awpf_stage_beta1 / awpf_stage_beta0 | worst_p95_s | 0.973 [0.950, 0.999] | 7/10 |
| S2HH | awpf_stage_beta1 / awpf_stage_beta0 | mean_wait_s | 1.011 [1.002, 1.020] | 3/10 |
| S2HH | awpf_stage_beta1 / awpf_stage_beta0 | max_queue_veh | 1.031 [1.020, 1.043] | 0/10 |
| S2HH | awpf_stage_beta1 / awpf_stage_beta0 | worst_p95_with_delay_s | 0.973 [0.950, 0.998] | 7/10 |
| S2HH | awpf_stage_beta1 / awpf_stage_beta0 | mean_wait_with_delay_s | 1.011 [1.002, 1.020] | 3/10 |
| S2HH | awpf_stage_beta2 / awpf_stage_beta0 | worst_p95_s | 0.965 [0.934, 0.998] | 7/10 |
| S2HH | awpf_stage_beta2 / awpf_stage_beta0 | mean_wait_s | 1.024 [1.015, 1.033] | 0/10 |
| S2HH | awpf_stage_beta2 / awpf_stage_beta0 | max_queue_veh | 1.045 [1.026, 1.060] | 1/10 |
| S2HH | awpf_stage_beta2 / awpf_stage_beta0 | worst_p95_with_delay_s | 0.965 [0.934, 0.998] | 7/10 |
| S2HH | awpf_stage_beta2 / awpf_stage_beta0 | mean_wait_with_delay_s | 1.024 [1.015, 1.032] | 0/10 |
| S2HH | awpf_stage_beta0 / webster | worst_p95_s | 0.595 [0.536, 0.656] | 10/10 |
| S2HH | awpf_stage_beta0 / webster | mean_wait_s | 0.911 [0.880, 0.940] | 10/10 |
| S2HH | awpf_stage_beta0 / webster | max_queue_veh | 0.970 [0.906, 1.026] | 4/10 |
| S2HH | awpf_stage_beta0 / webster | worst_p95_with_delay_s | 0.595 [0.536, 0.656] | 10/10 |
| S2HH | awpf_stage_beta0 / webster | mean_wait_with_delay_s | 0.911 [0.881, 0.940] | 10/10 |
| S2HH | awpf_stage_beta1 / webster | worst_p95_s | 0.580 [0.517, 0.646] | 10/10 |
| S2HH | awpf_stage_beta1 / webster | mean_wait_s | 0.921 [0.893, 0.950] | 10/10 |
| S2HH | awpf_stage_beta1 / webster | max_queue_veh | 1.000 [0.928, 1.064] | 3/10 |
| S2HH | awpf_stage_beta1 / webster | worst_p95_with_delay_s | 0.580 [0.517, 0.646] | 10/10 |
| S2HH | awpf_stage_beta1 / webster | mean_wait_with_delay_s | 0.921 [0.894, 0.950] | 10/10 |
| S2HH | awpf_stage_beta1 / actuated | worst_p95_s | 0.504 [0.464, 0.559] | 10/10 |
| S2HH | awpf_stage_beta1 / actuated | mean_wait_s | 0.642 [0.611, 0.674] | 10/10 |
| S2HH | awpf_stage_beta1 / actuated | max_queue_veh | 0.547 [0.498, 0.611] | 10/10 |
| S2HH | awpf_stage_beta1 / actuated | worst_p95_with_delay_s | 0.504 [0.465, 0.559] | 10/10 |
| S2HH | awpf_stage_beta1 / actuated | mean_wait_with_delay_s | 0.644 [0.613, 0.675] | 10/10 |
| S3HH | awpf_stage_beta1 / awpf_stage_beta0 | worst_p95_s | 0.904 [0.869, 0.937] | 10/10 |
| S3HH | awpf_stage_beta1 / awpf_stage_beta0 | mean_wait_s | 1.020 [1.004, 1.035] | 1/10 |
| S3HH | awpf_stage_beta1 / awpf_stage_beta0 | max_queue_veh | 1.040 [1.011, 1.075] | 0/10 |
| S3HH | awpf_stage_beta1 / awpf_stage_beta0 | worst_p95_with_delay_s | 0.904 [0.869, 0.937] | 10/10 |
| S3HH | awpf_stage_beta1 / awpf_stage_beta0 | mean_wait_with_delay_s | 1.020 [1.004, 1.034] | 1/10 |
| S3HH | awpf_stage_beta2 / awpf_stage_beta0 | worst_p95_s | 0.922 [0.891, 0.955] | 10/10 |
| S3HH | awpf_stage_beta2 / awpf_stage_beta0 | mean_wait_s | 1.045 [1.020, 1.069] | 1/10 |
| S3HH | awpf_stage_beta2 / awpf_stage_beta0 | max_queue_veh | 1.064 [1.028, 1.102] | 1/10 |
| S3HH | awpf_stage_beta2 / awpf_stage_beta0 | worst_p95_with_delay_s | 0.923 [0.892, 0.954] | 10/10 |
| S3HH | awpf_stage_beta2 / awpf_stage_beta0 | mean_wait_with_delay_s | 1.045 [1.020, 1.069] | 1/10 |
| S3HH | awpf_stage_beta0 / webster | worst_p95_s | 0.292 [0.265, 0.318] | 10/10 |
| S3HH | awpf_stage_beta0 / webster | mean_wait_s | 0.285 [0.271, 0.299] | 10/10 |
| S3HH | awpf_stage_beta0 / webster | max_queue_veh | 0.568 [0.530, 0.604] | 10/10 |
| S3HH | awpf_stage_beta0 / webster | worst_p95_with_delay_s | 0.282 [0.254, 0.310] | 10/10 |
| S3HH | awpf_stage_beta0 / webster | mean_wait_with_delay_s | 0.282 [0.267, 0.298] | 10/10 |
| S3HH | awpf_stage_beta1 / webster | worst_p95_s | 0.264 [0.238, 0.291] | 10/10 |
| S3HH | awpf_stage_beta1 / webster | mean_wait_s | 0.291 [0.277, 0.305] | 10/10 |
| S3HH | awpf_stage_beta1 / webster | max_queue_veh | 0.591 [0.548, 0.633] | 10/10 |
| S3HH | awpf_stage_beta1 / webster | worst_p95_with_delay_s | 0.255 [0.228, 0.282] | 10/10 |
| S3HH | awpf_stage_beta1 / webster | mean_wait_with_delay_s | 0.288 [0.273, 0.304] | 10/10 |
| S3HH | awpf_stage_beta1 / actuated | worst_p95_s | 0.601 [0.575, 0.628] | 10/10 |
| S3HH | awpf_stage_beta1 / actuated | mean_wait_s | 0.699 [0.671, 0.728] | 10/10 |
| S3HH | awpf_stage_beta1 / actuated | max_queue_veh | 0.602 [0.582, 0.626] | 10/10 |
| S3HH | awpf_stage_beta1 / actuated | worst_p95_with_delay_s | 0.602 [0.576, 0.629] | 10/10 |
| S3HH | awpf_stage_beta1 / actuated | mean_wait_with_delay_s | 0.701 [0.672, 0.729] | 10/10 |
