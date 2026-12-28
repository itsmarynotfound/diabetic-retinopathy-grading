#!/usr/bin/env python3
"""Build the advisor-facing DR project slide deck and speaker notes."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/figures/DR_Advisor_Presentation_2026-12-28.pdf"
NOTES = ROOT / "docs/ADVISOR_PRESENTATION_NOTES.md"
W, H = 13.333 * inch, 7.5 * inch

FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
pdfmetrics.registerFont(TTFont("Arial", FONT))
pdfmetrics.registerFont(TTFont("Arial-Bold", FONT_BOLD))

NAVY = colors.HexColor("#14263D")
BLUE = colors.HexColor("#315B85")
TEAL = colors.HexColor("#1A8A83")
ORANGE = colors.HexColor("#E69A3A")
INK = colors.HexColor("#203044")
MUTED = colors.HexColor("#5F6E7C")
PALE = colors.HexColor("#F3F6F9")
LINE = colors.HexColor("#D9E1E8")
WHITE = colors.white
RED = colors.HexColor("#A83C42")

styles = {
    "title": ParagraphStyle("title", fontName="Arial-Bold", fontSize=29, leading=35, textColor=WHITE),
    "subtitle": ParagraphStyle("subtitle", fontName="Arial", fontSize=15, leading=21, textColor=colors.HexColor("#DCE7F2")),
    "h": ParagraphStyle("h", fontName="Arial-Bold", fontSize=23, leading=27, textColor=NAVY),
    "body": ParagraphStyle("body", fontName="Arial", fontSize=13, leading=18, textColor=INK),
    "small": ParagraphStyle("small", fontName="Arial", fontSize=10.2, leading=13.5, textColor=MUTED),
    "cardh": ParagraphStyle("cardh", fontName="Arial-Bold", fontSize=15, leading=18, textColor=NAVY),
    "card": ParagraphStyle("card", fontName="Arial", fontSize=11.5, leading=15.5, textColor=INK),
    "table": ParagraphStyle("table", fontName="Arial", fontSize=10.2, leading=13, textColor=INK),
    "table_small": ParagraphStyle("table_small", fontName="Arial", fontSize=8.8, leading=11, textColor=INK),
    "white": ParagraphStyle("white", fontName="Arial", fontSize=14, leading=20, textColor=WHITE),
}


def para(c: canvas.Canvas, text: str, x: float, top: float, width: float, style="body") -> float:
    p = Paragraph(text, styles[style])
    _, height = p.wrap(width, H)
    p.drawOn(c, x, top - height)
    return height


def base(c: canvas.Canvas, title: str, number: int, section: str = "DANIŞMAN GÖRÜŞMESİ") -> None:
    c.setFillColor(PALE)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(TEAL)
    c.rect(0, H - 0.13 * inch, W, 0.13 * inch, stroke=0, fill=1)
    para(c, title, 0.62 * inch, H - 0.43 * inch, W - 1.24 * inch, "h")
    c.setStrokeColor(LINE)
    c.line(0.62 * inch, 0.48 * inch, W - 0.62 * inch, 0.48 * inch)
    c.setFillColor(MUTED)
    c.setFont("Arial", 8.5)
    c.drawString(0.62 * inch, 0.27 * inch, section)
    c.drawRightString(W - 0.62 * inch, 0.27 * inch, f"{number:02d}")


def bullet_list(c: canvas.Canvas, items: list[str], x: float, top: float, width: float, fs=13, gap=12, color=TEAL) -> None:
    style = ParagraphStyle("bullet", fontName="Arial", fontSize=fs, leading=fs * 1.42, textColor=INK)
    y = top
    for item in items:
        c.setFillColor(color)
        c.circle(x + 0.07 * inch, y - 9, 3, stroke=0, fill=1)
        p = Paragraph(item, style)
        _, h = p.wrap(width - 0.25 * inch, H)
        p.drawOn(c, x + 0.25 * inch, y - h)
        y -= h + gap


def card(c: canvas.Canvas, x: float, top: float, width: float, height: float, heading: str, body: str, accent=TEAL) -> None:
    y = top - height
    c.setFillColor(WHITE)
    c.roundRect(x, y, width, height, 10, stroke=0, fill=1)
    c.setFillColor(accent)
    c.roundRect(x, y, 0.09 * inch, height, 5, stroke=0, fill=1)
    para(c, heading, x + 0.24 * inch, top - 0.20 * inch, width - 0.43 * inch, "cardh")
    para(c, body, x + 0.24 * inch, top - 0.58 * inch, width - 0.43 * inch, "card")


def table(c: canvas.Canvas, rows: list[list[str]], x: float, top: float, widths: list[float], small=False, aligns=None, row_heights=None) -> float:
    st = "table_small" if small else "table"
    data = [[Paragraph(str(cell), styles[st]) for cell in row] for row in rows]
    t = Table(data, colWidths=widths, rowHeights=row_heights, repeatRows=1)
    cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("FONTNAME", (0, 0), (-1, 0), "Arial-Bold"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("GRID", (0, 0), (-1, -1), 0.45, LINE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, colors.HexColor("#F7F9FB")]),
    ]
    if aligns:
        for col, alignment in enumerate(aligns):
            cmds.append(("ALIGN", (col, 1), (col, -1), alignment))
    t.setStyle(TableStyle(cmds))
    _, height = t.wrap(sum(widths), H)
    t.drawOn(c, x, top - height)
    return height


def start_slide(c: canvas.Canvas, title: str, number: int, notes: list[str]) -> None:
    base(c, title, number)
    notes.append(f"## Slayt {number}: {title}\n\n" + "\n\n".join(notes.pop() if False else []))


def make_deck() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(OUT), pagesize=(W, H), pageCompression=1)
    c.setTitle("DR grading: dış doğrulama sonuçları ve proje kararı")
    c.setAuthor("Araştırma ekibi")
    note_sections: list[tuple[str, str]] = []

    # 1 — Title
    c.setFillColor(NAVY)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(TEAL)
    c.rect(0, 0, 0.22 * inch, H, stroke=0, fill=1)
    c.setFillColor(ORANGE)
    c.circle(W - 1.10 * inch, H - 1.05 * inch, 0.36 * inch, stroke=0, fill=1)
    para(c, "APTOS ile eğitilen DR modellerinde<br/>dış veri kümesi performansı", 0.95 * inch, H - 1.15 * inch, 10.5 * inch, "title")
    para(c, "Kontrollü karşılaştırma, sınıf bazlı hatalar ve bildiri için karar", 0.98 * inch, H - 2.65 * inch, 10.7 * inch, "subtitle")
    c.setFillColor(colors.HexColor("#AEC2D6")); c.setFont("Arial", 11)
    c.drawString(0.98 * inch, 1.20 * inch, "Danışman görüşmesi · 28 Aralık 2026")
    c.drawString(0.98 * inch, 0.83 * inch, "Beş sınıflı DR derecelendirmesi · 3 dış test kümesi")
    c.showPage()
    note_sections.append(("Slayt 1 — Başlık", "Bugün amacım yeni bir modelin üstün olduğunu iddia etmek değil. Tamamlanan kontrollü karşılaştırmanın ne gösterdiğini, dış testlerde hangi sınıflarda sorun yaşandığını ve bildirinin katkısının yeterli olup olmadığını konuşmak."))

    # 2 — question
    base(c, "Araştırma sorusu ve çalışma iddiası", 2)
    card(c, 0.72*inch, H-1.22*inch, 5.85*inch, 2.0*inch, "Araştırma sorusu", "APTOS üzerinde eğitilen farklı CNN, ViT ve hibrit modeller, eğitimde görmedikleri retinal veri kümelerinde beş DR derecesini ne kadar tutarlı sınıflandırıyor?", TEAL)
    card(c, 6.78*inch, H-1.22*inch, 5.85*inch, 2.0*inch, "Önceden belirlenen karşılaştırma", "Aynı veri bölmesi, sabit eğitim reçetesi ve üç seed ile model ailelerini; ayrıca füzyon ve kayıp seçimlerini karşılaştırmak.", BLUE)
    para(c, "Bu sunumun ana mesajı", 0.85*inch, H-3.75*inch, 3.1*inch, "cardh")
    para(c, "İç testte güçlü performans, dış testte sınıf ve veri kümesine göre değişen sonuçlarla birlikte görülüyor. Önerilen cross-attention + CORAL koşulu genel üstünlük göstermedi.", 0.85*inch, H-4.20*inch, 11.4*inch, "body")
    para(c, "İddia sınırı: Bu, retrospektif model karşılaştırmasıdır; klinik doğrulama veya yeni mimari üstünlüğü çalışması değildir.", 0.85*inch, H-5.30*inch, 11.4*inch, "small")
    c.showPage()
    note_sections.append(("Slayt 2 — Soru", "Çalışmayı dış genellenebilirlik sorusuna bağlıyoruz. Ana hipotezimiz hibrit model her yerde daha iyi demek değil; eş koşullarda karşılaştırma yapmak. Sonuçlar bu protokol altında hibrit üstünlüğünü desteklemedi."))

    # 3 — data
    base(c, "Veri kümeleri ve değerlendirme kapsamı", 3)
    rows = [
        ["Küme", "Kullanım", "Test n", "Grade 0/1/2/3/4"],
        ["APTOS 2019", "Eğitim / doğrulama / iç test", "350 iç test", "180 / 34 / 92 / 17 / 27"],
        ["Messidor-2", "Dış test", "1.740", "1.017 / 268 / 345 / 75 / 35"],
        ["IDRiD", "Resmî test bölümü", "103", "34 / 5 / 32 / 19 / 13"],
        ["DDR", "Orijinal test bölümü", "3.725", "1.846 / 189 / 1.344 / 71 / 275"],
    ]
    table(c, rows, 0.72*inch, H-1.30*inch, [1.55*inch, 2.6*inch, 1.2*inch, 4.65*inch])
    card(c, 0.72*inch, H-4.10*inch, 5.85*inch, 1.55*inch, "Dış test kuralı", "Hedef veri üzerinde ince ayar, eşik seçimi veya hedef istatistiğiyle normalizasyon yapılmadı.", TEAL)
    card(c, 6.78*inch, H-4.10*inch, 5.85*inch, 1.55*inch, "Sınıf dengesizliği", "Veri kümelerinin grade dağılımları farklı. Bu nedenle her veri kümesi ayrı raporlandı.", ORANGE)
    para(c, "Etiket sırası: 0 no DR · 1 mild · 2 moderate · 3 severe · 4 proliferative DR. Messidor-2 etiket kaynağı ve erişim zinciri ayrıca netleştirilmeli.", 0.85*inch, H-6.05*inch, 11.6*inch, "small")
    c.showPage()
    note_sections.append(("Slayt 3 — Veri", "APTOS iç test 350 görüntü. Dış setler Messidor-2 1740, IDRiD resmi test 103, DDR test 3725. Grade sıralaması 0'dan 4'e. Dış testlerde tuning yapılmadı. IDRiD'de grade 1 yalnızca 5 örnek; sınıf bazlı oranı yorumlarken bu çok küçük destek sayısını hatırlatmak gerekiyor."))

    # 4 — design
    base(c, "Deney tasarımı ve tamamlanan koşular", 4)
    flow = [
        ("APTOS eğitim", "Model parametreleri yalnız eğitim verisiyle öğrenildi"),
        ("APTOS doğrulama", "Checkpoint seçimi; sabit tarif"),
        ("Dondurulmuş test", "APTOS iç test + 3 harici test kümesi"),
    ]
    x0, gap, cw = 0.78*inch, 0.35*inch, 3.80*inch
    for i, (head, body) in enumerate(flow):
        x = x0 + i*(cw+gap)
        card(c, x, H-1.55*inch, cw, 1.75*inch, head, body, [TEAL, BLUE, ORANGE][i])
        if i < 2:
            c.setFillColor(MUTED); c.setFont("Arial-Bold", 21); c.drawString(x+cw+0.08*inch, H-2.45*inch, "→")
    rows = [
        ["Ana modeller", "Seed", "Eğitim koşusu"],
        ["6 model koşulu × 4 veri kümesi", "42, 43, 44", "18"],
        ["DINOv2 doğrusal probu × 4 veri kümesi", "Tek seed", "1 ek"],
        ["Toplam dondurulmuş değerlendirme", "19 koşu", "76 model-küme"],
    ]
    table(c, rows, 1.10*inch, H-4.05*inch, [5.5*inch, 2.3*inch, 2.6*inch])
    para(c, "Bir koşu, tek model/seed eğitimidir. Değerlendirme sayısı = model/seed koşusu × 4 veri kümesi.", 1.12*inch, H-6.05*inch, 10.5*inch, "small")
    c.showPage()
    note_sections.append(("Slayt 4 — Tasarım", "Altı ana koşulun üç seed'i 18 eğitim koşusu eder. DINOv2 doğrusal probu tek seed ile ek olarak eğitildi. 19 koşunun her biri dört veri kümesinde değerlendirildi: 76 koşu-veri kümesi sonucu. DINOv2 web ön eğitimi retinal görüntü örtüşmesi açısından kesin dışlanamadığı için ana karşılaştırmadan ayrı tutuluyor."))

    # 5 — models
    base(c, "Karşılaştırılan model koşulları", 5)
    rows = [
        ["Model", "Yapı / amaç", "Ön eğitim"],
        ["EfficientNet-B0", "CNN baseline", "ImageNet"],
        ["DeiT-S", "ViT baseline", "ImageNet"],
        ["CoAtNet-0", "Hazır CNN–Transformer hibriti", "ImageNet"],
        ["Cross-attention + CORAL", "Önerilen füzyon + ordinal kayıp", "ImageNet dalları"],
        ["Late fusion + CORAL", "Geç füzyon + ordinal kayıp", "ImageNet dalları"],
        ["Cross-attention + CE", "Füzyon sabit, kayıp karşılaştırması", "ImageNet dalları"],
        ["DINOv2 linear probe", "Dondurulmuş özellik + doğrusal başlık; ek", "Web ön eğitim"],
    ]
    table(c, rows, 0.72*inch, H-1.22*inch, [2.75*inch, 5.5*inch, 2.65*inch], small=True)
    card(c, 0.72*inch, H-5.05*inch, 5.85*inch, 1.32*inch, "Sabit reçete", "Ana koşullarda aynı epoch sayısı ve ortak eğitim ayarları kullanıldı.", TEAL)
    card(c, 6.78*inch, H-5.05*inch, 5.85*inch, 1.32*inch, "Seed caveat", "EfficientNet-B0 üç seed'i de kesinti sonrası devam etti; RNG yeniden başladı.", ORANGE)
    c.showPage()
    note_sections.append(("Slayt 5 — Modeller", "Model koşullarını aynı omurgalar ve ortak reçeteyle karşılaştırdık. Cross-attention+CORAL önerilen model. Late fusion ve CE karşılaştırmaları kontrollü ablation niyetinde. EfficientNet seed'lerinin kesintisiz RNG akışına sahip olmadığını yöntemsel sınırlama olarak söylemeliyiz."))

    # 6 — result table
    base(c, "Birincil sonuç: beş sınıflı QWK", 6)
    rows = [
        ["Model", "APTOS", "Messidor-2", "IDRiD", "DDR"],
        ["EfficientNet-B0", "0.847 ± .019", "0.442 ± .068", "0.492 ± .034", "0.291 ± .038"],
        ["DeiT-S", "0.839 ± .021", "0.323 ± .051", "0.425 ± .150", "0.246 ± .100"],
        ["CoAtNet-0", "0.893 ± .012", "0.493 ± .054", "0.599 ± .078", "0.303 ± .088"],
        ["Cross-attn + CORAL", "0.870 ± .022", "0.383 ± .114", "0.520 ± .079", "0.244 ± .017"],
        ["Late fusion + CORAL", "0.878 ± .013", "0.439 ± .064", "0.526 ± .119", "0.314 ± .067"],
        ["Cross-attn + CE", "0.884 ± .004", "0.396 ± .044", "0.500 ± .012", "0.223 ± .088"],
    ]
    h = table(c, rows, 0.75*inch, H-1.25*inch, [2.7*inch, 2.1*inch, 2.1*inch, 2.1*inch, 2.1*inch], small=True)
    para(c, "Hücreler: seed 42/43/44 ortalaması ± örnek standart sapması. Kalın yıldız yerine küme liderleri turkuazla işaretli.", 0.78*inch, H-1.50*inch-h, 11.4*inch, "small")
    para(c, "Gözlenen liderler: CoAtNet-0 APTOS, Messidor-2 ve IDRiD'de; late fusion + CORAL DDR'de. Cross-attention + CORAL hiçbir kümede lider değil.", 0.80*inch, H-2.20*inch-h, 11.5*inch, "body")
    # Highlight leader cells in visible grid.
    c.setStrokeColor(TEAL); c.setLineWidth(1.7)
    # Table origin y, column bounds: leader row/cell rectangles based on row count.
    row_h = h / len(rows)
    for col, row_idx in [(1,3),(2,3),(3,3),(4,5)]:
        x = 0.75*inch + sum([2.7,2.1,2.1,2.1,2.1][0:col])*inch
        y = H-1.25*inch - (row_idx+1)*row_h
        c.roundRect(x+2, y+2, [2.7,2.1,2.1,2.1,2.1][col]*inch-4, row_h-4, 4, stroke=1, fill=0)
    c.showPage()
    note_sections.append(("Slayt 6 — QWK", "QWK ortalama ve seed örnek standart sapması. CoAtNet üç test kümesinde en yüksek gözlenen ortalamayı verdi; DDR'de late fusion önde. Önerilen cross-attention+CORAL hiçbirinde öne çıkmadı. Üç seed genel üstünlük veya istatistiksel anlamlılık iddiasına yetmez. APTOS, eğitimden ayrılmış iç testtir; dış küme değildir."))

    # 7 — external gap
    base(c, "İç testten dış teste geçiş: aynı model, farklı sonuç", 7)
    # numeric cards
    vals = [("APTOS", "0.893", "CoAtNet-0", "İç test"), ("Messidor-2", "0.493", "CoAtNet-0", "Dış test"), ("IDRiD", "0.599", "CoAtNet-0", "Dış test"), ("DDR", "0.314", "Late fusion", "Dış test")]
    for i, (name, score, model, typ) in enumerate(vals):
        x = 0.72*inch + i*3.02*inch
        card(c, x, H-1.42*inch, 2.78*inch, 2.08*inch, name, f"<font size='25' color='#1A8A83'><b>{score}</b></font><br/>{model}<br/>{typ}", TEAL if i == 0 else BLUE)
    para(c, "Önemli yorum", 0.82*inch, H-4.05*inch, 2.0*inch, "cardh")
    bullet_list(c, [
        "Aynı eğitim bölmesi ve reçete korunmasına rağmen QWK dış kümelerde değişiyor.",
        "Bu tablo dış genellenebilirliğin veri kümesine bağlı olduğunu gösteriyor; tek başına sebebi açıklamıyor.",
        "CoAtNet'in üç kümedeki liderliği, test kümelerinde model seçimi yapıldığı anlamına gelmez; liderlik yalnız sonuçları özetlemek için veriliyor.",
    ], 0.82*inch, H-4.52*inch, 11.5*inch, fs=12.5, gap=8)
    c.showPage()
    note_sections.append(("Slayt 7 — Dış sonuç", "Bu QWK'ler ayrı veri kümelerindeki en yüksek ortalamalardır, tek deploy edilecek model seçimi değildir. Sonuç dağılımı veri kümesine göre değişiyor. Kamera farkı, etiket farkı ya da preprocessing etkisi olarak nedensellik kurmuyoruz."))

    # 8 — class recall
    base(c, "Kritik bulgu: grade 1–2 dış test recall düşük", 8)
    rows = [
        ["Dış küme", "Grade 1 recall", "Grade 2 recall", "QWK liderinin grade 0 tahmini"],
        ["Messidor-2", "%0,1–3,5", "%6,8–17,2", "%84,7 (gerçek grade 0: %58,4)"],
        ["DDR", "%0–1,8", "%1,5–6,0", "%91,1 (gerçek grade 0: %49,6)"],
    ]
    table(c, rows, 0.75*inch, H-1.30*inch, [2.2*inch, 2.3*inch, 2.3*inch, 4.7*inch])
    card(c, 0.75*inch, H-3.25*inch, 5.70*inch, 1.70*inch, "Bu ne demek?", "Hatalar yalnızca önerilen hibritte görünmüyor; düşük grade 1–2 recall altı ana model koşulunun tamamında görülüyor.", RED)
    card(c, 6.65*inch, H-3.25*inch, 5.70*inch, 1.70*inch, "Ne demek değil?", "Tek başına kamera kayması, etiket kalitesi veya belirli bir dönüşümün neden olduğunu kanıtlamıyor.", ORANGE)
    para(c, "Recall aralıkları üç seed'in birleştirilmiş karışıklık matrislerinden; IDRiD için grade 1 desteği yalnızca 5 görüntüdür.", 0.82*inch, H-5.55*inch, 11.2*inch, "small")
    c.showPage()
    note_sections.append(("Slayt 8 — Sınıf bazlı hata", "Bu, sonuçların en kritik bölümü. Tüm altı modelde Messidor ve DDR grade 1–2 recall aralıkları çok düşük. QWK liderleri grade 0'a fazla yığılıyor. Bu, klinik sevk açısından doğrudan kullanım iddiasını engeller. Yine de model çıktısı ve referans etiketler bağımsız klinik incelemeden geçmediği için neden hakkında hüküm vermeyiz."))

    # 9 — binary metrics
    base(c, "İkili sevk metriği: sıralama ile çalışma noktası farklı", 9)
    card(c, 0.78*inch, H-1.38*inch, 5.75*inch, 2.20*inch, "Sabit referable tanımı", "Pozitif = grade ≥ 2. Skor = P(grade 2)+P(grade 3)+P(grade 4). Eşik 0,5 olarak sabit; hedef veride ayarlanmadı.", TEAL)
    card(c, 6.78*inch, H-1.38*inch, 5.75*inch, 2.20*inch, "Dış test duyarlılığı", "Messidor-2: %18,6–35,3<br/>DDR: %11,0–18,6<br/><br/>Özgüllük yüksek olsa da duyarlılık düşük.", RED)
    para(c, "AUC / AP modelin pozitifleri sıralamadaki başarısını özetler. Eşik 0,5'teki duyarlılık ise belirli bir çalışma noktasını anlatır. İyi AUC/AP tek başına klinik sevk eşiğinin uygun olduğunu göstermez.", 0.85*inch, H-4.12*inch, 11.4*inch, "body")
    para(c, "Bu retrospektif sonuçlar klinik karar eşiği önerisi değildir.", 0.85*inch, H-5.48*inch, 11.4*inch, "small")
    c.showPage()
    note_sections.append(("Slayt 9 — İkili metrik", "Referable DR burada grade 2 ve üzeri. Eşik 0.5 prespecified, dış testte tuning yok. AUC/AP ranking metric; sensitivity/specificity belirli threshold. Büyük dış kümelerde sensitivity düşük. Bu klinik deployment iddiası değil; sadece sabit threshold altında gözlenen sonuç."))

    # 10 — ablations and cost
    base(c, "Ablasyon ve maliyet: üstünlük tutarlı değil", 10)
    rows = [
        ["Karşılaştırma", "APTOS", "Messidor-2", "IDRiD", "DDR"],
        ["Cross-attn CORAL − CoAtNet QWK", "−0.022", "−0.109", "−0.079", "−0.059"],
        ["Cross-attn CORAL − Late fusion QWK", "−0.007", "−0.056", "−0.006", "−0.069"],
        ["CORAL − unweighted CE QWK", "−0.014", "−0.013", "+0.020", "+0.021"],
    ]
    table(c, rows, 0.75*inch, H-1.32*inch, [4.0*inch, 1.55*inch, 1.8*inch, 1.45*inch, 1.35*inch], small=True)
    para(c, "Seed eşleştirmeli farklar tanımlayıcıdır; inferans testi değildir. CORAL–CE farkının işareti veri kümesine göre değişiyor.", 0.82*inch, H-3.10*inch, 11.4*inch, "small")
    card(c, 0.78*inch, H-3.72*inch, 5.75*inch, 1.65*inch, "Model boyutu", "Cross-attention + CORAL: 26,63 M parametre<br/>CoAtNet-0: 26,67 M parametre", BLUE)
    card(c, 6.78*inch, H-3.72*inch, 5.75*inch, 1.65*inch, "Ölçülen CPU gecikmesi", "Cross-attention + CORAL: 101,84 ms p50<br/>CoAtNet-0: 23,11 ms p50<br/>Aynı Apple ARM CPU; cihaz özel ölçüm.", ORANGE)
    c.showPage()
    note_sections.append(("Slayt 10 — Ablasyon/maliyet", "Eşleştirilmiş seed farkları tüm veri kümelerinde cross-attention CORAL'ın CoAtNet ve late fusion'dan düşük olduğunu gösteriyor; ancak küçük seed sayısıyla bunları anlamlılık testi diye anlatmayalım. CORAL ile CE farkı dataset-dependent. Maliyet ölçümü tek Apple ARM CPU'ya özgü; hibrit yaklaşık 4.4 kat yavaş, parametre sayıları benzer."))

    # 11 — contribution / literature
    base(c, "Literatür karşısında savunulabilir katkı", 11)
    card(c, 0.78*inch, H-1.40*inch, 5.75*inch, 2.05*inch, "Literatürde zaten var", "CNN–Transformer hibritleri, dikkatli füzyon, ordinal DR sınıflandırması ve APTOS'tan dış veri kümelerine test önceki çalışmalarda kullanılmıştır.", ORANGE)
    card(c, 6.78*inch, H-1.40*inch, 5.75*inch, 2.05*inch, "Bu çalışmanın olası katkısı", "Aynı sabit protokol altında tekrarlı karşılaştırma, üç dış kümede sonuçların ayrı raporlanması ve sınıf bazlı başarısızlığın şeffaf analizi.", TEAL)
    para(c, "Güvenli anlatım", 0.85*inch, H-4.05*inch, 2.2*inch, "cardh")
    bullet_list(c, [
        "“Bu protokolde ve bu veri bölmelerinde gözlenen sonuçlar…”",
        "“Önerilen cross-attention + CORAL koşulu genel üstünlük göstermedi.”",
        "“Grade 1–2 dış test hataları daha ayrıntılı doğrulama gerektiriyor.”",
    ], 0.85*inch, H-4.48*inch, 11.4*inch, fs=12.5, gap=8)
    c.showPage()
    note_sections.append(("Slayt 11 — Katkı", "Literatürde mimari fikirler zaten var. ‘İlk’ veya yeni mimari iddiası kurmuyoruz. Olası katkı; model kıyasını aynı protokolle yapmak, dış kümeleri ayrı raporlamak ve sınıf hata örüntüsünü saklamadan analiz etmek. Bunun konferans katkısı olarak yeterli olup olmadığını hocayla kararlaştıracağız."))

    # 12 — limitations
    base(c, "Sınırlılıklar ve gönderim önündeki açık konular", 12)
    bullet_list(c, [
        "Messidor-2 görüntü paketi üçüncü taraf Kaggle sürümünden; lisans kartı ve erişim kaydı arşivlenmemiş. Etiket eşleşmesi görüntü kullanım iznini kanıtlamaz.",
        "APTOS bölmeleri görüntü düzeyinde; hasta kimliği olmadığı için hasta düzeyinde bağımsızlık iddiası yok.",
        "IDRiD dış test n=103; grade 1'de beş görüntü var.",
        "EfficientNet-B0 üç seed'i kesinti sonrası devam ettirildi ve RNG yeniden başladı.",
        "Sabit hiperparametre reçetesi kullanıldı; her mimariye özel kapsamlı tuning yapılmadı.",
        "DINOv2 tek seed ve olası web ön eğitim örtüşmesi nedeniyle keşifseldir.",
        "Konferans şablonu, yazar beyanları ve bilimsel metnin yazarlarca son kontrolü tamamlanmalı.",
    ], 0.85*inch, H-1.32*inch, 11.5*inch, fs=12.2, gap=8, color=ORANGE)
    c.showPage()
    note_sections.append(("Slayt 12 — Sınırlılıklar", "Özellikle Messidor provenance, hasta düzeyi split, küçük IDRiD ve EfficientNet resume durumlarını saklamayalım. Bu noktalar hem yorum gücünü hem gönderim kararını etkiliyor. Ayrıca bildiri metninin yazarlarca yazılması ve venue'nin güncel formatına göre tamamlanması gerekiyor."))

    # 13 — decisions
    base(c, "Hocayla bugün netleştirelim: kararlar ve 24 saatlik plan", 13)
    rows = [
        ["Karar", "Önerilen sonraki adım"],
        ["Katkı yeterli mi?", "Sınıf bazlı dış başarısızlık + kontrollü karşılaştırma çerçevesini danışmanla kararlaştır."],
        ["Önce ne denetlensin?", "Etiket/provenans, görüntü ön işleme ve prediction decoding için sınırlı, kayıtlı sanity audit."],
        ["Yeni eğitim gerekir mi?", "Yalnızca denetim somut bir yazılım/veri hatası bulursa; aynı protokolü önceden dondur."],
        ["Konferans ve izinler?", "Venue kararını, şablonu ve Messidor-2 erişim/provenance yolunu netleştir."],
    ]
    table(c, rows, 0.78*inch, H-1.28*inch, [3.05*inch, 8.55*inch], small=True)
    c.setFillColor(NAVY); c.roundRect(0.82*inch, 0.83*inch, 11.65*inch, 0.70*inch, 8, stroke=0, fill=1)
    para(c, "Hedef: sonucu olduğundan iyi göstermek değil; neyi bildiğimizi, neyi bilmediğimizi ve sıradaki kararı netleştirmek.", 1.02*inch, 1.38*inch, 11.2*inch, "white")
    c.showPage()
    note_sections.append(("Slayt 13 — Kararlar", "Hocadan dört karar isteyelim: bu katkı yeterli mi; önce hangi teknik/provenance audit yapılmalı; hangi bulgu olursa yeniden eğitim anlamlı; hangi venue ve veri izinleri gerekli. Eğer bug bulunmazsa hedef testi yeniden ayarlamak yerine sonucu şeffaf raporlamak."))

    # 14 — closing
    c.setFillColor(NAVY); c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(TEAL); c.rect(0, H-0.13*inch, W, 0.13*inch, stroke=0, fill=1)
    para(c, "Kapanış", 0.85*inch, H-0.75*inch, 4*inch, "subtitle")
    para(c, "Deney matrisi tamamlandı.<br/>Dış testte sınıf bazlı sorun açık.<br/>Katkı çerçevesi danışman kararı bekliyor.", 0.85*inch, H-1.40*inch, 11.3*inch, "title")
    para(c, "Sorular ve öneriler", 0.88*inch, 1.13*inch, 6*inch, "subtitle")
    c.setFillColor(colors.HexColor("#AEC2D6")); c.setFont("Arial", 9)
    c.drawRightString(W-0.65*inch, 0.38*inch, "Kaynaklar ve sayısal ayrıntılar: proje içi raporlar ve sonuç dosyaları")
    c.showPage()
    note_sections.append(("Slayt 14 — Kapanış", "Son cümle: Deney matrisi tamamlandı; dış testte ciddi sınıf bazlı sorun var; bu bulgunun konferans katkısı olup olmayacağına danışmanla karar vermek istiyoruz. Soruları al."))

    c.save()

    with NOTES.open("w", encoding="utf-8") as f:
        f.write("# Danışman sunumu — konuşma notları\n\n")
        f.write("PDF slaytları: `figures/DR_Advisor_Presentation_2026-12-28.pdf`\n\n")
        f.write("Süre önerisi: 10–12 dakika sunum, ardından 10 dakika soru/karar. Sayılar ana sonuç dosyalarıyla aynı dondurulmuş deney matrisinden alınmıştır.\n\n")
        for title, body in note_sections:
            f.write(f"## {title}\n\n{body}\n\n")
        f.write("## Sorulabilecek sorulara kısa yanıtlar\n\n")
        f.write("- **Sonuç kötü mü?** İç APTOS sonucu güçlü; dış testte özellikle grade 1–2 sonuçları zayıf. Bu, iddiayı sınırlar ve raporlanması gereken bulgudur.\n")
        f.write("- **Neden böyle oldu?** Mevcut analiz nedeni belirlemiyor. Kamera, preprocessing veya etiket sorunlarından birini kanıtlamadık.\n")
        f.write("- **Eşiği ayarlasak duyarlılık artar mı?** Artabilir; ancak dış test etiketine göre eşik seçmek bağımsız değerlendirmeyi bozar. Yeni eşik ancak ayrı eğitim/kalibrasyon verisi ve önceden belirlenmiş tasarımla incelenmeli.\n")
        f.write("- **Yarın yeni eğitim yapalım mı?** Önce denetim. Somut hata yoksa hızlı eğitimden yeni, güvenilir üstünlük beklemek gerçekçi değil.\n")
        f.write("- **Bildiri gönderime hazır mı?** Hayır. Katkı yeterliliği, Messidor-2 erişim/provenansı, venue şablonu, yazar beyanları ve yazarların son bilimsel kontrolü açık.\n")
        f.write("\n## Kaynak belgeler\n\n- `MEETING_BRIEF.md`\n- `CLASS_ERROR_ANALYSIS.md`\n- `SUPPLEMENTARY_RESULTS.md`\n- `CLAIM_EVIDENCE_MAP.md`\n- `PAPER_COMPLETION_CHECKLIST.md`\n")


if __name__ == "__main__":
    make_deck()
    print(OUT.relative_to(ROOT))
    print(NOTES.relative_to(ROOT))
