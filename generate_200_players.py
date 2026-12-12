import pyodbc
import random
from datetime import date, timedelta

conn_str = (
    'DRIVER={ODBC Driver 17 for SQL Server};'
    'SERVER=localhost\\SQLEXPRESS;'
    'DATABASE=futbol_scouting_db;'
    'Trusted_Connection=yes;'
)
conn = pyodbc.connect(conn_str)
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
    
    piyarsa_degeri = round(random.uniform(500000, 50000000), 2)
    
    gun = random.randint(180, 1825)
    sozlesme_bitisi = date.today() + timedelta(days=gun)
    
    genel_not = round(random.uniform(5.0, 9.5), 1)
    
    cursor.execute("""
        INSERT INTO Oyuncular (Ad, Soyad, Dogum_Tarihi, Boy, Kilo, Uyruk_ulke_id, Takim_id, Mevki_id, Piyarsa_Degeri, Sozlesme_Bitis, Genel_Not)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (ad, soyad, dogum_tarihi, boy, kilo, ulke[0], takim[0], mevkiler[mevki], piyarsa_degeri, sozlesme_bitisi, genel_not))
    
    cursor.execute("SELECT MAX(oyuncu_id) FROM Oyuncular")
    oyuncu_id = cursor.fetchone()[0]
    
    # Her oyuncuya 1-3 scout raporu ekle
    rapor_sayisi = random.randint(1, 3)
    for _ in range(rapor_sayisi):
        scout_id = random.choice(scoutlar)
        puan = round(random.uniform(6.0, 9.5), 1)
        teknik = random.choice(["Teknik iyi", "Pas fuerza", "Fizik güçlü", "Hızlı", "Zekalı", "Disiplinli"])
        mental = random.choice(["Motivasyon yüksek", "Liderlik", "Çalışkan", "Soğukkanlı", "Güvenilir"])
        rapor_tarihi = date.today() - timedelta(days=random.randint(1, 365))
        
        cursor.execute("""
            INSERT INTO Scout_Raporlari (scout_id, oyuncu_id, Puan, Teknik_Yorum, Mental_Yorum, Rapor_Tarihi)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (scout_id, oyuncu_id, puan, teknik, mental, rapor_tarihi))

conn.commit()
print("200 players and scout reports added successfully!")
conn.close()