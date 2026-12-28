# Danışman sunumu — konuşma notları

PDF slaytları: `figures/DR_Advisor_Presentation_2026-12-28.pdf`

Süre önerisi: 10–12 dakika sunum, ardından 10 dakika soru/karar. Sayılar ana sonuç dosyalarıyla aynı dondurulmuş deney matrisinden alınmıştır.

## Slayt 1 — Başlık

Bugün amacım yeni bir modelin üstün olduğunu iddia etmek değil. Tamamlanan kontrollü karşılaştırmanın ne gösterdiğini, dış testlerde hangi sınıflarda sorun yaşandığını ve bildirinin katkısının yeterli olup olmadığını konuşmak.

## Slayt 2 — Soru

Çalışmayı dış genellenebilirlik sorusuna bağlıyoruz. Ana hipotezimiz hibrit model her yerde daha iyi demek değil; eş koşullarda karşılaştırma yapmak. Sonuçlar bu protokol altında hibrit üstünlüğünü desteklemedi.

## Slayt 3 — Veri

APTOS iç test 350 görüntü. Dış setler Messidor-2 1740, IDRiD resmi test 103, DDR test 3725. Grade sıralaması 0'dan 4'e. Dış testlerde tuning yapılmadı. IDRiD'de grade 1 yalnızca 5 örnek; sınıf bazlı oranı yorumlarken bu çok küçük destek sayısını hatırlatmak gerekiyor.

## Slayt 4 — Tasarım

Altı ana koşulun üç seed'i 18 eğitim koşusu eder. DINOv2 doğrusal probu tek seed ile ek olarak eğitildi. 19 koşunun her biri dört veri kümesinde değerlendirildi: 76 koşu-veri kümesi sonucu. DINOv2 web ön eğitimi retinal görüntü örtüşmesi açısından kesin dışlanamadığı için ana karşılaştırmadan ayrı tutuluyor.

## Slayt 5 — Modeller

Model koşullarını aynı omurgalar ve ortak reçeteyle karşılaştırdık. Cross-attention+CORAL önerilen model. Late fusion ve CE karşılaştırmaları kontrollü ablation niyetinde. EfficientNet seed'lerinin kesintisiz RNG akışına sahip olmadığını yöntemsel sınırlama olarak söylemeliyiz.

## Slayt 6 — QWK

QWK ortalama ve seed örnek standart sapması. CoAtNet üç test kümesinde en yüksek gözlenen ortalamayı verdi; DDR'de late fusion önde. Önerilen cross-attention+CORAL hiçbirinde öne çıkmadı. Üç seed genel üstünlük veya istatistiksel anlamlılık iddiasına yetmez. APTOS, eğitimden ayrılmış iç testtir; dış küme değildir.

## Slayt 7 — Dış sonuç

Bu QWK'ler ayrı veri kümelerindeki en yüksek ortalamalardır, tek deploy edilecek model seçimi değildir. Sonuç dağılımı veri kümesine göre değişiyor. Kamera farkı, etiket farkı ya da preprocessing etkisi olarak nedensellik kurmuyoruz.

## Slayt 8 — Sınıf bazlı hata

Bu, sonuçların en kritik bölümü. Tüm altı modelde Messidor ve DDR grade 1–2 recall aralıkları çok düşük. QWK liderleri grade 0'a fazla yığılıyor. Bu, klinik sevk açısından doğrudan kullanım iddiasını engeller. Yine de model çıktısı ve referans etiketler bağımsız klinik incelemeden geçmediği için neden hakkında hüküm vermeyiz.

## Slayt 9 — İkili metrik

Referable DR burada grade 2 ve üzeri. Eşik 0.5 prespecified, dış testte tuning yok. AUC/AP ranking metric; sensitivity/specificity belirli threshold. Büyük dış kümelerde sensitivity düşük. Bu klinik deployment iddiası değil; sadece sabit threshold altında gözlenen sonuç.

## Slayt 10 — Ablasyon/maliyet

Eşleştirilmiş seed farkları tüm veri kümelerinde cross-attention CORAL'ın CoAtNet ve late fusion'dan düşük olduğunu gösteriyor; ancak küçük seed sayısıyla bunları anlamlılık testi diye anlatmayalım. CORAL ile CE farkı dataset-dependent. Maliyet ölçümü tek Apple ARM CPU'ya özgü; hibrit yaklaşık 4.4 kat yavaş, parametre sayıları benzer.

## Slayt 11 — Katkı

Literatürde mimari fikirler zaten var. ‘İlk’ veya yeni mimari iddiası kurmuyoruz. Olası katkı; model kıyasını aynı protokolle yapmak, dış kümeleri ayrı raporlamak ve sınıf hata örüntüsünü saklamadan analiz etmek. Bunun konferans katkısı olarak yeterli olup olmadığını hocayla kararlaştıracağız.

## Slayt 12 — Sınırlılıklar

Özellikle Messidor provenance, hasta düzeyi split, küçük IDRiD ve EfficientNet resume durumlarını saklamayalım. Bu noktalar hem yorum gücünü hem gönderim kararını etkiliyor. Ayrıca bildiri metninin yazarlarca yazılması ve venue'nin güncel formatına göre tamamlanması gerekiyor.

## Slayt 13 — Kararlar

Hocadan dört karar isteyelim: bu katkı yeterli mi; önce hangi teknik/provenance audit yapılmalı; hangi bulgu olursa yeniden eğitim anlamlı; hangi venue ve veri izinleri gerekli. Eğer bug bulunmazsa hedef testi yeniden ayarlamak yerine sonucu şeffaf raporlamak.

## Slayt 14 — Kapanış

Son cümle: Deney matrisi tamamlandı; dış testte ciddi sınıf bazlı sorun var; bu bulgunun konferans katkısı olup olmayacağına danışmanla karar vermek istiyoruz. Soruları al.

## Sorulabilecek sorulara kısa yanıtlar

- **Sonuç kötü mü?** İç APTOS sonucu güçlü; dış testte özellikle grade 1–2 sonuçları zayıf. Bu, iddiayı sınırlar ve raporlanması gereken bulgudur.
- **Neden böyle oldu?** Mevcut analiz nedeni belirlemiyor. Kamera, preprocessing veya etiket sorunlarından birini kanıtlamadık.
- **Eşiği ayarlasak duyarlılık artar mı?** Artabilir; ancak dış test etiketine göre eşik seçmek bağımsız değerlendirmeyi bozar. Yeni eşik ancak ayrı eğitim/kalibrasyon verisi ve önceden belirlenmiş tasarımla incelenmeli.
- **Yarın yeni eğitim yapalım mı?** Önce denetim. Somut hata yoksa hızlı eğitimden yeni, güvenilir üstünlük beklemek gerçekçi değil.
- **Bildiri gönderime hazır mı?** Hayır. Katkı yeterliliği, Messidor-2 erişim/provenansı, venue şablonu, yazar beyanları ve yazarların son bilimsel kontrolü açık.

## Kaynak belgeler

- `MEETING_BRIEF.md`
- `CLASS_ERROR_ANALYSIS.md`
- `SUPPLEMENTARY_RESULTS.md`
- `CLAIM_EVIDENCE_MAP.md`
- `PAPER_COMPLETION_CHECKLIST.md`
