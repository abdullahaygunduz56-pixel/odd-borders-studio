# Countryballs Tarih Videosu Kiti

Bu tür videolara **"Countryballs"** (ülke topları) animasyonu denir. Ülkeler, bayraklarıyla boyanmış toplar olarak canlandırılır. Kökeni internetteki "Polandball" mizahına dayanır. YouTube'da genelde **"countryballs history"** ya da **"animated history"** (animasyonlu tarih) diye aranır.

Bu kitteki video **tamamen kodla** üretiliyor: yapay zekâ video modeli yok, ekran kartı gerekmiyor, maliyeti sıfır.

## İçindekiler
| Dosya | Ne işe yarar |
|---|---|
| `tr/lines.json` | **Türkçe senaryo.** Her satır: kim konuşuyor (N=anlatıcı, U=İngiltere, Z=Zanzibar), hangi sahne (shot), metin |
| `tr/tts_tr.py` | Türkçe seslendirme (Piper, ücretsiz) |
| `tr/render_tr.py` | Animasyon: karakterler, harita, sahneler, yazılar, altyazı |
| `tr/mix2.py` | Ses miksi: konuşma, müzik, patlama ve geçiş efektleri |
| `en/` | Aynısının İngilizce versiyonu (Kokoro seslendirme) |
| `setup.sh` | Gerekli programları, ses modellerini ve harita verisini indirir |
| `build_tr.sh` / `build_en.sh` | Tek komutla videoyu üretir |

## Çalıştırma
```
bash setup.sh
bash build_tr.sh
```

## Yeni konu için
Yeni bir konuda video yapmak için `lines.json` yeni senaryoyla yazılır. `render_tr.py` içinde yeni sahneler (shot) ve gerekiyorsa yeni ülke topları eklenir: `tex()` fonksiyonu bayrak çizer, `ball()` karakteri çizer.

## Videonun formülü
1. **Soğuk açılış (ilk 10 sn):** En çarpıcı anla başla ("Saat 09:40, bayrak indi"), sonra bir soru sor ("Çayın soğumadan bir savaşı nasıl kaybedersin?")
2. **Başlık:** Patlama sesiyle büyük başlık, iki karakter karşı karşıya ("VS")
3. **Harita:** Dünya haritasından olayın geçtiği yere yakınlaş
4. **Diyaloglar:** Esprili kısa replikler, ağızlar sese göre açılıp kapanır
5. **Ekranda rakamlar:** "≈3.000 SAVUNUCU", "5 SAVAŞ GEMİSİ" gibi zıplayarak gelen büyük yazılar
6. **Ciddi an:** Kayıplardan bahsederken müzik susar, görüntü griye döner
7. **Espri ile kapanış ve sonraki bölüme merak:** "Sıradaki bölüm: Emu Savaşı"
