"""
RainMemory - Geocoding Utilities
Koordinat <-> Adres dönüşümü için yardımcı fonksiyonlar
"""
import requests
from time import sleep


def reverse_geocode(latitude, longitude, timeout=10):
    """
    Koordinattan adres bilgisi alır (Nominatim OpenStreetMap API)
    
    Returns:
        dict: {
            'city': str,
            'district': str,
            'full_address': str,
            'success': bool,
            'error': str
        }
    """
    result = {
        'city': None,
        'district': None,
        'full_address': None,
        'success': False,
        'error': None
    }
    
    try:
        # Nominatim API (OpenStreetMap)
        url = "https://nominatim.openstreetmap.org/reverse"
        params = {
            'lat': latitude,
            'lon': longitude,
            'format': 'json',
            'addressdetails': 1,
            'accept-language': 'tr'
        }
        headers = {
            'User-Agent': 'RainMemory/1.0'
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=timeout)
        response.raise_for_status()
        
        data = response.json()
        
        if 'address' in data:
            address = data['address']
            
            # İl bilgisi
            city = (
                address.get('province') or 
                address.get('state') or 
                address.get('city') or
                address.get('town')
            )
            
            # İlçe bilgisi
            district = (
                address.get('county') or
                address.get('municipality') or
                address.get('suburb') or
                address.get('district') or
                address.get('neighbourhood')
            )
            
            result['city'] = city
            result['district'] = district
            result['full_address'] = data.get('display_name', '')
            result['success'] = True
            
        else:
            result['error'] = "Adres bilgisi bulunamadı"
            
    except requests.exceptions.Timeout:
        result['error'] = "API zaman aşımı"
    except requests.exceptions.RequestException as e:
        result['error'] = f"API hatası: {str(e)}"
    except Exception as e:
        result['error'] = f"Beklenmeyen hata: {str(e)}"
    
    return result


def geocode_address(city, district=None, timeout=10):
    """
    Adres bilgisinden koordinat alır (Nominatim OpenStreetMap API)
    
    Returns:
        dict: {
            'latitude': float,
            'longitude': float,
            'full_address': str,
            'success': bool,
            'error': str
        }
    """
    result = {
        'latitude': None,
        'longitude': None,
        'full_address': None,
        'success': False,
        'error': None
    }
    
    try:
        # Sorgu oluştur
        query_parts = []
        if district:
            query_parts.append(district)
        query_parts.append(city)
        query_parts.append("Türkiye")
        
        query = ", ".join(query_parts)
        
        # Nominatim API
        url = "https://nominatim.openstreetmap.org/search"
        params = {
            'q': query,
            'format': 'json',
            'addressdetails': 1,
            'limit': 1,
            'accept-language': 'tr'
        }
        headers = {
            'User-Agent': 'RainMemory/1.0'
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=timeout)
        response.raise_for_status()
        
        data = response.json()
        
        if data and len(data) > 0:
            location = data[0]
            result['latitude'] = float(location['lat'])
            result['longitude'] = float(location['lon'])
            result['full_address'] = location.get('display_name', '')
            result['success'] = True
        else:
            result['error'] = "Konum bulunamadı"
            
    except requests.exceptions.Timeout:
        result['error'] = "API zaman aşımı"
    except requests.exceptions.RequestException as e:
        result['error'] = f"API hatası: {str(e)}"
    except Exception as e:
        result['error'] = f"Beklenmeyen hata: {str(e)}"
    
    return result


