"""Proje kaynaklarından metin SQL içeren A4 PDF rapor taslağı üretir."""
from pathlib import Path
from datetime import datetime, timezone
from html import escape
import json
import os
import re
import textwrap

from PIL import Image as PILImage, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, PageBreak,
    Image, Table, TableStyle, XPreformatted, KeepTogether,
)
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
EVIDENCE = DOCS / 'evidence'
OUTPUT = ROOT / 'output' / 'pdf'
OUTPUT.mkdir(parents=True, exist_ok=True)
EVIDENCE.mkdir(parents=True, exist_ok=True)
PDF = OUTPUT / 'ProjeGrupNo_OgrenciNo1_OgrenciNo2_OgrenciNo3_TASLAK.pdf'
WIDTH, HEIGHT = A4
CONTENT = WIDTH - 40 * mm
BLUE = colors.HexColor('#235c91')
INK = colors.HexColor('#172b45')


def find_fonts():
    candidates = [Path(os.environ.get('REPORT_FONT_DIR', '.')), Path('C:/Windows/Fonts'),
                  Path('/usr/share/fonts/truetype/dejavu'),
                  Path('/Library/Fonts'), Path('/System/Library/Fonts/Supplemental')]
    for folder in candidates:
        for names in [('times.ttf', 'timesbd.ttf', 'cour.ttf'),
                      ('Times New Roman.ttf', 'Times New Roman Bold.ttf', 'Courier New.ttf'),
                      ('DejaVuSerif.ttf', 'DejaVuSerif-Bold.ttf', 'DejaVuSansMono.ttf')]:
            paths = [folder / name for name in names]
            if all(path.exists() for path in paths):
                return paths
    raise SystemExit('Türkçe destekleyen fontlar bulunamadı. REPORT_FONT_DIR ayarlayın.')


REGULAR, BOLD, MONO = find_fonts()
for name, path in [('Report', REGULAR), ('ReportBold', BOLD), ('ReportMono', MONO)]:
    pdfmetrics.registerFont(TTFont(name, str(path)))
pdfmetrics.registerFontFamily('Report', normal='Report', bold='ReportBold', italic='Report', boldItalic='ReportBold')
BODY = ParagraphStyle('Body', fontName='Report', fontSize=11, leading=15,
                      spaceAfter=7, textColor=INK)
H1 = ParagraphStyle('H1', parent=BODY, fontName='ReportBold', fontSize=16,
                    leading=21, textColor=BLUE, spaceBefore=10, spaceAfter=14, keepWithNext=True)
H2 = ParagraphStyle('H2', parent=H1, fontSize=12, leading=17, spaceBefore=12, spaceAfter=8)
SMALL = ParagraphStyle('Small', parent=BODY, fontSize=9, leading=12, textColor=colors.HexColor('#555555'))
CODE = ParagraphStyle('Code', fontName='ReportMono', fontSize=7.6, leading=10.2,
                      textColor=INK, backColor=colors.HexColor('#f6f7fa'), borderPadding=5,
                      spaceAfter=8)
CENTER = ParagraphStyle('Center', parent=BODY, alignment=TA_CENTER, spaceAfter=12)


class ReportDocument(BaseDocTemplate):
    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name in ('H1', 'H2'):
            level = 0 if flowable.style.name == 'H1' else 1
            self.notify('TOCEntry', (level, flowable.getPlainText(), self.page))


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont('Report', 8)
    canvas.setFillColor(colors.HexColor('#666666'))
    if doc.page > 1:
        canvas.drawRightString(WIDTH - 20 * mm, HEIGHT - 12 * mm,
                               'Veri Tabanı Sistemleri - Dönem Projesi Raporu / TASLAK')
    canvas.drawCentredString(WIDTH / 2, 12 * mm, f'Sayfa {doc.page}')
    canvas.restoreState()


story = []
markdown = ['# Futbol Kulübü Scouting ve Transfer Yönetim Sistemi - Rapor Taslağı',
            '\nGrup: [GRUP NO]; üyeler: [ÖĞRENCİ NO / AD SOYAD] × 3; ders sorumlusu: [AD SOYAD].\n']


