"""Proje kaynaklarından metin SQL içeren A4 dönem projesi raporu üretir."""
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
PDF = OUTPUT / 'ProjeGrupNo_260260132_190260068_220260046.pdf'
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
                               'Veri Tabanı Sistemleri - Dönem Projesi Raporu')
    canvas.drawCentredString(WIDTH / 2, 12 * mm, f'Sayfa {doc.page}')
    canvas.restoreState()


story = []
markdown = ['# Futbol Kulübü Scouting ve Transfer Yönetim Sistemi - Dönem Projesi Raporu',
            '\nGrup: [GRUP NO]; Azra Bozkale - 260260132; Derviş İlbey - 190260068; Ceyhun Eren - 220260046; ders sorumlusu: Dr. Öğr. Üyesi Ertan Bütün; teslim: [GG/AA/YYYY].\n']


def heading(title, level=1):
    story.append(Paragraph(escape(title), H1 if level == 1 else H2))
    markdown.append('\n' + '#' * (level + 1) + ' ' + title + '\n')


def para(value):
    story.append(Paragraph(escape(value), BODY))
    markdown.append(value + '\n')


def bullet(value):
    story.append(Paragraph('• ' + escape(value), BODY))
    markdown.append('- ' + value)


def report_table(headers, rows, widths=None):
    data = [[Paragraph(escape(str(cell)), SMALL) for cell in row] for row in [headers, *rows]]
    table = Table(data, colWidths=widths, repeatRows=1, hAlign='LEFT')
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#dce5f2')),
        ('GRID', (0,0), (-1,-1), .4, colors.HexColor('#aab6c6')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 4 if len(rows)>15 else 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4 if len(rows)>15 else 6),
    ]))
    story.extend([table, Spacer(1, 5*mm)])
    markdown.extend(['| ' + ' | '.join(map(str, headers)) + ' |',
                     '| ' + ' | '.join('---' for _ in headers) + ' |',
                     *['| ' + ' | '.join(str(cell).replace('\n',' ') for cell in row) + ' |' for row in rows], ''])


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
              ('Takım Üyesi 1', '260260132 - Azra Bozkale'),
              ('Takım Üyesi 2', '190260068 - Derviş İlbey'),
              ('Takım Üyesi 3', '220260046 - Ceyhun Eren'),
              ('Ders Sorumlusu', 'Dr. Öğr. Üyesi Ertan Bütün'),
              ('Teslim Tarihi', '[GG/AA/YYYY]')]
table = Table([[Paragraph(a, SMALL), Paragraph(b, SMALL)] for a, b in cover_rows],
              colWidths=[48 * mm, 110 * mm])
table.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), .5, colors.grey),
                           ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#dce5f2')),
                           ('TOPPADDING', (0, 0), (-1, -1), 7),
                           ('BOTTOMPADDING', (0, 0), (-1, -1), 7)]))
story.extend([table, PageBreak()])
story.append(Paragraph('İÇİNDEKİLER', H1))
toc = TableOfContents()
toc.levelStyles = [ParagraphStyle('TOC1', parent=BODY, fontSize=11, leading=17, spaceBefore=6),
                   ParagraphStyle('TOC2', parent=SMALL, leftIndent=14, leading=14)]
story.extend([toc, PageBreak()])

heading('1. GİRİŞ VE PROJE TANIMI')
heading('1.1 Projenin Amacı ve Kapsamı', 2)
para('Bu proje, futbol kulüplerinin oyuncu gözlemlerini, scout raporlarını ve transfer hedeflerini ilişkisel bir veritabanında yönetmek amacıyla geliştirilmiştir. Oyuncular mevki, yaş ve piyasa değerine göre aranır; scout değerlendirmeleri puan ve yorumlarıyla saklanır. Yönetici transfer hedefi ekleyebilir ve çıkarabilir.')
para('Veritabanı Microsoft SQL Server, sorgu dili T-SQL, uygulama sunucusu Python/Flask, arayüz HTML/CSS/JavaScript kullanır. Docker kurulumu uygulama ile ayrı bir SQL Server Express test ortamı sağlar. İş verileri JSON dosyalarında veya tarayıcı depolamasında tutulmaz.')
para('Bu belge, 2026_VeriTabani_Donem_Projesi_Rapor_Formati_Guncel.docx şablonunun 1-13 bölümleri esas alınarak hazırlanmıştır. Kapaktaki grup numarası ve teslim tarihi teslim öncesinde doldurulmalıdır. SQL ve tarayıcı test kanıtları ayrı Docker demo veritabanına aittir; yerel 200 oyunculuk veri kümesini temsil etmez. Bölüm 6.3’teki kullanıcı tarafından sağlanan SSMS diyagramı ise yerel SQL Server veritabanına aittir.')

