"""Mevcut kayıtlara dokunmadan 200 demo oyuncu ekler."""
import random
from datetime import date, timedelta

from database import get_db_connection


def main():
    conn = get_db_connection()
    try:
        cursor = conn.cursor()

        # Mevki ID'lerini al
        cursor.execute("SELECT mevki_id, Mevki_Adi FROM Mevkiler ORDER BY mevki_id")
        mevkiler = {row[1]: row[0] for row in cursor.fetchall()}
        print("Mevki count:", len(mevkiler))

        # Takim ID'lerini al
        cursor.execute("SELECT takim_id, Takim_Adi FROM Takimlar ORDER BY takim_id")
        takimlar = cursor.fetchall()
        print("Takim count:", len(takimlar))

        # Ulke ID'lerini al
        cursor.execute("SELECT ulke_id, Ulke_Adi FROM Ulke ORDER BY ulke_id")
        ulkeler = cursor.fetchall()
        print("Ulke count:", len(ulkeler))

        # Scout ID'lerini al
        cursor.execute("SELECT scout_id FROM Scoutlar ORDER BY scout_id")
        scoutlar = [row[0] for row in cursor.fetchall()]
        print("Scout count:", len(scoutlar))

        # Turk isimler
        adlar = [
            "Ahmet", "Mehmet", "Ali", "Veli", "Hasan", "Hüseyin", "İbrahim", "Ömer", "Yusuf", "Emre",
            "Can", "Deniz", "Barış", "Burak", "Cem", "Doruk", "Efe", "Emir", "Ensar", "Göktuğ",
            "Kaan", "Kerem", "Levent", "Mert", "Okan", "Onur", "Recep", "Sinan", "Tolga", "Yiğit",
            "Zeynep", "Elif", "Ayşe", "Fatma", "Emine", "Hatice", "Sultan", "Büşra", "Ceren", "Dilara"
        ]

        soyadlar = [
            "Yılmaz", "Kaya", "Demir", "Çelik", "Şahin", "Yıldız", "Öztürk", "Aydın", "Özdemir", "Arslan",
            "Doğan", "Kılıç", "Aslan", "Çetinkaya", "Korkmaz", "Tunç", "Polat", "Aksoy", "Koç", "Kurt",
            "Özkan", "Şimşek", "Balcı", "Erdoğan", "Güneş", "Aktaş", "Uzun", "Yavaş", "Balaban", "Koçak"
        ]

        ulke_isimleri = ["Türkiye", "Fransa", "İngiltere", "Almanya", "İspanya", "İtalya", "Portekiz", "Brezilya", "Argentin", "Hollanda"]

        mevki_listesi = list(mevkiler.keys())

        # 200 oyuncu ekle
        for i in range(1, 201):
            ad = random.choice(adlar) + " " + random.choice(adlar)
            soyad = random.choice(soyadlar)
            dogum_yil = random.randint(1991, 2008)
            dogum_ay = random.randint(1, 12)
            dogum_gun = random.randint(1, 28)
            dogum_tarihi = date(dogum_yil, dogum_ay, dogum_gun)

            boy = round(random.uniform(1.65, 1.95), 2)
            kilo = round(random.uniform(60.0, 95.0), 1)

            ulke = random.choice(ulkeler)
            takim = random.choice(takimlar)
            mevki = random.choice(mevki_listesi)

            piyasa_degeri = round(random.uniform(500000, 50000000), 2)

            gun = random.randint(180, 1825)
            sozlesme_bitisi = date.today() + timedelta(days=gun)

            # SCOPE_IDENTITY bu INSERT'ün ürettiği kimliği verir (MAX eşzamanlı kayıtta yanılır).
            cursor.execute("""
                SET NOCOUNT ON;
                INSERT INTO Oyuncular (Ad, Soyad, Dogum_Tarihi, Boy, Kilo, Uyruk_ulke_id, Takim_id, Mevki_id, Piyasa_Degeri, Sozlesme_Bitis)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                SELECT CAST(SCOPE_IDENTITY() AS INT);
            """, (ad, soyad, dogum_tarihi, boy, kilo, ulke[0], takim[0], mevkiler[mevki], piyasa_degeri, sozlesme_bitisi))

            oyuncu_id = cursor.fetchone()[0]

            # Her oyuncuya 1-3 scout raporu ekle
            rapor_sayisi = random.randint(1, 3)
            for _ in range(rapor_sayisi):
                scout_id = random.choice(scoutlar)
                puan = round(random.uniform(6.0, 9.5), 1)
                teknik = random.choice(["Teknik iyi", "Pası güçlü", "Fizik güçlü", "Hızlı", "Zekalı", "Disiplinli"])
                mental = random.choice(["Motivasyon yüksek", "Liderlik", "Çalışkan", "Soğukkanlı", "Güvenilir"])
                rapor_tarihi = date.today() - timedelta(days=random.randint(1, 365))

                cursor.execute("""
                    INSERT INTO Scout_Raporlari (scout_id, oyuncu_id, Puan, Teknik_Yorum, Mental_Yorum, Rapor_Tarihi)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (scout_id, oyuncu_id, puan, teknik, mental, rapor_tarihi))

        conn.commit()
        print("200 players and scout reports added successfully!")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