def heading(title, level=1):
    story.append(Paragraph(escape(title), H1 if level == 1 else H2))
    markdown.append('\n' + '#' * (level + 1) + ' ' + title + '\n')


def para(value):
    story.append(Paragraph(escape(value), BODY))
    markdown.append(value + '\n')


def bullet(value):
    story.append(Paragraph('• ' + escape(value), BODY))
    markdown.append('- ' + value)


def wrap_line(line, limit=100):
    """SQL literals are never split; whitespace outside them is a safe line break."""
    if len(line) <= limit:
        return [line]
    indent = ' ' * min(len(line) - len(line.lstrip()), 12)
    comment = line.lstrip().startswith('--')
    if comment:
        return textwrap.wrap(line.strip()[2:].strip(), limit - 3,
                             initial_indent=indent + '-- ', subsequent_indent=indent + '-- ',
                             break_long_words=False, break_on_hyphens=False)
    result = []
    while len(line) > limit:
        quoted = False
        breaks = []
        index = 0
        while index < min(len(line), limit + 1):
            char = line[index]
            if char == "'":
                if quoted and index + 1 < len(line) and line[index + 1] == "'":
                    index += 2
                    continue
                quoted = not quoted
            if char == ' ' and not quoted and index > len(indent) + 10:
                breaks.append(index)
            index += 1
        if not breaks:
            break
        cut = breaks[-1]
        result.append(line[:cut].rstrip())
        line = indent + '    ' + line[cut:].lstrip()
    return result + [line]


def code(source, language='sql'):
    markdown.append('```' + language + '\n' + source.rstrip() + '\n```\n')
    lines = [part for line in source.expandtabs(4).splitlines() for part in wrap_line(line)]
    # Short, independent flowables allow page breaks without cutting a line of code.
    for start in range(0, len(lines), 32):
        chunk = escape('\n'.join(lines[start:start + 32]))
        if language == 'sql':
            chunk = re.sub(r'\b(CREATE|OR|ALTER|PROCEDURE|AS|BEGIN|END|SELECT|FROM|WHERE|ORDER|BY|'
                           r'INSERT|INTO|VALUES|UPDATE|SET|DELETE|DECLARE|IF|ELSE|THROW|TRY|CATCH|'
                           r'TRANSACTION|COMMIT|ROLLBACK|SAVE|GO|USE|TABLE|VIEW|TRIGGER|JOIN|ON|'
                           r'LEFT|INNER|NOT|NULL|PRIMARY|KEY|FOREIGN|REFERENCES|CHECK|UNIQUE)\b',
                           r'<font color="#a51eb2">\1</font>', chunk)
        story.append(XPreformatted(chunk, CODE))


def sql_file(path):
    story.append(Paragraph(escape(path), SMALL))
    code((ROOT / path).read_text(encoding='utf-8-sig'))


def image(path, max_height=200 * mm):
    path = Path(path)
    if not path.exists():
        para('EKSİK GÖRSEL: ' + path.name + '. Bu alan teslim öncesinde tamamlanmalıdır.')
        return
    with PILImage.open(path) as im:
        width, height = im.size
    scale = min(CONTENT / width, max_height / height)
    story.append(Image(str(path), width=width * scale, height=height * scale))
    story.append(Spacer(1, 7 * mm))
    markdown.append(f'![{path.stem}]({os.path.relpath(path, DOCS).replace(os.sep, "/")})\n')


def evidence_image(filename, title, records, subtitle):
    font = ImageFont.truetype(str(REGULAR), 23)
    bold = ImageFont.truetype(str(BOLD), 27)
    rows = []
    for record in records:
        rows.append(' | '.join(f'{key}: {"NULL" if value is None else value}' for key, value in record.items()))
    lines = [line for row in rows for line in textwrap.wrap(row, 88, break_long_words=False)]
    height = 150 + len(lines) * 36
    im = PILImage.new('RGB', (1260, height), '#f4f7fb')
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, 0, 1260, 63), fill='#172b45')
    draw.text((28, 16), title, font=bold, fill='white')
    draw.text((28, 80), subtitle, font=font, fill='#475569')
    for n, line in enumerate(lines):
        draw.text((28, 126 + n * 36), line, font=font, fill='#172b45')
    path = EVIDENCE / filename
    im.save(path)
    return path