heading('1.2 Hedef Kullanıcılar', 2)
para('Scoutlar oyuncu gözlemleri ve raporlarıyla; transfer sorumluları aday listesi, bedel ve durum takibiyle; teknik ekip oyuncu profili ve performans karşılaştırmasıyla ilgilenir. Bu roller kullanım senaryosudur; mevcut yerel ders demosunda ayrı kullanıcı hesabı ve rol tabanlı erişim sistemi uygulanmamıştır. Proje canlı transfer sözleşmesi, ödeme veya gerçek zamanlı veri sağlayıcısı içermez.')
heading('2. PROJE GEREKSİNİMLERİ')
heading('2.1 Fonksiyonel Gereksinimler', 2)
functional = [
 ('FR-01','Oyuncu arama','Mevki, yaş ve bedel filtreleriyle oyuncu listeleme.'),
 ('FR-02','Oyuncu detayı','Profil, scout raporları ve maç istatistiklerini gösterme.'),
 ('FR-03','Scout listesi','Scout, takım, uzmanlık ve rapor bilgilerini gösterme.'),
 ('FR-04','Rapor ekleme','Geçerli oyuncu/scout için 1-10 puanlı rapor ekleme.'),
 ('FR-05','Transfer hedefi CRUD','Hedef listeleme, ekleme, bedel/durum/etiket güncelleme ve hedeften çıkarma.'),
 ('FR-06','Kritik aday sorgusu','23 yaşından küçük, 2 milyon altı, altı ay içinde sözleşmesi bitecek ve ortalaması 8.5 üstü sol bekleri arama.'),
 ('FR-07','Sözleşme uyarısı','Yeni/değişen sözleşmede uygun oyuncuyu tekil hedefe ekleme; güncel etiketi gösterme.'),
 ('FR-08','Genel not tutarlılığı','Rapor INSERT/UPDATE/DELETE sonrası ortalamayı güncelleme; rapor yoksa NULL.'),
 ('FR-09','Atomik işlem','Rapor ve genel notu birlikte commit etme; hatada rollback.'),
]
report_table(['ID','Gereksinim Adı','Açıklama'], functional, [20*mm,42*mm,108*mm])
heading('2.2 Fonksiyonel Olmayan Gereksinimler', 2)
report_table(['ID','Gereksinim Adı','Açıklama'], [
 ('NFR-01','Girdi güvenliği','Parametreli SQL, CSRF ve sunucu doğrulaması. Yerel demo internete açılmaz.'),
 ('NFR-02','Veri bütünlüğü','PK, FK, UNIQUE, CHECK, NOT NULL ve transaction kullanımı.'),
 ('NFR-03','Taşınabilirlik','Windows SQL Server/ODBC veya Docker; Apple Silicon için harici x86-64 SQL Server.'),
 ('NFR-04','Tekrarlanabilir kurulum','Sıralı SQL dosyaları, README ve veriyi koruyan güncelleme komutu.'),
 ('NFR-05','Sorgu erişimi','Filtre ve ilişki alanlarında indeksler; küçük ders veri kümesi, yük testi yapılmadı.'),
 ('NFR-06','Hata yönetimi','SQL hatasında rollback; istemciye bağlantı ayrıntısı vermeyen hata mesajı.'),
], [20*mm,42*mm,108*mm])
heading('2.3 İş Kuralları ve Kısıtlamalar', 2)
para('Özgün şablonda iş kuralları için ikinci kez 2.2 kullanılmıştır; bu raporda karışıklığı önlemek için 2.3 olarak numaralandırılmıştır. Günlük otomatik yedekleme, kullanıcı girişi ve üretim yük testi mevcut özellik olarak ileri sürülmez.')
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

