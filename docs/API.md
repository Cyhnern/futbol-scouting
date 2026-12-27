# Web API ve frontend

Veriler Microsoft SQL Server'da tutulur. Flask, parametreli T-SQL sorgularını çalıştırıp JSON döndürür. JavaScript istemcisi veritabanına doğrudan bağlanmaz.

| Yöntem | Adres | İşlem |
| --- | --- | --- |
| GET | `/api/csrf` | Oturuma ait CSRF anahtarını alır; önbelleğe alınmaz. |
| GET | `/api/oyuncular` | Oyuncuları listeler; `mevki`, `max_yas`, `max_deger` filtrelerini kabul eder. |
| GET | `/api/oyuncular/1` | Bir oyuncunun detayını getirir; olmayan kimlikte 404 döner. |
| GET | `/api/transfer-hedefleri` | Transfer hedeflerini listeler. Ekleme/çıkarma mevcut HTML formlarından yapılır. |
| POST | `/api/raporlar` | Scout raporunu saklı yordamla ekler; aynı transaction içindeki tetikleyici genel notu günceller. |

Oyuncu listesi örneği: `GET /api/oyuncular?max_yas=23&max_deger=2000000`.
Liste cevabı `{"data": [...], "count": 4}` biçimindedir; sayı mevcut veriye göre değişir. Parasal değerler ve notlar hassasiyet kaybolmaması için JSON metni, tarihler ISO 8601, bilinmeyen değerler `null` olarak gönderilir.

Rapor ekleme gövdesi:

```json
{
  "scout_id": 1,
  "oyuncu_id": 1,
  "puan": "8.7",
  "teknik_yorum": "Pas kalitesi yüksek.",
  "mental_yorum": "Takım oyununa uyumlu."
}
```

Aynı oturum çerezi korunarak önce `/api/csrf` çağrılır. Dönen `csrf_token`, POST isteğinde `X-CSRF-Token` başlığında gönderilir. İçerik türü `application/json` olmalıdır. Puan 1-10 arasında ve en fazla bir ondalıklı, kimlikler pozitif SQL INT, yorumlar en fazla 10.000 karakter olmalıdır.

Başarılı POST 201 döner:

```json
{
  "data": {"oyuncu_id": 1, "genel_not": "8.55"},
  "message": "Scout raporu kaydedildi."
}
```

Bu not örnektir; mevcut raporların ortalamasına bağlıdır. Hata biçimi `{"error":{"code":"INVALID_REPORT","message":"..."}}` şeklindedir. Geçersiz veri/CSRF 400, bulunamayan kayıt 404, yanlış içerik türü 415, çok büyük POST 413, veritabanı hatası 503 döner. Veritabanı hatasında yazma işlemi geri alınır.

`static/js/api.js`, oyuncu filtrelerini `fetch` ile GET API'sine, rapor formunu POST API'sine bağlar. Dönen isim ve yorumlar güvenli DOM metinleri olarak işlenir. Hata formu silmez; kayıt sırasında düğme devre dışı kalır. JavaScript kapalıysa mevcut Flask HTML formları çalışmaya devam eder. CSRF, kullanıcı giriş sistemi değildir; proje yerel ders demosudur ve internete açık çok kullanıcılı hizmet için kimlik doğrulama/yetkilendirme ayrıca gerekir.

İşleyiciler: `api.py`; ortak filtre sorgusu: `scouting_queries.py`; ortak yordam çağrısı: `report_sql.py`. Aynı filtreyi SSMS'te çalıştırmak için `QUERIES/player_api_example.sql` kullanılabilir.

Kontroller (proje kökünde):

```bash
python -m unittest discover -s tests -v
python -m tests.check_api
```

İkinci komut hazır SQL Server ve en az bir scout/oyuncu ister; test raporunu rollback ile geri alır. Docker'da başına `docker compose exec web` eklenir.
