# Çok-model özeti

## ministral-3b-2512 (Mistral, 3B) — k_t=12, H01 tok/problem=6109.3, SC tok/örnek=494.1
Doğruluk: CoT=91.61, H01=93.25, L1=92.65, SC-3=92.72, SC-6=93.33, SC-12=93.68, SC-13=93.56, SC-30=93.38
- SC-6 − CoT: Δ=+1.72 GA=[1.06, 2.4] s0: 30/25 p=0.590 pH=1.000, s1: 43/12 p=0.000 pH=0.000, s2: 42/10 p=0.000 pH=0.000 | lehte 2/3, aleyhte 0/3
- SC-12 − CoT: Δ=+2.07 GA=[1.36, 2.81] s0: 31/17 p=0.061 pH=0.242, s1: 46/12 p=0.000 pH=0.000, s2: 43/9 p=0.000 pH=0.000 | lehte 2/3, aleyhte 0/3
- H01 − CoT: Δ=+1.64 GA=[0.86, 2.43] s0: 38/19 p=0.017 pH=0.086, s1: 48/23 p=0.004 pH=0.013, s2: 43/22 p=0.013 pH=0.039 | lehte 2/3, aleyhte 0/3
- H01 − SC-6: Δ=-0.08 GA=[-0.71, 0.56] s0: 31/17 p=0.061 pH=0.242, s1: 17/23 p=0.429 pH=0.429, s2: 19/30 p=0.153 pH=0.153 | lehte 0/3, aleyhte 0/3
- H01 − SC-12: Δ=-0.43 GA=[-1.06, 0.2] s0: 23/18 p=0.532 pH=1.000, s1: 13/22 p=0.176 pH=0.353, s2: 16/29 p=0.074 pH=0.147 | lehte 0/3, aleyhte 0/3
  - [adim/3] SC-6 − CoT: Δ=+0.90 GA=[0.0, 1.7969] ham lehte 1/3, Holm lehte 0/3, aleyhte 0/3
  - [adim/4] SC-6 − CoT: Δ=+2.69 GA=[1.0101, 4.4893] ham lehte 2/3, Holm lehte 0/3, aleyhte 0/3
  - [adim/5+] SC-6 − CoT: Δ=+2.46 GA=[0.8205, 4.2051] ham lehte 2/3, Holm lehte 1/3, aleyhte 0/3
  - [adim/3] SC-12 − CoT: Δ=+1.35 GA=[0.3594, 2.4259] ham lehte 1/3, Holm lehte 0/3, aleyhte 0/3
  - [adim/4] SC-12 − CoT: Δ=+2.58 GA=[1.0101, 4.3771] ham lehte 1/3, Holm lehte 0/3, aleyhte 0/3
  - [adim/5+] SC-12 − CoT: Δ=+3.59 GA=[1.5385, 5.641] ham lehte 2/3, Holm lehte 1/3, aleyhte 0/3
  - [adim/5+] H01 − CoT: Δ=+2.77 GA=[0.7179, 4.9231] ham lehte 1/3, Holm lehte 0/3, aleyhte 0/3
  - [adim/5+] H01 − SC-6: Δ=+0.31 GA=[-1.2308, 1.8462] ham lehte 1/3, Holm lehte 0/3, aleyhte 0/3
  - [islem/CB] SC-6 − CoT: Δ=+1.55 GA=[0.6623, 2.4283] ham lehte 2/3, Holm lehte 1/3, aleyhte 0/3
  - [islem/OKY] SC-6 − CoT: Δ=+2.02 GA=[0.954, 3.1425] ham lehte 2/3, Holm lehte 1/3, aleyhte 0/3
  - [islem/CB] SC-12 − CoT: Δ=+1.93 GA=[0.9934, 2.9249] ham lehte 2/3, Holm lehte 2/3, aleyhte 0/3
  - [islem/OKY] SC-12 − CoT: Δ=+2.36 GA=[1.1223, 3.6476] ham lehte 2/3, Holm lehte 1/3, aleyhte 0/3
  - [islem/CB] H01 − CoT: Δ=+1.21 GA=[0.1656, 2.2627] ham lehte 1/3, Holm lehte 0/3, aleyhte 0/3
  - [islem/OKY] H01 − CoT: Δ=+2.36 GA=[1.0101, 3.7037] ham lehte 3/3, Holm lehte 0/3, aleyhte 0/3

