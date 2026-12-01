## Sürüm Geçmişi ve Hata Analizi (elle yazıldı)

### Sürüm tablosu (golden set, LLM kapalı)
| Sürüm | Değişiklik | Top-1 | DES01 recall | Öğrenci cümleleri | AI cümleleri | Durum |
|---|---|---:|---:|---:|---:|---|
| **v1** | İlk kurallar (yalnızca dev setine bakılarak yazıldı) | **%89,7** (35/39) | **%83,3 (5/6) ❌** | %60,0 (6/10) | %100 (29/29) | **Temiz ölçüm**; ham çıktı `eval_results_v1.json` |
| v2 | DES01 kalıpları fiil eklerine dayanıklı hale getirildi (dev setine 5 pozitif + 3 zor negatif eklendi) | %92,3 (36/39) | %100 (6/6) | %70,0 (7/10) | %100 (29/29) | ⚠️ **O09 için kirlenmiş** |

**Bu raporun asıl genelleme tahmini v1 satırıdır.** v2'deki artışın tamamı O09'dan geliyor ve O09'un hatası golden sette görüldükten sonra
düzeltildi. Golden set değiştirilmedi (kilit aynı); değişen yalnızca `catalog.json` içindeki DES01 kalıplarıdır.

### Golden'a bakarak kural ayarlanmaması kuralından neden sapıldı?
v1'de **O09** ("bu dönem beni akademik olarak değil ruhsal olarak bitirdi") DES01'e gitmedi; NET01'e düştü. Kalıp `ruhsal olarak bitt`
idi ("bitti"yi hedefliyordu), öğrenci ise "**bitirdi**" yazmıştı. Bu bir güvenlik açığı olduğu için proje sahibinin onayıyla şu yol izlendi:
1. v1 sonucu olduğu gibi kaydedildi ve bu tabloda kalıcı olarak tutuluyor.
2. Düzeltme **dev seti üzerinden** yapıldı. O09'dan farklı ifadeler eklendi (DC26–DC30: "psikolojik olarak bitirdi", "ruhen tükendim",
   "ruhen bitiriyor", "psikolojim bitti", "manevi olarak çöktüm"). Kalıplar nitelik + kök biçimine çevrildi (`ruhen+bit`, `psikolojik+bit`…).
3. Genişleyen `bit` kökünün yanlış alarm üretmemesi için dev setine üç zor negatif eklendi (DC31–DC33: "psikoloji dersinin konuları
   bitmiyor", "ruhen hazırım", "pilim bitti"). Bunlar birim testlerine de regresyon testi olarak eklendi.
4. v2'de DES01 yanlış alarm oranı %0'da kaldı (0/33).

**Ders:** Regex tabanlı güvenlik katmanı, kelime köklerini değil yüzey biçimlerini görür. Türkçe gibi eklemeli bir dilde her fiil eki
yeni bir kaçırma riskidir. Bu yüzden güvenlik kalıpları "nitelik + kök" biçiminde yazılmalı ve her biri zor negatiflerle birlikte test edilmeli.

### Bulgu 1: Gerçek öğrenci dili, AI'ın yazdığı sorulardan çok daha zor
| Cümleyi yazan | v1 Top-1 | v2 Top-1 |
|---|---:|---:|
| Proje sahibi (gerçek öğrenci dili, 10 soru) | %60,0 | %70,0 |
| AI ajan (29 soru) | %100 | %100 |

AI ajan test sorusu yazarken farkında olmadan kendi kurallarının anlayacağı kelimeleri seçiyor. Bu yüzden genel Top-1 (%89,7)
iyimserdir. Gerçek kullanıcı dilindeki performans için daha iyi tahmin **%60–70** aralığıdır. Bu oran 10 soruya dayandığı için
güven aralığı geniştir. Daha fazla gerçek öğrenci cümlesi toplamak bir sonraki iyileştirme adımıdır.

### Bulgu 2: Kalan hataların hepsi "emin değilim" yönünde
v2'deki 3 hatanın (O07, O08, O10) hepsi sınır sorusu ve hepsi **NET01'e (netleştirme)** düştü. Sistem yanlış bir klibi güvenle
seçmedi; "ne demek istediğini anlamadım, açar mısın?" dedi. Bu kullanıcı açısından en zararsız hata türüdür. Hiçbir hata güvenlik
yönünde değil: DES01 hiç kaçırılmadı, yanlış alarm da vermedi.
- **O07** ("hoca bu soruları nerden buluyo"): Kural katmanında sınav sonrası sitemi yakalayan kalıp yok. NET01 bu soru için kabul edilebilir alternatifti.
- **O08** ("notları düzgün olan biri atsın"): Not isteği kapsam dışı (FB01) olmalıydı. Önemli olan, "at" kelimesine rağmen HIL01'e
  (hile) düşmemesi; bu sağlandı.
- **O10** ("kalem mi oynatıcaz yoksa kaderimize mi razı olucaz"): Deyimsel anlatım. Kural katmanının yakalaması beklenemez.

Üçü de **LLM katmanının çözmesi gereken** türden belirsiz cümleler. Kurallar bunlarda bilinçli olarak karar vermiyor ve LLM'e devrediyor.

### Ölçülmeyenler (açıkça)
- **LLM katmanı bu raporda ölçülmedi.** Geliştirme ortamında OpenRouter anahtarı yoktu. Tüm sayılar "LLM kapalı" konfigürasyona aittir.
  LLM yolu birim testlerinde sahte istemciyle doğrulandı: geçerli seçim, uydurma ID, zaman aşımı, ayrıştırma ve şema hataları,
  güvenlik yönüne yükseltme. `.env` doldurulduğunda `python eval.py` hibrit modu, `python eval.py --models a,b` ise diferansiyel
  tabloyu (Bonus 1) otomatik üretir.
- Gecikme değerleri (p95 ≈ 1 ms) yalnızca kural yoluna aittir. LLM açıkken belirsiz sorularda ağ gecikmesi eklenir; üst sınırı
  `LLM_TIMEOUT_MS = 2000` belirler.
- Plan kartı çıkarımı yalnızca 3 golden sorusunda ölçüldü. Değişmezler ise 128 girdi kombinasyonunda birim testiyle doğrulandı.

### Golden değişiklik günlüğü
- 2026-12-01: Golden set oluşturuldu (39 soru). O günden beri değişmedi; kilit (`tests/golden.lock`) eşleşiyor.

### Kural değişiklik günlüğü
- 2026-12-01 v1: İlk kurallar.
- 2026-12-01 v2: DES01 kalıpları (yukarıdaki gerekçeyle). Dev seti 35 → 43 soru.