heading('4. İLİŞKİSEL ŞEMALAR')
heading("4.1 E-R'dan İlişkisel Şemalara Dönüşüm", 2)
para('Her varlık tabloya, her varlık kimliği birincil anahtara dönüştürülmüştür. Bire çok ilişkiler çok tarafındaki yabancı anahtarla temsil edilir. Ara tablolarda ilişkiye ait puan, tarih ve performans nitelikleri bulunur.')
schema_sql = (ROOT / 'DATABASE/01_create_database.sql').read_text(encoding='utf-8-sig')
for match in re.finditer(r'CREATE TABLE (\w+) \((.*?)\n\);', schema_sql, re.S):
    columns = re.findall(r'^\s+(\w+)\s+(?:INT|NVARCHAR|DECIMAL|DATE|DATETIME)\b', match.group(2), re.M)
    para(match.group(1) + '(' + ', '.join(columns) + ')')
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
heading('6.3 Veri Tabanı Diyagramı', 2)
para('Aşağıdaki görüntü, kullanıcı tarafından paylaşılan SSMS veritabanı diyagramıdır. Yerel futbol_scouting_db veritabanının 10 uygulama tablosu ve yabancı anahtar bağlantıları genel görünümde gösterilir. Ayrıntılı alanlar Bölüm 3, Bölüm 5.2 ve tablo oluşturma SQL kodlarında verilmiştir.')
image(EVIDENCE / 'ssms_database_diagram.png', 190 * mm)
heading('6.4 Mevcut Veritabanını Yükseltme', 2)
sql_file('DATABASE/07_upgrade_existing.sql')

heading('7. ÖRNEK VERİLER')
heading('7.1 Veri Ekleme Komutları (INSERT)', 2)
para('Başlangıç dosyası ilişkili ülke, şehir, takım, mevki, oyuncu, scout, maç, istatistik ve rapor örnekleri içerir. İlk kurulumda 13 oyuncu vardır. İsteğe bağlı 200 oyunculuk üretici ayrı ve veri değiştiren bir demo aracıdır; mevcut çalışma verilerinde çalıştırılmaz. Bu belgedeki kanıtlar ilk kurulum verisini kullanan izole test ortamındandır.')
sql_file('DATABASE/02_insert_seed_data.sql')

heading('8. SQL KOMUTLARI VE SCRIPT DOSYALARI')
heading('8.1 Gereksinim Bazlı SQL Komutları ve Script Dosyaları', 2)
report_table(['Gereksinim','SQL / Script Dosyası','İşlem ve Açıklama'], [
 ('FR-01','QUERIES/player_api_example.sql','JOIN ve yaş/bedel/mevki koşulları; API SELECT sorgusu.'),
 ('FR-02, FR-03','QUERIES/requirements_read.sql','Oyuncu profili, rapor geçmişi ve scout rapor sayıları.'),
 ('FR-04, FR-09','DATABASE/05_stored_procedures.sql; QUERIES/transaction_demo.sql','EXEC ile rapor ekleme; OUTPUT, COMMIT ve ROLLBACK.'),
 ('FR-05','QUERIES/transfer_crud_demo.sql; api.py','SELECT, INSERT, UPDATE, DELETE; API parametreleriyle aynı hedef işlemleri.'),
 ('FR-06','QUERIES/critical_query_sol_bek.sql','JOIN, GROUP BY ve HAVING ile aday seçme.'),
 ('FR-07','DATABASE/06_triggers.sql; DATABASE/04_create_views.sql','Sözleşme tetikleyicisi ve tarihe bağlı görünüm etiketi.'),
 ('FR-08','DATABASE/06_triggers.sql; QUERIES/requirements_read.sql','Rapor ortalamasını güncelleme ve tutarlılık sorgusu.'),
], [24*mm,72*mm,74*mm])
para('Görünümler oyuncu detayı ve transfer listesi gibi tekrarlanan JOIN işlemlerini düzenler. Kritik sorgu sol bek adaylarını yaş, bedel ve rapor ölçütleriyle arar. API filtre örneğinde yaş, doğum günü dikkate alınarak hesaplanır. API uygulamasında kullanıcı değerleri ? parametreleriyle bağlanır; metin birleştirmesiyle SQL oluşturulmaz.')
for path in ['DATABASE/03_create_indexes.sql', 'DATABASE/04_create_views.sql',
             'QUERIES/critical_query_sol_bek.sql', 'QUERIES/player_api_example.sql',
             'QUERIES/requirements_read.sql', 'QUERIES/transfer_crud_demo.sql']:
    sql_file(path)