## ministral-8b-2512 (Mistral, 8B) — k_t=13, H01 tok/problem=5172.1, SC tok/örnek=404.7
Doğruluk: CoT=94.47, H01=95.30, L1=95.40, SC-3=95.15, SC-6=95.30, SC-13=95.63, SC-30=95.53
- SC-6 − CoT: Δ=+0.83 GA=[0.35, 1.34] s0: 24/9 p=0.015 pH=0.044, s1: 17/11 p=0.345 pH=1.000, s2: 19/7 p=0.031 pH=0.124 | lehte 1/3, aleyhte 0/3
- SC-13 − CoT: Δ=+1.16 GA=[0.58, 1.77] s0: 27/7 p=0.001 pH=0.006, s1: 20/11 p=0.151 pH=0.754, s2: 24/7 p=0.004 pH=0.020 | lehte 2/3, aleyhte 0/3
- H01 − CoT: Δ=+0.83 GA=[0.28, 1.42] s0: 28/10 p=0.006 pH=0.023, s1: 16/11 p=0.441 pH=1.000, s2: 21/11 p=0.112 pH=0.335 | lehte 1/3, aleyhte 0/3
- H01 − SC-6: Δ=+0.00 GA=[-0.48, 0.45] s0: 15/12 p=0.700 pH=1.000, s1: 11/12 p=1.000 pH=1.000, s2: 9/11 p=0.823 pH=0.823 | lehte 0/3, aleyhte 0/3
- H01 − SC-13: Δ=-0.33 GA=[-0.78, 0.1] s0: 8/10 p=0.814 pH=1.000, s1: 8/12 p=0.502 pH=1.000, s2: 6/13 p=0.169 pH=0.337 | lehte 0/3, aleyhte 0/3
  - [adim/3] SC-6 − CoT: Δ=+1.44 GA=[0.4492, 2.6056] ham lehte 1/3, Holm lehte 0/3, aleyhte 0/3
  - [adim/3] SC-13 − CoT: Δ=+1.62 GA=[0.5391, 2.8751] ham lehte 1/3, Holm lehte 0/3, aleyhte 0/3
  - [adim/3] H01 − CoT: Δ=+1.35 GA=[0.1797, 2.6056] ham lehte 1/3, Holm lehte 0/3, aleyhte 0/3
  - [islem/OKY] SC-6 − CoT: Δ=+1.12 GA=[0.2806, 2.0202] ham lehte 2/3, Holm lehte 0/3, aleyhte 0/3
  - [islem/OKY] SC-13 − CoT: Δ=+1.46 GA=[0.4489, 2.5253] ham lehte 2/3, Holm lehte 0/3, aleyhte 0/3
  - [islem/OKY] H01 − CoT: Δ=+0.84 GA=[-0.0561, 1.7957] ham lehte 1/3, Holm lehte 0/3, aleyhte 0/3

## zai-glm-5-3-flash (GLM, --) — k_t=11, H01 tok/problem=3826.0, SC tok/örnek=351.9
Doğruluk: CoT=97.42, H01=97.73, L1=97.70, SC-3=97.78, SC-6=97.73, SC-11=97.83, SC-13=97.75, SC-30=97.80
- SC-6 − CoT: Δ=+0.30 GA=[0.0, 0.61] s0: 8/5 p=0.579 pH=1.000, s1: 9/5 p=0.423 pH=1.000, s2: 8/3 p=0.228 pH=0.683 | lehte 0/3, aleyhte 0/3
- SC-11 − CoT: Δ=+0.40 GA=[0.08, 0.71] s0: 8/3 p=0.228 pH=1.000, s1: 7/3 p=0.343 pH=1.000, s2: 9/2 p=0.070 pH=0.352 | lehte 0/3, aleyhte 0/3
- H01 − CoT: Δ=+0.30 GA=[0.05, 0.58] s0: 9/5 p=0.423 pH=1.000, s1: 9/8 p=1.000 pH=1.000, s2: 10/3 p=0.096 pH=0.384 | lehte 0/3, aleyhte 0/3
- H01 − SC-6: Δ=+0.00 GA=[-0.25, 0.28] s0: 4/3 p=1.000 pH=1.000, s1: 5/8 p=0.579 pH=1.000, s2: 4/2 p=0.683 pH=1.000 | lehte 0/3, aleyhte 0/3
- H01 − SC-11: Δ=-0.10 GA=[-0.35, 0.18] s0: 3/4 p=1.000 pH=1.000, s1: 4/7 p=0.546 pH=1.000, s2: 3/3 p=0.683 pH=1.000 | lehte 0/3, aleyhte 0/3