# Türkiye'nin büyük şehirleri için merkez koordinatları (fallback için)
TURKEY_CITIES = {
    'Adana': (37.0000, 35.3213),
    'Adıyaman': (37.7648, 38.2786),
    'Afyonkarahisar': (38.7507, 30.5567),
    'Ağrı': (39.7191, 43.0503),
    'Aksaray': (38.3687, 34.0370),
    'Amasya': (40.6499, 35.8353),
    'Ankara': (39.9334, 32.8597),
    'Antalya': (36.8969, 30.7133),
    'Ardahan': (41.1105, 42.7022),
    'Artvin': (41.1828, 41.8183),
    'Aydın': (37.8560, 27.8416),
    'Balıkesir': (39.6484, 27.8826),
    'Bartın': (41.5811, 32.4610),
    'Batman': (37.8812, 41.1351),
    'Bayburt': (40.2552, 40.2249),
    'Bilecik': (40.0567, 30.0665),
    'Bingöl': (39.0626, 40.7696),
    'Bitlis': (38.3938, 42.1232),
    'Bolu': (40.5760, 31.5788),
    'Burdur': (37.4613, 30.0665),
    'Bursa': (40.2669, 29.0634),
    'Çanakkale': (40.1553, 26.4142),
    'Çankırı': (40.6013, 33.6134),
    'Çorum': (40.5506, 34.9556),
    'Denizli': (37.7765, 29.0864),
    'Diyarbakır': (37.9144, 40.2306),
    'Düzce': (40.8438, 31.1565),
    'Edirne': (41.6818, 26.5623),
    'Elazığ': (38.6810, 39.2264),
    'Erzincan': (39.7500, 39.5000),
    'Erzurum': (39.9000, 41.2700),
    'Eskişehir': (39.7767, 30.5206),
    'Gaziantep': (37.0662, 37.3833),
    'Giresun': (40.9128, 38.3895),
    'Gümüşhane': (40.4386, 39.5086),
    'Hakkari': (37.5744, 43.7408),
    'Hatay': (36.4018, 36.3498),
    'Iğdır': (39.8880, 44.0048),
    'Isparta': (37.7648, 30.5566),
    'İstanbul': (41.0082, 28.9784),
    'İzmir': (38.4237, 27.1428),
    'Kahramanmaraş': (37.5858, 36.9371),
    'Karabük': (41.2061, 32.6204),
    'Karaman': (37.1759, 33.2287),
    'Kars': (40.6013, 43.0975),
    'Kastamonu': (41.3887, 33.7827),
    'Kayseri': (38.7312, 35.4787),
    'Kırıkkale': (39.8468, 33.5153),
    'Kırklareli': (41.7333, 27.2167),
    'Kırşehir': (39.1425, 34.1709),
    'Kilis': (36.7184, 37.1212),
    'Kocaeli': (40.8533, 29.8815),
    'Konya': (37.8667, 32.4833),
    'Kütahya': (39.4242, 29.9833),
    'Malatya': (38.3552, 38.3095),
    'Manisa': (38.6191, 27.4289),
    'Mardin': (37.3212, 40.7245),
    'Mersin': (36.8121, 34.6415),
    'Muğla': (37.2153, 28.3636),
    'Muş': (38.9462, 41.7539),
    'Nevşehir': (38.6939, 34.6857),
    'Niğde': (37.9667, 34.6833),
    'Ordu': (40.9839, 37.8764),
    'Osmaniye': (37.2130, 36.1763),
    'Rize': (41.0201, 40.5234),
    'Sakarya': (40.6940, 30.4358),
    'Samsun': (41.2928, 36.3313),
    'Siirt': (37.9333, 41.9500),
    'Sinop': (42.0231, 35.1531),
    'Sivas': (39.7477, 37.0179),
    'Şanlıurfa': (37.1591, 38.7969),
    'Şırnak': (37.4187, 42.4918),
    'Tekirdağ': (40.9833, 27.5167),
    'Tokat': (40.3167, 36.5500),
    'Trabzon': (41.0015, 39.7178),
    'Tunceli': (39.3074, 39.4388),
    'Uşak': (38.6823, 29.4082),
    'Van': (38.4891, 43.4089),
    'Yalova': (40.6500, 29.2667),
    'Yozgat': (39.8181, 34.8147),
    'Zonguldak': (41.4564, 31.7987)
}


def get_city_coordinates(city_name):
    """
    Şehir adından koordinat döndürür (fallback için)
    """
    # Normalize et
    city_normalized = city_name.strip().title()
    
    if city_normalized in TURKEY_CITIES:
        lat, lon = TURKEY_CITIES[city_normalized]
        return {'latitude': lat, 'longitude': lon, 'success': True}
    
    # Bulunamazsa API'yi dene
    return geocode_address(city_name)
