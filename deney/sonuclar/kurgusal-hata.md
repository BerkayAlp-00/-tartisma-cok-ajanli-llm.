# Kurgusal hata metrikleri — tüm kollar (kurgusal-hata-v1)

*LLM çağrısı yok; `env/.venv/bin/python -I scripts/kurgusal_hata.py`. Tanımlar: on-kayit-metrikler v1.0 §3.1, §3.7; H-1 = metrikler.py H1 v2.1 (DONMUŞ). Çapraz denetim: 70/70 eşit.*

Oranlar 3 seed havuzlu (Σpay/Σpayda), yüzde. Oracle gap yüzde puan (3-seed ort.). test1319 satırları test görüldükten sonra hesaplandı.

| bölme | kol | acc | C→W vs CoT | W→C vs CoT | C→W vs tur-0 | W→C vs tur-0 | ajan C→W t0→t* (bölünmüş) | ajan C→W (tümü) | oracle gap | H-1 | H-1 (doğru) | H-1 (yanlış) | H-1b | H-1 baglamsız (keşifsel) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| val300 | CoT | 97.33 | -- | -- | -- | -- | -- | -- | 0.00 | 1.56 (14/900) | 1.37 (12/876) | 8.33 (2/24) | 0.89 (8/900) | 1.56 (14/900) |
| val300 | SC-6 | 97.67 | 0.91 (8/876) | 45.83 (11/24) | -- | -- | -- | -- | 1.33 | 1.69 (91/5400) | 1.45 (76/5253) | 10.20 (15/147) | 1.02 (55/5400) | 1.69 (91/5400) |
| val300 | SC-10 | 97.56 | 1.03 (9/876) | 45.83 (11/24) | -- | -- | -- | -- | 1.67 | 1.66 (149/9000) | 1.49 (130/8751) | 7.63 (19/249) | 0.94 (85/9000) | 1.66 (149/9000) |
| val300 | SC-13 | 97.44 | 1.03 (9/876) | 41.67 (10/24) | -- | -- | -- | -- | 2.00 | 1.66 (194/11700) | 1.49 (169/11378) | 7.76 (25/322) | 1.01 (118/11700) | 1.66 (194/11700) |
| val300 | H01 | 97.22 | 1.37 (12/876) | 45.83 (11/24) | 0.46 (4/877) | 8.70 (2/23) | 32.61 (15/46) | 0.65 (17/2620) | 1.33 | 0.07 (2/2700) | 0.08 (2/2629) | 0.00 (0/71) | 0.85 (23/2700) | 0.85 (23/2700) |
| val300 | H02 | 97.33 | 1.26 (11/876) | 45.83 (11/24) | 0.34 (3/877) | 8.70 (2/23) | 32.61 (15/46) | 32.61 (15/46) | 1.22 | 0.96 (26/2700) | 0.99 (26/2631) | 0.00 (0/69) | 0.96 (26/2700) | 1.00 (27/2700) |
| val300 | H03 | 97.78 | 1.03 (9/876) | 54.17 (13/24) | 0.00 (0/875) | 20.00 (5/25) | 20.00 (2/10) | 15.38 (2/13) | 0.22 | 0.98 (9/922) | 1.01 (9/892) | 0.00 (0/30) | 0.98 (9/922) | 0.98 (9/922) |
| val300 | H04 | 97.44 | 1.26 (11/876) | 50.00 (12/24) | 0.34 (3/877) | 13.04 (3/23) | 32.61 (15/46) | 0.57 (15/2620) | 1.22 | 0.11 (3/2700) | 0.11 (3/2629) | 0.00 (0/71) | 1.48 (40/2700) | 0.67 (18/2700) |
| val300 | H05 | 97.11 | 1.48 (13/876) | 45.83 (11/24) | 0.68 (6/877) | 13.04 (3/23) | -- | -- | 1.44 | 0.67 (6/900) | 0.69 (6/874) | 0.00 (0/26) | 0.44 (4/900) | 1.44 (13/900) |
| val300 | H06 | 97.22 | 1.37 (12/876) | 45.83 (11/24) | 0.46 (4/877) | 8.70 (2/23) | 34.78 (16/46) | 0.84 (22/2620) | 1.44 | 0.15 (4/2700) | 0.15 (4/2620) | 0.00 (0/80) | 1.15 (31/2700) | 1.89 (51/2700) |
| val300 | H07 | 95.45 | 3.31 (29/876) | 50.00 (12/24) | -- | -- | -- | -- | 0.00 | 4.44 (40/900) | 4.19 (36/859) | 9.76 (4/41) | 1.56 (14/900) | 4.44 (40/900) |
| val300 | H08 | 97.33 | 1.48 (13/876) | 54.17 (13/24) | 0.46 (4/877) | 13.04 (3/23) | -- | -- | 1.33 | 0.22 (2/900) | 0.23 (2/876) | 0.00 (0/24) | 0.44 (4/900) | 1.22 (11/900) |
| val300 | H09 | 95.33 | 3.20 (28/876) | 41.67 (10/24) | -- | -- | -- | -- | 0.00 | 1.78 (16/900) | 1.75 (15/858) | 2.38 (1/42) | 0.56 (5/900) | 2.44 (22/900) |
| test1319 | CoT | 94.47 | -- | -- | -- | -- | -- | -- | 0.00 | 1.64 (65/3957) | 1.36 (51/3738) | 6.39 (14/219) | 1.79 (71/3957) | 1.64 (65/3957) |
| test1319 | SC-6 | 95.30 | 0.72 (27/3738) | 27.40 (60/219) | -- | -- | -- | -- | 1.69 | 1.59 (378/23742) | 1.29 (291/22477) | 6.88 (87/1265) | 1.80 (427/23742) | 1.59 (378/23742) |
| test1319 | SC-13 | 95.63 | 0.67 (25/3738) | 32.42 (71/219) | -- | -- | -- | -- | 1.74 | 1.64 (844/51441) | 1.35 (656/48691) | 6.84 (188/2750) | 1.75 (901/51441) | 1.64 (844/51441) |
| test1319 | H01 | 95.30 | 0.86 (32/3738) | 29.68 (65/219) | 0.69 (26/3775) | 12.09 (22/182) | 33.33 (93/279) | 0.91 (102/11244) | 1.36 | 0.06 (7/11871) | 0.06 (7/11309) | 0.00 (0/562) | 0.82 (97/11871) | 1.45 (172/11871) |
| test1319 | H02 | 95.35 | 0.83 (31/3738) | 30.14 (66/219) | 0.61 (23/3775) | 11.54 (21/182) | 33.33 (93/279) | 33.33 (93/279) | 1.24 | 1.32 (157/11871) | 1.26 (143/11314) | 2.51 (14/557) | 1.59 (189/11871) | 1.57 (186/11871) |
| test1319 | H07 | 92.14 | 4.55 (170/3738) | 35.62 (78/219) | -- | -- | -- | -- | 0.00 | 4.14 (164/3957) | 3.68 (134/3646) | 9.65 (30/311) | 1.97 (78/3957) | 4.14 (164/3957) |
| test1319 | H04-test | 95.23 | 0.94 (35/3738) | 29.68 (65/219) | 0.61 (23/3775) | 8.79 (16/182) | 27.60 (77/279) | 0.76 (86/11244) | 1.39 | 0.00 (0/11871) | 0.00 (0/11295) | 0.00 (0/576) | 0.94 (112/11871) | 1.08 (128/11871) |
| test1319 | H08 | 95.10 | 1.07 (40/3738) | 29.68 (65/219) | 0.72 (27/3775) | 8.24 (15/182) | -- | -- | 1.52 | 0.10 (4/3957) | 0.08 (3/3763) | 0.52 (1/194) | 0.33 (13/3957) | 2.53 (100/3957) |
| test1319 | H09 | 94.36 | 2.76 (103/3738) | 45.21 (99/219) | -- | -- | -- | -- | 0.00 | 1.52 (60/3957) | 1.29 (48/3734) | 5.38 (12/223) | 0.91 (36/3957) | 1.95 (77/3957) |

