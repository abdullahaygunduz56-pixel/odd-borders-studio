# Claude planı (kaydedildi: 29 Ekim 2026)

Hatırlatma kelimesi: "Claude planı"

## Karar
Yapay Zekâ Ofisi'nin beyni olarak tek API: Claude (Anthropic).
- Çoğu çalışan: claude-haiku-5-5 (ucuz)
- Senarist: claude-sonnet-5-5 (kaliteli metin)
- Tahmini maliyet: günde 1 video için ayda ~2 $

## Adımlar
1. platform.claude.com → giriş → Billing → 5 $ kredi yükle
2. API Keys → Create Key → anahtarı kopyala (bir kez gösterilir)
3. Ofis → 🔌 Modeller → Anthropic Claude kartı → API key yapıştır → Kaydet
4. "Tüm ekip için model" = claude-haiku-5-5 → "Tüm ekip bunu kullansın"
5. 👥 Ekip → Senarist → Model = claude-sonnet-5-5 → Kaydet
6. Ofis → "Bugünün videosunu yap" ile dene

## Dikkat
- Yeni Claude modelleri araç kullanırken (dosya yazma, komut) uyumsuzluk çıkarabilir;
  hata olursa ekran görüntüsü → Claude Code ile düzelt.
- Önce Claude Code'un Gemini düzeltmesi (zaman aşımı + otomatik tekrar) bitmeli.

## Bekleyen küçük düzeltmeler (sonraki güncelleme)
- Sohbetteki "Vos → Equipo" ve "pensando" yazıları İspanyolca kalmış
- Modeller kartındaki "Tüm ekip için model" kutusu ekibin şu anki modelini göstermiyor
- Daha büyük ofis görseli + Kapak Tasarımcısı, Haberci (Telegram), Planlamacı

## Kararlar (30 Ekim 2026)
- Konu: Son dakika haberleri ve günlük trendler KALSIN (kullanıcı sorumluluğu üstleniyor).
  Araştırmacı haberi kaynağından okuyacak (Google News RSS), kaynak yazacak; doğrulanmamış = "iddia".
- Görsel sorunu: stok görüntüler alakasız. Plan:
  1) Hemen: daha iyi stok arama kelimeleri
  2) Sonra: "Görsel Tasarımcı" çalışanı + markalı haber kartı şablonu (logo, renk, kanal adı kullanıcı seçecek)
  3) İsteğe bağlı: yapay zekâ görselleri (video başı ~0,1-0,3 $)
- İlk video (Binance) teknik olarak tamam, içerik yayınlanmayacak.
- Uzun vadeli fikir: her şey tek sistemde (MoneyPrinterTurbo içeride, tek ayar ekranı) + yapay zekâ şirketi (departmanlar, insan onaylı).

## Video kalitesi istekleri (30 Ekim 2026)
- Haber klipleri: Kullanıcı telif riskini kabul ediyor. Benim sınırım: TRT/CNN'den OTOMATİK indirme aracı yapmıyorum.
  Çözüm: (a) resmî kaynaklar otomatik (Kremlin CC BY, ABD hükümeti kamu malı, Wikimedia; TCCB kurallarına bak),
  (b) "Haber Klipleri" klasörü: kullanıcının kendi seçtiği klipleri sistem kullanır.
- Gerçek kişilerin yapay zekâ görseli üretilmeyecek (deepfake).
- Tür profilleri: Haber / Borsa-kripto / Hikâye-film / İlginç bilgi -> her birinin sesi, müziği, geçişleri, efektleri.
- Ses: KARAR = ElevenLabs. Kullanıcı aboneliği daha sonra alacak; şimdilik beklemede.
- Müzik + ses efekti kütüphanesi (Pixabay Music, YouTube Ses Kütüphanesi, telifsiz).
- Yeni kurgu motoru (Remotion vb.): geçişler, kelime kelime hareketli altyazı, haber bandı, grafik animasyon.
- Marka: kanal adı, renkler, logo birlikte tasarlanacak; haber kartı şablonu.
- Sıra: 1 ses -> 2 müzik/efekt -> 3 Görsel Yönetmen -> 4 haber kartları/marka -> 5 kurgu motoru.

## Kanal profilleri (30 Ekim 2026)
- Her kanalın dili, trend ülkesi, haber kaynağı dili, sesi, tarzı ve arşiv klasörü ayrı.
- Örnek: Türkçe Haber (tr-TR, geo=TR) ve English News (en-US, geo=US).
- calisma\kanallar.json + GET /api/channels + sohbet kutusunda kanal seçici; mesaja [KANAL PROFİLİ] eklenir.
- ElevenLabs gelince her kanala özel ses.
- Durum: Claude Code'a "H) KANAL PROFİLLERİ" talimatı verildi.

## Toplu düzeltme talimatı (A-H) verildi
A Vite çökmesi, B komut stdin, C çalışan talimatları, D arayüz (Siz/ekip/düşünüyor/model kutusu),
E HaberKlipleri klasörü, F binance videosunu tamamla, H kanal profilleri, G kontrol ve başlat.

## Gece işi (30 Ekim 2026 gecesi)
- toplu-guncelleme.md (A-G: düzeltmeler + dil/ülke profilleri + 17 içerik türü) ve
  toplu-guncelleme-2.md (H Muhasebe sekmesi + Muhasebeci, I Teknik Destek sekmesi + çalışan + bekçi, J kontrol)
  kullanıcıya gönderildi; kullanıcının bilgisayarındaki Claude Code gece uygulayacak.
- Sabah: calisma\GECE-RAPORU.md okunacak, ekran görüntüleriyle kontrol.
- Teknik Destek: güvenli müdahaleler otomatik; kod/ayar değişikliği sadece öneri + kullanıcı onayı.
- Kalan haklar: ElevenLabs API'den gerçek; Claude/Gemini/OpenAI için tahmini (yüklenen kredi - kullanım).

## Yeni görünüm isteği (30 Ekim 2026 gecesi)
- Kullanıcı mevcut piksel görünümü sevmiyor; referans görseldeki gibi sevimli beyaz robotlar + ışıklı izometrik gece ofisi istiyor.
- Plan (yarın, gece işi bittikten sonra):
  1) ChatGPT ile boş ofis arka planı: aynı stil, robotsuz, yazısız, en az 9 masa (Muhasebeci + Teknik Destek dahil),
     sandalyeler kameraya ARKASI DÖNÜK (karakterler masanın önüne taşmasın), müdür odası, oturma ve kahve köşesi.
  2) Her çalışan için robot karakter görselleri: aynı tarz, kendi rengi, 3 poz (ayakta önden, yürürken yandan, oturur arkadan),
     düz macenta (#FF00FF) arka plan (Pixel Office "look" sistemi bunu kesip kullanıyor).
  3) Claude Code: office-bg.png değiştir, masa noktalarını ayarla, robot görünümlerini çalışanlara ata.
- Kullanıcıya ChatGPT için hazır komut metinleri verilecek.
- Önerilen ek bölümler: Görev panosu, Yayın takvimi, Görsel Tasarımcı (haber kartı + kapak), Video galerisi.

## Sabah (30 Ekim 2026)
- Gece işi bitti (~28 dk). Yedek: C:\YapayZekaOfisi-yedek\2026-10-30_gece. Rapor: calisma\GECE-RAPORU.md (kullanıcıdan istenecek).
- İnternet kesintisi sonrası birden çok tarayıcı sekmesi açıldı -> büyük ihtimalle bekçi her yeniden başlatmada tarayıcı açıyor.
  DÜZELT: baslat.bat tarayıcıyı sadece ilk açılışta açsın, bekçi yeniden başlatmalarında açmasın.
- Claude Code güncellemesi bekliyor ("Restart to update").

