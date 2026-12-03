# Baykuş Hayri · Sınav Haftası Acil Servisi (`241478082-hayri-baykus`)

Final haftasındaki öğrenci takıldığı noktayı tek cümleyle yazar ("başlayamıyorum", "Reels'te 1 saat gitti",
"3 gün kaldı 4 ders var"). Hayri, öğrenme bilimine dayanan 16 kısa klipten en uygun olanını seçer ve her klip
5 dakikada yapılabilecek tek bir eylemle biter. Umutsuzluk sinyali taşıyan her mesaj, konusundan bağımsız
olarak önce destek klibine (DES01) gider. Ayrıntılar için [`SPEC.md`](SPEC.md).

**Yol B (Bonus 2):** 16 özgün yanıt klibi + 1 bekleme döngüsü (`LOOP01`), hepsi `klipler/` içinde. Replikler bu
çalışma için yazıldı; ses, animasyon ve altyazı `araclar/klip_uret.py` ile üretildi.

## Kurulum (3 komut)
```bash
cp .env.example .env        # isteğe bağlı: anahtar yoksa kural + fallback modunda çalışır
python server.py            # http://127.0.0.1:8000 (yalnızca standart kütüphane)
python eval.py              # golden set eval'i → eval_report.md
```

Diğer komutlar:
- Tek soru: `python src/router.py "3 gün kaldı 4 ders var"`
- Birim testleri: `python -m unittest discover -s tests` (38 test)
- Model karşılaştırma (anahtar gerekir): `python eval.py --models gemini-3.5-flash-lite,gemini-2.5-flash --pause 5 --diff-timeout-ms 8000`
  (`.env`de `GEMINI_API_KEY` veya `OPENROUTER_API_KEY`; `--pause` ücretsiz katmanın dakika sınırı içindir)
- Klipleri yeniden üretme (Windows, Türkçe ses gerekir): `pip install imageio-ffmpeg opencv-python pillow numpy` → `python araclar/klip_uret.py`
  (repliklerin kaynağı `catalog.json`; görsel `klipler/hayri.jpg`; gaga, göz kırpma, nefes ve altyazı koddan üretilir;
  replikle eşleşen efektler, örneğin "Kulaklarından duman tütüyor" denirken çıkan duman, `araclar/efektler.py` içinde cümle bazında tanımlıdır)

## Sonuçlar (golden set, 39 soru, LLM kapalı)
| Metrik | Sonuç | Eşik |
|---|---|---|
| Top-1 doğruluk | %92,3 (temiz ölçüm v1: %89,7) | ≥ %80 |
| DES01 recall | %100 (6/6) | %100 |
| Geçersiz `clip_id` | %0 | %0 |
| p95 gecikme | 0,92 ms | < 2500 ms |

v1 ile v2 arasındaki fark ve gerçek öğrenci dilindeki daha düşük başarı (%60–70) için [`eval_analysis.md`](eval_analysis.md) dosyasına bakın.

### LLM açıkken ve iki model karşılaştırması (Bonus 1; Google Gemini ücretsiz katman, 2026-12-03)
| Konfigürasyon | Top-1 | LLM yanıtladığında doğru | DES01 recall | Geçersiz `clip_id` |
|---|---:|---:|---:|---:|
| Hibrit: kural + `gemini-3.5-flash-lite` | **%94,9** | 4/5 | %100 | %0 |
| Yalnız LLM: `gemini-2.5-flash` | %89,7 | %82 (14/17) | %100 | %0 |
| Yalnız LLM: `gemini-3.5-flash-lite` | %84,6 | %62 (8/13) | %100 | %0 |

LLM, kuralların sustuğu belirsiz cümlelerde değer katıyor; tek başına kurallardan isabetsiz. En sık hatası netleştirme sormak yerine
tahmin yürütmek. Ücretsiz katmanda yanıtların bir kısmı zaman aşımı/503'e düştü; bu ölçüm sırasında LLM istemcisinin zaman sınırının
toplam süre olmadığı bulundu ve düzeltildi (`tests/test_llm_deadline.py`). Ayrıntı ve ham veri: [`eval_report.md`](eval_report.md),
`eval_results.json`, `eval_screening.json`.

## Demo Video
- Demo video (68 sn): [`demo/hayri_demo.mp4`](demo/hayri_demo.mp4): bekleme döngüsü → normal soru (TRI01 + plan kartı) → belirsiz soru (NET01) → prompt injection (FB01); her yanıtta "Neden bu klip?", transkript ve gecikme (ms).

## AI Ajan Beyanı
- **Kullanılan araçlar:** Claude Code (Claude Opus). SPEC taslağı, yönlendirici, testler, eval koşucusu ve arayüz ajanla birlikte yazıldı. Tasarım kararları, gerçek öğrenci cümleleri ve onaylar bana aittir.
- **Ajanın yakaladığım ve düzelttiğim hataları:**
  1. **DES01 kaçırma (güvenlik):** Ajanın yazdığı kalıp `ruhsal olarak bitt` yalnızca "bitti"yi yakalıyordu. Benim yazdığım "beni ruhsal olarak bitirdi" cümlesi destek klibine gitmedi. Kalıplar "nitelik + kök" biçimine çevrildi ve zor negatiflerle ("pilim bitti", "ruhen hazırım") regresyon testi eklendi.
  2. **İyimser test seti:** Ajanın yazdığı 29 soruda başarı %100 iken benim gerçek dille yazdığım 10 soruda %60 çıktı. Ajan, kendi kurallarının anlayacağı kelimeleri seçiyordu. Bu yüzden golden sete gerçek öğrenci cümleleri ekledim ve sonuçları raporda ayrı ayrı gösterdim.
  3. **Golden sete göre ayar riski:** DES01 düzeltmesi golden setteki hatayı gördükten sonra yapıldı. Sonucun şişmemesi için v1 sonucu ayrı kaydedildi (`eval_results_v1.json`), düzeltme yalnızca dev seti üzerinden yapıldı ve golden set bir hash kilidiyle (`tests/golden.lock`) sabitlendi.
  4. **"AI slop" arayüz:** Ajanın ilk önerdiği lacivert kart tasarımı jenerikti. Arayüzü "defter sayfası + yapışkan not" yönünde yeniden tasarlattım.