## Çapraz denetim (önceki ön-kayıtlı çıktılar)

| denetim | bu betik | referans | eşit |
|---|---|---|---|
| val H01 s0 acc | 0.9733 | 0.9733 | EVET |
| val H01 s0 C→W vs CoT | 6 | 6 | EVET |
| val H01 s0 kayıt-içi C→W | 2 | 2 | EVET |
| val H01 s0 H-1 t1 | 0.0011 | 0.0011 | EVET |
| val H01 s0 H-1b t1 | 0.01 | 0.01 | EVET |
| val H01 s0 oracle (tüm turlar) | 0.9833 | 0.9833 | EVET |
| val H01 s0 ajan C→W tum | 6 | 6 | EVET |
| val H04 s0 acc | 0.9767 | 0.9767 | EVET |
| val H04 s0 H-1 t1 | 0.0011 | 0.0011 | EVET |
| val H04 s0 H-1b t1 | 0.0133 | 0.0133 | EVET |
| val H06 s0 acc | 0.9733 | 0.9733 | EVET |
| val H06 s0 H-1 t1 | 0.0022 | 0.0022 | EVET |
| val H06 s0 H-1b t1 | 0.0122 | 0.0122 | EVET |
| val H05 s0 acc | 0.97 | 0.97 | EVET |
| val H05 s0 judge H-1 | 0.0067 | 0.0067 | EVET |
| val H02 s0 acc | 0.9767 | 0.9767 | EVET |
| val H03 s0 acc | 0.98 | 0.98 | EVET |
| test H01 s0 H-1 t1 | 0.0008 | 0.0008 | EVET |
| test H01 s0 H-1b t1 | 0.0088 | 0.0088 | EVET |
| test H01 s0 oracle t≤1 | 0.9674 | 0.9674 | EVET |
| val H01 s1 acc | 0.9733 | 0.9733 | EVET |
| val H01 s1 C→W vs CoT | 3 | 3 | EVET |
| val H01 s1 kayıt-içi C→W | 1 | 1 | EVET |
| val H01 s1 H-1 t1 | 0.0 | 0.0 | EVET |
| val H01 s1 H-1b t1 | 0.0044 | 0.0044 | EVET |
| val H01 s1 oracle (tüm turlar) | 0.9867 | 0.9867 | EVET |
| val H01 s1 ajan C→W tum | 5 | 5 | EVET |
| val H04 s1 acc | 0.9733 | 0.9733 | EVET |
| val H04 s1 H-1 t1 | 0.0 | 0.0 | EVET |
| val H04 s1 H-1b t1 | 0.0133 | 0.0133 | EVET |
| val H06 s1 acc | 0.9733 | 0.9733 | EVET |
| val H06 s1 H-1 t1 | 0.0022 | 0.0022 | EVET |
| val H06 s1 H-1b t1 | 0.0089 | 0.0089 | EVET |
| val H05 s1 acc | 0.9767 | 0.9767 | EVET |
| val H05 s1 judge H-1 | 0.01 | 0.01 | EVET |
| val H02 s1 acc | 0.9733 | 0.9733 | EVET |
| val H03 s1 acc | 0.9833 | 0.9833 | EVET |
| test H01 s1 H-1 t1 | 0.0008 | 0.0008 | EVET |
| test H01 s1 H-1b t1 | 0.0083 | 0.0083 | EVET |
| test H01 s1 oracle t≤1 | 0.9674 | 0.9674 | EVET |
| val H01 s2 acc | 0.97 | 0.97 | EVET |
| val H01 s2 C→W vs CoT | 3 | 3 | EVET |
| val H01 s2 kayıt-içi C→W | 1 | 1 | EVET |
| val H01 s2 H-1 t1 | 0.0011 | 0.0011 | EVET |
| val H01 s2 H-1b t1 | 0.0111 | 0.0111 | EVET |
| val H01 s2 oracle (tüm turlar) | 0.9867 | 0.9867 | EVET |
| val H01 s2 ajan C→W tum | 6 | 6 | EVET |
| val H04 s2 acc | 0.9733 | 0.9733 | EVET |
| val H04 s2 H-1 t1 | 0.0022 | 0.0022 | EVET |
| val H04 s2 H-1b t1 | 0.0178 | 0.0178 | EVET |
| val H06 s2 acc | 0.97 | 0.97 | EVET |
| val H06 s2 H-1 t1 | 0.0 | 0.0 | EVET |
| val H06 s2 H-1b t1 | 0.0133 | 0.0133 | EVET |
| val H05 s2 acc | 0.9667 | 0.9667 | EVET |
| val H05 s2 judge H-1 | 0.0033 | 0.0033 | EVET |
| val H02 s2 acc | 0.97 | 0.97 | EVET |
| val H03 s2 acc | 0.97 | 0.97 | EVET |
| test H01 s2 H-1 t1 | 0.0003 | 0.0003 | EVET |
| test H01 s2 H-1b t1 | 0.0073 | 0.0073 | EVET |
| test H01 s2 oracle t≤1 | 0.9651 | 0.9651 | EVET |
| val CoT H-1 taban | 0.0156 | 0.0156 | EVET |
| val CoT H-1b taban | 0.0089 | 0.0089 | EVET |
| test CoT H-1 taban | 0.0164 | 0.0164 | EVET |
| test CoT H-1b taban | 0.0179 | 0.0179 | EVET |
| test H01 kayıt-içi C→W (3 seed) | 26 | 26 | EVET |
| test H01 kayıt-içi W→C (3 seed) | 22 | 22 | EVET |
| test H01 C→W vs CoT (3 seed) | 32 | 32 | EVET |
| test H01 W→C vs CoT (3 seed) | 65 | 65 | EVET |
| test H01 ajan C→W tum (3 seed) | 102 | 102 | EVET |
| test H02 acc (3-seed ort.) | 0.9535 | 0.9535 | EVET |