def load_evidence(name):
    return json.loads((EVIDENCE / name).read_text(encoding='utf-8-sig'))


# Cover follows the supplied cover's hierarchy; final student information is pending.
story.append(Spacer(1, 12 * mm))
for line in ['FIRAT ÜNİVERSİTESİ', 'Mühendislik Fakültesi', 'Bilgisayar Mühendisliği Bölümü']:
    story.append(Paragraph('<b>' + line + '</b>', CENTER))
story.append(Spacer(1, 23 * mm))
for line in ['BMÜ329 VERİ TABANI SİSTEMLERİ', 'DÖNEM PROJESİ RAPORU']:
    story.append(Paragraph('<b>' + line + '</b>', CENTER))
story.append(Spacer(1, 18 * mm))
story.append(Paragraph('<b>FUTBOL KULÜBÜ SCOUTING VE<br/>TRANSFER YÖNETİM SİSTEMİ</b>',
                       ParagraphStyle('Title', parent=CENTER, textColor=BLUE, fontSize=15, leading=20)))
story.append(Spacer(1, 28 * mm))
cover_rows = [('Grup No', '[GRUP NUMARASI]'),
              ('Takım Üyesi 1', '[ÖĞRENCİ NO] - [AD SOYAD]'),
              ('Takım Üyesi 2', '[ÖĞRENCİ NO] - [AD SOYAD]'),
              ('Takım Üyesi 3', '[ÖĞRENCİ NO] - [AD SOYAD]'),
              ('Ders Sorumlusu', '[ÖĞRETİM ÜYESİNİN ADI]'),
              ('Teslim Tarihi', '[GG/AA/YYYY]')]
table = Table([[Paragraph(a, SMALL), Paragraph(b, SMALL)] for a, b in cover_rows],
              colWidths=[48 * mm, 110 * mm])
table.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), .5, colors.grey),
                           ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#dce5f2')),
                           ('TOPPADDING', (0, 0), (-1, -1), 7),
                           ('BOTTOMPADDING', (0, 0), (-1, -1), 7)]))
story.extend([table, Spacer(1, 10 * mm), Paragraph('TASLAK - Kişisel bilgiler daha sonra eklenecektir.', CENTER), PageBreak()])
story.append(Paragraph('İÇİNDEKİLER', H1))
toc = TableOfContents()
toc.levelStyles = [ParagraphStyle('TOC1', parent=BODY, fontSize=11, leading=17, spaceBefore=6),
                   ParagraphStyle('TOC2', parent=SMALL, leftIndent=14, leading=14)]
story.extend([toc, PageBreak()])

heading('1. PROJE TANITIMI')
para('Bu proje, futbol kulüplerinin oyuncu gözlemlerini, scout raporlarını ve transfer hedeflerini ilişkisel bir veritabanında yönetmek amacıyla geliştirilmiştir. Oyuncular mevki, yaş ve piyasa değerine göre aranır; scout değerlendirmeleri puan ve yorumlarıyla saklanır. Yönetici transfer hedefi ekleyebilir ve çıkarabilir.')
para('Veritabanı Microsoft SQL Server, sorgu dili T-SQL, uygulama sunucusu Python/Flask, arayüz HTML/CSS/JavaScript kullanır. Docker kurulumu uygulama ile ayrı bir SQL Server Express test ortamı sağlar. İş verileri JSON dosyalarında veya tarayıcı depolamasında tutulmaz.')
para('Bu belge, paylaşılan kapak ve değerlendirme maddelerine göre hazırlanmış teknik taslaktır. Tam rapor şablonuyla son biçim kontrolü ve kapak bilgileri teslim öncesinde tamamlanmalıdır. SQL ve tarayıcı test kanıtları ayrı Docker demo veritabanına aittir; yerel 200 oyunculuk veri kümesini temsil etmez. Bölüm 6.2’deki gerçek SSMS diyagram görüntüsü ise yerel SQL Server veritabanından alınmıştır.')

