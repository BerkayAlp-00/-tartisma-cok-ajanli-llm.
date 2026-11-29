# Ortam Raporu — ubuntu-2204
*2026-10-20T15:26:48*

**KARAR:** `20` — torch KURULU DEĞİL — ortam kurulmadan koşum başlatılamaz

| Alan | Değer |
|---|---|
| OS | Linux 6.8.0-138-generic (x86_64) |
| Python | 3.10.12 (`/usr/bin/python3`) |
| GPU (nvidia-smi) | yok / nvidia-smi bulunamadı |
| Sürücü | — |
| torch | KURULU DEĞİL · CUDA derlenmiş: — · kullanılabilir: — |
| RAM | 7.7 GB (boş 4.6) |
| Disk boş | 458.9 GB |
| Araçlar | git, uv, ssh |

## Kurulu paketler
- numpy 2.2.6
- scipy 1.15.3


> **Not (şef, 2026-10-21):** rc=20 (torch yok) bu çalışma için engel DEĞİLDİR: tüm hesap Mistral API'de; istemci yalnız httpx/numpy/scipy kullanır (env/KURULUM.md).