heading('9. SAKLI YORDAM VE TETİKLEYİCİ')
heading('9.1 sp_yeni_scout_raporu_ekle (Stored Procedure)', 2)
heading('9.1.1 Saklı Yordamın Amacı ve Parametreleri', 2)
para('sp_yeni_scout_raporu_ekle scout kimliği, oyuncu kimliği, puan ve iki yorum alır. Puanı ve referans kayıtlarını doğrular. Raporu ekler; aynı işlemde tetikleyici genel notu yeniler. @p_yeni_not OUTPUT ile güncel ortalama çağırana döner. Yordam dış transaction varsa savepoint kullanır ve dış işlemi kendiliğinden commit etmez.')
heading('9.1.2 Saklı Yordam SQL Kodu', 2)
sql_file('DATABASE/05_stored_procedures.sql')
heading('9.1.3 Test Senaryoları ve Sonuçları', 2)
report_results = load_evidence('report_evidence.json')
image(evidence_image('procedure_test.png', 'Saklı yordam - gerçek test sonuçları',
                     [report_results[0], *report_results[3:]],
                     'SQL Server 2025 Express / Python test istemcisi çıktısı'))
heading('9.2 Tetikleyiciler (Trigger)', 2)
heading('9.2.1 Amaç ve Tetikleme Koşulu', 2)
para('trg_scout_raporu_genel_not INSERT, UPDATE ve DELETE sonrası ilgili oyuncuların puan ortalamasını hesaplar. inserted/deleted kümeleri kullanıldığı için çok satırlı işlemleri kapsar. Hiç rapor kalmazsa genel not NULL olur. Sözleşme tetikleyicisi, ilgili sözleşme alanı gerçekten değiştiğinde veya yeni oyuncu girildiğinde uygun oyuncuyu transfer listesine tekil ekler; genel not değişimini sözleşme değişimi saymaz.')
heading('9.2.2 Tetikleyici SQL Kodları', 2)
sql_file('DATABASE/06_triggers.sql')
heading('9.2.3 Test Senaryoları ve Sonuçları', 2)
image(evidence_image('trigger_test.png', 'Rapor tetikleyicisi - gerçek test sonuçları', report_results[:3],
                     'INSERT / UPDATE / DELETE; test yazmaları sonunda rollback'))
para('Sözleşme tetikleyicisi için daha önce gerçek SQL Server üzerinde tests/check_database_labels.py çalıştırılmıştır: altı takvim ayı sınırı, tekrar hedef oluşmaması, sözleşme yenileme, geçmiş tarih, bilinmeyen tarih ve manuel etiketin korunması kontrolleri geçmiştir. Bu kontrolün çıktısı PASS: six calendar months, duplicate prevention, renewal, expiry, unknown date, manual label şeklindedir. Yazmalar test sonunda rollback ile geri alınmıştır.')
para('tests/check_contract_trigger.py ayrı SQL Server 2025 Express Docker ortamında çalıştırılmıştır. Çok satırlı INSERT, altı ay sınırı, tekillik, manuel çıkarma sonrası ilgisiz güncelleme, gerçek sözleşme değişimi ve NULL tarih kontrolleri geçmiştir; tüm test yazmaları rollback ile geri alınmıştır.')
image(evidence_image('contract_trigger_test.png', 'Sözleşme tetikleyicisi - gerçek sonuçlar',
                     load_evidence('contract_trigger_evidence.json'),
                     'SQL Server 2025 Express / test sonunda rollback'))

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
heading('11.1 Uygulamanın Genel Yapısı', 2)
para('İstek akışı tarayıcı → Flask JSON API → pyodbc → parametreli T-SQL → SQL Server şeklindedir. api.py JSON endpoint’lerini, scouting_queries.py ortak SELECT sorgusunu, report_sql.py ortak EXEC çağrısını içerir. İş verilerinin tek kalıcı kaynağı SQL Server’dır. GET endpoint’leri veri okur; POST /api/raporlar saklı yordamla yazar ve başarılıysa bağlantıyı commit eder; hatada rollback uygular.')
for text in ['GET /api/csrf: oturum CSRF anahtarı; Cache-Control: no-store.',
             'GET /api/oyuncular: mevki, max_yas ve max_deger filtreleriyle liste.',
             'GET /api/oyuncular/<id>: tek oyuncu; bulunamazsa 404.',
             'GET /api/transfer-hedefleri: mevcut hedef listesi (FR-05).',
             'POST /api/transfer-hedefleri: oyuncu, bedel, durum ve etiketle hedef ekleme; 201 (FR-05).',
             'PATCH /api/transfer-hedefleri/<id>: bedel, durum veya etiketi kısmen güncelleme; 200 (FR-05).',
             'DELETE /api/transfer-hedefleri/<id>: yalnız hedef kaydını silme, oyuncuyu koruma; 200 (FR-05).',
             'POST /api/raporlar: scout_id, oyuncu_id, puan, teknik_yorum, mental_yorum içeren JSON; başarılıysa 201.']:
    bullet(text)