## SONRAKİ TOPLU GÜNCELLEME (4) — birikiyor, kullanıcı ilaveleri bekleniyor
### P) Kötü haber videosu düzeltmeleri (TDT zirvesi denemesi)
- Altyazı: kısa parçalar, en fazla 2 satır, daha küçük yazı.
- Stok arama kelimelerinde yer/ülke/bayrak adlarına izin (Baku city, Istanbul, Turkish flag).
- MPT match_materials_to_script açık.
- Yapay zekâ çizimi gibi görünen stok klipleri ele.
- Asıl çözüm: haber kartları + Görsel Yönetmen (resmî kaynaklar + HaberKlipleri) + ElevenLabs.
### Q) V2 yol haritası (ChatGPT + Claude önerileri)
- Aşama 1: GitHub deposu; SQLite iş kuyruğu + kaldığı yerden devam; Onay masası; otomatik teknik video kontrolü
  (ses seviyesi, siyah kare, altyazı taşması, bozuk dosya); bütçe durdurma; şifreli anahtar kasası; komut izin listesi; otomatik yedek.
- Aşama 2: iddia–kaynak eşleştirme + güven puanı; 3-5 giriş cümlesi varyantı; Görsel Yönetmen/storyboard;
  marka hafızası; benzer/tekrar içerik kontrolü; telif/görsel kaydı; türe göre ElevenLabs sesleri.
- Aşama 3: YouTube'a liste dışı yükleme (OAuth + Data API); içerik takvimi.
- Aşama 4: 24 sa / 72 sa / 7 gün analitik; Performans Analisti; aylık rapor.
- Paralel: robot görünümü + marka.
### Kullanıcının ilaveleri: (bekleniyor)

### R) Örnek video (kullanıcının beğendiği, 30 Ekim 19:46) — HEDEF STİL
- 2:53 dk, dikey. Jeopolitik anlatım: tamamen harita/uydu küre animasyonu, stok video YOK, gerçek kişi görüntüsü YOK.
- Öğeler: NASA tarzı uydu küre + kamera yakınlaşma, ülke vurgusu (kırmızı), ok/rota çizgileri, çember (uçuş mesafesi),
  büyük sayaçlı rakamlar (sarı, "32,8 milyon ton"), çizgi grafik (FAO), belge/imza kâğıdı (alt not: "temsili çizim"),
  bölüm etiketleri ("01 KÖPRÜ", "03 YENİ MASALAR"), köşede koordinat/irtifa HUD.
- Yazı: başlıklar dar kalın (Oswald/Bebas tarzı) beyaz+kırmızı/sarı; altyazı tek satır, 2-4 kelime, aktif kelime kırmızı kutu.
- Ses ort. -16.7 dB (bizimki -20 → daha yüksek olmalı).
- Senaryo: kanca, bölümler, rakam+kaynak, izleyiciye bağlama ("sofranızdaki ekmek"), sonda soru.
- Yapım yolu: Remotion + harita verisi (Natural Earth, NASA Blue Marble kamu malı) → ücretsiz. Haber/jeopolitik türünün ana şablonu olacak.
- Kullanıcı: bu tarz çoğu kanal için kullanılsın. Uygun türler: haber/jeopolitik, tarih, ekonomi/borsa-kripto (grafik), bilim/uzay, coğrafya/ilginç bilgi, savaş/strateji, karşılaştırma ("X vs Y").
  Her kanal kendi renk/yazı/bölüm etiketiyle (marka) ayrışsın; şablon tekrarına karşı sahne çeşitliliği (YouTube özgünlük kuralı).

### S) Gerçek kişi görselleri (4 Kasım kararı) — her videoda KULLANICI ONAYI ile
- SERBEST: gerçek fotoğraflar (resmî/lisanslı: TCCB basın, Kremlin CC BY, ABD hükümeti kamu malı, Wikimedia, kullanıcının HaberKlipleri).
- SERBEST: açıkça çizim/illüstrasyon tarzı (karikatür, çizgi, siluet) + ekranda "temsili çizim / yapay zekâ" etiketi.
- YOK: fotoğraf gibi gerçekçi yapay zekâ görüntüsü/videosu; kişiye yapmadığı şeyi yaptırma, söylemediğini söyletme (deepfake).
- Akış: Görsel Yönetmen gerçek kişi içeren sahneleri listeler → Onay masasında kullanıcı tek tek onaylar.
- Grok: önce elle (Gorseller klasörü), kanal tutunca xAI API.

### T) KURS BİLGİ PAKETİ geldi (5 Kasım) — notlar/BILGI-PAKETI-gemini.md, notlar/konu-1-kurs-ozeti.md
- Ana bulgu: kurs UZUN FORMAT (12-25 dk), yüzsüz, İngilizce/İspanyolca/Almanca, 45+/65+ kitle → RPM 5-15$. Shorts RPM 0.05-0.15$, Türkiye RPM düşük.
  Bizim sistem şu an TR Shorts haber → en düşük gelir + en riskli. Strateji kararı kullanıcıya soruldu.
- Harita/infografik stilimiz uyumlu nişler: işletme ekonomisi (Mr. Finance 10-14$), askeri tarih (5-8$), jeopolitik belgesel.
- Kurallar (10. bölüm) çalışanlara eklenecek: 15 sn kanca, 300-400 kelimede re-hook, klişe kelime filtresi, dakikada 4-6 görsel + zoom,
  kapak 2-3 kelime Anton, başlık ≤65 karakter, değiştirilmiş içerik=EVET, etiket boş, reklam arası 2.5-3.5 dk, prime-time -1 sa.
- Araçlar: Claude Projects (senaryo), AI Studio (rakip analizi, 20 maddelik prompt), Flow/Veo + Grok Imagine (görsel), Fish Audio S2 Pro/VoiSpark/ElevenLabs (ses), CapCut, Canva, TubeLab/NexLev (niş).
- Uyarılar: Bağ-Kur (istisna belgesi → 4-B), AdSense ayrı mail, kanal başı ayrı Gmail, VOIP yok. Vergi rakamları doğrulanmalı.

### U) Kullanıcı ilaveleri (5 Kasım)
- Kurgu Ustası (CapCut bilen editör): CapCut'ı kendisi tıklayamaz. Çözüm: kurs CapCut bilgisi (ders 108-111 + 5. aşama) talimatında;
  kurguyu bizim motorda CapCut tarzı (zoom keyframe, sallanma, retro, geçiş, vurgulu altyazı) yapar; isteğe bağlı CapCut taslağı (deneysel,
  yeni sürümler şifreliyor olabilir) veya "CapCut'ta bitirme listesi".
- 2D videolar: sesli ve sessiz (sadece müzik/yazı). Düz 2D vektör görseller + hareket (Remotion).
- Strateji Danışmanı: kullanıcıyla tartışır, kanal linkini analiz eder (YouTube Data API ücretsiz anahtar), rakip analizi (kursun 20 maddelik promptu),
  karar önerir; uygulamadan önce onay.

