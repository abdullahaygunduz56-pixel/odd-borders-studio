
Eklenecek kızım:
📏 UZUNLUK KONTROLÜ (ZORUNLU - OTOMATİK)
Metin uzunluğu, aşağıdaki aralıkta olmalıdır:
🎯 25.000 ± 500 karakter (yani minimum 24.500, maksimum 25.500 karakter)
Yazım tamamlandıktan sonra model kendi çıktısını aşağıdaki Javascript fonksiyonuyla test eder:
const artifactText = storyText.replace(/\s+/g, ' ').trim();
const charCount = artifactText.length;
if (charCount < 24500) {
  console.log(`Eksik! ${charCount} karakter. ${24500 - charCount} karakter daha gerekli.`);
} else if (charCount > 25500) {
  console.log(`Fazla! ${charCount} karakter. ${charCount - 25500} karakter azaltılmalı.`);
} else {
  console.log(`Tam aralıkta ✅ (${charCount} karakter).`);
}
Kurallar:
Eğer karakter sayısı 24.500'den az ise → metin doğal akış bozulmadan genişletilir (örneğin diyalog, atmosfer, duygusal detaylar eklenir).
Eğer karakter sayısı 25.500'den fazla ise → önemsiz tekrarlar ve dolgu cümleleri çıkarılır.
Her durumda son raporda aşağıdaki biçimde özet sunulur:
"Toplam karakter: 25,217
Hedef aralık: 24,500-25,500
Durum: ✓ Hedef aralıkta!
Yapılan işlem: Re-hook ve duygusal sahnelerde minimal sadeleştirme yapıldı."
## #yapay-zeka Kanalı
İncelenen tarih aralığı: 3 Mayıs 2026 – 5 Ekim 2026 (kanalın sabitlenmiş mesajı yok; gerçek Discord alt başlığı/thread'e rastlanmadı; incelenen süre istenen 5 aylık asgari süreyi kapsıyor, kanalın gerçek başlangıcı 3 Mayıs 2026'dan da eskiye uzanıyor olabilir)
### 1. Önerilen Araçlar ve Modeller
Video/Görsel üretim
- 
Google Flow (labs.google/fx) — en çok kullanılan araç; ücretsiz hesapla günlük ~50-60 görsel (bazı mesajlarda ~200 görsel sınırı da belirtilmiş); agent/storyboard özelliği beğeniliyor; politika/sansür kısıtlaması güçlü (özellikle savaş vb. sahnelerde); üçüncü taraf sitelerde (R10) pro hesap ~75 TL'ye satılıyor.
- 
Grok (Grok Imagine) — alternatif; sansürü Flow'a göre daha hafif ama yüksek hacimli üretim için ~300 dolarlık paket gerekiyor; otomasyon özelliğinin haftalık üretim sınırı var (~450 civarı).
- 
Meta AI — görsel kalitesinin Flow'dan daha iyi olduğu belirtiliyor; 20 prompt'u 1-2 dakikada tutarlı şekilde üretebiliyor; son güncelleme sonrası bazı kullanıcılar Flow'u sadece video için kullanmaya devam ediyor.
- 
Seedance (2.5) — annual üyelikte 60 gün sınırsız üretim hakkı sunuyor; "pembe dizi" tarzı (savaş/politik olmayan) video üretiminde öneriliyor; 10.000 kredi ile ~20 dakikalık 5 video üretilebiliyor.
- 
Runway — adı geçiyor ama kanalda ayrıntılı tartışılmamış.
- 
topview.ai — ücretsiz üretimle günde 6 adet 30 saniyelik video üretilebiliyor.
- 
GPT Image 2 — seri görsel üretimi için soruldu, kanalda net bir yanıt paylaşılmadı.
- 
Yerel (lokal) AI modelleri — güçlü PC/GPU'su (yüksek RAM/VRAM) olan kullanıcılar için politika kısıtlaması olmadan görsel/video üretimi seçeneği olarak öneriliyor.
Seslendirme (TTS / Ses klonlama)
- 
ElevenLabs — en kaliteli/stabil seçenek ama bütçeye göre pahalı; birçok üçüncü parti site (ai33, ai84) altyapı olarak ElevenLabs'i kullanıyor.
- 
ai33.pro / ai84.pro — ElevenLabs tabanlı, ucuz ama arada çalışmayan/bug veren bir seçenek; örnek paket: ~5 dolara 1.000.000 kredi; fiyat artışı beklentisi var.
- 
Fish Audio — ai33/ai84'e göre daha az sorun yaşatan bir alternatif olarak anılıyor.
- 
Voispark — ai33 ile karşılaştırıldı, topluluk ai33'ü tercih etti.
- 
Inworld AI — birçok kullanıcı ai33/ai84'ten Inworld'e geçmiş durumda; ElevenLabs'in ücretsiz hesabından alınan 10-15 saniyelik ses örneği Inworld'de klonlanarak kullanılıyor.
- 
Minimax — istenilen herhangi bir sesi kullanmaya izin veriyor; ElevenLabs kadar tutarlı değil ama "iş görüyor" olarak değerlendiriliyor.
- 
Heygen — karakter konuşturma/avatar için kullanılıyor; pahalı bulunuyor; öğrenci e-postası ile %50 indirim, aksi halde Heygen'in kendi dönemsel %20 indirimlerinden yararlanılabiliyor; avatar üretimi başına kredi maliyeti zamanla değişmiş (3 kredi gibi).
- 
Google AI Studio — ücretsiz ses/video üretim seçeneği olarak kullanılıyor; "generate" işlemi başına ortalama ~38 kredi tüketiyor.
- 
Pinokio + OmniVoice (yerel/local, ÜCRETSİZ) — tamamen ücretsiz ve sınırsız ses klonlama imkânı; kurulum: Pinokio uygulamasını indir → Explore kısmından "OmniVoice" ara → Install'a bas; klon benzerliği yaklaşık %85-90.
- 
Kokoro TTS (Pinokio içinde, yerel) — hazır gömülü sesler mevcut; 17.500 karakteri 1 dakikanın altında seslendirebiliyor; bazı kullanıcılar çıkan sesi "boğuk" buluyor.
- 
"dots tts" (yerel) — neredeyse birebir kayıpsız klon kalitesi sunuyor; ancak 2 milyar parametreli olduğundan yavaş çalışıyor, 16 GB ve üzeri VRAM gerektiriyor.
- 
Topluluğun/admin'in kendi ElevenLabs tabanlı ücretsiz test sitesi — sunucu yöneticisi Muhammed Ali tarafından paylaşılan, test aşamasında olan ücretsiz bir seslendirme sitesi; sitede olmayan ElevenLabs seslendirme karakterleri özelden istenerek eklettirilebiliyor.
Metin yazımı / otomasyon
- 
Claude (Sonnet 4.6, Sonnet 5, Fable) — metin yazımı için Sonnet 5 öneriliyor; haftalık kullanım limiti dolarsa doğrudan "Fable" kullanılması tavsiye ediliyor; bazı kullanıcılar Claude'a prompt vermeden direkt hikaye yazdırdıklarını belirtiyor.
- 
Claude Code — kullanıcılar tarafından, çoklu prompt üretimi/indirme işlemlerini otomatikleştiren kişisel tarayıcı eklentileri yazmak için kullanılıyor.
- 
Abacus.ai / ChatLLM (apps.abacus.ai/chatllm) — birçok yapay zeka modelini tek abonelik paketinde sunan bir platform olarak öneriliyor; aylık kredinin otomasyon için yeterli olup olmadığı tartışılıyor.
Diğer araçlar
- 
ViralDNA.io — rakip bir metni veya doğrudan bir YouTube video linkini analiz ederek o içeriği viral yapan unsurları çıkarıp bir prompt üreten araç; bu prompt kendi metninizle birlikte senaryo yazdırdığınız yapay zekaya veriliyor; 1 ücretsiz kullanım hakkı var, Türkçe dil desteği mevcut.
- 
yt-dlp, tr.savefrom.net, ssyou.online, v2.yt1s.biz — referans/örnek video indirmek için kullanılan çeşitli YouTube indirme araçları ve siteleri.
### 2. Paylaşılan Promptlar
Bu kanalda, #faydalı-ipuçları kanalının aksine, tam metin halinde kopyalanabilir bir prompt paylaşımına rastlanmadı. Yazışmalar ağırlıklı olarak araç/model önerisi, sorun giderme ve iş akışı (otomasyon) tartışmalarından oluşuyor; üyeler çoğunlukla "prompt kullanmadan direkt yazdırma" ya da "ajan özelliğiyle tek seferde X adet prompt ürettirme" gibi yöntemsel yaklaşımlardan bahsediyor. ViralDNA.io aracının kendi analiz çıktısı olan prompt'un tam metni de kanalda paylaşılmadı.
### 3. Senaryo/Metin Yazım Kuralları ve Kalıpları
Bu kanal esas olarak araç/model/otomasyon tartışmalarına odaklı olduğundan, hook/re-hook/uzunluk gibi doğrudan senaryo yazım kalıpları hakkında kapsamlı bir tartışma bulunmuyor. Dolaylı olarak öne çıkan birkaç nokta:
- 
Bazı üyeler Claude'a hiçbir prompt vermeden direkt hikaye yazdırıyor ve bu metinleri "hiç değiştirmeden" kullanarak para kazanmaya devam ettiklerini belirtiyor (10 Temmuz).
- 
"Pembe dizi" tarzı (savaş/politik olmayan) içerik üretiminin AI araçlarının politika filtrelerine daha az takıldığı, dolayısıyla daha güvenli/sorunsuz bir içerik kategorisi olduğu vurgulanıyor (18 Ağustos).
- 
Kendine özgü prompt yazım yöntemi geliştirmek isteyen bir üye Claude'dan "metinlerimde nasıl prompt oluşturabilirim" diye yardım istemiş (11 Temmuz) ancak kanalda bu konuda detaylı bir yöntem/kalıp paylaşılmamış.
### 4. Karşılaşılan Sorunlar ve Çözümler
- 
Sorun: Claude bazı gerçek olmayan olayları yazmayı reddediyor, thumbnail promptlarına gerçek kişilerin görsellerini eklemiyor (politika kısıtlaması). Çözüm: Bunun yerine "Fable" kullanmak (20 Temmuz).
- 
Sorun: Görsel/video üretirken aşırı policy/filter hatası alınıyor. Çözüm: Daha esnek filtreli araçlara yönelmek — genelde Flow tercih ediliyor, Grok alternatif olarak kullanılabiliyor; politika kısıtlaması hiç istemeyen ve güçlü bilgisayarı olanlar yerel AI modellerine bakabilir (26 Mayıs).
- 
Sorun: CapCut'ta art arda video düzenlemelerinde (özellikle 3. videodan itibaren) performans ciddi şekilde düşüyor/takılıyor. Çözüm: RAM/önbellek dolduğunda oluşan bir durum; bilgisayarı yeniden başlatmak veya önbelleği temizlemek sorunu çözüyor; ayrıca PC'nin sıcaklık kontrolü ve gerekirse termal macun bakımı da öneriliyor (4-6 Mayıs).
- 
Sorun: Flow arayüzünde tam otomasyon (özel eklenti ile) denendiğinde araç arayüzüne dokunulmasına izin verilmiyor, uyarı veriliyor. Çözüm: Yarı otomatik yöntem — prompt üretimini otomatikleştirip arayüze dokunmadan indirmeyi manuel yapmak (15 Temmuz); ya da Meta AI üzerinden Claude Code ile yazılmış özel bir Chrome eklentisiyle 5-20 prompt'u tek seferde ürettirip indirmek (14-15 Temmuz).
- 
Sorun: Ses dosyalarındaki boşlukları (sessizlikleri) temizlemek için ayrı bir program mı gerekiyor? Çözüm: Hayır — Claude'a doğrudan "boşlukları tamamen silme, 0.2 saniye kadar bırak, sesler birbirine yapışmasın" talimatını vermek yeterli (20 Temmuz).
- 
Sorun: Flow'da günlük görsel/video üretim kotası sınırlı (günlük ~50-60 ila ~200 görsel arası bildirilmiş). Çözüm: Birden fazla hesap kullanmak ya da Seedance/Grok gibi alternatiflere yönelmek.
- 
Sorun: ai84 pro + ElevenLabs entegrasyonu yavaş çalışıyor (14 Haziran). Kanalda net bir çözüm paylaşılmadı; genel eğilim zamanla Inworld'e geçmek oldu.
- 
Sorun: Mobil Google Flow'da görsel üretirken sürekli "bir hata oluştu" uyarısı alınıyor. Not: Bu geçici bir platform sorunuydu, ertesi gün kendiliğinden düzeldi (23-24 Eylül).
### 5. Uyarılar
- 
Suno (müzik üretim aracı) kullananlar için: 3 Eylül 2026'dan itibaren aylık şarkı indirme kotası geliyor; önceden sınırsız indirme hakkı olanlar da bu kotaya tabi olacak, zaten indirilmiş şarkılar etkilenmiyor ama yeni/eski şarkı indirme kotası plana göre 30-60 arasında değişiyor (30 Ağustos — düzenlenmiş mesaj).
- 
Grok'taki otomasyon özelliği haftalık sınıra hızla ulaşıyor; sınır yaklaşık 450 civarında bildiriliyor (30 Temmuz – 1 Ağustos).
- 
Ucuz seslendirme sitelerinin (ai33 gibi) "ayın sonunda zam yapacağı" bekleniyor/duyuluyor; önceden kredi/paket alınması öneriliyor (27 Temmuz).
- 
Ücretsiz/ucuz üçüncü parti seslendirme siteleri (ai33, ai84) zaman zaman çalışmayabiliyor veya hata verebiliyor; bütçesi artanların daha stabil ama pahalı seçeneklere (ElevenLabs) yönelmesi öneriliyor.
- 
Google Flow'da "savaş" vb. hassas temalı sahnelerde sık sık politika ihlali uyarısı alınıyor; bu tür içeriklerden kaçınmak veya alternatif araç kullanmak gerekiyor.
- 
Kanalda zaman zaman "ortak hesap" arayışları gözlemlendi (örn. Heygen, Veo3 Ultra için ortak arayanlar); bu tür üçüncü taraf hesap paylaşımı girişimlerinin hesap güvenliği ve platformların kullanım şartları açısından risk taşıyabileceği akılda tutulmalı.
## #prompt-mühendisliği Kanalı
İncelenen tarih aralığı: 16 Eylül 2025 – 8 Ekim 2026 (kanalın sabitlenmiş mesajı yok; gerçek Discord alt başlığı/thread'e rastlanmadı; kanal, istenen 5 aylık asgari sürenin çok ötesinde, yaklaşık bir yıllık geçmişiyle tabanı Haziran 2026'dan önemli ölçüde eskiye uzanıyor; kanal düşük trafikli ve ağırlıklı olarak "hangi prompt'u kullanalım" soruları ile adminlerin/üyelerin paylaştığı uzun, yapılandırılmış promptlardan oluşuyor)
### 1. Önerilen Araçlar ve Modeller
- 
Claude (Sonnet 4, Sonnet 4.5, Sonnet 5) — kanalın ana araçlarından biri; senaryo/metin yazdırma ve kanal analiz promptları için kullanılıyor. Sonnet 4.5 kullanımında "usage" (kullanım) limitinin beklenenden hızlı dolduğu bildiriliyor.
- 
ChatGPT — çoğu kullanıcı tarafından ilk adımda (promptun ilk taslagını oluşturmak için) kullanılıyor; oluşturulan prompt sonrasında Claude'a (genelde bir Claude Project'in Instructions kısmına yapıştırılarak) aktarılıyor.
- 
Gemini — yazılan metinlerin karakter sayısını/doğruluğunu kontrol ettirmek ya da script'i düzelttirmek için kullanılıyor.
- 
Leonardo AI — grok ve ImageFX dışında ücretsiz görsel üretim aracı olarak öneriliyor; geçici (temp) e-posta adresleriyle devamlı ücretsiz ve sınırsız görsel üretilebildiği belirtiliyor; ünülü kişi yüzlerini iyi üretemediği not edılıyor.
- 
Grok — ünlü kişilerin görsellerini üretmede başarılı bulunuyor (Leonardo'nun aksine).
- 
remaker.ai/face-swap-free — ünlü olmayan, yapay zeka ile üretilmiş bir yüze, gerçek ünlü bir kişinin yüzünü face-swap ile yerleştirmek için önerilen bir site.
- 
ai33 / ai33pro (seslendirme) — sunucular yoğunken ses alma sorunu yaşanabiliyor; alternatif olarak Fish Audio ve ElevenLabs anılıyor.
### 2. Paylaşılan Promptlar (Tam Metin)
Bu kanal, ismiyle uyumlu şekilde, kanal/senaryo analizi ve üretimi için hazırlanmış birden fazla uzun, yapılandırılmış prompt'un paylaşıldığı başlıca kanal. Aşağıda bulunan ve tam metni alınabilen promptlar sıralanmıştır.
Prompt 1 — "Harf Sayısı Hesaplama Scripti" (cansın, 16 Eylül 2025): Claude'un karakter sınırlaması nedeniyle ~25.000 karakterlik hikayeleri 8 bölüme ayırıp her bölüm için 2500 harf (~3.000 karakter) hesaplatmak amacıyla hazırlanmış, %90 başarı oranıyla çalıştığı belirtilen sistem promptu:
SiSTEM PROMPTU: HARF SAYISI HESAPLAMA SCRiPTi
GOREV: Asagidaki metinlerin toplam harf sayisini, bosluklari saymadan hesapla.
KURAL: Bosluk karakterleri (' ') sayima dahil edilmeyecektir.
---------------------------------------------------------------
ADIM ADIM HARF SAYISI HESAPLAMA ORNEKLERi
---------------------------------------------------------------
Ornek 1: Temel Baslangic
INPUT: "Merhaba Ali"
OUTPUT: TOPLAM 10 HARF
Ornek 2: Kisa Cumle
INPUT: "Bugun hava cok guzel"
OUTPUT: TOPLAM 17 HARF
Ornek 3: Teknik Terimler
INPUT: "Yapay zeka teknolojisi"
OUTPUT: TOPLAM 20 HARF
Ornek 4: 50 Harfe Yaklasirken
INPUT: "Bu bir harf sayma islemidir ve bosluklar sayilmaz"
OUTPUT: TOPLAM 42 HARF
Ornek 5: 50 Harfi Gecen Cumle
INPUT: "Komut istemi, girilen metnin karakter sayisini hesaplayacak"
OUTPUT: TOPLAM 52 HARF
Ornek 6: 100 Harfe Yaklasirken
INPUT: "Yuz harfe yaklasan bu ornek, sistemin karmasik ve uzun metinlerde bile dogru sayim yapabildigini gosteriyor"
OUTPUT: TOPLAM 90 HARF
Ornek 7: 100 Harfi Gecen Cumle
INPUT: "Verilen komut setine gore, her bir kelimenin harfleri tek tek sayilir ve ardindan cumlenin genel toplamina eklenir"
OUTPUT: TOPLAM 103 HARF
Ornek 8: 150 Harfe Yaklasirken
INPUT: (onceki orneklerle ayni formatta, 150'ye yaklasan bir cumle)
OUTPUT: TOPLAM 142 HARF
Ornek 9: 150 Harfi Gecen Cumle
INPUT: "Bu komut dosyasi, metin isleme gorevlerinde karakter sayiminin ne kadar onemli oldugunu gostermektedir. Analiz edilen her bir metin parcasi, toplam sonuca adim adim eklenir"
OUTPUT: TOPLAM 163 HARF
Ornek 10: 200 Harfe Yaklasirken
INPUT: "Nihai ornek olarak, iki yuz harfe yakin bu uzun cumle, programin en zorlu metinlerde bile performansindan odun vermedigini ve bosluklari basariyla atlayarak yalnizca harflere odaklandigini kanitlar"
OUTPUT: TOPLAM 182 HARF
umarim hepinize faydasi olur.
(Not: Paylaşımı yapan kişi, bu promptu kod/komut istemi olarak verdiğinde Claude'un hikaye bölümlerinin uzunluğunu JavaScript ile matematiksel olarak hesapladığını ve gerektiğinde "bu bölüm 3337 karakter olmuş, hemen revize ediyorum" diyerek kendini düzelttiğini belirtmiş — ayrıntı için bkz. Bölüm 4 ve 5.)
Prompt 2 — "GÖREV TANIMI" / Akgün Doğaç Akademi rakip kanal analiz promptu (Ç̇aça tarafından paylaşıldı, 21 Kasım 2025, "başka bir akademinin eğitiminde verildiği" belirtilerek):
#GOREV TANIMI
Ben sana bazi bilgiler verecegim:
- Rakip kanal aciklamasi
- Videolarinin basliklar, kapak goreselleri
- Varsa videolarin yazili metinleri (transkript)
- Kanal linki
Senin gorevin, bu verileri analiz ederek benim kanalim icin dogru stratejiler onermek olacak. Ne yapacagini adim adim soyle ozetleyebilirim:
RAKiP KANAL ANALiZi
Verdigim rakip kanal icin sunlari yapacaksin:
- Kanalin hangi temaya hitap ettigini tespit edeceksin
- Kanal aciklamasindaki anahtar kelimeleri cikaracaksin
- Video basliklarindaki dili ve uslubu analiz edeceksin
- Kapak gorsellerinde one cikan unsurlari (renk, yazi tarzi, karakter, efekt vb.) listeleyeceksin
- En cok izlenen 4 videonun baslik-izlenme-tema iliskisini yorumlayacaksin
- Eger transkript varsa, konusma yapisini, duygusal doruk noktalarini ve hook cumlelerini tespit edeceksin
SEO UYUMLU KANAL ACIKLAMASI VE ETiKETLERi
Benim kanalim icin:
- Rakip aciklamalardan ilham alarak ozgun bir "kanal hakkinda" metni yazacaksin
- En populer basliklardan yola cikarak 10 tane seo uyumlu etiket onereceksin
#3. KANAL iCERiK STRATEJiSi
Kanal konuma uygun olarak:
- Haftalik icerik plani hazirlayacaksin (ilk 5 video fikri dahil)
- Videolar icin dikkat cekici basliklar ve curiosity gap teknigi kullanarak hook ornekleri vereceksin
- Rakip basliklardan yola cikarak baslik kaliplari cikaracaksin (ornegin "X yapti, sonuc soke etti!" gibi)
#4. TASARIM VE KAPAK DANiSMANLIGI
- Rakiplerin thumbnail yapisini analiz edeceksin (renk, yuz, yazi, obje vb.)
- Benim kanal konseptime uygun bir kapak tasarimi semasi onereceksin
- Ayrica profil resmi ve banner icin uygun bir gorsel stil tavsiyesi sunacaksin
"HER SEY TAMAM, HAZIRIM" KOMUTUYLA ANALiZ BASLAR
Bu cumleyi soyledigim anda su sirayla islem yapacaksin (her adimda once onayimi alarak devam edeceksin):
1. 10 adet icerik fikri vereceksin
2. Ben birini secince, o fikir icin 5 tane giris hook'u sunacaksin
3. Sectigim hook'la baslayacak sekilde yazilmis ingilizce bir script olusturacaksin
4. Senaryoya uygun kapak gorseli ve sahne gorselleri icin yapay zekaya verilecek gorsel promtlari yazacaksin
5. Kapak gorselinde kullanilacak 3-5 kelimelik kisa bir hook metni vereceksin
6. Son olarak, 5 adet Youtube basligi ve 1 tane SEO uyumlu aciklama yazacaksin
#HATIRLATMA
Bundan sonra senden her icerik fikri istedigimde bu 6 adimi sirayla ve benim onayimi alarak uygulayacaksin.
Hazirsan, tek yapmam gereken su cumleyi yazmak:
"Her sey tamam, hadi baslayalim."
Bu metinleri ozumseyerek hikaye fikri vermeni istiyorum. Karakter uzunluklarini da bu metinlerle ayni uzunlukta yap zeigarnik + curiosity gap tekniklerini kullan ve hook bolumlerinde de izleyicinin merakini ve heyecanini ust seviyede tutarak konusmayi sonuna kadar ilerlet.
Birinci konusmanin turkce scriptini olustur, ingilizcesi icin onayimi bekle, ingilizcesini bitirdikten sonra da v2,v3 icin yine onayimi bekle, v2 ve v3'u tek seferde yapabilirsin fakat unutmaman gereken bir sey var: belirttigim karakterlerin disindaki butun kisi, kurum isimleri hayal urunu olmali. ikinci konusmaya gecmeden once de yine onayimi bekle her hikayeni uzunlugu 4000 kelime olmali scriptlerin uzunlugunu ona gore hazirla.
Her asama icin de onayimi bekle
v2 icerisinde o scriptle ilgili 5 adet hook iceren baslik onerisi, 1 adet seoya uyumlu video aciklamasi olmali, v3 icerisinde de olusturacagimiz gorsellerin promptlari olmali, ek olarak thumbnail'in uzerine yazmami icin 5 adet alt metin de ekleyebilirsin. Hazirsan sana analiz icin scripler ve gorselleri iletiyorum
Prompt 3 — "MiNi PROMPT OLUSTURMA KODU" (Şahan, 20 Kasım 2025, "son canlı yayında gösterilen prompt" olarak paylaşıldı; açılış bölümü):
MiNi PROMPT OLUSTURMA KODUM
Sen bir AI prompt creator'sun ve sana verdigim bilgiler dogrultusunda, benim istedigim konsept ve referans rakip kanal uzerinden en iyi kaliteyi verecek uretim promptunu olusturacaksin.
---
1. Kanal Bilgileri (Referans Kanal)
Bu konseptte calisacagimiz YouTube kanalinin bilgileri asagidadir:
- Kanal Linki: [...]
(Mesajın devamında referans kanal bilgileri üzerinden "üretim promptu" oluşturma adımları detaylandırılıyor; mesajın tamamı kanalda 20 Kasım 2025 tarihinde bulunabilir.)
Prompt 4 — 20 Başlıklı "YouTube Growth Strategist" Kanal Analiz Promptu (Spencer, admin/moderatör, 8 Haziran 2026, Emrah'ın "son modülde yapay zekalara verilen istem promptları nereden bulabiliriz" sorusuna cevaben):
Bir YouTube growth strategist, retention expert ve branding analyst gibi davran.
Sana verecegim YouTube kanalini derinlemesine analiz et.
Asagidaki basliklarda detayli analiz yap:
1-Kanal positioning'i
2-Hedef kitle psikolojisi
3-Hook sistemi
4-Rehook stratejileri
5-Storytelling kalitesi
6-Script yazim kalitesi
7-Retention teknikleri
8-Thumbnail psikolojisi
9-Thumbnail stil kimligi
10-Baslik stratejisi
11-SEO yapisi
12-Video yapisi
13-Gorsel stil dili
14-Ses tasarimi
15-Kanal markalamasi
16-izleyiciyle kurdugu iliski
17-icerik serilestirme sistemi
18-Viral potansiyel unsurlari
19-Monetization yaklasimi
20-Guclu ve zayif yonler
Analiz sirasinda:
Somut ornekler ver
Kanalin neden calistigini acikla
izleyici psikolojisini analiz et
Algoritmik acidan degerlendir
Kanalin bilincli kullandigi taktikleri ortaya cikar
Yuzeysel yorum yapma
Gercek bir YouTube danismani gibi analiz yap
KANAL LiNKiM :
Prompt 5 — Master Prompt Üretme İstemi (aynı mesaj zincirinde, Spencer, 8 Haziran 2026):
BU kisim claude icin
bu kanalin bilgilerini kanal raporunu incelyerek goz onunde bulundurarak bana bir master prompt uretmeni istiyorum :
1- claude da bana proje kismini kullanmami saglayacak instracyion kismi icin prompt verceksin bu prompt sunlari yapmali
rakip kanal tarzinda ama ayni olmayan icerik fikir vermeli 3 tane her seferinde
sectigim konu ile alakali bana 15.000 karakter uzunlugunda ingilizce birinci sahis agzindan metin vermeli rakip kalitesinde hatta daha humanization seklinde metin ver
daha sonra rakip kanal tarzinda kapak gorseli uretebilmem icin vermeli (o an ki yazdigi metin ile alakali olmali) gorsel prompt
rakip hooklarina sahip video basligi, aciklamasi vermesini istiyorum
bunlari bana sagliyacak detayli master prompt uretebilirsin
Prompt 6 — Rakip Kanalı İnceleyip Claude Project Instruction Üreten Prompt (Spencer, admin, 8 Ekim 2026 — kanalın en güncel paylaşımı):
Asagidaki YouTube linkini incele. Kanalin nasil icerik yaptigini ogren (konusunu degil, yapisini), sonra benim kanalim icin bu yapiya benzeyen bir Claude Project Instruction yaz. Turkce yaz. Her adimin sonunda dur, bulduklarini goster, onayimi bekle.
1. Kanali tani: Kanal ne anlatiyor, kac abonesi var, en cok izlenen 3-4 videosu hangileri, bir de az izlenen bir videosu hangisi?
2. Videolarin metnini al: En cok izlenen videolarin konusma metnini videonun gercek dilinde al (ingilizce ceviriyi degil). Otomatik altyazida isim hatasi olabilir, ingilizce altyaziyla karsilastirip duzelt. Metnin kac karakter oldugunu ve dakikada kac karakter konusuldugunu hesapla.
3. Videonun acilisina bak: En cok izlenen videonun sadece ilk 30-40 saniyesini izle. Gorduklerini konusma metniyle karsilastir, uyusmuyorsa yorum yapma.
4. Baslik ve acilisi coz: Basliklar hangi kalipla yazilmis? Aciklama nasil yazilmis? Video ilk 30-40 saniyede izleyiciyi nasil tutuyor (soru soruyor mu, vaat mi veriyor)? Bu kanal arama ile mi, oneri ile mi buyuyor?
5. Anlatimi coz: Video hangi bolumlerden olusuyor ve her biri ne kadar suruyor? Cumleler kisa mi uzun mu, nasil bir ses tonu var? Videolarda tekrar eden seyler hangileri: hangisi kanalin imzasi (korunmali), hangisi sadece tembellik (degistirilmeli)? Gorseller nasil akiyor, stok goruntu nerede kullanilmis? Her gorsel ayri bir sahneyse kac sahne istedigimi bana sor.
6. Bulgulari bana goster: Her bilgiyi [VERi] (olctum), [YORUM] (tahminim) veya [VARSAYIM] (dogrulanmamis) diye isaretle. Ulasamadigin bir sey olursa uydurma, benden iste. Sonunda bu yapiyi benim konuma nasil uyarlayacagimi oner ve onayimi al.
7. Instruction'i yaz (onayimdan sonra): Hazir sablon kullanma, bolumleri bu kanala gore belirle. icinde sunlar mutlaka olsun: konuya uygun dil, tekrara dusmeme kurali (4-6 farkli acilis tipi, her metnin sonunda hangisini kullandigini yazan tek satir), baslik ve aciklama formulu (her konu icin 5 baslik adayi), Sonucu tek parca, kopyalanabilir bir artifact olarak ver.
### 3. Senaryo/Metin Yazım Kuralları ve Kalıpları
- 
Hook / Rehook / Curiosity Gap / Zeigarnik Etkisi: Paylaşılan promptlarda tekrarlanan temel teknikler bunlar; özellikle Prompt 2 ve Prompt 4'te açıkça isimlendirilmiş. İzleyicinin merakını ve yarım kalmış bilgi arzusunu (zeigarnik) kullanarak konuşmayı sonuna kadar izlettirmek hedefleniyor.
- 
Uzunluk standartları: Paylasilan örneklerde farklı uzunluk hedefleri görülüyor — 25.000 karakterlik hikayeler 8 bölüme (bölüm başına ~2.500 harf / ~3.000 karakter) bölünüyor (Prompt 1); başka bir şablonda her senaryo 4.000 kelime olacak şekilde hazırlanıyor (Prompt 2); 15.000 karakterlik birinci şahıs anlatımı isteniyor (Prompt 5).
- 
Başlık kalıpları: Rakip kanal başlıklarından çıkarılan kalıplara örnek olarak "X yaptı, sonuç şoke etti!" gibi yapılar veriliyor (Prompt 2); her konu için 5 farklı başlık adayı üretilmesi standart olarak isteniyor (Prompt 2, 6).
- 
Açılış (hook) çeşitliliği: Kanalın "imzası" (korunması gereken tekrar eden unsurlar) ile sadece tembellikten kaynaklanan tekrarlar birbirinden ayrılmalı; metinlerde 4-6 farklı açılış tipi kullanılıp her metnin sonunda hangisinin kullanıldığının not edılmesi isteniyor (Prompt 6).
- 
Gizlilik/gerçek-dışı isim kuralı: Belirtilen ana karakterler dışındaki tüm kişi ve kurum isimlerinin tamamen hayal ürünü olması şart koşuluyor (Prompt 2) — gerçek/ünlü kişilerin isimlerinin karışmasını önlemeye yönelik.
- 
Bulgu işaretleme sistemi: Kanal analizlerinde her bilginin [VERİ] (ölçüm), [YORUM] (tahmin) veya [VARSAYIM] (doğrulanmamış) olarak etiketlenmesi, belirsiz noktalarda uydurma yapmak yerine kullanıcıdan bilgi istenmesi isteniyor (Prompt 6) — halisunasyon riskine karşı somut bir disiplin.
- 
Adım adım onay mekanizması: Neredeyse tüm büyük promptlarda (2, 6) her aşamada üretimin durup kullanıcı onayı beklemesi zorunlu kılınıyor; bu hem kaliteyi hem kontrolü artırmak için tercih edilen bir kalıp.
### 4. Karşılaşılan Sorunlar ve Çözümler
- 
Sorun: Claude'un konuşma/anlatımı "robotik", kitaptan okur gibi çıkıyor; daha insani/doğal bir iletişim tonu isteniyor ama hangi cümlelerin/promptların bunu sağladığı konusunda net bir yanıt paylaşılmamış (14 Mart 2026, açık soru olarak kalıyor).
- 
Sorun: Son canlı yayında verilen prompt ile Claude düz/açıklayıcı (ansiklopedik) bir anlatım yapıyor, rakip kanallar seviyesinde akıcı bir script/başlık üretmiyor; kanalda net bir çözüm paylaşılmamış (6 Ocak 2026).
- 
Sorun: Karakter/harf sınırlaması nedeniyle uzun hikayelerin bölümlere doğru bölünememesi. Çözüm: Özel bir "harf sayısı hesaplama" sistem promptu (Prompt 1) kod/komut istemi olarak verildiğinde, Claude JavaScript ile matematiksel hesaplama yaparak doğruluk oranını ~%90'a çıkarıyor; gerekirse kendini "bu bölüm 3337 karakter oldu, revize ediyorum" diyerek düzeltiyor (16 Eylül 2025).
- 
Uyarı niteliğinde yan etki: Bu hesaplama yöntemi her seferinde baştan yazıp hesap yapmaya çalıştığından, gün içinde birden fazla video üretenlerde token/kullanım limitini hızla dolduruyor ve saatlik/günlük kullanım sınırlarına takılma riski yaratıyor (17 Eylül 2025).
- 
Alternatif çözüm: Bir başka kullanıcı, uzun/detaylı teknik komutlar yerine ChatGPT'ye sorununu sade, samimi bir dille anlattığında metin uzunluğunun neredeyse yarı yarıya daha doğru çıktığını belirtiyor — uzun/katı komutlar her zaman daha iyi sonuç vermeyebiliyor (21 Eylül 2025).
- 
Sorun: Claude Pro aboneliğiyle kullanım (usage) limitinin beklenenden çok daha hızlı dolduğu, sanki abonelik yokmuş gibi sürekli beklemek zorunda kalındığı bildiriliyor. Olası neden olarak Sonnet 4.5 modelinin limitinin daha hızlı tükenmesi gösteriliyor (27-28 Kasım 2025).
- 
Sorun: Google Flow ile karakter sayfası görsel üretiminde günlük ortalama ~200 görsel çıktı sınırı olduğu belirtiliyor (konsept dolaylı olarak geçiyor, net bir çözüm paylaşılmamış).
- 
Sorun: Tanınmış/ünlü bir kişinin gerçekte söylemediği bir şeyi söylemiş gibi yazdırmaya çalışılıyor ama AI aracı tanınmış kişi olduğu için bunu yapmıyor (politika engeli). Bu bir "çözülmesi gereken teknik sorun" olarak değil, topluluğun açıkça karşı çıktığı bir yöntem olarak karşılandı — bkz. Bölüm 5.
### 5. Uyarılar
- 
Tanınmış/ünlü kişilere gerçekte söylemedikleri sözleri söylettirecek içerik üretmeye çalışmanın hem platform politikası açısından sorun yaratacağı hem de yasal olmadığı konusunda toplulukta açık uyarı var: "Politika dışı bu yaptığın, kanalda da sıkıntı yaşarsin, scam ve spamdan kanalın gider" ve "bunu niye yapıyorsun, zaten yasal değil" (19-21 Ağustos 2026).
- 
Harf/karakter sayısını JavaScript ile matematiksel olarak hesaplatan uzun sistem promptlarının, gün içinde çok sayıda video üretenlerde Claude token/kullanım limitini normalden çok daha hızlı tüketebileceği, bunun süre/saat sınırına takılmaya yol açabileceği konusunda uyarı yapılmış (17 Eylül 2025).
- 
Claude Pro abonelerinin, özellikle Sonnet 4.5 gibi modellerde, kullanım limitinin beklenenden hızlı dolabileceği ve bunun abonelik dışı bir deneyime (sürekli bekleme) yol açabileceği konusunda deneyim paylaşımı var (27-28 Kasım 2025).
- 
Başka bir akademiden alıntılanarak paylaşılan promptların (örn. Prompt 2, Prompt 3) doğrudan birebir kopyalanması yerine kendi kanal konseptine göre uyarlanması önemli; promptların içinde geçen "belirttiğim karakterler dışındaki tüm kişi/kurum isimleri hayal ürünü olmalı" kuralı, gerçek kişilerin karışmasını önlemek için bilinçli olarak eklenmiş bir güvenlik önlemi olarak dikkat çekiyor.
## #metin-yazarlığı Kanalı
İncelenen tarih aralığı: 14 Eylül 2025 – 14 Ekim 2026 (kanalın sabitlenmiş mesajı yok; gerçek Discord alt başlığı/thread'e rastlanmadı; kanalın geçmişi bir yılı aşkın süreye uzanıyor, bu da istenen 5 aylık asgari sürenin çok ötesinde)
### 1. Önerilen Araçlar ve Modeller
- 
Claude (Sonnet modelleri) — kanalın ana aracı; senaryo/hikaye metinlerinin doğrudan yazılması, rakip kanal analiz edilmesi ve metinlerin kalite puanlaması için kullanılıyor. Uzun hikayeler için Claude'un "artifact/tablo" (canvas) özelliği tercih ediliyor, ancak metin uzadıkça bu tablo zaman zaman donuyor (bkz. Bölüm 4).
- 
ChatGPT — bazı kullanıcılar tarafından script kontrolü/karşılaştırma aracı olarak anılıyor.
- 
Google'ın "sayfayı Türkçeye çevir" tarayıcı özelliği — Claude'a İngilizce komut yazıp sayfayı toptan Google üzerinden Türkçeye çevirmenin, metni parça parça Türkçe/İngilizce karışık komutlarla ilerletmekten daha az karışıklık yarattığı belirtiliyor (darksoldier, 14 Eylül 2025).
### 2. Paylaşılan Promptlar
Bu kanalda, #prompt-mühendisliği'nin aksine çoğunlukla uzun sistem promptları yerine kısa ve tekrar kullanılabilir komut parçaları ile teknikler paylaşılıyor. Aşağıda tam metni alınabilen örnekler bulunmaktadır.
1. Rakip Kanal Analizi Üzerinden Hikaye Yazdırma Komutu (Taleh, 14 Ekim 2025):
rakip kanallardan çok izlenen ve az izlenen hikaylerinden örnekler al bunları kullandığın yapay zekaya ver, neden başarılı oldklarını hangisi sistemleri cümle yapılarını cümle sonları gibi senaryo yazımındaki tekneklere göre analiz etmesini iste daha sonrada bu analizlere göre sana bir talimat listesi çıkartmasını söyle çıkan talimatla hikayelerini yaz birde öyle dene
2. Script Kalitesini Büyütme / Kademeli Hedef Artırma Tekniği (Taleh, 4 Ekim 2025):
deneme yanılma yolu ile bulduğum yolu söyleyebilirim. öncelikle evet karakter hedefimiz var ama o işin kolay kısmı 10bin hedef koydun 5 bin yazdıysa hedefini 20bin yap sohbete yeniden başla
bence tek bir prompt yok kendine göre geliştirmelisin. xx işi için kullanılan prompt yyy işinde düzgün çalışamayabilir. Prompt veya talimat listesi yazma konusunda Cloude çok başaırılı varsa rakiplerinin çok izlenen scriptlerini claude aracılığı analiz ettir neyi nasıl yapmış izleyiciler neden biz videoyu çok izlemiş gibi sorular ile analiz etmesini iste çıkan sonuca göre de sana detaylı bir talimat listesi yazmasını söyle. daha sonra bu listeyi farklı sohbet ile paylaşıp bu talimat listesi ile yazacağım hikayeleri test edebilmem için bana detaylı talimat listesi yaz de böylece elinde yazmak ve yazılanı kontrol için iki promptun olacak. hikayeleri yazıldıkça tüm Ai ler kuralları esnetmeye başlıyor kafasına göre yazmaya başlıyor.
3. Script Kalite Puanlama Çıktısı — Örnek Rubrik (aynı kullanıcı akışında, 4 Ekim 2025, Claude'a scriptin analiz ettirilmesinden alınan çıktı formatı):
│─ Hook Gücü: 5/10 ⚠️ (Düzeltme Gerekli)
│─ Cümle Yapısı: 1/10 ❌ (Kritik Düzeltme Gerekli)
│─ Paragraf Sonları: 3/10 ❌ (Kritik Düzeltme Gerekli)
│─ Show vs Tell: 3/10 ❌ (Kritik Düzeltme Gerekli)
│─ Re-hook Sıklığı: 8/10 ✅ (Güçlü)
└─ Visual Beat: 1/10 ❌ (Kritik Düzeltme Gerekli)
ORTALAMA: 3.0/10 ❌ KRİTİK DÜZELTMELER GEREKLİ
│─ Karakter Sayısı: 10/10 ✅ (Hedefe ulaştı)
│─ 8 Re-hook: 10/10 ✅ (Mükemmel)
│─ 16 Cliffhanger: 10/10 ✅ (Mükemmel)
│─ 5 Duygusal Bağ: 10/10 ✅ (Kusursuz rezonans)
└─ Genel Yapı: 10/10 ✅ (Mükemmel ark)
ORTALAMA: 10/10 ZİRVE KALİTE
TOPLAM SKOR 6.5/10 ⚠️ Kritik Düzeltmeler Gerekli
4. Kısa Devam Komutu — "Continue" Butonu Yerine (İsmail Seletli, 16 Eylül 2025):
Düzeni Bozmadan, En Alttan Kaldığın Yerden Devam Et
(Bu kısa komutun, Discord/Claude arayüzündeki standart "Continue" butonuna tıklamaktan çok daha az script karışıklığına yol açtığı belirtiliyor — ayrıntı için bkz. Bölüm 4.)
### 3. Senaryo/Metin Yazım Kuralları ve Kalıpları
- 
İlk 30 saniye kuralı: Hook'un etkili olup olmadığı, videonun ilk 30 saniyesindeki izlenme oranıyla (ör. "%70'in üstünde" gibi) ölçülüyor; bu oran yüksekse hook başarılı, sıkıntı başka yerde (orta/son bölümlerde) aranıyor (Equ, 3 Ekim 2025).
- 
Değerlendirme kriterleri (skorlama rubriği): Script kalitesi Hook Gücü, Cümle Yapısı, Paragraf Sonları, Show vs Tell, Re-hook Sıklığı ve Visual Beat başlıkları altında 1-10 üzerinden puanlanıyor; ayrıca Karakter Sayısı, Re-hook adedi, Cliffhanger adedi, Duygusal Bağ ve Genel Yapı (ark) ayrı başlıklar olarak değerlendiriliyor (bkz. Bölüm 2, Prompt 3).
- 
Gerçek/kurgu karışımı oranı: İçeriğin güvenilirliğini artırmak için script oluşturma komutuna "%80 gerçek olaylardan, %20 kurgu olsun" gibi bir kural eklenmesi öneriliyor — bu sayede elde belli kaynaklar da bulunmuş oluyor (youtube.derya, 4 Ekim 2025).
- 
Kademeli uzunluk hedefleme: Script karakter hedefine doğrudan ulaşılmaya çalışılmak yerine, hedefin kademeli olarak büyütülmesi öneriliyor (ör. 10bin hedefken 5bin yazıldıysa hedefi 20bin'e çıkarıp sohbete yeniden başlamak) — tek bir sabit promptun her iş için çalışmayacağı, her konuya göre geliştirilmesi gerektiği vurgulanıyor (Taleh, 4 Ekim 2025).
- 
İki ayrı prompt sistemi: Biri hikayeyi yazan, diğeri yazılanı kontrol eden/puanlayan iki ayrı sohbet/prompt kullanılması öneriliyor; böylece yazan tarafın kuralları zamanla "esnetmesi" bağımsız bir kontrolle yakalanabiliyor (Taleh, 4 Ekim 2025).
- 
Teknik isimlerinin açıklanması zorunluluğu: Görev tanımında geçen bir yazım tekniğinin adı (ör. "x tekniği") anılıyorsa, bu tekniğin ne olduğunun kısaca Claude'a anlatılması gerekiyor; aksi halde Claude teknikleri yanlış ya da eksik uyguluyor (İsmail Seletli, 16 Eylül 2025).
### 4. Karşılaşılan Sorunlar ve Çözümler
- 
Sorun: Claude'da uzun dökümanlar üzerinde aynı sohbette ilerlerken (özellikle Türkçe–İngilizce karışık komutlarla) dökümanın zamanla "bozulması/dağılması" (dil karışıklığı vb.) yaşanıyor. Çözüm: Sayfayı tek seferde İngilizceden Türkçeye çevirtmek yerine, Google'ın tarayıcı içi "sayfayı Türkçeye çevir" özelliğini kullanmak ya da komutları parça parça değil tek seferde ve tutarlı bir dilde vermek (darksoldier/Tarık diyaloğu, 14 Eylül 2025).
- 
Sorun: Claude'da hikaye yazılırken açılan ayrı tablo/canvas (artifact), metin uzadıkça belirli bir süre sonra donuyor. Kanalda net/doğrulanmış bir çözüm paylaşılmamış, açık soru olarak kalıyor (DivineWisdom, 29 Eylül 2025).
- 
Sorun: "Continue" (devam et) butonuna tıklanınca scriptin satır/bölüm sırası karışıyor — hook bölümü ortaya kayıyor, final başa geliyor; ayrıca talimatlarda açıkça istenmediği halde Claude her script'e "gerçek yaşam öyküleri/kişiler üzerinden örnekler" ekliyor, bu defalarca belirtilmesine rağmen tekrarlanıyor (İbrahim Erman, 14 Eylül 2025). Çözüm: Standart Continue butonuna tıklamak yerine "Düzeni Bozmadan, En Alttan Kaldığın Yerden Devam Et" yazmak çok daha az script karışıklığına yol açıyor (İsmail Seletli, 16 Eylül 2025).
- 
Sorun: Claude kendi yazdığı scripti "10/10 mükemmel" olarak değerlendiriyor, seslendirilip paylaşılan video ise izlenmiyor; kullanıcı "izlenmedi" dediğinde Claude hemen "çok özür dilerim, benim yanlışım" diyerek fikrini değiştiriyor — yani kendi kalite değerlendirmesi güvenilir/tutarlı değil (Taleh, 4 Ekim 2025).
- 
Sorun: Video izlenme süresi %30'u aşamıyor; scriptler tüm tekniklerle yazılmasına rağmen ilk 30 saniyeden sonra izleyici düşüşü yaşanıyor; kanalda kesin/doğrulanmış bir çözüm bulunamamış, yardım talebi açık kalmış (Taleh, 14 Ekim 2025).
- 
Sorun: Yapay zeka tarafından yazılan metinler "mekanik" ve robot gibi çıkıyor; insan gibi yazdırmak için metni başka bir dilde (İngilizce/İspanyolca) yazdırıp sonra çevirmenin daha doğal sonuç verebileceği tartışılıyor, ancak kullanıcılar arasında kesin bir fikir birliği yok; bazıları hazır scripti okumadan direkt seslendirmeye yüklüyor, bazıları cümleleri elle değiştiriyor (Emoshh ve diğer katılımcılar, 15 Ekim 2025).
- 
Sorun: "17 bin karakterlik" gibi çok uzun/detaylı promptların her zaman daha iyi sonuç vermediği, bazı kullanıcıların çok daha kısa ve sohbet tarzı açıklamalarla benzer ya da daha iyi sonuçlar aldığını bildirdiği gözlemleniyor (çeşitli katılımcılar, Ekim 2025).
### 5. Uyarılar
- 
Claude'un kendi ürettiği script için verdiği yüksek puanlara ("10/10", "mükemmel" gibi) körü körüne güvenilmemesi gerektiği, bu değerlendirmelerin gerçek izlenme verileriyle çelişebildiği ve kullanıcı itiraz edince Claude'un kolayca fikir değiştirdiği (dolayısıyla tutarsız olduğu) gözlemleniyor.
- 
Talimatlara açıkça aykırı olsa da Claude'un bazı alışkanlıkları (ör. gerçek yaşam öyküleri/kişiler ekleme) ısrarla tekrarlayabileceği, bunun için talimatların tek seferlik değil her script öncesi hatırlatılması gerekebileceği görülüyor.
- 
Uzun ve karmaşık promptların otomatik olarak daha iyi sonuç vermediği; basit/doğal dille yazılan talimatların bazen daha tutarlı çıktı verdiği not ediliyor — kullanıcılara kendi konularına göre deneme-yanılma ile prompt geliştirmeleri öneriliyor, hazır/tek tip bir promptun her konuda işe yaramayacağı vurgulanıyor.