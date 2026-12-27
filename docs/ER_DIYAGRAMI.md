# ER diyagramı ve normalizasyon

GitHub aşağıdaki diyagramı otomatik çizer. Alanlar `DATABASE/01_create_database.sql` ile aynıdır. Rapora veya slayta eklemek için hazır görsel: [er_diyagrami.png](er_diyagrami.png).

```mermaid
erDiagram
    Ulke ||--o{ Sehir : "bulundurur"
    Ulke ||--o{ Oyuncular : "uyruk"
    Sehir ||--o{ Takimlar : "ev sahibi"
    Takimlar ||--o{ Oyuncular : "kadro"
    Takimlar ||--o{ Scoutlar : "çalıştırır"
    Takimlar ||--o{ Maclar : "ev sahibi takım"
    Takimlar ||--o{ Maclar : "deplasman takımı"
    Mevkiler ||--o{ Oyuncular : "oynar"
    Maclar ||--o{ Mac_Istatistikleri : "içerir"
    Oyuncular ||--o{ Mac_Istatistikleri : "üretir"
    Scoutlar ||--o{ Scout_Raporlari : "yazar"
    Oyuncular ||--o{ Scout_Raporlari : "değerlendirilir"
    Oyuncular ||--o| Transfer_Hedefleri : "hedef olur"

    Ulke {
        INT ulke_id PK
        NVARCHAR Ulke_Adi UK
    }
    Sehir {
        INT sehir_id PK
        NVARCHAR Sehir_Adi
        INT ulke_id FK
    }
    Takimlar {
        INT takim_id PK
        NVARCHAR Takim_Adi
        NVARCHAR Lig
        DECIMAL Butce
        INT sehir_id FK
    }
    Mevkiler {
        INT mevki_id PK
        NVARCHAR Mevki_Adi UK
    }
    Oyuncular {
        INT oyuncu_id PK
        NVARCHAR Ad
        NVARCHAR Soyad
        DATE Dogum_Tarihi
        DECIMAL Boy
        DECIMAL Kilo
        INT Uyruk_ulke_id FK
        INT Takim_id FK
        INT Mevki_id FK
        DECIMAL Piyasa_Degeri
        DATE Sozlesme_Bitis
        DECIMAL Genel_Not
    }
    Scoutlar {
        INT scout_id PK
        NVARCHAR Ad
        NVARCHAR Soyad
        NVARCHAR Uzmanlik_Alani
        INT Takim_id FK
    }
    Maclar {
        INT mac_id PK
        INT Ev_Sahibi_takim_id FK
        INT Deplasman_takim_id FK
        DATETIME Mac_Tarihi
        NVARCHAR Skor
    }
    Mac_Istatistikleri {
        INT istatistik_id PK
        INT mac_id FK
        INT oyuncu_id FK
        INT Calisma_Suresi
        DECIMAL Kosu_Mesafesi
        DECIMAL Pas_Yuzdesi
        DECIMAL Ikili_Mucadele
        INT Kilit_Pas
        INT Gol
        INT Asist
    }
    Scout_Raporlari {
        INT rapor_id PK
        INT scout_id FK
        INT oyuncu_id FK
        DECIMAL Puan
        NVARCHAR Teknik_Yorum
        NVARCHAR Mental_Yorum
        DATETIME Rapor_Tarihi
    }
    Transfer_Hedefleri {
        INT hedef_id PK
        INT oyuncu_id FK, UK
        DECIMAL Onerilen_Bedel
        NVARCHAR Durum
        NVARCHAR Etiket
        DATETIME Eklenme_Tarihi
    }
```

## İlişkiler

- **Çoka çok:** Bir maçta birçok oyuncu, bir oyuncunun birçok maçı vardır. `Mac_Istatistikleri` ara tablosu bu ilişkiyi kurar; `UNIQUE (mac_id, oyuncu_id)` aynı oyuncunun bir maça iki kez yazılmasını engeller.
- **Çoka çok:** Scout ile oyuncu arasındaki ilişki `Scout_Raporlari` üzerindendir. Aynı scout aynı oyuncuyu farklı tarihlerde değerlendirebildiği için burada UNIQUE yoktur.
- **Bire en fazla bir:** `UNIQUE (oyuncu_id)` bir oyuncunun en çok bir transfer hedefi olmasını sağlar.

## Normalizasyon

- **1NF:** Tekrarlayan sütun grubu yoktur. `Maclar.Skor` gösterim amaçlı metindir (`2-1`); goller üzerinde hesap yapılacaksa ev sahibi ve deplasman golü olarak ikiye ayrılmalıdır.
- **2NF:** Tabloların birincil anahtarı tek sütundur. Ara tablodaki istatistikler de `(mac_id, oyuncu_id)` çiftinin tamamına bağlıdır.
- **3NF:** Ülke, şehir, takım ve mevki adları kendi tablolarındadır; oyuncu satırında yalnız kimlikleri tutulur.
- **Bilinçli istisna:** `Oyuncular.Genel_Not`, `Scout_Raporlari.Puan` ortalamasından türetilir. Listelerde her seferinde hesaplamamak için saklanır. `trg_scout_raporu_genel_not`, rapor eklendiğinde, değiştiğinde veya silindiğinde notu günceller; rapor yoksa değer `NULL` olur.