para('Tarihler ISO 8601, DECIMAL değerler hassasiyeti koruyan JSON metni ve bilinmeyen alanlar null olarak döner. Geçersiz veri/CSRF 400, yanlış içerik türü 415, büyük istek 413, bulunamayan kayıt 404 ve veritabanı hatası 503 ile bildirilir. JSON hata cevaplarında sunucu bağlantı bilgileri gösterilmez. CSRF kullanıcı yetkilendirmesi değildir; internet hizmetine dönüştürülürse kullanıcı girişi ve yetkiler ayrıca tasarlanmalıdır.')
heading('11.2 Web API ve Veri Tabanı Entegrasyonu', 2)
para('GET oyuncu uç noktaları FR-01/FR-02 için SELECT/JOIN kullanır; POST rapor FR-04/FR-09 için Bölüm 9.1 yordamını çağırır. Transfer POST/PATCH/DELETE FR-05 için INSERT/UPDATE/DELETE uygular. Değerler pyodbc parametreleriyle bağlanır; PATCH sütunları yalnız sabit izin listesinden seçilir. Bölüm 8.1 ilgili SQL dosyalarını listeler. Yazma başarıyla tamamlanırsa commit, SQL hatasında rollback uygulanır. Var olmayan hedef 404, aynı oyuncuyu tekrar ekleme 409 döndürür.')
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
para('Önceki tarayıcı testinde en fazla 23 yaş filtresi 4 oyuncu döndürmüş ve tüm sonuç yaşları koşulu karşılamıştır. Rapor formu API üzerinden 201 cevabı almış, güncel genel notu göstermiş ve yalnız başarıdan sonra temizlenmiştir. Güncel sürümde 39 birim testi geçmiştir. Kanıtların JSON kayıtları docs/evidence klasöründedir; test ortamı uygulamadan ayrıdır.')
heading('11.3 Frontend Arayüzü ve Veri Tabanı İşlemlerinin Test Edilmesi', 2)
para('Transfer sayfasında Hedeflere Ekle formu POST, her hedefin Düzenle formu PATCH, Hedeflerden Çıkar düğmesi DELETE API isteği gönderir. Başarı sonrası güncel liste yeniden açılır; hatada girilen değerler korunur. JavaScript kapalıyken HTML POST yolları aynı işlemleri destekler. Silme yalnız Transfer_Hedefleri satırını kaldırır. Gerçek SQL Server CRUD kontrolü tests/check_target_api.py ile geçmiştir: POST 201, PATCH 200, DELETE 200; oyuncu sayısı 13 olarak korunmuştur. Aşağıdaki örnek çıktılar gerçek API/SQL testinden alınmıştır.')
image(evidence_image('target_api_test.png', 'Transfer API - gerçek SQL Server sonuçları',
                     load_evidence('target_api_evidence.json'),
                     'POST / PATCH / DELETE; test yazmaları rollback ile geri alındı'))
image(EVIDENCE / 'frontend_filters.jpg', 205 * mm)
image(EVIDENCE / 'frontend_report.jpg', 205 * mm)
para('Chrome tarayıcısında Ali Demir, Chrome API testi etiketiyle hedeflere eklenmiş; bedeli 1.250.000,50 € ve durumu Teklif Yapıldı olarak düzenlenmiş; ardından hedeften çıkarılmıştır. Ekleme/güncelleme/çıkarma başarı mesajları görülmüştür. Sunucu erişim günlüğünde POST /api/transfer-hedefleri 201, PATCH /api/transfer-hedefleri/10 200 ve DELETE /api/transfer-hedefleri/10 200 istekleri doğrulanmıştır. Bunlar yalnız geçici demo veritabanındaki işlemlerdir.')
for screenshot in ['frontend_target_add.png', 'frontend_target_update.png',
                   'frontend_target_updated_row.png', 'frontend_target_delete.png']:
    image(EVIDENCE / screenshot, 155 * mm)

