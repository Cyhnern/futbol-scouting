"""Mevcut oyuncu, rapor, maç ve transfer kayıtlarını silip 200 demo oyuncu üretir. Hata olursa hepsi geri alınır."""
import random
import sys

from database import get_db_connection


def main():
    conn = get_db_connection()
    try:
        cursor = conn.cursor()

        cursor.execute("DELETE FROM Mac_Istatistikleri")
        cursor.execute("DELETE FROM Maclar")
        cursor.execute("DELETE FROM Transfer_Hedefleri")
        cursor.execute("DELETE FROM Scout_Raporlari")
        cursor.execute("DELETE FROM Oyuncular")
        print("Mevcut oyuncular temizlendi.")

        oyuncular = []
        mevkiler = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        takimlar = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        ulkeler = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]

        # 200 oyuncu uret
        isimler = ["Lionel", "Cristiano", "Kylian", "Erling", "Vinicius", "Jude", "Kevin", "Mohamed", "Virgil", "Trent",
        "Bukayo", "Martin", "Gabriel", "Declan", "Enzo", "Nicolas", "Cole", "Thiago", "Reece", "Bruno",
        "Marcus", "Andre", "Casemiro", "Raphael", "Alexander", "Bruno", "Kieran", "Edin", "Dusan", "Fred",
        "Mert", "Bright", "Irfan", "Dominik", "Alexander", "Cengiz", "Sofyan", "Mauro", "Wilfried", "Lucas",
        "Victor", "Sacha", "Kerem", "Yunus", "Carlos", "Eren", "Hakan", "Ciro", "Alex", "Soualiho",
        "Miralem", "Gedson", "Semih", "Atakan", "Trevoh", "Tomas", "Denis", "Arturas", "Robert", "Lamine",
        "Pedri", "Jules", "Frenkie", "Antoine", "Jan", "Marcos", "Luka", "Toni", "David", "Bernardo",
        "Rodri", "Ruben", "Ilkay", "Kyle", "Phil", "Erling", "Antonio", "Lautaro", "Nicolo", "Hakan",
        "Federico", "Dusan", "Adrien", "Bremer", "Arkadiusz", "Tim", "Olivier", "Mike", "Theo", "Rafael",
        "Gianluigi", "Alessandro", "Federico", "Matthijs", "Stefan", "Ederson", "Manuel", "Alphonso", "Joshua", "Leroy",
        "Serge", "Thomas", "Leon", "Mathijs", "Vinicius", "Rodrygo", "Eder", "Federico", "Jude", "Aurélien",
        "Eduardo", "Takefusa", "Martin", "Martin", "Martin", "Martin", "Martin", "Martin", "Martin", "Martin"]

        soyisimler = ["Messi", "Ronaldo", "Mbappe", "Haaland", "Junior", "Bellingham", "De Bruyne", "Salah", "van Dijk", "Alexander-Arnold",
        "Saka", "Odegaard", "Martinelli", "Rice", "Fernandez", "Jackson", "Palmer", "Silva", "James", "Fernandes",
        "Rashford", "Onana", "Casemiro", "Varane", "Isak", "Guimaraes", "Trippier", "Dzeko", "Tadic", "Frederico",
        "Muldur", "Osayi-Samuel", "Kahveci", "Livakovic", "Djiku", "Under", "Amrabat", "Icardi", "Zaha", "Torreira",
        "Nelsson", "Boey", "Akturkoglu", "Akgun", "Vinicius", "Elmalı", "Ozkan", "Immobilie", "Telles", "Meite",
        "Pjanic", "Fernandes", "Kilicoglu", "Kerim", "Chalobah", "Nidaye", "Odoi", "Kacinas", "Lewandowski", "Yamal",
        "Gonzalez", "Kounde", "de Jong", "Griezmann", "Oblak", "Llorente", "Modric", "Kroos", "Alaba", "Silva",
        "Rodrigo", "Dias", "Gundogan", "Walker", "Foden", "Haaland", "Rudiger", "Martinez", "Barella", "Calhanoglu",
        "Chiesa", "Vlahovic", "Rabiot", "Bremer", "Milik", "Maignan", "Giroud", "Theo", "Leao", "Maignan",
        "Tomori", "Theo", "Hernandez", "Ederson", "Neuer", "Davies", "Musiala", "Coman", "Goretzka", "Pavard",
        "Junior", "Rodrygo", "Militao", "Carvajal", "Camavinga", "Tchouameni", "Valverde", "Asensio", "Kubo", "Oyarzabal"]

        # Benzersiz isimler icin sayac
        for i in range(200):
            ad = isimler[i % len(isimler)]
            soyad = soyisimler[i % len(soyisimler)]

            # Yasi 17-38 arasinda
            dogum_yil = 2026 - random.randint(17, 38)
            dogum_ay = random.randint(1, 12)
            dogum_gun = random.randint(1, 28)
            dogum_tarihi = f"{dogum_yil:04d}-{dogum_ay:02d}-{dogum_gun:02d}"

            boy = round(random.uniform(1.65, 2.00), 2)
            kilo = round(random.uniform(60, 90), 1)
            ulke_id = random.choice(ulkeler)
            takim_id = random.choice(takimlar)
            mevki_id = random.choice(mevkiler)
            piyasa_degeri = round(random.uniform(500000, 200000000), 2)

            # Sözlesme bitisi 2025-2030 arasi
            soz_yil = random.randint(2025, 2030)
            soz_ay = random.randint(1, 12)
            soz_gun = random.randint(1, 28)
            sozlesme_bitis = f"{soz_yil:04d}-{soz_ay:02d}-{soz_gun:02d}"

            oyuncular.append((ad, soyad, dogum_tarihi, boy, kilo, ulke_id, takim_id, mevki_id, piyasa_degeri, sozlesme_bitis))

        for o in oyuncular:
            cursor.execute("""
                INSERT INTO Oyuncular (Ad, Soyad, Dogum_Tarihi, Boy, Kilo, Uyruk_ulke_id, Takim_id, Mevki_id, Piyasa_Degeri, Sozlesme_Bitis)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, o)
        print(f"{len(oyuncular)} oyuncu eklendi.")

        # Scout raporlari ekle
        cursor.execute("SELECT scout_id FROM Scoutlar")
        scout_ids = [row[0] for row in cursor.fetchall()]

        cursor.execute("SELECT oyuncu_id FROM Oyuncular")
        oyuncu_ids = [row[0] for row in cursor.fetchall()]

        rapor_sayisi = 0
        for oyuncu_id in oyuncu_ids:
            scout_id = random.choice(scout_ids)
            puan = round(random.uniform(7.0, 9.5), 1)
            cursor.execute("""
                INSERT INTO Scout_Raporlari (scout_id, oyuncu_id, Puan, Teknik_Yorum, Mental_Yorum, Rapor_Tarihi)
                VALUES (?, ?, ?, ?, ?, GETDATE())
            """, (scout_id, oyuncu_id, puan, "Mukemmel teknik yetenek.", "Disiplinli ve caliskan."))
            rapor_sayisi += 1

        conn.commit()
        print(f"{rapor_sayisi} scout raporu eklendi.")
        print("Islem tamamlandi.")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    if "--evet" not in sys.argv:
        sys.exit("DİKKAT: Mevcut oyuncu, rapor, maç ve transfer kayıtlarını siler. "
                 "Devam etmek için: python generate_real_players.py --evet")
    main()
