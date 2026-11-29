import sqlite3
from pathlib import Path

DB_PATH = Path('data/rainmemory.db')
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

print('=' * 70)
print('VERİTABANI ŞEMA RAPORU')
print('=' * 70)

# Tüm tabloları listele
cursor.execute("""
    SELECT name FROM sqlite_master 
    WHERE type='table' AND name NOT LIKE 'sqlite_%'
    ORDER BY name
""")
tables = cursor.fetchall()

print(f'\nToplam Tablo: {len(tables)}\n')

for (table_name,) in tables:
    cursor.execute(f'PRAGMA table_info({table_name})')
    columns = cursor.fetchall()
    
    cursor.execute(f'SELECT COUNT(*) FROM {table_name}')
    row_count = cursor.fetchone()[0]
    
    print(f'{table_name}')
    print(f'  Kayit: {row_count}')
    print(f'  Sutunlar ({len(columns)}):')
    for col in columns:
        print(f'    - {col[1]} ({col[2]})')
    print()

# İndeksler
cursor.execute("""
    SELECT name, tbl_name FROM sqlite_master 
    WHERE type='index' AND name LIKE 'idx_%'
    ORDER BY name
""")
indexes = cursor.fetchall()

print(f'Toplam Custom Indeks: {len(indexes)}\n')
for idx_name, table in indexes:
    print(f'  - {idx_name} -> {table}')

conn.close()
print('\n' + '=' * 70)
print('SEMA RAPORU TAMAMLANDI')
print('=' * 70)