heading('12. TAKIM ÇALIŞMASI VE GÖREV DAĞILIMI')
heading('12.1 Takım Üyeleri ve Rolleri', 2)
para('Geliştirme ve entegrasyon Ceyhun Eren tarafından yürütülmüştür. Ekip içi teknik inceleme, sunum ve proje bakım sorumlulukları üç üyeye eşit sayıda iş başlığıyla dağıtılmıştır. Aşağıdaki roller sorumluluk atamasını belirtir; bir incelemenin yapıldığına veya ortak geliştirme katkısına ilişkin tamamlanma beyanı değildir. Sunumda her üye tüm sistemi açıklayabilmeli, kendi sorumluluk alanındaki ayrıntıları ayrıca sunabilmelidir.')
report_table(['Takım Üyesi','Öğrenci No','Temel Rol ve Sorumluluk Alanı'], [
 ('Azra Bozkale','260260132','Veri tabanı tasarımı sorumlusu: gereksinimler, E-R modeli, ilişkisel şemalar, normalizasyon, SQL Server şeması ve PK/FK yapısının inceleme ve sunumu (1-6).'),
 ('Derviş İlbey','190260068','SQL ve iş kuralları sorumlusu: alan kısıtları, örnek veriler, sorgular, saklı yordam, tetikleyiciler ve transaction kodunun inceleme ve sunumu (7-12).'),
 ('Ceyhun Eren','220260046','Geliştirme ve entegrasyon sorumlusu: COMMIT/ROLLBACK testleri, Web API, frontend, uygulama testleri, rapor ve teslim koordinasyonu (13-18).'),
], [36*mm,30*mm,104*mm])
heading('12.2 Gerçekleştirilen İşler ve Sorumluluk Matrisi', 2)
jobs = ['Gereksinimlerin belirlenmesi','E-R diyagramı','İlişkisel şemalar','Normalizasyon',
        'SQL Server şeması','PK/FK tanımları','Nitelik kısıtlamaları','Örnek veriler',
        'SQL sorgu dosyaları','Saklı yordam','Tetikleyiciler','Transaction kodu',
        'COMMIT/ROLLBACK testleri','Web API entegrasyonu','Frontend geliştirme',
        'Uygulama testleri','Rapor ve dokümantasyon','Son kontrol ve teslim']