heading('2. PROJE GEREKSİNİMLERİ')
for text in [
    'Ülke, şehir, takım, mevki, oyuncu, scout, maç, maç istatistiği, scout raporu ve transfer hedefleri ayrı tablolarda tutulmalıdır.',
    'Her oyuncu bir ülke, takım ve mevkiyle ilişkilendirilmelidir. Bir oyuncu için birden fazla scout raporu girilebilmelidir.',
    'Rapor puanı 1-10 aralığında olmalıdır. Rapor ekleme, güncelleme ve silme sonrasında oyuncunun genel notu rapor ortalamasına eşit olmalıdır; raporu olmayan oyuncunun notu NULL olmalıdır.',
    'Oyuncu listesi kullanıcıya 1’den başlayan görüntü sırası göstermelidir. Kalıcı oyuncu kimliği birincil anahtardır; silme ve rollback nedeniyle boşluk içerebilir.',
    'Bir oyuncu en fazla bir transfer hedefi olabilir. Kullanıcı hedef ekleyip çıkarabilmelidir; negatif bedel kabul edilmemelidir.',
    'Rapor ve genel not güncellemesi atomik olmalıdır. Başarılı işlem commit edilmeli; hata durumunda değişiklikler rollback ile geri alınmalıdır.',
    'Frontend, Web API üzerinden oyuncu filtrelemeli ve scout raporu kaydetmelidir. Sorgu parametreleri doğrulanmalı ve SQL değerleri parametreli gönderilmelidir.',
]:
    bullet(text)

heading('3. VERİ TABANI TASARIMI - VARLIK-İLİŞKİ (E-R) MODELİ')
para('Ülke-şehir-takım hiyerarşisi ve oyuncunun ülke, takım, mevki bağlantıları bire çoktur. Scout-oyuncu çoktan çoğa ilişkisi Scout_Raporlari, maç-oyuncu çoktan çoğa ilişkisi Mac_Istatistikleri üzerinden kurulur. Transfer hedefi ilişkisi oyuncu başına sıfır veya bir kayıttır.')
heading('3.1 E-R Diyagramı Görseli', 2)
image(DOCS / 'er_diyagrami.png', 205 * mm)

heading('4. İLİŞKİSEL VERİ MODELİNE DÖNÜŞÜM')
para('Her varlık tabloya, her varlık kimliği birincil anahtara dönüştürülmüştür. Bire çok ilişkiler çok tarafındaki yabancı anahtarla temsil edilir. Ara tablolarda ilişkiye ait puan, tarih ve performans nitelikleri bulunur.')
for text in [
    'Ulke: PK ulke_id; alternatif anahtar Ulke_Adi.',
    'Sehir: PK sehir_id; FK ulke_id → Ulke. Şehir adı farklı ülkelerde tekrar edebilir.',
    'Takimlar: PK takim_id; FK sehir_id → Sehir; takım adı, lig ve bütçe.',
    'Mevkiler: PK mevki_id; alternatif anahtar Mevki_Adi.',
    'Oyuncular: PK oyuncu_id; FK Uyruk_ulke_id → Ulke, Takim_id → Takimlar, Mevki_id → Mevkiler; ad, soyad, doğum tarihi, fiziksel özellikler, bedel, sözleşme bitişi ve genel not.',
    'Scoutlar: PK scout_id; FK Takim_id → Takimlar; ad, soyad ve uzmanlık alanı.',
    'Maclar: PK mac_id; iki ayrı FK Ev_Sahibi_takim_id ve Deplasman_takim_id → Takimlar; tarih ve skor.',
    'Mac_Istatistikleri: PK istatistik_id; alternatif anahtar (mac_id, oyuncu_id); iki alan da FK. Süre, mesafe, pas, mücadele, kilit pas, gol ve asist maç-oyuncu çiftine aittir.',
    'Scout_Raporlari: PK rapor_id; FK scout_id ve oyuncu_id. Aynı scout bir oyuncu için farklı zamanlarda rapor yazabilir; bu çift tekil değildir.',
    'Transfer_Hedefleri: PK hedef_id; oyuncu_id hem FK hem alternatif anahtardır. Önerilen bedel, durum, etiket ve eklenme tarihi bulunur.',
]:
    bullet(text)

