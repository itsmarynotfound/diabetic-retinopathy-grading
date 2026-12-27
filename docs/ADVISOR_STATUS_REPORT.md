# Danışmana Kısa İlerleme Raporu

**Tarih:** 27 Aralık 2026  
**Çalışma:** APTOS ile eğitilen diyabetik retinopati derecelendirme modellerinin çoklu veri kümesinde dış test karşılaştırması

## Amaç ve yöntem

APTOS üzerinde beş sınıflı (ICDR 0–4) modeller eğitildi; aynı modeller APTOS test bölümünde ve Messidor-2, IDRiD, DDR veri kümelerinde hedef veriye uyarlama yapılmadan değerlendirildi. Ana karşılaştırma altı model koşulunu üç seed ile içeriyor: EfficientNet-B0, DeiT-S, CoAtNet-0, cross-attention + CORAL hibriti, late-fusion + CORAL ve cross-attention + ağırlıksız CE. DINOv2 doğrusal sınıflandırıcı tek seed’li, ek ve keşifsel koşul. Böylece 19 eğitim koşusu ve 76 model/veri kümesi değerlendirmesi tamamlandı.

## Tamamlanan çalışmalar

- APTOS görüntüleri ve bölmeleri yinelenen içerik ve çelişkili etiketler açısından denetlendi. Veri kayıtları toplam 9.268’den 9.062’ye indirildi; APTOS için sabit, görüntü düzeyinde 2.794/350/350 eğitim/doğrulama/test bölmesi kuruldu. Hasta düzeyinde ayrım doğrulanamıyor.
- Dış test kümeleri: Messidor-2 1.740, IDRiD resmî test bölümü 103, DDR test bölümü 3.725 görüntü. Model seçimi ve hedef veri kümesi üzerinde ince ayar, eşik seçimi veya normalizasyon istatistiği çıkarımı yapılmadı.
- Messidor-2 paketindeki 1.744 derecelendirilebilir etiket, Google Brain'in uzmanlarca karara bağlanmış etiketleriyle görüntü kimliği üzerinden eşleştirildi; eşleşen kayıtlarda DR derecesi, DME ve derecelendirilebilirlik farkı bulunmadı. Dört yinelenen kayıt çıkarıldı. Ancak kullanılan üçüncü taraf Kaggle görüntü paketinin lisans/erişim kaydı hâlâ eksik.
- Literatür ve iddia sınırları gözden geçirildi. Hibrit füzyon, ordinal kayıp ve çoklu veri kümesinde dış test önceki çalışmalarda mevcut; bu nedenle çalışma yeni mimari veya “ilk” dış test iddiası taşımıyor.
- Sonuç tabloları toplu sonuç dosyalarıyla karşılaştırıldı. Ana QWK tablosu, ek metrik tablosu ve eşleştirilmiş füzyon/kayıp karşılaştırmaları kaynak sonuçlarla tutarlı.

## Başlıca sonuç

Birincil ölçüt beş sınıflı QWK’dir (ortalama ± seed standart sapması). CoAtNet-0 APTOS test, Messidor-2 ve IDRiD’de en yüksek ortalamaya sahipti; DDR’de late-fusion + CORAL en yüksek ortalamayı verdi.

| Model | APTOS | Messidor-2 | IDRiD | DDR |
|---|---:|---:|---:|---:|
| CoAtNet-0 | 0.893 ± 0.012 | 0.493 ± 0.054 | 0.599 ± 0.078 | 0.303 ± 0.088 |
| Late-fusion + CORAL | 0.878 ± 0.013 | 0.439 ± 0.064 | 0.526 ± 0.119 | **0.314 ± 0.067** |
| Cross-attention + CORAL | 0.870 ± 0.022 | 0.383 ± 0.114 | 0.520 ± 0.079 | 0.244 ± 0.017 |

Dolayısıyla önerilen cross-attention + CORAL hibriti hiçbir veri kümesinde en yüksek QWK’yi almadı. Seed eşleştirmeli farklar tanımlayıcıdır; üç seed, genel veya istatistiksel üstünlük iddiasını desteklemez. DINOv2 tek seed ile çalıştırıldı ve ana ImageNet kontrollü sıralamaya alınmadı.

### Sınıf bazlı dış-test hatası

Üç seed’in karışıklık matrisleri birleştirildiğinde, tüm altı ana koşulda Messidor-2 grade-1 recall %0,1–3,5 ve grade-2 recall %6,8–17,2; DDR’de sırasıyla %0–1,8 ve %1,5–6,0 aralığında kaldı. QWK liderleri Messidor-2 görüntülerinin %84,7’sini, DDR görüntülerinin %91,1’ini grade 0 tahmin etti; gerçek grade-0 prevalansı %58,4 ve %49,6 idi. Bu ortak hata örüntüsünün nedeni belirlenmiş değil. Karışıklık matrisi satır sayıları tüm seed’lerde denetlenen grade sayılarıyla eşleşiyor; bu, üçüncü taraf referans etiketlerinin klinik doğruluğunu tek başına doğrulamıyor. Ayrıntı: `CLASS_ERROR_ANALYSIS.md`.

## Yöntemsel sınırlamalar

- Üç EfficientNet-B0 seed’inin tamamı kesintiden sonra devam ettirildi; devam sırasında RNG yeniden başlatıldı. Bu koşular kesintisiz çalıştırmayla aynı rastgele akışı izlemez.
- Hasta kimlikleri bulunmadığından bölmeler hasta düzeyinde değildir; IDRiD test kümesi 103 görüntüyle küçüktür.
- Messidor-2 üçüncü taraf görüntü paketinin erişim/lisans zinciri netleştirilmelidir. DINOv2 ön eğitim verilerindeki retinal görüntü örtüşmesi dışlanamıyor.
- Sonuçlar sabit eğitim tarifi ve yayımlanmış görüntü bölmeleri için geçerlidir; prospektif klinik performans veya klinik kullanıma hazır olma göstermez.

## Bildiri için kalan işler

1. Danışman ve yazar ekibi konferansı seçmeli. ICIP 2027 şimdilik seçenek olarak önerildi; karar verilmedi.
2. Messidor-2 paketinin kaynak/izin kaydı ve mümkün olan diğer veri erişim belgeleri tamamlanmalı veya sınırlama olarak net biçimde ele alınmalı.
3. Yazar listesi, kurumlar, fon, çıkar çatışması, etik/veri erişim metni ve katkı beyanları ekipten alınmalı.
4. Seçilen konferansın güncel şablonuna göre bildirinin uzunluğu, kaynakçası ve tabloları düzenlenmeli; son bilimsel kontrol yazarlarca yapılmalı.
5. Konferansın AI kullanım beyanı kuralı incelenmeli. Mevcut taslakta AI kullanım beyanı yok; gerekiyorsa kullanılan araç ve katkının gerçek kapsamı yazarlar tarafından doğrulanarak açıklanmalı.
6. Danışmanla sınıf-bazlı dış-test hatası ve bu sonuçların bildiri katkısına yeterli olup olmadığı karara bağlanmalı. Dış test verileri eşik/model ayarı için kullanılmamalı.

**Genel durum:** Deney matrisi ve sonuçların ilk raporlaması tamamlandı. Bilimsel sonuç taslağı mevcut; veri erişim kaydı, ekip beyanları ve konferansa özgü düzenleme tamamlanmadan bildiri gönderime hazır sayılmaz.
