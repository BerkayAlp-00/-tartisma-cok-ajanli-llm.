# Ortam Kurulumu — 11.1 ministral-8b (K1, 2026-10-20)
- Makine: `env/ortam-yerel.md` (CPU, GPU yok; torch gerekmez — yalnız HTTP istemcisi).
- Sanal ortam: `uv venv -p <python3.11.17> env/.venv && uv pip install -p env/.venv/bin/python -r env/requirements.lock` (lock miras workspace'ten birebir; py3.10 filelock 4.1.1 ile uyumsuz olduğu için 3.11.17).
- LLM: Mistral La Plateforme `https://api.mistral.ai/v1/chat/completions`, model **ministral-8b-2512** (pinli), `random_seed`, T=0.7, top_p=0.95, max_tokens=4096, thinking yok. Anahtar `~/.config/mistral/api_key` (600) veya `MISTRAL_API_KEY`; workspace'e yazılmaz.
- Hız sınırı: hesap 188 istek/dk, 625k token/dk (yanıt başlıkları `x-ratelimit-*`, 2026-10-20). İstemci içi sınırlayıcı 170/dk, 429 → Retry-After/üstel bekleme. Aynı anda TEK koşum süreci (kuyruk paralel=1).
- İstemci: `scripts/llm_istemci.py` (miras Ollama istemcisinin API yüzeyi korunarak yeniden yazıldı; eski sürüm `scripts/_miras/llm_istemci_ollama.py`). Duman: on_kontrol + 3 çağrı OK (n_hata 0, n_model_uyumsuz 0).
- Determinizm: API `random_seed` verilse de bit-bit determinizm garanti edilmez → seed'ler arası fark ve tekrar koşum farkı beklenir; makalede beyan.

## API anahtarı değişikliği (2026-10-24)
İlk Mistral organizasyonunun API bütçesi 2026-10-21 18:15'te doldu (HTTP 402, code 2303). Ek kolların (K7) kalan koşumları kullanıcının sağladığı başka bir organizasyonun anahtarıyla sürdürüldü; model kimliği (ministral-8b-2512), hız limitleri (188 istek/dk, 625k token/dk) ve istemci ayarları aynı. Anahtar metni hiçbir dosyaya yazılmadı.

## Hız ayarı (2026-10-24, API Pro)
Kullanıcı Mistral API Pro'ya geçti: limit 1500 istek/dk, 2M token/dk (yanıt başlıkları). Kalan kuyruklar `MISTRAL_RPM=1200 DEBATE_PARALEL=32` ortam değişkenleriyle başlatılır (llm_istemci.py dosyası DEĞİŞMEDİ; sabitler env'den okunur). Seed/örnekleme/model aynı → sonuçları etkilemez, yalnız duvar süresi kısalır.