para('Şablondaki talimat veren, gerçekleştiren, kontrol eden ve durum sütunları aşağıda verilmiştir. Gerçekleştiren sütunu bildirilen geliştirme katkısını, kontrol eden sütunu atanmış inceleme sorumluluğunu gösterir. Bir kontrolün tamamlandığı ayrıca bildirilmediği için görev ataması tamamlanmış inceleme olarak sunulmaz. Teknik çıktıların hazır olması ile ekip incelemesinin tamamlanması farklı durumlardır.')
team = ['Azra Bozkale', 'Derviş İlbey', 'Ceyhun Eren']
report_table(['No','Yapılan İş / Özellik','Talimat Veren','Gerçekleştiren','Kontrol Eden','Durum'], [
 (i,job,'Ceyhun Eren','Ceyhun Eren' if i<18 else 'Teslim koordinasyonu: Ceyhun Eren',
  team[(i-1)//6] + ' (atanan)', 'Çıktı hazır' if i<18 else 'Grup no ve tarih girilecek')
 for i,job in enumerate(jobs,1)
], [8*mm,40*mm,26*mm,30*mm,35*mm,31*mm])
heading('12.3 Dengeli İnceleme, Sunum ve Bakım Görevleri', 2)
para('Her üye altı başlıkta asıl sorumlu, altı başlıkta yönlendiren ve altı başlıkta çapraz kontrol sorumlusudur. Bu eşit dağılım görev atamasıdır; geçmiş geliştirme katkısını değiştirmez.')
report_table(['No','Çalışma Başlığı','Yönlendirme (atanan)','Asıl Sorumlu (atanan)','Çapraz Kontrol (atanan)'], [
 (i,job,team[((i-1)//6+1)%3],team[(i-1)//6],team[((i-1)//6+2)%3])
 for i,job in enumerate(jobs,1)
], [9*mm,43*mm,29*mm,29*mm,60*mm])
heading('13. SONUÇ VE DEĞERLENDİRME')
para('Proje ilişkisel modelleme, anahtar/kısıt tasarımı ve T-SQL iş mantığını çalışan bir web uygulamasına bağlamaktadır. Kalıcı kimlik ile ekrandaki sıra numarasının ayrılması, doğum gününe göre yaş hesabı ve rapor ortalamasının tetikleyiciyle korunması veri tutarlılığı açısından temel kazanımlardır. Transaction sahipliği ve savepoint kullanımı, Python ve SSMS çağrılarında işlemin yanlışlıkla erken commit edilmesini önler. Docker ortamıyla çalışma verisinden bağımsız doğrulama yapılabilmiştir.')
para('Karşılaşılan sorunlar arasında eski sütun adının yükseltilmesi, manuel çıkarılan hedefin ilgisiz not değişiminde tekrar eklenmesi ve çok platformlu SQL Server kurulumu yer almıştır. Çözümler sırasıyla veri koruyan şema yükseltmesi, sözleşme değişimini denetleyen tetikleyici ve Apple Silicon için harici SQL Server seçeneğidir. Transfer CRUD ve çok satırlı sözleşme testlerinin gerçek SQL doğrulaması ve Chrome üzerinden arayüz kontrolü tamamlanmıştır. Teknik çıktıların inceleme ve sunum sorumlulukları Bölüm 12’de dengeli biçimde atanmıştır. Kapaktaki grup numarası ve teslim tarihi tamamlanarak son teslim dosyası hazırlanır.')
heading('EK A. KURULUM, DOĞRULAMA VE KAYNAKLAR')
para('Üç ekip üyesinin kurulum ve GitHub çalışma adımları README.md içindedir. Windows’ta SQL Server Express/SSMS ve ODBC ile yerel kurulum; Docker’da uygulama ve SQL Server birlikte kullanılabilir. Apple Silicon için ARM uygulama konteyneri ve harici x86-64 SQL Server yolu belgelenmiştir. Docker volume verisi ve GitHub kodu farklıdır; git pull veritabanı kayıtlarını eşitlemez.')
para('Birim testleri: python -m unittest discover -s tests -v. Gerçek SQL Server kontrolleri: python -m tests.check_api; python -m tests.check_report_procedure; python -m tests.check_transaction_demo. Sonuncusu yalnız ayrı demo veritabanı içindir. Test kanıtları raporda gerçek çalıştırma değerleriyle kullanılmıştır; yeniden çalıştırıldığında kimlik, tarih, ortalama ve sayılar değişebilir.')
para('Proje kaynakları: DATABASE/00-07 SQL dosyaları, QUERIES/*.sql, app.py, api.py, static/js/api.js ve tests/. Teknik kullanım belgeleri docs/API.md ve docs/TRANSACTION.md. Bu PDF docs/build_report.py ile üretilir; SQL dosyaları görsel yerine metin olarak doğrudan kaynaklardan alınır. Kullanılan rapor şablonu: https://docs.google.com/document/d/1Xd5wLy7C5nlyUkEL2zyCXnO3zLSpLD1P/edit .')
para('Başvuru kaynakları: Microsoft Learn, BEGIN TRANSACTION (Transact-SQL), https://learn.microsoft.com/en-us/sql/t-sql/language-elements/begin-transaction-transact-sql ; Microsoft Learn, TRY...CATCH (Transact-SQL), https://learn.microsoft.com/en-us/sql/t-sql/language-elements/try-catch-transact-sql ; Flask, JavaScript, fetch and JSON, https://flask.palletsprojects.com/en/stable/patterns/javascript/ .')

doc = ReportDocument(str(PDF), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                     topMargin=21 * mm, bottomMargin=20 * mm,
                     title='Futbol Scouting - BMÜ329 Dönem Projesi Raporu', author='Proje Ekibi')
doc.addPageTemplates([PageTemplate(id='A4', frames=[Frame(20 * mm, 20 * mm,
                     CONTENT, HEIGHT - 41 * mm, leftPadding=0, rightPadding=0,
                     topPadding=0, bottomPadding=0)], onPage=footer)])
doc.multiBuild(story)
(DOCS / 'RAPOR.md').write_text('\n'.join(markdown), encoding='utf-8')
print(PDF)
