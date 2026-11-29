import sqlite3

conn = sqlite3.connect('data/backups/rainmemory_backup_20261128_164638.db')
cursor = conn.cursor()

cursor.execute('SELECT COUNT(*) FROM flood_reports')
print('Yedek dosyasindaki kayit sayisi:', cursor.fetchone()[0])

cursor.execute('SELECT id, city, district FROM flood_reports LIMIT 3')
print('\nIlk 3 kayit:')
for row in cursor.fetchall():
    print(f'  ID {row[0]}: {row[1]} / {row[2]}')

conn.close()
print('\nYedek dosyasi gecerli ve kullanilabilir!')