heading('5. NORMALİZASYON')
heading('5.1 Normalizasyon Adımları ve İşlevsel Bağımlılıklar', 2)
para('Başlangıçta oyuncu, ülke/şehir/takım adları ve çok sayıda rapor tek kayıt içinde tutulursa tekrar ve güncelleme anomalileri oluşur. Birinci normal form için her alan tek değer taşır, tekrarlayan rapor ve maç grupları ayrı satırlara alınır. Skor gösterim amaçlı tek metindir; gol aritmetiği gerekirse ev/deplasman gol sütunlarına ayrılmalıdır.')
para('Temel bağımlılıklar ulke_id → Ulke_Adi; sehir_id → Sehir_Adi, ulke_id; takim_id → Takim_Adi, Lig, Butce, sehir_id; oyuncu_id → oyuncu nitelikleri ve FK’ler; scout_id → scout nitelikleri; mac_id → maç nitelikleri; rapor_id → rapor nitelikleri şeklindedir. Mac_Istatistikleri için hem istatistik_id hem (mac_id, oyuncu_id) tüm istatistikleri belirler. Transfer_Hedefleri için hem hedef_id hem oyuncu_id diğer nitelikleri belirler.')
para('İkinci normal form değerlendirmesi yalnız tek sütunlu PK’ye dayanmaz: alternatif bileşik anahtar (mac_id, oyuncu_id) da incelenir. İstatistikler çiftin tamamına bağlıdır; oyuncunun adı veya maçın tarihi ara tabloda tutulmaz. Böylece bu aday anahtarın bir parçasına bağlı anahtar dışı nitelik bulunmaz.')
para('Üçüncü normal form için ulke_id → Ulke_Adi, sehir_id → şehir bilgileri ve mevki_id → Mevki_Adi bağımlılıkları ayrı tablolarda tutulur. Oyuncu tablosunda ülke, şehir, takım ve mevki adları tekrar edilmez. Belirtilen iş kuralları ve aday anahtarlar altında anahtar dışı nitelikler arasında geçişli bağımlılık bulunmaz; tanımlanan belirleyiciler aday anahtardır. Yeni iş kuralları eklendiğinde BCNF değerlendirmesi yeniden yapılmalıdır.')
para('Genel_Not, rapor ortalamasının saklanan bir özetidir. Bu, farklı tablolar arasında kontrollü veri tekrarıdır; tek başına aynı tablo içindeki 3NF işlevsel bağımlılık koşulunu ihlal ettiği anlamına gelmez. Türetilmiş değer tutarlılığı rapor tetikleyicisiyle korunur. Bütçe ve piyasa değeri farklı iş nitelikleridir; biri diğerinden türetilmez.')
heading('5.2 Son Normalize Edilmiş Şema', 2)
image(DOCS / 'er_diyagrami.png', 205 * mm)

heading('6. SQL SERVER VERİ TABANI ŞEMASI')
para('INT IDENTITY kalıcı kimlikler, NVARCHAR Türkçe metin, DATE/DATETIME tarihler, DECIMAL bedel ve puanlar için kullanılmıştır. PK satır kimliğini, FK referans bütünlüğünü, UNIQUE tekilliği, CHECK alan kurallarını sağlar. NULL rapor yokluğu veya bilinmeyen sözleşme gibi durumları temsil eder.')
para('Aşağıdaki 00-06 dosyaları boş demo veritabanı içindir. 01 mevcut tabloları DROP eder; gerçek çalışma veritabanında tekrar çalıştırılmamalıdır. Python setup_db.py dolu veritabanını korur. Mevcut veri update_labels.py ile, 07 yükseltmesi ve güncel görünüm/yordam/tetikleyiciler uygulanarak korunur.')
heading('6.1 Veritabanı ve Tablo Oluşturma SQL Kodları', 2)
sql_file('DATABASE/00_create_database.sql')
sql_file('DATABASE/01_create_database.sql')
heading('6.2 Veritabanı Diyagramı Ekran Görüntüsü', 2)
para('Aşağıdaki görüntü, SQL Server Management Studio 22 içinde yerel futbol_scouting_db veritabanına bağlanılarak alınmıştır. Diagram_0 adıyla kaydedilen diyagramda 10 uygulama tablosu ve yabancı anahtar bağlantıları genel görünümde gösterilir. Ayrıntılı alanlar Bölüm 3, Bölüm 5.2 ve tablo oluşturma SQL kodlarında verilmiştir.')
image(EVIDENCE / 'ssms_database_diagram.png', 190 * mm)
heading('6.3 Mevcut Veritabanını Yükseltme', 2)
sql_file('DATABASE/07_upgrade_existing.sql')

