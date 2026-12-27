# Danışman için acil sonuç özeti

**Tarih:** 27 Aralık 2026  
**Amaç:** Mevcut deneylerin yarınki görüşmede kısa ve doğru biçimde sunulması.

## Tek cümlelik sonuç

APTOS iç testinde modeller iyi sonuç verdi; ancak dış veri kümelerine geçince özellikle grade 1–2 tanımada belirgin performans düşüşü oluştu ve önerilen cross-attention + CORAL modeli hiçbir veri kümesinde en yüksek QWK'yi alamadı.

## Deneylerde ne yapıldı?

- Altı ana model koşulu APTOS üzerinde üç seed (42, 43, 44) ile eğitilip APTOS, Messidor-2, IDRiD ve DDR üzerinde değerlendirildi.
- Buna ek olarak DINOv2 özellikleriyle bir tek-seed doğrusal prob çalıştırıldı. Bu sonuç keşifseldir ve ana karşılaştırmanın parçası değildir.
- Ana sonuç: 18 eğitim koşusu, 1 ek eğitim koşusu ve toplam 76 model-veri kümesi değerlendirmesi.
- Dış testlerde modele ince ayar yapılmadı; dış test sonuçlarıyla eşik/model seçilmedi.

## En önemli sayılar

| Veri kümesi | En yüksek ortalama QWK | Öne çıkan koşul | Kısa yorum |
|---|---:|---|---|
| APTOS iç test | 0.893 ± 0.012 | CoAtNet-0 | İç testte güçlü sonuç |
| Messidor-2 | 0.493 ± 0.054 | CoAtNet-0 | Dış testte düşüş |
| IDRiD | 0.599 ± 0.078 | CoAtNet-0 | Küçük test kümesi (n=103) |
| DDR | 0.314 ± 0.067 | Late fusion + CORAL | Dış testte düşüş |

Önerilen cross-attention + CORAL QWK değerleri sırasıyla **0.870, 0.383, 0.520 ve 0.244** oldu; dört veri kümesinin hiçbirinde en yüksek değildi.

## Dış testlerdeki kritik hata

Üç seed'in sınıf bazlı hata özetinde grade 1 recall Messidor-2'de **%0,1–3,5**, DDR'de **%0–1,8**; grade 2 recall ise sırasıyla **%6,8–17,2** ve **%1,5–6,0** aralığında kaldı. QWK liderleri Messidor-2 görüntülerinin **%84,7**'sini, DDR görüntülerinin **%91,1**'ini grade 0 tahmin etti. Bu, QWK/AUC gibi özet metriklerin sınıf bazlı sorunu tek başına göstermediğini ortaya koyuyor.

Bu sayılar hata örüntüsünü gösterir; sebebini açıklamaz. Kamera farkı, etiket hatası veya belirli bir ön işleme adımı neden olarak kanıtlanmış değildir. Klinik sevk başarısı iddiası da çıkarılamaz.

## Yarın danışmanla alınması gereken karar

1. Bu çalışma, **sabit protokollü model karşılaştırması ve dış veri kümelerinde gözlenen başarısızlık analizi** olarak konferans bildirisine dönüştürülsün mü?
2. Yeni eğitimden önce, hangi somut denetim yapılacak: etiket/provenans, görüntü ön işleme veya model çıktısı? Denetim bir yazılım/veri hatası göstermedikçe dış testlere göre yeniden ayar yapılmamalı.
3. Messidor-2 görüntü paketinin kaynak ve kullanım koşulları çözülebiliyor mu? Bu açık konu gönderim kararını etkileyebilir.

## Dürüst durum

Sonuçlar yeni hibrit model üstünlüğünü desteklemiyor. Buna rağmen, tamamlanmış karşılaştırma ve ciddi dış-test hatasının şeffaf analizi araştırma bulgusu olabilir; konferans katkısı için yeterliliğini danışman ve yazar ekibi değerlendirmeli. Bildiri henüz gönderime hazır değil: veri erişim/provenans konusu, seçilecek konferansın geçerli şablonu ve yazar beyanları açık; bilimsel metni yazarlar yazıp doğrulamalı.

**Kaynak dosyalar:** [Tam danışman brifingi](MEETING_BRIEF.md), [sınıf bazlı hata analizi](CLASS_ERROR_ANALYSIS.md), [tüm ek metrikler](SUPPLEMENTARY_RESULTS.md), [iddia–kanıt eşlemesi](CLAIM_EVIDENCE_MAP.md).
