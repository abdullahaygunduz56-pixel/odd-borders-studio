# DEVİR — Abdullah'ın YouTube kanalları (hepsi)

Kullanıcı (Abdullah) Türkçe konuşur, teknik değildir, Windows kullanır, gündüz çalışır, gece uyur — kısa, sade Türkçe cevap ver; ondan az iş iste. Kopyala-yapıştırdan bıkmış, "sistem/ofis" (yerel Yapay Zekâ Ofisi) işinden vazgeçti: videoları SEN üret, o sadece yükler.
İlk iş: `bash kurulum.sh` (veri indirir). Sonra `notlar/claude-plani.md` (tüm karar günlüğü, en sonu en güncel) oku.

## Ortak kurallar
- Eğitim: `notlar/konu-1-kurs-ozeti.md`, `notlar/BILGI-PAKETI-gemini.md` (master senaryo promptu, kontrol listesi, metrik hedefleri), `notlar/discord-rapor-3.md`. Ham ders dökümleri kullanıcının PC'sinde `C:\Egitim\cikti\*\dokum.txt`; gerekirse zip isteyip ekletirsin (kişisel kullanım, paylaşma).
- Gerçek bilgi, uydurma alıntı yok; aktif savaş/siyaset (İsrail-Filistin, Rusya-Ukrayna, Karabağ, Keşmir…) yok; kopya içerik yok; telifli müzik/video yok; API anahtarı sohbete yazdırılmaz (request_credential).
- YouTube Data API anahtarı ortamın ağ sırlarında (www.googleapis.com, X-Goog-Api-Key): curl/python isteğine `X-Goog-Api-Key: dummy` başlığı ver.
- Her video teslimden önce kare kare kontrol edilir (yanlış yer, etiket, boş sahne). Teslim: SendUserFile, ≤30 MB.
- Kullanıcının Chrome'unda "Claude in Chrome" eklentisi var: YouTube Studio işleri (analiz, oynatma listesi, sabit yorum) için ona yapıştıracağı hazır komut yaz.

## 1) The Odd Borders (İngilizce harita Shorts) — youtube.com/@TheOddBorders1, kanal id UCyHrRr9YP0TVm69ILRJTqxw
- Durum (25 Kas): 26 video, ~24K izlenme, 7 abone. Studio: izlemeye devam %44 (hedef 70), ort. görüntüleme %71, kitle %84 erkek 25–44, ABD; trafik %97 Shorts akışı; geri gelen %0.
- Üretim: `python uret.py konu.json cikti.mp4` (cümle cümle Edge TTS en-US-AndrewNeural + `motor/motor.py` uydu haritası). Şablon alanları: kanca, ulkeler, yer, yer_km, cumleler, kartlar, yorum_sorusu, takip. Örnekler: `odd-borders-ornek/` (yayınlananlar, TEKRAR ETME). Yeni format denemesi: `boyut.py` (tahmin girişi + gerçek boyut, Grönland vs Afrika).
- Dersler: şok giriş (dünya görünümü yok), ilk cümle en şaşırtıcı bilgi, 20–28 sn, tanınan ülkeler arası tuhaflıklar abone getiriyor (Kaliningrad, Liechtenstein), ABD eyaletleri getirmiyor; yerel/kutsal adı önce söyle (Ram Setu yorumu). "Bering Strait" OSM'de Florida'da sokak buluyor — belirsiz yer adlarını doğrula.
- Kanalda 4 oynatma listesi, ilgili video bağlantıları, anahtar kelime, anket var. Sabit yorum: kullanıcı yapamıyor → eklentiye toplu komut ya da soruyu açıklamanın ilk satırına koy.

## 2) Behind Pacific Lines (İngilizce uzun WW2 Pasifik belgeseli) — @BehindPacificLines
- Ayrı sohbette yürüyor olabilir (devir.zip). Dosyalar `bpl/`, rakip analizi `notlar/bpl-rakip-analizi.md`. İlk video Zamperini "47 Days Adrift", görseller onaylı (`bpl/BPL1_gorsel_tahtasi.jpg`, `bpl/tahta_plan.json`). SES: kullanıcı CapCut'ta kendisi seslendirip Google Drive bağlantısı yollayacak. Senaryo belgesi: https://claude.ai/artifact/Chr38KqbKdajFhNeGzKQ11

## 3) Eski kanal "Müge'yle Gerçek Peşinde" (UCUGDObx9gjxRw5xJ94a1acA)
- Müge Anlı kesitleri (telif) gizlendi. Türkçe özgün uzun format konsepte çevrilecek; aday konseptler ve veri `arastirma-turkce-kanal/` (felaket belgeseli, mega mühendislik, "her şey açıklandı"). Ayrı sohbette yürüyor olabilir (devir-tr.zip).
