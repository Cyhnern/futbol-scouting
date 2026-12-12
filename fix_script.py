content = open('c:/Users/Ceyhun/OneDrive/Masaüstü/veritabanilab/WEB_APP/generate_200_players.py', 'r', encoding='utf-8').read()
content = content.replace('cursor.execute("SELECT SCOPE_IDENTITY()")\n    oyuncu_id = int(cursor.fetchone()[0])', 'cursor.execute("SELECT MAX(oyuncu_id) FROM Oyuncular")\n    oyuncu_id = cursor.fetchone()[0]')
open('c:/Users/Ceyhun/OneDrive/Masaüstü/veritabanilab/WEB_APP/generate_200_players.py', 'w', encoding='utf-8').write(content)
print('Done')