heading('7. ÖRNEK VERİLERİN EKLENMESİ')
para('Başlangıç dosyası ilişkili ülke, şehir, takım, mevki, oyuncu, scout, maç, istatistik ve rapor örnekleri içerir. İlk kurulumda 13 oyuncu vardır. İsteğe bağlı 200 oyunculuk üretici ayrı ve veri değiştiren bir demo aracıdır; mevcut çalışma verilerinde çalıştırılmaz. Bu belgedeki kanıtlar ilk kurulum verisini kullanan izole test ortamındandır.')
sql_file('DATABASE/02_insert_seed_data.sql')

heading('8. SQL SORGULARI, GÖRÜNÜMLER VE İNDEKSLER')
para('Görünümler oyuncu detayı ve transfer listesi gibi tekrarlanan JOIN işlemlerini düzenler. Kritik sorgu sol bek adaylarını yaş, bedel ve rapor ölçütleriyle arar. API filtre örneğinde yaş, doğum günü dikkate alınarak hesaplanır. API uygulamasında kullanıcı değerleri ? parametreleriyle bağlanır; metin birleştirmesiyle SQL oluşturulmaz.')
for path in ['DATABASE/03_create_indexes.sql', 'DATABASE/04_create_views.sql',
             'QUERIES/critical_query_sol_bek.sql', 'QUERIES/player_api_example.sql']:
    sql_file(path)

heading('9. SAKLI YORDAM VE TETİKLEYİCİ')
heading('9.1.1 Saklı Yordamın Amacı ve Parametreleri', 2)
para('sp_yeni_scout_raporu_ekle scout kimliği, oyuncu kimliği, puan ve iki yorum alır. Puanı ve referans kayıtlarını doğrular. Raporu ekler; aynı işlemde tetikleyici genel notu yeniler. @p_yeni_not OUTPUT ile güncel ortalama çağırana döner. Yordam dış transaction varsa savepoint kullanır ve dış işlemi kendiliğinden commit etmez.')
heading('9.1.2 Saklı Yordam SQL Kodu', 2)
sql_file('DATABASE/05_stored_procedures.sql')
heading('9.1.3 Test Senaryoları ve Sonuçları', 2)
report_results = load_evidence('report_evidence.json')
image(evidence_image('procedure_test.png', 'Saklı yordam - gerçek test sonuçları',
                     [report_results[0], *report_results[3:]],
                     'SQL Server 2025 Express / Python test istemcisi çıktısı'))
heading('9.2.1 Tetikleyicilerin Amacı', 2)
para('trg_scout_raporu_genel_not INSERT, UPDATE ve DELETE sonrası ilgili oyuncuların puan ortalamasını hesaplar. inserted/deleted kümeleri kullanıldığı için çok satırlı işlemleri kapsar. Hiç rapor kalmazsa genel not NULL olur. Sözleşme tetikleyicisi, ilgili sözleşme alanı gerçekten değiştiğinde veya yeni oyuncu girildiğinde uygun oyuncuyu transfer listesine tekil ekler; genel not değişimini sözleşme değişimi saymaz.')
heading('9.2.2 Tetikleyici SQL Kodları', 2)
sql_file('DATABASE/06_triggers.sql')
heading('9.2.3 Test Senaryoları ve Sonuçları', 2)
image(evidence_image('trigger_test.png', 'Rapor tetikleyicisi - gerçek test sonuçları', report_results[:3],
                     'INSERT / UPDATE / DELETE; test yazmaları sonunda rollback'))

