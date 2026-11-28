# The Odd Borders — Şablon Motoru

Uydu haritalı Shorts videolarını **kodla** üretir. Yapay zekâ sadece içerik (konu.json) verir;
kamera, vurgu, etiket yeri, yazı yeri ve kalite kontrolü tamamen kodla hesaplanır.

## Kurulum (Windows)
    python -m pip install -r gereksinimler.txt
ffmpeg ve ffprobe PATH'te olmalı.

## Çalıştırma
    python motor.py konu.json cikti.mp4 --ses anlatim.mp3 [--muzik muzik.mp3]
Çıkış kodu: 0 = TAMAM, 2 = kalite kontrolü HATA (rapor: cikti_rapor.json), 3 = girdi hatası (stderr'de sebep).
Paralel işçi sayısı: ortam değişkeni MOTOR_IS (varsayılan çekirdek/2, en fazla 6).
Uydu karoları `onbellek/` klasöründe saklanır (HARITA_ONBELLEK ile değiştirilebilir).

## ÖNERİLEN GİRDİ: SABİT ŞABLON (yapay zekâ sadece bunu yazar)
```json
{
  "kanca":   "Why do Colombia and Venezuela argue over this sea?",
  "ulkeler": ["Colombia", "Venezuela"],          // 1–3 ülke (veya {"bolge":"Kaliningrad","ulke":"Russia"})
  "yer":     "Gulf of Venezuela",                // İSTEĞE BAĞLI: tek bir gerçek yer adı (kasaba, ada, körfez, koridor, bölge)
  "cumleler":["...", "...", "...", "...", "..."], // 5–8 cümle; her cümle bir sahne
  "kartlar": [{"cumle": 1, "metin": "2,219 km"}, {"cumle": 3, "metin": "1987"}],  // isteğe bağlı, kaynaktaki kısa rakamlar
  "zamanlar":[[0,4.1],[4.1,8.3]]                 // isteğe bağlı: her cümlenin ses içindeki [başlangıç, bitiş]
}
```
Sahne düzenini motor kurar: dünya → ülkeler (renkli, adlı) → yer → ülkeler → yer … → ülkeler.
Yapay zekâ iğne, zoom, kamera, sahne türü SEÇMEZ. Ülkeler yerin ~600 km çevresiyle gösterilir; küçük yerin adı kutuyla yazılır.
Eski "sahneler" biçimi de çalışmaya devam eder. `ornekler/` içindeki 10 konu bu biçimde ve hepsi kalite kontrolünden geçer.

## konu.json şeması — KOD veya KOORDİNAT GEREKMEZ, ADLARI YAZMAK YETER
```json
{
  "kanca": "Belgium or Netherlands? Both?",
  "zamanlar": [[0.0, 5.2], [5.2, 9.8]],          // isteğe bağlı: her sahnenin ses içindeki [başlangıç, bitiş] sn
  "sahneler": [
    {
      "soz": "Anlatım cümlesi",                     // zorunlu
      "gorunum": "dunya" | "bolge" | "nokta",      // isteğe bağlı
      "vurgu":   ["Panama", "Colombia"],           // kırmızı. Ülke, eyalet/il, şehir, kasaba, köy, ada, nehir… ADI
      "etiket":  ["Panama", "Colombia"],           // adı yazılacak yerler (yer yoksa otomatik atlanır)
      "cerceve": ["Lithuania", "Latvia"],          // kameranın sığdıracağı yerler (vurgusuz)
      "nokta":   "Darién Gap",                     // ADI (veya [boylam, enlem]) — iğne + halka
      "nokta_ad":"Darién Gap",
      "km":      250,                              // nokta görünümünde ekran genişliği
      "kart":    "106 km",                         // büyük bilgi kartı
      "rota":    [[lon,lat], ...]                  // animasyonlu sarı çizgi
    }
  ]
}
```
Belirsiz adlar için ülke ipucu: `{"yer": "Baarle-Hertog", "ulke": "Belgium"}`,
eyalet/il: `{"bolge": "Kaliningrad", "ulke": "Russia"}`, istenen etiket adı: `"ad": "..."`.

### Adlar nasıl bulunur (sırayla)
1. Ülkeler: Natural Earth (~258), İngilizce/Türkçe/yerel adlar, ISO kodları, takma adlar (USA, UK, Holland, Türkiye…), küçük yazım hataları.
2. Eyalet/il/bölge: Natural Earth admin-1 (~4.600).
3. Şehir, kasaba, köy: GeoNames (nüfusu 500+ olan ~237.000 yer, alternatif adlarla), çevrimdışı.
4. Her şey (sınır şekliyle): OpenStreetMap Nominatim, önbellekli, saniyede ≤1 istek.
5. Doğal yerler, koridorlar, boğazlar: Wikipedia koordinatı.
Hiçbiri bulamazsa öğe atlanır, raporda uyarı olur, video DURMAZ. Yapay zekâ koordinat yazmışsa ve adıyla 60 km'den fazla
uyuşmuyorsa adın gerçek koordinatı kullanılır.

## Motorun garanti ettikleri (kodla)
- Konu daima ekranın orta bandında; kanca üstte, altyazı altta. Çakışma olmaz.
- Etiketler ülkenin kendi poligonunun içinde (polylabel); yer yoksa yazılmaz, raporda uyarı.
- Vurgu ekranda çok küçükse otomatik halka.
- Uzun kanca otomatik küçülür. Bulunamayan yer atlanır (uyarı). Sadece hiçbir sahnede gösterilecek yer yoksa HATA (çıkış 3).
- Ses -14 LUFS, tepe -1,5 dB; müzik anlatımın altında.
