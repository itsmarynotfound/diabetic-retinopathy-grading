# Bizim çalışmaya benzeyen DR literatürü — sade karşılaştırma

**Tarama tarihi:** 28 Aralık 2026  
**Kapsam:** APTOS ile eğitim, beş dereceli DR sınıflandırması, augmentation, CNN/ViT/hibrit karşılaştırması ve bağımsız dış test.  
**Bu belge sistematik derleme değildir.** Yakın ve karar açısından önemli örnekleri özetler; her yayının tam protokolünü gönderimden önce yazarlar yeniden doğrulamalıdır.

## Önce bizim işin kısa tanımı

APTOS üzerinde altı ana model koşulunu üç seed (42, 43, 44) ile eğittik. Her koşulu APTOS iç testinde ve Messidor-2, IDRiD, DDR dış testlerinde değerlendirdik. Dış testlerde ince ayar veya eşik seçimi yapılmadı. Model başına 10 epoch kullanıldı. Şu anki eğitim augmentation'ı yatay çevirme (%50 olasılık) ve ±10° rastgele döndürmedir.

Sonuçlarımızda CoAtNet-0, APTOS, Messidor-2 ve IDRiD'de en yüksek ortalama QWK'yi; late-fusion + CORAL ise DDR'de en yüksek ortalama QWK'yi verdi. Önerilen cross-attention + CORAL hiçbir kümede en yüksek olmadı. Messidor-2 ve DDR'de tüm ana koşullarda grade 1–2 recall düşüktü. Sonuç, genel bir hibrit-model üstünlüğünü desteklemiyor.

## Yakın çalışmalar