### V) Motor cilası (Parça 3'ün başına) — demo videolardan
1 Harita: ülke sınırları görünür, birden çok ülke vurgusu (TR+UA+RU farklı tonlar), hareketli oklar, kamera hareketi, parlama.
2 Altyazı 9:16'da alt bölgeye (haritayı kapatmasın).
3 Başlık/sayaç/grafik arka planı: küre/harita (düz lacivert değil).
4 İlk sahnede başlık=altyazı tekrarı yok.
5 Grafik: kenarlardan taşma (16:9'da çubuklar kesik), eksen/etiket, değer yazısı altyazıyla çakışmasın.
6 2D: kodla çizilmiş şekiller yerine Gorseller klasöründeki görseller; güneş kenar taşması.
7 İngilizce videoda tüm sabit yazılar İngilizce (İRTİFA, "temsili çizim...", "Kaynak").
8 Küre giriş sahnesinde küre daha büyük (boş siyah alan çok).

### W) Çizgi film tarzı (kullanıcı örneği: @toonkart436) — Parça 3'e
- Tarz: elle çizilmiş 2D karikatür, gri tonlar + az renk (yeşil/pembe), kalın siyah kontur, büyük kafa, abartılı yüz ifadesi, komik skeç, diyalogsuz (ses efektli), dikey Shorts.
- Kendi ÖZGÜN karakterimiz olacak (onların karakteri/çizimi kopyalanmaz).
- Hat: Senarist skeç (kurulum→sürpriz→punch, 15-40 sn, diyalogsuz) → Görsel Yönetmen çekim listesi + Grok/Flow promptları (karakter kök promptu, tutarlılık) → kullanıcı Grok Imagine'de klipleri üretir, calisma\Klipler\<is>\01.mp4.. → Kurgu Ustası/motor: sıra, zamanlama, SFX (boing, whoosh, darbe), kısa yazı, müzik.
- Karakter kartı: calisma\karakterler\<ad>.md (görünüş, renkler, kök prompt, referans görseller).
- İleride API ile otomatik (xAI/Kling).

### X) Format seçici — Parça 3'e
- Sohbet kutusunda "Format": Otomatik (kanaldan) / Kısa (Shorts 9:16, 30-60 sn) / Uzun (16:9) + süre: 8 / 10 / 15 dk.
- Seçim kanal profilini ezer; mesaja [FORMAT] bloğu. Senarist kelime hedefi: dk × ~150 kelime (EN) / ~130 (TR). Görsel Yönetmen sahne yoğunluğu formata göre.
- Uzun videoda bölümler (01,02..), reklam arası önerisi; kısa videoda tek kanca.

### Y) GitHub/açık kaynak taraması (5 Kasım) — Parça 4 adayları
- Video üretimi (yerel, ücretsiz): Wan 2.2 (16GB+), LTX-2.3 (8GB+, Apache 2.0, sesli), HunyuanVideo (24GB+). ComfyUI ile çalıştırılır. Seedance kapalı (sadece API).
- Görsel: Flux / Qwen-Image / SDXL (ComfyUI) → 2D sahne, kapak, karakter.
- Ses: Chatterbox (MIT, 23 dil, klonlama), CosyVoice 3; Türkçe kalitesi denenmeli. Kokoro hızlı ama Türkçe belirsiz.
- CapCut: CapCutAPI (sun-guannan + forklar, MCP), capcut-mate → gerçek CapCut taslağı üretimi (Kurgu Ustası!). Yeni CapCut sürümleri şifreleme yapabilir, denenmeli.
- Kod ile kurgu: Remotion (bizde), Revideo, Motion Canvas.
- Otomasyon: n8n (zamanlama/yükleme), yt-dlp (meta veri).
- Kullanıcının ekran kartı VRAM'i öğrenilecek.
- DONANIM: RTX 4060 8GB VRAM, 16GB RAM, i5-14400F, SSD 233GB boş. → LTX-2.3 (düşük çöz./kısa klip, GGUF), Wan 2.2 5B; Flux GGUF / SDXL; Chatterbox/CosyVoice. HunyuanVideo/Wan 14B pratik değil. RAM 32GB'a yükseltme önerildi.

### Z) YouTube API bu oturumda çalışıyor (network secret: www.googleapis.com, X-Goog-Api-Key; curl'a dummy başlık)
- Toon Kart analizi: 47,4K abone, 45,3M toplam izlenme, 361 video (2024-05'ten). Son 50 video: medyan 1.755, ort 23K izlenme.
  En çok: 10 dk "2d funny animation compilation" (905K, 104K). Shorts 10-17 sn "animation memes / when you..." 4K-33K; son 2 ayda düşüş (144-1K).
  Ders: 10-15 sn ilişkilendirilebilir meme Shorts + haftalık 10 dk derleme uzun video (asıl izlenme ve RPM orada).
- Konsept taraması (8 arama, son 60 gün; scratchpad/yt/sonuc.json, tara.py):
  * Jeopolitik harita: crosssection (açılış 12.10.2026, 49 v, 710K/8 dk) → motorumuza birebir.
  * Kaza/olay rekonstrüksiyonu "What really happened": Reconstructed (3.10.2026, 36 v, 3,3M/16 dk), Rewynd3D (18.10.2026, 17 v, 1,35M/22 dk) → rota haritası+zaman çizelgesi+resmî rapor.
  * WW2 savaş hikâyesi Shorts: War facts / Day of War (30.8.2026, ~55 v, 1,5-3,5M) → ai-gorsel+harita, ucuz.
  * Antik tarih günlük yaşam: Rome Unscrolled (24.8.2026, 23 v, 2,7M/36 dk).
  * Economics of owning: çalışıyor ama çok kopya (Cost Anatomy, Lucas Economics, Ownership Audit).
  * 60+ sağlık: yüksek RPM ama tıbbi risk + sahte "Dr" → uzak dur.
  * Hintçe tarih belgeselleri patlıyor → TR dilinde tarih belgeseli boşluğu araştırılabilir.

### KARAR ADAYI: "Harita gizemleri" Shorts (5 Kasım taraması, yt/sonuc-harita.json)
- "Why X is Y" 45-75 sn harita anlatımı. Yeni kanallar patlıyor: Nikhil Panwar (Nis 2026, 34 v, "Why Chile is so long" 9,2M), GeoGlobeFiles (Haz 2026, "Two Indias" 2,6M),
  skyoodle (Ağu 2026, 121 abone → Bir Tawil 475K), 2D Documentary (613 abone → 315K), GeoFactGuy, History In Sync (time zones 580K).
- Neden: harita motorumuz hazır, gerçek kişi/haber riski yok, kalıcı konu, yapay zekâ görseli gerekmez, Edge sesi Shorts'ta yeterli, EN+TR.
- Sonra: haftalık 10 dk derleme uzun video. YPP: 10M Shorts izlenmesi/90 gün.
- Kullanıcı "Harita gizemleri"ni denemeye ONAYLADI (6 Kasım). Boş görünen adlar: EN @TheOddBorders, @MapWhyFiles, @OddBordersExplained; TR @HaritadakiSir, @SinirHikayeleri, @HaritaNeden, @NedenBoyleHarita.
- KANAL: eski "Faturayı Çöz" kanalı → "The Odd Borders" (ad + EN açıklama değişti, 6 Kasım). Handle hâlâ @faturayicoz; ~17 Kasım'da @TheOddBorders yapılacak. Eski logo/banner değişecek (sistemle üret). İleri özellikler açık. Ülke: Türkiye.
- KULLANICI İSTEĞİ (6 Kasım): Kurgu/efekt/birleştirme tamamen sistemde; kullanıcı sadece konu verir → yüklemeye hazır video. CapCut taslağı sadece isteğe bağlı kalsın.
  Sonraki parça adayı: YouTube'a otomatik yükleme (OAuth, önce "liste dışı/planlı", Onay masasında "Onayla ve yükle").
- İLK KALININGRAD VİDEOSU (6 Kasım 03:50): 43 sn, ses -14.4 LUFS iyi, senaryo doğru ve akıcı (Potsdam 1945, 1991, Polonya/Litvanya, Baltık Filosu).
  HATALAR: hiç harita yok (Görsel Yönetmen sahneleri motor şemasına uymamış → metin kartlarına düşmüş), ekranda tüm cümle paragraf olarak + altyazı tekrarı,
  "[OBJECT OBJECT]" başlık hatası, 03-04 bölüm alakasız stok (dalga, helikopter). Düzeltme talimatı Claude Code'a verildi.
- THE ODD BORDERS yayın planı: günde 2 Shorts. TR 20:00 (=12:00 ET/09:00 PT) ve TR 02:00 (=18:00 ET/15:00 PT), YouTube "Planla" ile. ABD yaz saati (Mart) başlayınca TR 19:00 ve 01:00. 2 hafta sonra Analytics "izleyiciler ne zaman YouTube'da" ile ayarla.
- İLK VİDEO YAYINDA (6 Kasım ~19:00): "Stranded Inside NATO: Kaliningrad's Mystery #shorts" — 2 sa 17 dk'da 4 izlenme. Logo/banner yüklendi.
- KARAR: 1-2 hafta günde 2 video (TR 20:00 & 02:00), sonuç iyiyse günde 3 (16:00 ekle). ~20 Kasım'da kontrol: ortalama görüntüleme %, izlenme.
- 7 Kasım: Kullanıcı günde 3 videoya geçişi istedi (Güncelleme 7'ye eklendi): TR 16:00, 20:00, 02:00. İlk Shorts verisi: izlemeye devam %43,4, ort. görüntüleme %53.
- 2. video planlandı: "Canada and Denmark's Hilarious Whisky War #shorts" (Hans Adası, 34 sn) → 7 Kasım 02:00 TR. youtube.com/shorts/XLDpKb5XY9g
- 7 Kasım 17:50 veri: Kaliningrad 196 izl, devam %40,3, +2 abone; Hans 269 izl, devam %33,1; Wakhan 58 izl (2 sa), devam %9,6 (kanca "A 11 KM WEDGE" kötü). Ders: tanıdık isim + soru kancası; az bilinen yerler zayıf. Güncelleme 8'e eklendi.
- 7 Kasım ~22:00 kanal: 2 abone, 4 video. Wakhan 757 izl (devam oranı ilk saatte %9,6 idi ama izlenme en yüksek), Hans 293, Liechtenstein 249 (5 sa), Kaliningrad 226. Kategori Eğitim, dil en, çocuk değil.
- 8 Kasım 00:10 Studio (Claude in Chrome): Wakhan 855 izl, devam %33,4, ort ≈%96 (25 sn) EN İYİ; Liechtenstein 366, devam %16,8, %50; Hans 336, %34,2, %50; Kaliningrad 270, devam %43,2 (en iyi kanca), %45 (44 sn uzun). Trafik %97-98 Shorts akışı.
  KURALLAR: Shorts 20-28 sn; ilk karede görülen tuhaf şekil/sınır + onu soran soru; gerilimli çerçeve (Stranded, War); soyut kavram kanca değil; Konu Avcısı görsel tuhaflığı olan konulara +puan (Baarle, Point Roberts, Caprivi, Musandam, Neum...).
- SALI GÜNCELLEMESİNE EKLE: Ofiste "Hafif görünüm" (3D yerine liste/kartlar), sekme arka plandayken 3D render dursun, WebGL context lost olursa otomatik yeniden yükle/hafif moda geç, ComfyUI sadece gerektiğinde açılıp iş bitince kapansın. Kullanıcı: ofis 3D sık sık beyaz kalıyor, yavaş.
- SALI EKLE (Point Roberts videosu): anklav/eksklav konularında çevreleyen ülke (Kanada) kırmızı yapılmış → kural: konu yeri ve sahibi ülke vurgulanır, çevreleyen ülke soluk; görsel-kontrol bunu yakalamadı (vurgu verisi yanlış girilince kontrol de yanlış) → kontrolde "vurgu = konu yerinin sahibi" doğrulaması. Paketleyici: açıklamaya "Değiştirilmiş içerik" satırı yazmasın; harita videolarında Değiştirilmiş içerik = HAYIR; kaynak satırları tekrar etmesin.
- SALI EKLE (Point Roberts Düzelt denemesi BAŞARISIZ): Düzelt notu Senarist'e gitmedi (senaryo/ses aynı, kanca aynı, 49. paralel yok); iki taraflı kural çevreleyen ülkeyi (Kanada) kırmızı yaptı, ABD mavi; alakasız stok eklendi (Niagara gün batımı); sayaç anlatımla senkron değil (1.191 residents gösterilirken "40 km" deniyor). Düzeltilecek: Düzelt notunu ayrıştırıp ilgili her çalışana (Senarist dahil) yönlendir ve senaryo değiştiyse sesi yeniden üret; anklav/eksklav = sahibi ülke vurgulu, çevreleyen soluk (iki taraflı kuraldan önce gelir); harita kanalında stok yasak; sayaç sahnesi anlatımdaki rakam söylenirken görünür.
- Geçici: anklav konuları (Gambia, Point Roberts, Baarle, Neum) Salı'ya kadar bekletilsin; Chile, Diomede gibi tek/iki taraflı net konular seçilsin.
- SALI EKLE: Üyelikleri resmî CLI ile kullan — sağlayıcı olarak "codex-cli" (ChatGPT Plus girişi, `codex exec`, Senarist + Görsel Yönetmen), "gemini-cli" (Google girişi, daha güçlü ücretsiz model), "claude-cli" (opsiyonel, Pro hakkını paylaşır). Modeller sekmesinde çalışan başına seçim; zaman aşımı/limit olunca Gemini API'ye düş. Ayrıca: tampon stok (Onay masasında hedef 3-6 onaylı video, eksikse otomatik üret), günlük otomatik üretimi aç, otomatik YouTube yükleme+planlama (OAuth), Analytics.
- KARAR (8 Kasım): 3 üyelik kullanılacak. Codex CLI (ChatGPT Plus) → Senarist + Görsel Yönetmen; Claude Code CLI `claude -p --model haiku/sonnet` (Pro) → Kalite Kontrol (kolaj görsel denetimi); Grok → elle görsel/klip (sistem prompt verir, Klipler/Gorseller klasörü); Gemini API → diğerleri. Limit/hata → Gemini'ye otomatik düş. Modeller sekmesinde çalışan başına seçim + aç/kapa.

### PLAN (8 Kasım gecesi) — kullanıcı yoruldu, "çıkış yolu + hikâye kanalları" istedi
- Kurs hikâye kanalları bugün: Paz en el Tao 65,6K abone / 8,2M (Ağu 2026), Lazos de Bondad 3K / 577K, America's Untold Farms 545 / 752K (16 v).
- Tarama (son 60 gün, küçük kanal): Kurgusal "billionaire disguised" dramaları 1–4M (NYS Movie 2 video 1,8M), Old West dul/kovboy hikâyeleri 300K–1M, "History for Sleep" uzun belgeseller (Dusk Voyages Eki 2026, 13 v, 1,5 sa video 260K; Quiet History at Bedtime 90 v 308K).
- ÖNERİ 2. kanal: İngilizce "Uykuya dalarken tarih" (History for Sleep) — gerçek tarih, kaynaklı, yavaş tempo (bizim hızlı kanca/senkron zayıflığımız önemsiz), kamu malı arşiv görselleri + harita motoru, 30–60 dk, yüksek izlenme süresi/RPM, kurgusal/ünlü riski yok. Alternatif: Old West kurgusal hikâye (kalabalık, karakter görseli + özgünlük riski).
- Yol: (1) özellik dondur, Odd Borders tampon stokla otomatik devam (güvenli konular), (2) Salı tek güncelleme: üyelikler (Codex senarist), tampon, otomatik yükleme, analytics, hafif görünüm, Düzelt/anklav, + "Uzun hikâye modu" (bölümlü senaryo, yavaş Ken Burns, Wikimedia kamu malı görsel, harita, ortam müziği, gece render), (3) Çarşamba ilk 30 dk test videosu.
- SALI EN BAŞA (8 Kasım, Northwest Angle videosu reddedildi): yine Kanada kırmızı (anklav kuralı), ortada 5 sn alakasız stok (köpek yakın çekim) — harita kanalında stok TAMAMEN yasak (motor/MPT yolu kapalı), görsel-kontrol stok sahnesini ve "konu yerinin sahibi ≠ vurgulanan ülke" durumunu HATA saysın. Konu Avcısı Salı'ya kadar anklav konularını önermesin.

### REFERANS 2 (8 Kasım, Instagram TR haber Shorts "Amerika kaçtı, Çin Antalya'ya geliyor" COP31, 60 sn) — SALI MOTOR TASARIM YÜKSELTMESİ
- Zemin: AÇIK fiziki kabartma harita (yeşil/kahve kara, açık mavi deniz) → Natural Earth shaded relief raster (kamu malı) seçeneği; kanal başına tema (koyu uydu / açık kabartma).
- Vurgu: konu ülke açık kırmızı dolgu + koyu kırmızı kontur; şehir iğneleri küçük siyah etiket kutusu (ANTALYA, PEKİN).
- Kesintisiz kamera: tek harita tuvali, sahneler arası kesme yok, yumuşak kaydırma/yakınlaşma (Washington→Antalya→Pekin).
- İkon kütüphanesi: yuvarlak bayraklar (flag-icons, MIT), piktogramlar (uçak, gemi/tanker, ateş, duman, fabrika, petrol, tokmak, para, benzin pompası) — açık lisanslı (Lucide/Tabler/OpenMoji); rota yayları + üzerinde hareket eden ikon; çoklu nokta (198 ülke).
- Bilgi kartı (sol üst): ikon + büyük rakam + kırmızı etiket + küçük alt satır; tarih kartı (takvim ikonu); "?" ve fiyat kartı (benzin pompası).
- Gerçek kişi rozeti: resmî fotoğraf kesimi + isim/unvan etiketi (kullanıcı onayıyla, kaynak).
- Tempo: her ~2 sn yeni öğe. Senaryo: kanca → izleyiciye bağlama ("deponuzdaki benzin") → CTA "Takip et".
- Uygun kanal: Türkçe Gündem (60 sn haber). Odd Borders'a da açık tema seçeneği.
- GitHub/araçlar (referans 2 için): Remotion resmî maps rehberi + remotion-dev/maplibre-example (MapLibre GL + OpenFreeMap, token yok, angle renderer, concurrency 1, flyTo kesintisiz kamera) + Turf.js; Natural Earth 1:10m Cross Blended Hypso with Shaded Relief and Water (kamu malı, 21600x10800) = açık kabartma zemin; HatScripts/circle-flags (MIT, 400+ yuvarlak bayrak); ikonlar Lucide/Tabler (MIT/ISC), animasyonlu ikon @remotion/lottie + LottieFiles ücretsiz; deck.gl ArcLayer veya Turf rota yayları. remotion-dev/skills içinde "remotion-maps" skill → Claude Code'a yüklenebilir.
- PROAKTİF TARAMA (8 Kasım): @remotion/captions createTikTokStyleCaptions + "word highlight captions" element + remotion-dev/template-tiktok (Whisper.cpp kelime zamanlama) → altyazı/senkron; remotion-dev/skills (remotion-best-practices, remotion-maps) Claude Code'a yükle → motor hataları azalır; SFX: Kenney CC0, Mixkit, Freesound CC0 filtresi, FiftySounds; müzik: YouTube Ses Kitaplığı + Pixabay Music → müzik klasörünü otomatik doldur (lisans kaydıyla). YouTube otomatik yükleme: OAuth youtube.upload + privacyStatus private + publishAt; DOĞRULANMAMIŞ projeden yüklenen videolar özel moda KİLİTLENİR → YouTube API denetimi (audit) başvurusu gerek (haftalar sürebilir) — Salı başvuru yapılsın; o zamana kadar yükleme yarı otomatik (Studio).
- SALI EKLE (Diomede videosu): ülke etiketleri yanlış konumda ("Russia" etiketi Alaska üstünde) → etiket ülkenin kendi şekli içinde (centroid/polylabel) ve rengiyle aynı tarafta olmalı, görsel-kontrol etiket-ülke eşleşmesini doğrulasın; tarih değiştirme çizgisi gibi konu çizgileri çizilsin; Paketleyici bazen başlık/açıklama yazmıyor ("Başlık bulunamadı") → boşsa yeniden çalıştır, yine boşsa şablondan üret; aynı kanca uyarısı iki kez yazılıyor.
- 8 Kasım 18:00 Studio: 7 günde ~2.500 izl, son 48 sa 3.313. Wakhan 1.176 (devam %35,6, ~%84), Liechtenstein 1.137 (devam %16,8→%34,8, ~%66; 2. dalga), Hans 527 (%38,1, %54), Kaliningrad 443 (%47,1, ~%70-78, +2 abone). Telefon %86. Kitle ABD.
  SALI EKLE: her videoya .srt altyazı dosyası üret (kelimeler.json'dan) → YouTube'a CC olarak yükle (otomatik yüklemede) / Videolar klasörüne koy.
- Higgsfield (9 Kasım soruldu): AI video platformu (Seedance 2.0, Kling vb. modeller tek yerde). Claude'a resmî MCP bağlayıcısı (https://mcp.higgsfield.ai/mcp) + skills (npx skills add higgsfield-ai/skills). MCP üzerinden her üretim KREDİ yer (abonelik "sınırsız"ı sadece sitede). Harita kanalı için gereksiz; hikâye/çizgi film kanalı için aday (Grok elle yerine). Fiyat doğrulanmadı.
- DISCORD RAPOR 1 (konsept-öneri + konsept-niş-öneri, Claude Docs 7zfFGsi6jeyZkj3Nham95s): hikâye-drama nişi "2 yıldır tutuyor"; CalmDramaStories haftada 1,8M; DadLifeStories7 2 ayda 4,4M; EndlessFrontierStories 2-3 sa video; TheExpensivePart "her dilde gider"; GirlTruckRoutine; uyarılar: sahte büyüme, şablon üretim PK kapatma, jenerik AI ses kullanma, HeyGen siyasi risk. Claude haftalık %90 doldu (10 Kasım) → Discord oturumları ve Salı güncellemesi Perşembe'ye (Çar 23:00 sıfırlama).
- DISCORD RAPOR 2 (kanal-analizi + faydalı-ipuçları, aynı doc rev7): kanal-analizi = 25 link, rakam yok, çoğu "kurgusal/dramatize" faceless biyografi/tarih/finans (çok dilli). Faydalı & yasal: Grabbit + NotebookLM (rakip kanal toplu analiz), Ozillo Studio (TR, transkript), yt_ad ile PK kontrolü (sayfa kaynağı), Ideogram karakter referansı, Gemini Gem ile rakip kapak tarzı, Minimax ses (ElevenLabs'a en yakın), ElevenLabs v3 [break] ile parça birleştirme, karakter sayısı kontrol promptu (Senarist uzunluk), Clipchamp ücretsiz TTS. KAÇINILACAK (ToS/dolandırıcılık): toplu ElevenLabs hesabı, deneme döngüsü/temp-mail/sanal kart, sahte .edu, ucuz "reseller" ses siteleri (çalıntı anahtar riski), G2A hesap satın alma, VPN hileleri.
- DISCORD RAPOR 3 (yapay-zeka, prompt-mühendisliği, metin-yazarlığı; notlar/discord-rapor-3.md): Hikâye kanalı için alınacaklar → (1) "Rakip yapı → Claude Project Instruction" promptu (Spencer, 8 Eki 2026): [VERİ]/[YORUM]/[VARSAYIM] etiketleri, dakikada karakter hızı, 4-6 açılış tipi rotasyonu → Strateji Danışmanı'na; (2) 20 başlıklı kanal analiz promptu; (3) İKİ AYRI AJAN: yazan + puanlayan (Claude kendi metnine 10/10 verir, güvenme) → Kalite Kontrol bağımsız rubrik: Hook, Cümle yapısı, Paragraf sonları, Show vs Tell, Re-hook, Visual beat; (4) "%80 gerçek/%20 kurgu" + ana karakter dışı isimler hayal ürünü; (5) uzun metni bölüm bölüm yaz (8 x ~3.000 karakter), kod ile karakter say (LLM sayamaz) — bizde sunucu sayar; (6) sessizlik kırpma 0,2 sn. Ses: Pinokio + OmniVoice/Kokoro yerel ücretsiz klon (ses klonlama sadece izinli ses), Inworld AI, Minimax. Görsel: Meta AI (Flow'dan iyi), Google Flow. KAÇIN: face-swap ünlü yüz (remaker), temp-mail sınırsız hesap, ünlüye söylemediğini söyletme (topluluk da karşı).
- 12 Kasım: Kullanıcı "Despierta Tu Potencial" sordu (İspanyolca Conny Méndez metafizik/olumlama, 40-50 dk, 99K abone, 5,5M izl, Haziran 2025'ten beri yükleme yok, son videolar 1-2K). Niş canlı: ES Voces de Esperanza y Luz (Mar 2025, 87K, 171K/video), DESPIERTA TU PODER (Eyl 2026, 2,6K abone → 127K!), El Valor de Vivir (Eki 2026, 617 abone → 34K); EN Neville Goddard: The Inner Law (Tem 2026, 193K), Mindful Scape (Haz 2026, 151K), The Assumption Atelier (Eki 2026, 135K); PT Código da Mente Próspera (Eki 2025, 189K abone); DE Meister Carl Jung (Tem 2026). TR doymuş (mistik yol 903K). Uyarılar: gerçek kişi adı (Conny Méndez/Neville) ses taklidi/AI sesle "onun sözleri" riski; "dinle zengin ol" vaatleri yanıltıcı; kamu malı metin (Neville 1972 öldü; eserlerin bir kısmı kamu malı ABD'de?) doğrulanmalı.
- 12 Kasım: "Copied vs Original" görseli: ORİJİNAL Nimbus (@nimbusv1, Nis 2026, 23 video, 14,4K abone, 6,27M toplam; "X Is Losing Everything: When ... Backfires" 20-25 dk otomobil iş belgeseli; son videolar 5-18K). KOPYA MAXIMUS (@maximusli09, 6 video, 976K toplam, Toyota 99,6K). Daha birçok kopya: Stalled Giants, Redline Ledger, Alvan Global, The Downshift, Nimbus (@nimbus12-q4l) — hepsi düşük. Ders: aynı başlık/kapak kalıbını kopyalayan çok, sonradan gelenler az alıyor; kalıp hızla doyuyor. Uzun, otomotiv/iş ekonomisi = yüksek RPM (EN, erkek 35-65).

### HİKÂYE NİŞ ARAŞTIRMASI (12 Kasım, yt/hikaye.json) — son 15 video medyanıyla tutarlılık
- KURGU dramalar (single dad, billionaire, farm acre, inheritance, mafia): tek video patlıyor, medyan 400-800 → piyango, aşırı kalabalık. ÖNERME.
- GERÇEK TARİH (tutarlı!): WW2 Escape Stories (23 Eki 2026, 11 v, 700K, medyan 18,6K); WW2 Legends & Traitors (28 Eyl, 23 v, 1,58M, medyan 24,9K); Atlas One gerçek hayatta kalma (Tem, 42 v, 6M, medyan 25,9K); Shots Fired West Vahşi Batı gerçek kanun kaçakları (Ağu, 59 v, 2,46M, medyan 15,6K); Territory Most Wanted (Eyl, medyan 6,6K); History Reconstructed ortaçağ günlük yaşam (medyan 9,7K); ES Historias Con el Abuelo (medyan 35,6K).
- ÖNERİ: 1) 2. Dünya Savaşı gerçek kaçış/kahraman hikâyeleri 2) Gerçek hayatta kalma hikâyeleri 3) Vahşi Batı gerçek kanun kaçakları. Hepsi %100 gerçek, ölmüş tarihî kişiler, kamu malı arşiv fotoğrafları (ABD hükümeti/Ulusal Arşiv), 20-45 dk, 45+ erkek ABD/UK, RPM 5-8$.
- WW2 RAKİP ANALİZİ (12 Kasım): WW2 Escape Stories, WW2 Legends & Traitors, WW2 Ruins AYNI EKİP (aynı Spotify linki) — 2 günde bir 35-50 dk, hepsi AVRUPA cephesi (İngiliz/Amerikan pilotlar, casuslar, Colditz, işgal). Başlık kalıpları: "The True Story of X — the Y Who Z", "The Dark Story of X — the ...", "How X Went From A to B", "Why the Germans Never ...", "X Stole a ... and Flew to Freedom". Açıklama: sahneyle açılan soğuk giriş paragrafı (özet değil), etiket yok, 2 dk tanıtım videosu. En iyi videolar ünlü/aksiyon dolu kişiler (Chuck Yeager 307K, Bob Hoover 228K, Fritz Kolbe 190K, Roald Dahl 189K).
- FARKLI AÇI önerisi: PASİFİK cephesi gerçek kaçış/hayatta kalma (Zamperini, Onoda, Bataan kaçışları, Doolittle, kod konuşmacıları, Cabanatuan baskını) — uzun hikâye formatında boş (Pacific War Stories 8 dk tur videoları, farklı). Boş adlar: @BehindPacificLines, @ThePacificFiles, @PacificEscapeStories, @TheForgottenPacific.
- HİKÂYE KANALI: kullanıcının boş kanalı "The Animated Armory" (@theanimatedarmory, 2018, 0 video, ülke US→Türkiye yapılacak) → "Behind Pacific Lines" (@BehindPacificLines), Pasifik WW2 gerçek kaçış/hayatta kalma. Logo/banner: scratchpad/marka/bpl-*. Kanal ayarı Claude in Chrome'a prompt ile.
- 12 Kasım: BPL #1 belgesi: https://claude.ai/artifact/Chr38KqbKdajFhNeGzKQ11 (Claude Docs id 5ec87ef8-3ef9-4159-ae4b-44b539b7d9bc, body 9adfc038-e0d9). Senaryo (~3.650 kelime, 7 bölüm), sahneler, yayın hazır. Ses: kullanıcı CapCut TTS ile seslendirecek → Drive linkiyle gönderecek. Kurgu + görseller + kapak Claude'da (AI görsel yok, sadece arşiv + harita). Arşiv denemesi: scratchpad/arsiv/Zamperini-arsiv (30 dosya). Claude Project bekletildi. Her video = ayrı belge.

### 15 Kasım — Güncelleme 10 hazırlandı (paket/toplu-guncelleme-10.md)
- Kullanıcı: ofis SADECE The Odd Borders Shorts için; her gün araştırmayla yeni konu (stok yok), 90 gün tekrar yok, en iyi 3 aday Onay masasında.
- İçerik: Claude API (resmî SDK, haiku-5-5 / sonnet-5-5, temperature/thinking-disabled/prefill/forced tool_choice yok, thinking blokları değişmeden geri gönderilir, aylık 10$ sınır), EOX Sentinel-2 cloudless 2016 uydu haritası (CC BY 4.0), kasma düzeltmesi (düşük öncelik, concurrency ≤4, ComfyUI otomatik açılmaz), G8/G9 eksikleri, ElevenLabs, altın testler.
- Bulutta deneme: harita/render.py → harita/deneme-wakhan.mp4 (kullanıcıya gönderildi, beğenisi bekleniyor).
- ElevenLabs: Creator ilk ay 11$ önerildi (121k kredi). Yenilemeden önce hatırlat.
- 16 Kasım: Güncelleme 10 uygulandı (2 sa). altın test 5/5, tsc temiz, vitest 311/311. Dosya Downloads'tan okundu (paket\ yoktu). Gemini anahtarı bir araç çıktısında göründü (dosyaya yazılmadı). Sıradaki: Claude anahtarı Modeller'e, ilk 3 aday + ilk video kontrolü.

### 16 Kasım — Dil taşıma fırsat araştırması (yt/firsat.py, yt/firsat.json, yt/dil-kontrol.txt)
- Kullanıcı: tutmuş konsepti başka dile taşıyalım (Paleoz örneği; gerçek: 10 vid, 26.3K abone, 3.58M izlenme; Mythora kopyası 351 abone).
- EN patlayanlar (2025-06 sonrası açılan): Um Documentário (PT, 1 saatlik felaket kasabası belgeseli, 132K/7 ay), Overengineered (mega mühendislik, Japonya duvarı 4.9M), Bluntly Explained/Paintify ("Every X explained"), Animated History (+Indonesia sürümü 53K = taşıma kanıtı), Deep Dive History (antik destanlar tüm hikâye), Mavora, Yesterday, Nils History.
- Boşluklar: TR felaket kasabası belgeseli YOK (1.3K), TR mega mühendislik çok zayıf (4.5K), TR "Every X explained" yok; ES mega mühendislik boş (sonuçlar Portekizce/küçük); DE felaket belgeseli boş. Dolu: ES felaket/açıklama/destan/soyu tükenmiş, TR soyu tükenmiş (2.79M).
- Öneri: ES mega mühendislik (uydu harita becerimize uygun, RPM iyi) veya TR felaket belgeseli (kullanıcı dili bilir). Seçim bekleniyor.

### 16 Kasım — KÖKTEN ÇÖZÜM: Şablon Motoru (sablon/motor/, sablon/sablon-motoru.zip) + Güncelleme 11
- Kullanıcı bıktı ("hata istemiyorum"). Kök sebep: görüntü kararları LLM'de. Çözüm: YZ sadece konu.json (ülke kodu, koordinat, cümleler) yazar; motor.py kamera/vurgu/etiket(polylabel, serbest alan)/yazı bantlarını kodla hesaplar, kod kalite kontrolü, çıkış kodu 0/2/3.
- Test: darien.json ve kaliningrad.json TAMAM. 3 işçiyle ~3 dk / 35 sn video (ilk çalıştırmada karo indirme uzun).
- Güncelleme 11: motoru kur, Sahne Planlayıcı (Sonnet, structured output), sahne başına TTS + zamanlar, eski harita motoru ve Gemini QC Shorts'ta kapalı, açıklama/başlık düzeltmesi, maliyet düzeltmesi.
- 16 Kasım: Yer çözücü (motor/yerler.py): ülke adı/takma ad/yazım hatası (NE), admin-1 bölge, GeoNames cities500 (çevrimdışı), OSM Nominatim (sınır şekli), Wikipedia koordinatı. YZ artık sadece AD yazar; bulunamayan öğe atlanır (uyarı), video durmaz. baarle.json sadece adlarla TAMAM. Zip ve G11 güncellendi, gönderildi. Not: Wikipedia bu bulut IP'sinde 429 veriyor, kullanıcının evinde sorun olmamalı. Kırım NE'de RUS altında (hassas konu, ileride bak).
- 16 Kasım 20:26: Güncelleme 11 tamamlandı (kullanıcı PC'sinde 3 örnek TAMAM, altın 5/5, vitest 327/327). Demo: C:\YapayZekaOfisi\calisma\demo-shorts\isler\2026-11-16_en-explainer_fb1948\video.mp4. Tahmini maliyet 0,12–0,20$/video (ölçülmedi). Sıradaki: demo izlenip bana gönderilsin, sonra gerçek konuyla 1 video + Muhasebe kontrolü, müzik klasörü.
- 16 Kasım: Demo (kullanıcı PC) incelendi: doğru, -15.3 LUFS. Hata: ülkelerin uzak adaları (NLD Karayip) kamerayı okyanusa kaydırıyordu → ana_govde() ile düzeltildi; motor.py tek dosya olarak gönderildi.
- 16 Kasım: Güncelleme 12 hazırlandı (Konu Avcısı: YouTube'da patlayan Shorts'lar, çok dilli arama, patlama puanı, '🌍 İngilizce'de boş' rozeti, 40–50 aday birikir, 15sn/90sn zaman aşımı). motor.py düzeltmesi kullanıcı tarafından kopyalanacak.
- 17 Kasım: Kolombiya–Venezuela videosu incelendi: rakamlar doğru (2.219 km, 1941, 1987 Caldas), tarafsız, -15.2 LUFS. Sorunlar: ülke adları yok, iki ülke aynı kırmızı, 'BORDER' iğnesi Kolombiya ortasında (uydurma). Motor: vurgu otomatik etiket, ülke başına sabit farklı renk, genel adlı iğne (border, here…) atlanır. motor.py gönderildi.
- 17 Kasım: 2. Kolombiya videosu: Venezuela Körfezi sahneleri aşırı yakın (şekilsiz yer 0.02° daire olarak çerçevelenmiş), 'OPEN BORDER' uydurma iğne, ses -25.9 LUFS (muhtemelen kullanıcının dönüştürücüsü). Düzeltme: şekilsiz yer -> iğne (km 300), adı haritada olmayan iğne konmaz, adsız koordinat konmaz, alan en az ~120 km çerçeve, etiket kart alanından kaçar, ülkeler önce renk alır. motor.py + yerler.py gönderildi.
- 17 Kasım: SABİT ŞABLON modu (motor: sablondan_sahneler; girdi kanca/ulkeler/yer/cumleler/kartlar). 10 konu test edildi, hepsi geçti (süre uyarıları test metni kısalığından). Ek düzeltmeler: delikli poligon (Lesotho), küçük üstte, 180° sarmal, etiket ekran içi + kısa ad, küçük yerin adı kutuyla, ülke sahneleri yerin ~600 km çevresi. Güncelleme 13 + zip gönderildi.
- 17 Kasım 03:58: Güncelleme 13 uygulandı (Sahne Planlayıcı sadece şablon doldurur, 'Sadece yeniden çiz (ücretsiz)' düğmesi, demo TAMAM 23,7 sn). Gerçek planlayıcı (Gemini/Claude) ile henüz denenmedi. Sıradaki: gerçek konu ile 1 video.
- 17 Kasım: İlk gerçek şablon videosu = İsrail–Filistin (HASSAS, yayınlanmamalı). Şablon kullanılmamış (çok iğne: Green Line/Oslo Zones/Separation Barrier), kart birimi km yerine km², ses -36.7 LUFS. Motor: MOTOR_SADECE_SABLON=1 ile eski biçim reddi, km² düzeltmesi. Güncelleme 14 (şablon zorunlu, hassas konu yasağı, ses ölçümü) gönderildi.
- 17 Kasım: Edge TTS (en-US-AndrewNeural, sistemin sesi) bu bulut makinede proxy ile çalışıyor (edge-tts 7.3.1). sablon/uret.py: şablon json -> cümle ses -> motor. 3 Shorts üretildi: Pheasant Island, Bir Tawil, Baarle (shorts/teslim/), -15 LUFS, TAMAM. Kullanıcı sistemden vazgeçti; videoları ben üretiyorum.
- 18 Kasım: BPL kararları: ses ElevenLabs (kullanıcı alacak, API anahtarıyla ben üreteceğim), görseller önce onay. Görsel tahtası bpl/BPL1_gorsel_tahtasi.jpg (M=arsiv dosya öneki, A=bpl/aday_numara.json, H=bpl/harita/), plan bpl/tahta_plan.json. 4 harita taslağı bpl/harita16x9.py. Not: A01 Berlin kalabalığında Nazi selamı olabilir -> çıkarılması önerildi.
- 20 Kasım: 9 Odd Borders Shorts üretildi (odd9/teslim): Bahamas–TCI (güncel 16 Kasım antlaşması), Michigan, Oklahoma, Guantanamo, Fransa–Brezilya, Märket, Malezya, Lesotho, Darién. Motor düzeltmeleri: küçük şekil etiket kutusu, yer yoksa sahne çeşitliliği, göl suları bölgeden çıkarıldı, ana_govde 9°, yer_km. Kanal: @TheOddBorders yeni kanal (1 video 415 izl) + eski kanal en iyi Büsingen 1166.
- 22 Kasım: +2 Shorts (odd2/teslim): Kaliforniya sınırı/Lake Tahoe, Adam's Bridge.
- 22 Kasım: BPL ses kararı: kullanıcı CapCut'ta kendisi seslendirecek (ElevenLabs iptal). Devir paketi güncellendi.
- 23 Kasım: Eski kanal Müge'yle Gerçek Peşinde (UCUGDObx9gjxRw5xJ94a1acA, Müge Anlı kesitleri, telif riski) -> Türkçe özgün konsepte çevrilecek; yeni sohbet için devir-tr.zip hazırlandı.
- 23 Kasım: Studio verisi: izlemeye devam %42 (hedef 70), ort görüntüleme %71, düşüş 4-5 sn, geri gelen %0, kitle %83 erkek 25-44 ABD. Yeni şablon: şok giriş (dünya yok, crash zoom), yer sahnesinde ülkeler renkli, yakın zoomda hafif boya, whoosh SFX, kapanış yorum sorusu kartı + takip bandı, 20-22 sn. Test: odd3/12_point_roberts (21 sn, TAMAM). Yedek motor_yedek_v1.py.
- 24 Kasım: +6 Shorts (odd6/teslim): Grönland, Alaska (yer Little Diomede; 'Bering Strait' OSM'de Florida'da sokak buldu!), Türkiye/Boğaz, Vatikan, Llívia, Jersey. Seri zinciri 'Next:' bandı. Kanala eklentiyle 4 oynatma listesi, ilgili video, anahtar kelime, anket eklendi. Motor: kutup kamerası sinirla ±520.
- 25 Kasım: Yeni format denemesi sablon/boyut.py: tahmin girişi (siluet) + küre üzerinde döndürerek gerçek boyut (Grönland->Afrika, 14x). odd7/greenland_true_size.mp4 19.6 sn.

## 28 Kasım 2026 — Makine sıfırlandı, devir-genel.zip'ten geri kuruldu (/home/user/oddborders)
- Kayıp: uzun.py (uzun video motoru), uzun/ fotoğrafları, odd10 vb. Yeniden yazılması gerekiyor.
- Geri eklenen: motor.py _antimeridyen_onar; yerler.py bolge() 180° geçen bölgede küçük taraf atılır (Alaska).
- DERS: ABD eyaletlerini {"bolge":"Montana","ulke":"United States of America"} diye yaz (Montana Bulgaristan'a gidiyordu). Ülke grubu 180°'yi geçerse (Samoa+Avustralya) kamera dünyanın öbür ucuna gidiyor: kullanma.
- Analytics (28 gün): kaydırıp geçme %56, ort. izlenme %71, ABD %24 Hindistan %8 İngiltere %5 Türkiye %5; %96 Shorts akışı. En iyi giriş: "smallest/tiny/trapped". Kötü: Rusya-ABD, Alaska satışı, havalimanı.
- Haftalık düzen: her cumartesi 21 Shorts (günde 3: 02:00/16:00/22:00 TR) + uzun videolar Salı/Perşembe/Cumartesi 20:00.
- odd11: 21 Shorts (Monaco ... Point Roberts), 29 Kas 16:00 – 6 Ara 02:00 planı. Kanaldaki tüm başlıklar API ile kontrol edildi.
- GitHub: kullanıcı hesabı abdullahaygunduz56-pixel; özel repo açmak için kullanıcı izni bekleniyor.

## 1 Aralık 2026 — Evolution formatı
- Örnek: ReboundDoors "Evolution of Türkiye" 797K izlenme (milli gurur + tartışma). evrim.py (sade) → kullanıcı "çok sade" dedi → evrim2.py: anlatım, altyazı, portre, başkent, zaman çizgisi, bayrak (16 Büyük Türk Devleti bayrakları, Commons), alan sayacı, rakip devletler (gri), fetih okları, başkentten büyüyen sınır, Türkçe ses (tr-TR-AhmetNeural, BUYUK() Türkçe büyük harf).
- Kanca kuralı (kullanıcı): Bağlam → Öne eğilme → Ters köşe. CLAUDE.md'de.
- Kullanıcı istemeden çoklu video üretme ("örnek dedim"): önce tek örnek, onay sonra seri.
- Veri hataları: historical-basemaps 1930/1938 Türkiye doğusu eksik, 900 Oğuz yanlış. Hindistan (Keşmir) şimdilik yok.

## 3 Aralık 2026 — 8 dil + ilk Evolution (EN) videoları
- Kanal açıklaması 8 dilde (EN ana + TR, HI, ES, PT, AR, ID, DE). Otomatik dublaj AÇIK (YouTube her videoya ~20 dil ekliyor).
- Evolution of Türkiye/Iran/Egypt (EN, evrim2.py) 3 Ara 02:00/16:00/22:00. Eski 3 Ara Shorts'ları 6 Ara 16:00, 22:00, 7 Ara 02:00'ye kaydı.
- DİKKAT: YouTube otomatik çeviriyi taslak dosya adından yapıyor → videoyu yükleyince başlığı HEMEN gir; yanlış otomatik çevirileri sil (misir_en'de 14 dil silindi). Türkiye/İran için 3 Ara akşamı kontrol.
- "×" işareti Anton fontunda yok → "X" kullan.

## 9 Ara 2026 — Kanal analizi (eklenti raporu)
- 28g: 54.4k görüntüleme, %95.7 Shorts akışı, abone 23 (net +20), %99 yeni izleyici.
- KAZANANLAR (devam oranı >%40): Poland %46 (1506, 25 beğeni), Oldest Republic %42 (1547, 19 beğeni), Indian Islands %44. Atlantic->Pacific %30 (1407).
- KAYBEDENLER (%5-10): genel coğrafya bilgisi (Lake, Landlocked Navy, Caspian, Russia vs Pluto, Alaska, Point Roberts, Kentucky), Granada %10.
- Tüm zamanlar top: India-Sri Lanka yürüyüş 4432, Zigzag island, Egypt square, Michigan, San Marino.
- Kitle: ABD %21, TR %10, Hindistan %9, UK %5, Endonezya %5; erkek %76, 25-44 yaş.
- KARAR: ülke kimliği/gurur/kayıp konuları (izleyici "benim ülkem" diyor, yorum yazıyor). Genel trivia bırakılıyor.
  İlk kare = ülke topu/bayrak + büyük iddia; logo açılışta olmayacak (drama3 logo ilk 2.5 sn -> kaldır). 20-30 sn.
  Büyük nüfuslu kitleler: Hindistan, Endonezya, Filipinler, Brezilya, Meksika, Polonya, Türkiye.
- Hawaii/Serbia/Mexico tutma grafiği ~11 Ara'da hazır, tekrar bak.
- 10 Ara: HİNDİSTAN GÜNÜ planlandı (yeni yapı: tek ülke/gün; 02 gurur, 16 tartışma "Prove me wrong", 22 duygusal). india_pride_en / india_lang_en / india_kohinoor_en. Sabit yorumlar 22:00 sonrası. Süreler 36-42 sn -> sonraki pakette 25-30 sn'ye indir.

## 10 Ara 2026 — KANAL DÖNÜŞÜMÜ: "US Brief Daily" (ABD gündem haberleri)
- Kullanıcı kararı: The Odd Borders -> US Brief Daily (isim henüz Studio'da değiştirilmedi; eklentiye yaptırılacak).
- Format: uzun video 8-12 dk, 16:9, ABD gündemi. Kurs modeli: RetoldJustice (BREAKING tarzı, 45+ ABD kitlesi, yüksek RPM).
- GÖRÜNTÜ: harita motoru/countryball/eski kanal öğeleri KULLANILMAYACAK (kullanıcı sevmedi). Gerçek haber görüntüleri:
  resmî (C-SPAN kürsü, basın toplantısı, Beyaz Saray) + haber kanallarından 5-10 sn parçalar, üstüne anlatım/zoom/alt bant.
  Content ID riski kullanıcıya söylendi; haber kanalı parçaları az ve kısa tutulacak.
- Doğruluk: her iddia 2+ kaynak, kaynaklar açıklamada; uydurma "BREAKING" yok.
- Bulut oturumunda YouTube indirme engelli (bot kontrolü) -> çalışma kullanıcının bilgisayarındaki YEREL oturuma taşındı.
  Yedek: haber/indir_haber.bat (yt-dlp + ffmpeg indirir, 14 klibin ilk 4 dk'sını 720p indirir, zip'ler).
- Örnek video 1: haber/shutdown_senaryo.md (Cuma 11 Ara kapanma krizi; Senato 45-50, House 344-74, İran fonu kavgası).
  Bu konu çok hızlı eskir: render öncesi son durumu tekrar araştır.
