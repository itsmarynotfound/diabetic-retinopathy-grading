# Danışman Görüşmesi İçin Güncel Brifing

**Son güncelleme:** 27 Aralık 2026  
**Amaç:** Çalışmanın mevcut sonuçlarını ve yayın önündeki kararları kısa biçimde aktarmak.

## Görüşmede 30 saniyede anlat

“APTOS üzerinde altı model koşulunu üçer seed ile, ayrıca DINOv2 doğrusal probunu bir seed ile çalıştırdık. Toplam 19 eğitim koşusu ve dört veri kümesinde 76 dondurulmuş değerlendirme tamamlandı. CoAtNet-0 dört test kümesinin üçünde en yüksek ortalama QWK’yi aldı; DDR’de late-fusion + CORAL öndeydi. Önerdiğimiz cross-attention + CORAL hibriti hiçbir kümede en yüksek değildi. Bu nedenle sonucu yeni mimari üstünlüğü olarak değil, sabit protokollü ve sızıntı denetimli karşılaştırma olarak sunuyoruz.”

## Deney ve veri özeti

- Altı ana koşulun her biri üç seed (42, 43, 44) ile çalıştı: EfficientNet-B0, DeiT-S, CoAtNet-0, cross-attention + CORAL, late-fusion + CORAL, cross-attention + ağırlıksız CE.
- DINOv2 ViT-S/14 özellikleri donduruldu; APTOS üzerinde yalnızca doğrusal sınıflandırıcı eğitildi. Tek seed ve ön eğitim örtüşmesi belirsizliği nedeniyle ek/keşifsel sonuçtur.
- Eğitim ve checkpoint seçimi APTOS’ta yapıldı. Messidor-2 (n=1.740), IDRiD resmi test bölümü (n=103) ve DDR test (n=3.725) hedef veriye uyarlama yapılmadan değerlendirildi. APTOS iç test n=350.
- APTOS görüntü kayıtları sızıntı kontrollerinden sonra 3.494’e indirildi ve görüntü düzeyinde 2.794/350/350 olarak bölündü. Hasta kimlikleri yok; hasta düzeyinde bağımsızlık iddia etmiyoruz.
- Üç EfficientNet-B0 seed’i de kesinti sonrasında devam ettirildi ve RNG yeniden başlatıldı. Bu durum açıkça raporlanmalı; kesintisiz tekrarlarla birebir eşdeğer değiller.
- Messidor-2 etiketlerinin 1.744 eşleşen satırı Google Brain'in uzmanlarca karara bağlanmış CSV etiketleriyle DR derecesi, DME ve derecelendirilebilirlik yönünden eşleşti. Fakat görüntüleri aldığımız üçüncü taraf Kaggle paketinin lisans/erişim kaydı hâlâ eksik.

## Ana QWK sonuçları (ortalama ± seed SD)

| Model | APTOS test | Messidor-2 | IDRiD | DDR |
|---|---:|---:|---:|---:|
| CoAtNet-0 | 0.893 ± 0.012 | 0.493 ± 0.054 | 0.599 ± 0.078 | 0.303 ± 0.088 |
| Late-fusion + CORAL | 0.878 ± 0.013 | 0.439 ± 0.064 | 0.526 ± 0.119 | **0.314 ± 0.067** |
| Cross-attention + CORAL | 0.870 ± 0.022 | 0.383 ± 0.114 | 0.520 ± 0.079 | 0.244 ± 0.017 |

Füzyon ve CORAL/CE karşılaştırmalarında üç seed arasındaki farklar değişken. Bu analizler tanımlayıcıdır; istatistiksel veya evrensel üstünlük sonucu çıkarmıyoruz. Tüm tablolar sonuç dosyalarına göre kontrol edildi.

## Yeni ve önemli bulgu: dış testlerde sınıf bazlı hata

Üç seed'in karışıklık matrisleri sınıf bazında birleştirildiğinde, grade 1 ve grade 2 tanıma oranları tüm altı ana koşulda çok düşük kaldı: Messidor-2’de grade-1 recall %0,1–3,5, grade-2 recall %6,8–17,2; DDR’de sırasıyla %0–1,8 ve %1,5–6,0. QWK liderleri Messidor-2 görüntülerinin %84,7’sini ve DDR görüntülerinin %91,1’ini grade 0 olarak tahmin etti; gerçek grade-0 oranları %58,4 ve %49,6. Dolayısıyla zayıflık yalnız önerilen hibrit koşuluna özgü değil. Sınıf sayıları ve grade sırası statik olarak denetlendi; bu hata örüntüsünün nedeni henüz belirlenmiş değil.

Bu bulgu, QWK ve AUC/AP yanında sınıf bazlı recall ile raporlanmalı. Dış test eşiklerini/modelini sonuçlara bakarak ayarlamamalıyız; bu sonuçlar klinik sevk performansı olarak sunulmamalı.

## Literatür ve katkı sınırı

APTOS’tan dış veri kümelerine test, CNN–Transformer hibritleri, CORAL ve çoklu veri kümesi değerlendirmesi önceki çalışmalarda mevcut. Çalışmanın savunulabilir katkısı, sızıntı denetimli sabit APTOS bölmesinde aynı eğitim reçetesiyle tekrarlı karşılaştırma ve eşleştirilmiş füzyon/kayıp incelemesidir. “İlk”, “yeni mimari” veya “hibrit daha iyi” iddiası kullanmıyoruz. Tarama odaklıdır; sistematik derleme değildir.

## Danışmanla kararlaştırılacaklar

1. **Katkı çerçevesi:** Bu dış grade-1/2 hataları ve sabit protokollü karşılaştırma konferans bildirisi için yeterli katkı sağlıyor mu; kapsamı daraltmak veya çalışmayı başka bir hedefe çevirmek gerekir mi?
2. **Konferans:** ICIP 2027 şu an pratik bir aday (31 Mart son tarih); EMBC (24 Ocak) ve MICCAI (25 Şubat) da incelendi. Ekip hangi konferansı hedeflesin?
3. **Kesintili koşular:** Üç EfficientNet seed’ini açık sınırlamayla koruyalım mı, yoksa kaynak varsa bu koşulları baştan tekrarlayalım mı?
4. **Messidor-2:** Paket izin/erişim kaydı çözülemezse dış testin bildiride kullanımı ve türetilmiş dosyaların paylaşımı için kurumun/sağlayıcının izlememizi istediği yol nedir?
5. **Gönderim beyanları:** Yazar sırası/kurumlar, fon, çıkar çatışması, etik/veri erişimi ve katkı beyanları kimlerden alınacak? Seçilen venue’nin AI kullanım açıklaması nasıl uygulanacak?

## Şu anki durum

Deney matrisi, ana ve ek sonuç tabloları ile sınıf-bazlı hata özeti tamamlandı. ICIP yönünde yazar çalışma planı var; ancak bilimsel metin yazarlarca yazılmalı. Bildiri şablona göre sonlandırılmadı ve gönderime hazır değil. Önce sınıf-bazlı hata örüntüsü ve çalışmanın katkı yeterliliği danışmanla karara bağlanmalı; ayrıca Messidor-2 erişim/provenans kaydı ve ekip beyanları açık.

Ek belgeler: [Danışman durum raporu](ADVISOR_STATUS_REPORT.md), [konferans seçenekleri](CONFERENCE_OPTIONS_2027.md), [tamamlama listesi](PAPER_COMPLETION_CHECKLIST.md).