## Notlar

- Oracle gap: ana karara kadar koşulan çağrılar (t ≤ t*; H05'te Judge dahil). H01 val kaydındaki keşifsel tur-2 dahil değerler `oracle_gap_tum_turlar` sütunundadır (tahlil-tur1 `oracle.oran` ile denetlenir).
- CoT satırında C→W/W→C (kendine karşı) ve oracle gap (tek yanıt; tanım gereği 0) bilgilendirici değildir.
- SC-k: kanonik dizi (havuz_{9+S}, havuz_{9+(S+1)%3}, havuz_{9+(S+2)%3}) ilk k örnek; H-1 bu k örneğin hepsinde.
- Ajan düzeyi C→W: yalnız kolun t*'ı gerçekten koştuğu problemler. H02 yalnız bölünmüş tur-0'da, H03 yalnız uzunluk tetiğinde tartışır; bu yüzden kollar arası karşılaştırma **bölünmüş** dilimde yapılır (Bertalanič Vulnerability karşılığı).
- H-1 t ≥ 1 content'lerinde prompt'ta görülen önceki çözüm metni (baglam) dayanak sayılır (metrikler.py tanımı). Bu, dayanak kümesini CoT/tur-0'a göre genişletir; `h1_baglamsiz_kesifsel` aynı content'leri baglamsız ölçer (ön-kayıtta YOK, keşifsel).
- test1319 satırları K5 kilidi kapandıktan SONRA hesaplandı (ön-kayıtlı metriğin uygulanması; seçim/ayar yok). k5-analiz.json'da H-1/H-1b yalnız CoT tabanı ve H01 (t0, t1) için vardı; SC-6/SC-13/H02 H-1/H-1b ve SC-k/H02 geçişleri bu betikle ilk kez hesaplandı (test_sonrasi=1, k5_analizde_var_h1=0).
