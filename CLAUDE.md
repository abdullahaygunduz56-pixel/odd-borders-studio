# The Odd Borders stüdyosu
Önce `BASLANGIC.md` ve `notlar/claude-plani.md` (en sonu en güncel) oku. Kurulum: `bash kurulum.sh` (harita verisini indirir, repoda yok).
- Shorts: `MOTOR_IS=3 python3 uret.py odd11/X.json odd11/X.mp4` (9:16, motor/motor.py)
- Uzun video: `MOTOR_IS=4 python3 uzun.py uzun/BOLUM.json cikti.mp4` (16:9)
- Gerçek boyut formatı: `python3 boyut.py cikti.mp4`
- ABD eyaletleri: {"bolge":"Montana","ulke":"United States of America"} biçiminde yaz.
- Her işten sonra commit + push (makine sıfırlanabilir). Video dosyaları repoya girmez.

## KANCA KURALI (her videoda zorunlu, kullanıcı kuralı)
1. Bağlam: konuyu ilk cümlenin ilk yarısında söyle.
2. Öne eğilme: kanıt, sorun, fayda ya da şaşırtıcı bilgiyle merak uyandır (ekranda da göster: sayı, karşılaştırma).
3. Ters köşe: izleyiciyi beklediği yönden başka yöne çek ("Ama hikâye ... değil, ... başladı").
Kanca en fazla ~8 sn. Evolution videolarında "kanca_asama" ile en büyük dönemi + bugünkü sınırı göster.
- Kullanıcı tercihi: Atatürk portresi/adı videolara konmaz (tarihî olgu adı geçmeden doğru anlatılır).
- Başlıklara "#shorts" KOYMA (otomatik çeviri etiketi bozuyor: #шорты, "kısa pantolon"…). #shorts sadece açıklamada.
- Eklenti talimatında: video yüklenince başlığı HEMEN gir (YouTube otomatik çeviriyi dosya adından yapıyor).