heading('10. TRANSACTION YÖNETİMİ')
heading('10.1 İş Senaryosu ve Atomiklik', 2)
para('Rapor kaydı ile oyuncunun genel notu birlikte değişir. Yalnız rapor veya yalnız ortalama kalırsa veri tutarsız olur. Yordam bağımsız çağrıda BEGIN TRANSACTION/COMMIT yönetir; Python bağlantısı veya üst SQL bloğu transaction açmışsa işlem sahipliği çağıranda kalır. Hata halinde TRY/CATCH, XACT_STATE ve ROLLBACK kullanılır. SET XACT_ABORT ON ile yürütme hataları başarısız transaction olarak ele alınır.')
heading('10.2 COMMIT ve ROLLBACK Gösterimi SQL Kodu', 2)
para('Bu dosya yalnız ayrı demo/test veritabanında çalıştırılır. İlk blok gerçekten commit eder. İkinci blok rapor ekledikten sonra bilinçli 51010 hatası üretip rollback yapar. Son blok yalnız benzersiz işaretli ilk demo raporunu temizleyip başlangıç sayı/notunu doğrular. Üretim veritabanında veya açık bir transaction içinde çalıştırılmamalıdır. IDENTITY boşlukları rollback başarısızlığı değildir.')
sql_file('QUERIES/transaction_demo.sql')
transactions = load_evidence('transaction_evidence.json')
heading('10.3 Başarılı Senaryo Testi', 2)
image(evidence_image('transaction_commit.png', 'COMMIT - gerçek SQL Server sonucu', transactions[:1],
                     'Rapor sayısı arttı; güncel ortalama aynı transaction içinde kaydedildi'))
heading('10.4 Hata Senaryosu ve ROLLBACK Testi', 2)
image(evidence_image('transaction_rollback.png', 'ROLLBACK - gerçek SQL Server sonucu', transactions[1:],
                     '51010 kasıtlı hata; rapor sayısı/not korundu; demo kaydı temizlendi'))

heading('11. WEB API VE FRONTEND UYGULAMASI')
heading('11.1 Web API Mimarisi ve Endpoint’ler', 2)
para('İstek akışı tarayıcı → Flask JSON API → pyodbc → parametreli T-SQL → SQL Server şeklindedir. api.py JSON endpoint’lerini, scouting_queries.py ortak SELECT sorgusunu, report_sql.py ortak EXEC çağrısını içerir. İş verilerinin tek kalıcı kaynağı SQL Server’dır. GET endpoint’leri veri okur; POST /api/raporlar saklı yordamla yazar ve başarılıysa bağlantıyı commit eder; hatada rollback uygular.')
for text in ['GET /api/csrf: oturum CSRF anahtarı; Cache-Control: no-store.',
             'GET /api/oyuncular: mevki, max_yas ve max_deger filtreleriyle liste.',
             'GET /api/oyuncular/<id>: tek oyuncu; bulunamazsa 404.',
             'GET /api/transfer-hedefleri: mevcut hedef listesi. Ekleme/çıkarma HTML formlarındadır.',
             'POST /api/raporlar: scout_id, oyuncu_id, puan, teknik_yorum, mental_yorum içeren JSON; başarılıysa 201.']:
    bullet(text)
