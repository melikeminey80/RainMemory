from geocoding import reverse_geocode, geocode_address, TURKEY_CITIES

print('✅ geocoding modülü yüklendi')
print(f'\n📊 Tanımlı şehir sayısı: {len(TURKEY_CITIES)}')
print(f'\nÖrnek şehirler: {list(TURKEY_CITIES.keys())[:5]}')

# Test reverse geocoding (Zonguldak merkezi)
print('\n🧪 Test: Reverse Geocoding (Zonguldak)')
result = reverse_geocode(41.4564, 31.7987)
print(f'Başarı: {result["success"]}')
if result['success']:
    print(f'Şehir: {result["city"]}')
    print(f'İlçe: {result["district"]}')
    print(f'Adres: {result["full_address"][:80]}')
else:
    print(f'Hata: {result["error"]}')

print('\n✅ Testler tamamlandı')
