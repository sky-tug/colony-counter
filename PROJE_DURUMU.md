# Proje durumu ve karar günlüğü

## Şu anki aşama
A8–A9 · Rapor ve sunum

## Sıradaki tek adım
Raporu ve slaytları gözden geçir; savunma sorularını prova et.

## Ölçüm geçmişi (geliştirme kümesi, 90 görüntü)
| Sürüm | MAE | Kesinlik | Duyarlılık | F1 | Not |
|---|---|---|---|---|---|
| baseline (A2) | 32.43 | 0.279 | 0.729 | 0.404 | gri + Otsu + açma/kapama, margin 0.10 |
| + dairesellik 0.5 | 27.82 | 0.296 | 0.697 | 0.416 | tarama: 0, 0.3, 0.5, 0.6, 0.7, 0.8 |
| + kenar payı 0.18 | 8.23 | 0.740 | 0.571 | 0.645 | tarama 0.05–0.20; F1 az 0.289, orta 0.541, yoğun 0.732 |
| aydınlatma düzeltme (median) | 15.03 | 0.585 | 0.721 | 0.646 | seçilmedi: az grupta F1 0.138'e düştü |
| + uyarlamalı eşik (adaptive) | 5.60 | 0.837 | 0.731 | 0.781 | F1 az 0.638, orta 0.728, yoğun 0.814 |
| havza açık (watershed) | 6.24 | 0.712 | 0.799 | 0.753 | seçilmedi: F1 az 0.510, orta 0.622, yoğun 0.835; süre 0.021 -> 0.036 s |

## Kararlar
- 2026-12-09: Klasör yapısı başlangıç belgesinin 8. bölümüne göre kuruldu.
- 2026-12-10: Veri: sayılabilir + düşük çözünürlük (12994–17417, 4424 görüntü, 2048x2048). Yoğunluk grupları 1/3 ve 2/3 yüzdeliklerinden: az <= 5 < orta <= 23 < yoğun. Grup başına 50 (30 dev + 20 test), tohum 42.
- 2026-12-10: 157 görüntüde colonies_number ile kutu sayısı farklı; kutu sayısı esas alındı.
- 2026-12-10: İşlem 0.25 ölçekte (512x512). Kap kenar payı 0.10 (gözle; A3'te ayarlanacak).
- 2026-12-10: Temel hat hataları: (1) kabın iç duvarı yaylar hâlinde koloni sayılıyor, (2) ortadaki ışık parlaklığı Otsu'yu bozuyor, özellikle az koloni olan kaplarda (histogram tek tepeli).
- 2026-12-12: min_circularity = 0.5 seçildi (dev'de en yüksek F1). 0.8 MAE'yi düşürdü (24.96) ama duyarlılığı 0.608'e indirdi; F1 esas alındı.
- 2026-12-12: margin_frac = 0.18 seçildi (dev'de en yüksek F1). Kenara yakın gerçek koloniler kaybediliyor; duyarlılık 0.571'e düştü.
- 2026-12-12 (AS2): Uyarlamalı eşik seçildi (F1 0.781, Otsu 0.645). En büyük kazanç az koloni olan kaplarda (0.289 -> 0.638): Otsu tek tepeli histogramda arka planı bölüyordu.
- 2026-12-12: Aydınlatma düzeltme (median) seçilmedi: orta/yoğun grupta iyileştirdi ama az grupta kötüleştirdi, toplam F1 aynı kaldı.
- 2026-12-12 (AS3): Havza kapalı bırakıldı. Duyarlılığı artırdı (0.731 -> 0.799) ama tek kolonileri de bölerek kesinliği düşürdü (0.837 -> 0.712); sadece yoğun grupta küçük kazanç.
- 2026-12-12 TEST (bir kez, --final): MAE 5.67, P 0.849, R 0.712, F1 0.775 (az 0.629, orta 0.746, yoğun 0.798). Dev 0.781 ile tutarlı.
- 2026-12-12 Ablasyon (test sonrası): aydınlatma düzeltme + uyarlamalı eşik dev'de F1 0.827. Test görüldüğü için ayar DEĞİŞTİRİLMEDİ; raporda gelecek çalışma olarak yazıldı. CLAHE zararlı (0.340), kenar payı 0.05 felaket (0.320), dairesellik süzgeci son ayarda etkisiz (0.781).
- 2026-12-12 Bozulma: gürültü sigma 40 -> F1 0.318, bulanıklık 16 -> 0.517; kontrast, parlaklık, çözünürlük etkisiz (0.78–0.85).
- 2026-12-13 v2 (kullanıcı kararı: yeni ayarla testi yeniden ölç): aydınlatma düzeltme açık. Dev F1 0.827 (MAE 4.81), Test F1 0.833 (MAE 4.42, P 0.938, R 0.750; az 0.887, orta 0.784, yoğun 0.842). Test görüldükten sonra seçildiği için raporda 0.775 ile birlikte, ayrı ve açıkça belirtilerek veriliyor.

## Dış bileşenler
(Henüz yok. Sadece kütüphaneler: OpenCV, scikit-image, NumPy, SciPy, pandas.)

## Hocaya sorulacaklar
- Teslim ve sunum tarihi
- Puan dağılımı
- Rapor dili

## 2026-12-13 · Terminalsiz demo başlatma (guncelleme-13)
- `scripts/demo_baslat.sh`: `.venv` içindeki streamlit'i arka planda başlatır, hazır olunca tarayıcıyı açar. Zaten çalışıyorsa sadece tarayıcıyı açar.
- `scripts/kisayol_kur.sh`: bir kez çalıştırılır, masaüstüne "Koloni Sayaci" simgesi koyar.
- `scripts/demo_durdur.sh`: demoyu kapatır.
- Demo varsayılanları zaten `config/default.yaml`'dan gelir (adaptive, median, kenar payı 0.18, dairesellik 0.5).

## 2026-12-13 · Demo arayüzü Türkçe (guncelleme-14)
- `app/demo.py`: seçeneklerin ekranda görünen adları Türkçe (config değerleri aynı kaldı), koloni tablosu sütunları Türkçe, Streamlit'in dosya yükleme kutusu CSS ile Türkçe.
- `.streamlit/config.toml`: "Deploy" düğmesi ve İngilizce menü gizlendi.
- `scripts/kisayol_kur.sh`: simge artık önce `~/Desktop` klasörüne kuruluyor.

## 2026-12-13 · Demo arayüzü İngilizce + koyu tema (guncelleme-15)
- guncelleme-14'teki Türkçe etiketler geri alındı; ekrandaki bütün yazılar İngilizce (sunum ve rapor dili ile aynı).
- `.streamlit/config.toml`: koyu lacivert arka plan, yeşil vurgu rengi (göz yormaması için).