| Çalışma | Ne yapmışlar? | Bizimle benzer tarafı | Temel fark ve dikkat |
|---|---|---|---|
| **Natasya ve ark., IEEE AIMS 2026** — kullanıcının eklediği PDF | APTOS'ta dokuz ImageNet modeli karşılaştırmış; validation QWK'ye göre ilk üç modeli soft voting ile birleştirip Grad-CAM göstermiş. Train/validation bölmesi 3.112/550, 20 epoch ve tek seed. ConvNeXt-Tiny validation QWK 0.9086; Top-3 ensemble 0.9084. | Çoklu mimari kıyaslaması, QWK ile sıralama, augmentation ve ensemble/yorumlama var. | **Dış test yok.** Bizdeki üç harici veri kümesi ve 3 seed'li karşılaştırma bu makalede yok. Ensemble, en iyi tek modeli geçmemiş. Augmentation tablosu çok sayıda dönüşüm listeliyor; fakat bazı olasılık/hparametre alanları boş, bu nedenle birebir uygulama tarifi belirsiz. DOI: [10.1109/AIMS71270.2026.11712907](https://doi.org/10.1109/AIMS71270.2026.11712907). |
| **Boumeshed ve ark., Diagnostics 2026** | APTOS'ta ImageNet ön eğitimli EfficientNet-B0 eğitip 1.744 Messidor-2 görüntüsünde sıfır-uyarlamalı dış test yapmış. Dört seed; ayrıca duplicate, preprocessing, calibration ve lesion/frequency özelliklerini incelemiş. Image-only EfficientNet-B0 için dört seed QWK: APTOS 0.882±0.009, Messidor-2 0.410±0.057. | APTOS→Messidor-2 dış doğrulaması, EfficientNet-B0, birden çok seed ve hata nedenlerini araştırma açısından çok yakın. | Tek ana grader/tek dış küme; bizim altı model koşulumuz ve üç dış testimiz yok. Bu makaledeki kalibrasyon/threshold sonuçları doğrudan aynı şey değil; yalnız validasyonla seçilen eşiklerin protokolü ayrıca incelenmeli. Sayılar farklı split ve reçetelerden, doğrudan sıralama yapılamaz. [Makale](https://www.mdpi.com/2075-4418/16/21/3596). |
| **PRISM-DR, Sensors 2026** | FSMT-1 düzeninde yalnız APTOS'u geliştirme kaynağı olarak kullanıp IDRiD, Messidor-2, DDR, EyePACS ve mBRSET üzerinde dış test raporlamış. APTOS-kaynak koşulunda QWK: IDRiD 0.7767, Messidor-2 0.5720, DDR 0.5376. | APTOS-only kaynak ve **bizim kullandığımız üç dış hedefin tamamı** var. Bu, dış hedef kombinasyonunun tek başına yeni olmadığını gösteriyor. | Çok daha büyük/karmaşık ConvNeXtV2-Base tabanlı sistem, multi-crop, frequency fusion ve prototype düzenlileştirmesi; 300 epoch. Makaledeki IDRiD hedef sayısı/split eşlemesi belirsiz: grade sayıları 413 ediyor, dataset özeti 516 diyor. Bu yüzden QWK sayıları bizim 103 görüntülük resmi testle birebir karşılaştırılamaz. [Makale](https://www.mdpi.com/1424-8220/26/14/4515). |
| **ORDER-DR, Frontiers 2026** | APTOS'ta üç seed ile iki yüksek çözünürlüklü EfficientNet-B0 kolunu eğitip APTOS doğrulamasında sabit eşikler seçmiş; Messidor-2'de dış test yapmış. Eğitim augmentation'ı: yatay çevirme, ±10° dönüş, hafif parlaklık/kontrast/doygunluk değişimi. | APTOS-only eğitim, dış Messidor testi, üç seed ve benzer düzeyde temel geometric augmentation var. | Tek dış hedef ve özel çift EfficientNet/risk tasarımı. QWK farkı yalnız augmentation'a bağlanamaz; çözünürlük 384, class balancing ve ordinal risk kolu da farklı. [Makale](https://www.frontiersin.org/journals/endocrinology/articles/10.3389/fendo.2026.1923216/full). |
| **EviProto-DR, Frontiers 2026** | APTOS ve DDR'yi geliştirme/eğitim alanı olarak kullanmış; Messidor-2'yi hiç eğitim veya tuning'e sokmadan dış test olarak tutmuş. Beş seed, 100 epoch, EfficientNet-B4 ve ordinal/prototype/uncertainty bileşenleri kullanmış. | Beş sınıf, APTOS eğitimi, dış Messidor testi, seed tekrarları ve sınıf dengesizliği/ordinal yapı ilgisi var. | DDR de eğitimde kullanıldığı için **APTOS-only çalışma değil**; ayrıca tek dış küme. Augmentation: flip, ±15° dönüş, color jitter, Gaussian blur; grade-aware oversampling de var. Yüksek sonuçları bizimle doğrudan kıyaslamak doğru olmaz. [Makale](https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2026.1941228/full). |

## Eklenen AIMS makalesindeki augmentation bize ne söylüyor?

Makalede yatay/dikey flip, 90° rotasyon, ±15° affine türü dönüş/±%10 ölçekleme, parlaklık-kontrast jitter, HSV jitter ve CLAHE listelenmiş. Bizde şu anda yalnız yatay flip ve ±10° rotasyon var. Yani **augmentation çeşidi bakımından** makaledeki liste daha geniş.

Fakat daha çok dönüşüm kullanmak otomatik olarak daha iyi dış test sonucu demek değildir. AIMS makalesinin ölçtüğü QWK APTOS validation üzerinde; Messidor-2, IDRiD veya DDR dış testleri yok. Ayrıca yöntemde “tüm augmentation'lar p=0.5” denmesine rağmen tabloda HSV/CLAHE olasılıkları belirtilmemiş. Bu makale, “çeşit artırılabilir” fikrine örnek; “biz de aynısını yapınca genelleme düzelir” kanıtı değildir.

Retina görüntüsünde dikkat: şiddetli renk/kontrast değişimi lezyon görünümünü yapaylaştırabilir; büyük crop küçük lezyonu silebilir. Her ekleme APTOS doğrulamada, önceden sabitlenmiş reçeteyle incelenmeli. Dış etiketlere bakıp augmentation seçilmemeli.

## Ortak sonuçlar ve bizim konumumuz

1. **Yalnız APTOS'ta iyi olmak dışarıda iyi olmayı garanti etmiyor.** APTOS→Messidor çalışmalarında QWK düşüşü sık görülen bir durum. Bu, bizim zayıf dış grade 1–2 sonuçlarımızın tekil/şaşırtıcı olmadığını gösterir; onları önemsiz yapmaz.
2. **Augmentation tek başına literatürde çözüm olarak kanıtlanmış değil.** Yakın makaleler renk/geometri dönüşümleri kullanıyor; fakat modeller, çözünürlük, class balancing, loss ve split'ler de farklı. Bir çalışmada daha çok augmentation ile daha iyi QWK görmek, artışın sadece augmentation'dan kaynaklandığını kanıtlamaz.
3. **Bizim dış hedeflerimiz yeni değil.** PRISM-DR APTOS-only koşulunda IDRiD, Messidor-2 ve DDR'yi zaten raporluyor. Bu nedenle “ilk APTOS→üç dış küme testi” iddiası kullanılamaz.
4. **Savunulabilir katkı daha dar:** leakage-controlled APTOS split'inde aynı sabit reçeteyle altı model koşulu/üç seed, eşleştirilmiş fusion/loss kıyaslamaları ve üç dış kümede sınıf bazlı hata raporu. Bu da danışmanın konferans katkısı olarak yeterli bulup bulmamasına bağlı; kesin kabul/yenilik garantisi vermez.
5. **Daha fazla augmentation deneyi yapılırsa**, eski ana tablo korunmalı. Aynı modelde “mevcut augmentation” ve “önceden tanımlanmış genişletilmiş augmentation” koşulları aynı split, seed, epoch ve reçeteyle karşılaştırılmalı; önce APTOS validation'da karar verilmeli. Bu yeni ve keşifsel ablation'dır. Sırf AIMS tablosundaki bütün dönüşümleri ekleyip modelin iyileştiğini varsayamayız.

## Terimler — kısa ve basit

- **Augmentation (veri artırma):** Aynı eğitim görüntüsünün farklı bir dönüşmüş görünümünü eğitim sırasında oluşturmak. Dosya sayısını kalıcı artırmak zorunda değildir. Bizde flip ve rotasyon her epoch'ta rastgele uygulanır.
- **Epoch:** Modelin eğitim kümesini bir kez görmesi. 10 epoch, “10 yeni veri kopyası” anlamına gelmez.
- **Seed:** Rastgele sayıların başlangıç ayarı. Farklı seed ile eğitim farklı sıraya/başlangıca sahip olur; tekrarların oynaklığını görmeye yarar.
- **Validation (doğrulama):** Model/ayar kararlarını vermek için eğitimden ayrılmış veri. Nihai bağımsız test gibi yorumlanmamalı.
- **Internal test (iç test):** Eğitim kaynağı APTOS içindeki, model seçiminde kullanılmayan sabit test bölümü.
- **External validation (dış doğrulama):** Başka veri kaynağında, model yeniden eğitilmeden/uyarlanmadan değerlendirme. Yeni kamera, kurum veya veri hazırlama farklarına dayanıklılığı sınar.
- **Domain shift (alan/veri dağılımı kayması):** Eğitim ve test görüntülerinin görünüşü, sınıf oranı veya etiket üretme biçimi farklı olduğunda oluşan fark. Hatanın nedeni tek başına bu terimle kanıtlanmış olmaz.
- **QWK:** 0–4 gibi sıralı sınıflarda uzak dereceler arasındaki hataya daha büyük ceza veren uyum ölçüsü. Grade 1'i kaçırma gibi sınıf bazlı sorunları tek başına göstermez.
- **Recall (duyarlılık):** Gerçekten o sınıfta olanların ne kadarını doğru buldu. Grade 1 recall %5 ise gerçek grade 1 örneklerin 100'de 5'i grade 1 tahmin edilmiştir.
- **Macro-F1:** Her sınıfın F1'ını eşit ağırlıkla ortalar; küçük sınıfların da görünmesini sağlar.
- **Ablation (bileşen deneyi):** Bir bileşeni değiştirip diğer koşulları aynı tutmak; örneğin aynı modelde mevcut augmentation ile genişletilmiş augmentation'ı kıyaslamak.
- **Zero-shot / target adaptation yok:** Hedef test veri kümesine göre eğitim veya ayar yapılmadan test etmek. Bu, hedef dağılımında eşik seçimi yapılmadığını da ayrıca söylemeyi gerektirir.
- **CORAL:** Sınıfları sıralı görerek kümülatif eşik görevleriyle eğitim yapan ordinal kayıp/yöntem. “QWK kullandık” demek CORAL kullandık demek değildir.
- **Calibration (kalibrasyon):** Modelin verdiği olasılıkların güvenilirliği; örneğin %80 güven dediği tahminler yaklaşık %80 oranında doğru mu?

## Hocaya sade anlatım

“Literatürde APTOS üzerinde çok sayıda mimari ve daha kapsamlı augmentation kullanan işler var; bunların bir kısmı yalnız APTOS doğrulamasında kalıyor. APTOS’tan Messidor-2’ye dış test yapan ve hatta APTOS-only olarak IDRiD, Messidor-2, DDR'yi birlikte değerlendiren yakın çalışmalar da var. Bu yüzden bizim yeniliğimiz ‘ilk dış test’ veya ‘yeni hibrit’ olamaz. Bizim sonuç, sabit ve leakage-kontrollü APTOS protokolünde altı modeli üç seed ile karşılaştırmamız ve dış testlerdeki sınıf bazlı bozulmayı açıkça raporlamamız olabilir. Hocam, bu kapsam bildiri için yeterli mi? Daha fazla augmentation istenirse bunu ana sonuçların yerine değil, aynı koşullarda kontrollü ek ablasyon olarak yapalım mı?”

## Kaynaklar

- Natasya et al. (2026), *Multi-Architecture Benchmarking and Explainable Ensemble Learning for Diabetic Retinopathy Grading on APTOS 2019*, IEEE AIMS 2026. [DOI](https://doi.org/10.1109/AIMS71270.2026.11712907). PDF user-provided copy.
- Boumeshed et al. (2026), *A Modular Diabetic Retinopathy Analysis Framework for Lesion Segmentation and Severity Grading: Cross-Dataset External Validation from APTOS to Messidor-2*, Diagnostics 16(21):3596. [Publisher](https://www.mdpi.com/2075-4418/16/21/3596).
- *Toward Reliable Diabetic Retinopathy Screening* (2026), PRISM-DR and fixed-source/multi-target evaluation, Sensors 26(14):4515. [Publisher](https://www.mdpi.com/1424-8220/26/14/4515).
- *ORDER-DR: External validation of severity grading and referable-risk stratification from fundus images* (2026). [Frontiers](https://www.frontiersin.org/journals/endocrinology/articles/10.3389/fendo.2026.1923216/full).
- *Ordinal prototype learning with evidential uncertainty for uncertainty-aware diabetic retinopathy grading* (2026), EviProto-DR. [Frontiers](https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2026.1941228/full).

