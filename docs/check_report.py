"""PDF metin kontrolü ve tüm sayfaların görsel inceleme kopyaları (output/qa)."""
from pathlib import Path
import json
from pypdf import PdfReader
import pypdfium2 as pdfium
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
path = ROOT / 'output/pdf/Proje18_260260132_190260068_220260046.pdf'
out = ROOT / 'output/qa'
out.mkdir(parents=True, exist_ok=True)
reader = PdfReader(path)
text = '\n'.join(page.extract_text() for page in reader.pages)
for value in ['CREATE OR ALTER PROCEDURE', 'COMMIT', 'ROLLBACK', '11.3 Frontend',
              'Azra Bozkale', 'Derviş İlbey', 'Ceyhun Eren', '260260132',
              '190260068', '220260046', '2.1 Fonksiyonel', '2.2 Fonksiyonel Olmayan',
              '12.2 Gerçekleştirilen', '13. SONUÇ', 'PATCH', 'DELETE']:
    assert value in text, value
assert '\ufffd' not in text
assert 'taslak' not in text.casefold()
assert 'taslak' not in str(reader.metadata).casefold()
assert '27/12/2026' in reader.pages[0].extract_text()
assert 'Grup No' in reader.pages[0].extract_text()
assert 'I. Öğretim - Çift Numaralı Öğrenciler' in reader.pages[0].extract_text()
assert '[GRUP' not in text and '[GG/AA/YYYY]' not in text
(out / 'extracted.txt').write_text(text, encoding='utf-8')
document = pdfium.PdfDocument(str(path))
thumbnails = []
for index, page in enumerate(document):
    rendered = page.render(scale=1.2).to_pil().convert('RGB')
    rendered.save(out / f'page-{index+1:02}.png')
    rendered.thumbnail((400, 566))
    thumbnail = Image.new('RGB', (420, 600), '#dfe5ed')
    thumbnail.paste(rendered, ((420-rendered.width)//2, 22))
    ImageDraw.Draw(thumbnail).text((15, 580), f'Sayfa {index+1}', fill='black')
    thumbnails.append(thumbnail)
for start in range(0, len(thumbnails), 6):
    sheet = Image.new('RGB', (1260, 1200), 'white')
    for j, thumb in enumerate(thumbnails[start:start+6]):
        sheet.paste(thumb, ((j % 3)*420, (j//3)*600))
    sheet.save(out / f'montage-{start//6+1:02}.png')
print(json.dumps({'pages': len(reader.pages), 'selectable_text_chars': len(text),
                  'missing_ssms_image': 'EKSİK GÖRSEL' in text}, ensure_ascii=False))