para('Tarihler ISO 8601, DECIMAL değerler hassasiyeti koruyan JSON metni ve bilinmeyen alanlar null olarak döner. Geçersiz veri/CSRF 400, yanlış içerik türü 415, büyük istek 413, bulunamayan kayıt 404 ve veritabanı hatası 503 ile bildirilir. JSON hata cevaplarında sunucu bağlantı bilgileri gösterilmez. CSRF kullanıcı yetkilendirmesi değildir; internet hizmetine dönüştürülürse kullanıcı girişi ve yetkiler ayrıca tasarlanmalıdır.')
heading('11.2 Frontend ile API Etkileşimi', 2)
para('static/js/api.js oyuncu filtrelerini fetch GET isteğine, rapor formunu fetch POST isteğine dönüştürür. POST aynı oturum çerezini ve X-CSRF-Token başlığını kullanır. Sonuçlar sayfa yenilenmeden gösterilir; kayıt sırasında düğme devre dışı kalır. Hata halinde girilen rapor korunur. JavaScript devre dışıysa mevcut Flask HTML yolları çalışmaya devam eder. İsimler DOM textContent üzerinden gösterilir.')
code("""const response = await fetch('/api/oyuncular?max_yas=23');
const body = await response.json();
// body.data: oyuncu listesi; body.count: sonuc sayisi

const tokenResponse = await fetch('/api/csrf');
const { csrf_token } = await tokenResponse.json();
await fetch('/api/raporlar', {
  method: 'POST',
  credentials: 'same-origin',
  headers: {
    'Content-Type': 'application/json',
    'X-CSRF-Token': csrf_token
  },
  body: JSON.stringify({scout_id: 1, oyuncu_id: 1, puan: '8.7'})
});""", 'javascript')
para('Tarayıcı testinde en fazla 23 yaş filtresi 4 oyuncu döndürmüş ve tüm sonuç yaşları koşulu karşılamıştır. Rapor formu API üzerinden 201 cevabı almış, güncel genel notu göstermiş ve yalnız başarıdan sonra temizlenmiştir. Otuz birim testi ve SQL Server üzerinde API, saklı yordam, tetikleyici ve transaction entegrasyon kontrolleri uygulanmıştır. Kanıtların JSON kayıtları docs/evidence klasöründedir; test ortamı uygulamadan ayrıdır.')
heading('11.3 Frontend Arayüzü', 2)
image(EVIDENCE / 'frontend_filters.jpg', 205 * mm)
image(EVIDENCE / 'frontend_report.jpg', 205 * mm)

heading('12. KURULUM, DOĞRULAMA VE KAYNAKLAR')
para('Üç ekip üyesinin kurulum ve GitHub çalışma adımları README.md içindedir. Windows’ta SQL Server Express/SSMS ve ODBC ile yerel kurulum; Docker’da uygulama ve SQL Server birlikte kullanılabilir. Apple Silicon için ARM uygulama konteyneri ve harici x86-64 SQL Server yolu belgelenmiştir. Docker volume verisi ve GitHub kodu farklıdır; git pull veritabanı kayıtlarını eşitlemez.')
para('Birim testleri: python -m unittest discover -s tests -v. Gerçek SQL Server kontrolleri: python -m tests.check_api; python -m tests.check_report_procedure; python -m tests.check_transaction_demo. Sonuncusu yalnız ayrı demo veritabanı içindir. Test kanıtları bu taslakta gerçek çalıştırma değerleriyle kullanılmıştır; yeniden çalıştırıldığında kimlik, tarih, ortalama ve sayılar değişebilir.')
para('Proje kaynakları: DATABASE/00-07 SQL dosyaları, QUERIES/*.sql, app.py, api.py, static/js/api.js ve tests/. Teknik kullanım belgeleri docs/API.md ve docs/TRANSACTION.md. Bu PDF docs/build_report.py ile üretilir; SQL dosyaları görsel yerine metin olarak doğrudan kaynaklardan alınır.')
para('Başvuru kaynakları: Microsoft Learn, BEGIN TRANSACTION (Transact-SQL), https://learn.microsoft.com/en-us/sql/t-sql/language-elements/begin-transaction-transact-sql ; Microsoft Learn, TRY...CATCH (Transact-SQL), https://learn.microsoft.com/en-us/sql/t-sql/language-elements/try-catch-transact-sql ; Flask, JavaScript, fetch and JSON, https://flask.palletsprojects.com/en/stable/patterns/javascript/ .')

doc = ReportDocument(str(PDF), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                     topMargin=21 * mm, bottomMargin=20 * mm,
                     title='Futbol Scouting - BMÜ329 Rapor Taslağı', author='Proje Ekibi')
doc.addPageTemplates([PageTemplate(id='A4', frames=[Frame(20 * mm, 20 * mm,
                     CONTENT, HEIGHT - 41 * mm, leftPadding=0, rightPadding=0,
                     topPadding=0, bottomPadding=0)], onPage=footer)])
doc.multiBuild(story)
(DOCS / 'RAPOR_TASLAK.md').write_text('\n'.join(markdown), encoding='utf-8')
print(PDF)
