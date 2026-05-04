import sqlite3
import requests
import re
from datetime import datetime


def veritabani_olustur():
    baglanti = sqlite3.connect("btk_final.db")
    cursor = baglanti.cursor()
    
    # veritabanında "kayitlar" adında bir tablo oluşturuyoruz, eğer zaten varsa oluşturmaz  
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS kayitlar (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        birim_adi TEXT,
        deger REAL,
        islem_tarihi TEXT
    )""")
    
   
    baglanti.commit()
    baglanti.close()
    print("Sistem: Veritabanı ve tablo başarıyla hazırlandı.")


def verileri_cek_ve_kaydet():
    web_adresi = "https://api.exchangerate-api.com/v4/latest/USD"
    cevap = requests.get(web_adresi)
    gelen_veri = cevap.json()
    
    secilen_kurlar = {
        "JPY": gelen_veri["rates"]["JPY"],
        "EUR": gelen_veri["rates"]["EUR"],
        "TRY": gelen_veri["rates"]["TRY"]
    }
    
    # getCurrentTime() fonksiyonu ile şu anki zamanı alıyoruz
    su_anki_zaman = str(datetime.now())
    
    baglanti = sqlite3.connect("btk_final.db")
    cursor = baglanti.cursor()


    for isim, miktar in secilen_kurlar.items():
        # kullanımı RegEx ile verileri temizleme (sadece sayıyı çıkarmak için)
        temiz_sayi = float(re.findall(r"\d+\.?\d*", str(miktar))[0])
        
        
        sorgu = "INSERT INTO kayitlar (birim_adi, deger, islem_tarihi) VALUES (?, ?, ?)"
        cursor.execute(sorgu, (isim, temiz_sayi, su_anki_zaman))
    
    baglanti.commit()
    baglanti.close()
    print("Sistem: Veriler çekildi ve veritabanına kaydedildi.")
    

def raporlari_yazdir():
    baglanti = sqlite3.connect("btk_final.db")
    cursor = baglanti.cursor()
    
    print("\n--- Değeri 50'den Büyük Olan Kayıtlar ---")
    cursor.execute("SELECT * FROM kayitlar WHERE deger > 50")
    yuksek_veriler = cursor.fetchall()
    for satir in yuksek_veriler:
        print(satir)
        
    print("\n--- Her Birim İçin En Yüksek Değerler ---")
# her bir birim için en yüksek değeri bulmak için SQL sorgusu kullanıyoruz ve max değerleri çekiyoruz
    cursor.execute("SELECT birim_adi, MAX(deger) FROM kayitlar GROUP BY birim_adi")
    en_yuksek_kurlar = cursor.fetchall()
    for kur in en_yuksek_kurlar:
        print(f"Döviz: {kur[0]} | Max Değer: {kur[1]}")
        
    baglanti.close()

veritabani_olustur()      
verileri_cek_ve_kaydet() 
raporlari_yazdir()       
