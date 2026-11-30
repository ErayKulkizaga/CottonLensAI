# İletişim öncesi bilimsel denetim (1 Aralık 2026)

Amaç: akademisyenlere yazmadan önce başlık iddialarının kanıtla, kodla ve Git/GitHub geçmişiyle tutarlı olduğunu doğrulamak. Yeni hipotez testi yapılmadı; tek ek analiz, sonradan yapılan bir yayım tarihi duyarlılık kontrolüdür (aşağıda B).

**Sonuç:** ana bulgu (Teksas hasat alanında sabitlenme ve gerçek zamanlı düzeltme) denetimden geçiyor. Ancak dört ifade, iletişimden önce düzeltilmeli (bölüm E).

## A. Yeniden üretim
`python research/reproduce.py` komutu, önbellekteki kamu verisinden 13 başlık sonucunun 13'ünü kanıt dosyalarıyla birebir aynı üretti ("ALL MATCH", 1 Aralık 2026, yaklaşık 2,5 dakika).

**Sınırlar:**
- Bu kontrol, önbellekten aynı sonucun çıktığını gösterir, girdilerin doğru olduğunu göstermez. T49'daki atlanan %0 satırı hatası tam olarak bu türdendi.
- Teksas alan girdilerinin yapısı önbellekteki QuickStats dökümünde kontrol edildi (bölüm B2). Canlı QuickStats ile satır satır karşılaştırma yapılmadı.
- Önbellek (`output/`) git'te değil; kanıt release'leri ise private depoda. Dışarıdan biri `reproduce.py`'yi çalıştırmak için verileri NASS API anahtarıyla yeniden çekmek zorunda. Kamuya açık bir girdi paketi (ör. Zenodo DOI) bu açığı kapatır.

## B. Crop Progress yayım tarihi (`pvp_at`) ve sızıntı
- Kural: rapor ayının 1'inden önceki son haftanın verisi kullanılıyor (`ref − 1 gün`). Haftalar pazar günü bitiyor ve bülten ertesi pazartesi, tatil haftalarında salı yayımlanıyor. USDA Crop Production ise ayın yaklaşık 10–12'sinde çıkıyor. Bu yüzden düzeltmede kullanılan her değer, düzeltilen USDA rakamından önce kamuya açıktı: **gerçek zamanlı düzeltmede sızıntı yok.**
- Modeller her sezon için yalnızca önceki sezonlarla kuruluyor (`g[g.year < y]`).
- "USDA bu bilgiye eksik tepki veriyor" yorumu için ayrıca kontrol edildi: ayın son günlerinde biten hafta, USDA'nın anket penceresinden sonra yayımlanmış olabilir. Kesim tarihi öne çekilerek sonuçlar yeniden üretildi (`research/crop_nowcast/pvp_timing_sensitivity.py`, `research/evidence/pvp-timing-sensitivity-20261201.json`):

| Kesim | TX alan Eyl–Ara MAPE (USDA 14,55) | p | TX 1 Ağu alan (USDA 15,60) | p | OK+KS (T49 S1) p | ABD erken üretim p |
|---|---|---|---|---|---|---|
| ref − 1 gün (kayıtlı) | 8,03 | 0,0003 | 12,23 | 0,025 | 0,045 (geçti) | 0,071 |
| ref − 3 gün (1'inden önce yayımlanmış) | 8,11 | 0,0003 | 12,37 | 0,027 | **0,050 (kaldı)** | 0,074 |
| ref − 8 gün (bir hafta önce) | 8,28 | 0,0004 | 12,60 | 0,033 | 0,042 (geçti) | 0,073 |

Teksas sonuçları kesim tarihine duyarlı değil. Oklahoma/Kansas sonucu ise 0,05 sınırının iki yanında dalgalanıyor.

## B2. USDA'nın Kasım ve Aralık Teksas alanı aynı
USDA'nın Kasım ve Aralık Teksas hasat alanı MAPE'leri birebir aynı (14,329). Önbellekteki ham QuickStats dökümünde kontrol edildi:
- 2012–2025 arasında her yıl `YEAR - DEC FORECAST` ile `NOV FORECAST` hasat alanı aynı.
- Üretim ise Aralık'ta değişiyor, yani USDA Aralık'ta yalnızca verimi güncelliyor.

Bu bir veri ya da birleştirme hatası değil; USDA'nın kendi davranışı ve sabitlenme bulgusuyla tutarlı. Ancak şu iki sonucu var:
- Eylül–Aralık birleşik testinde USDA tarafında Kasım ve Aralık aynı hatayı iki kez sayıyor.
- "4/4 ay" ifadesi dört bağımsız doğrulama değildir.

p değeri sezon bloklarıyla hesaplandığı için bu yapı p'yi şişirmez; ifade yine de buna göre yazılmalı.

## C. Ön kayıt ve kilit tarihleri (GitHub sunucu zamanı, UTC)
Commit tarihleri yerel saatten gelir ve değiştirilebilir. GitHub'ın push olayları ise sunucu tarafında zaman damgalanır. Aşağıdaki zamanlar `gh api repos/ErayKulkizaga/CottonLensAI/events` çıktısından alındı.

| Test | Ön kayıt push | Kanıt push |
|---|---|---|
| T49 | 16 Kas 16:44 | 16 Kas 17:48 |
| T50 | 16 Kas 18:27 | 16 Kas 18:30 |
| T51 | 16 Kas 19:05 | 16 Kas 19:09 |
| T52 | 16 Kas 20:19 | 16 Kas 20:23 |
| T55 | 16 Kas 22:28 | 16 Kas 22:32 |
| T56 | 28 Kas 14:48 | 28 Kas 14:58 |

İleriye dönük kilitler:
- Üretim kilidi: 16 Kasım, en geç 09:41'de push edildi.
- Teksas alan kilidi: 16 Kasım 17:50.
- Oklahoma/Kansas alan kilidi: 17 Kasım 08:44.

Üretim kilidi commit'i ilk kez 09:41'deki push'ta (`92df46c25`) görünüyor.

Kilitlerin hepsi puanlamada kullanılacak NASS kesin değerlerinden (Mayıs 2027) önce.

**Sınırlar:**
- Push zamanı, ön kayıt metninin sonuçtan önce var olduğunu kanıtlar. Verinin yerelde daha önce açılmadığını kanıtlamaz.
- GitHub olay listesi sınırlı süre ve sayıda tutuluyor. 1 Aralık'taki döküm (187 olay, 21 Eylül'e kadar) yerelde `output/audit/github-events-20261201.json` dosyasında. Public depoya konmaz; private `CottonLensAI-evidence` deposunda `audit-github-events-20261201` release'ine yüklendi.
- **Repo görünürlüğü (kullanıcı tarafından doğrulandı, 1 Aralık 2026).**
  - Depo 21 Eylül 2026'da private olarak oluşturuldu ve 17 Kasım 2026'da kamuya açıldı.
  - Olay listesindeki tek `PublicEvent`'in zamanı oluşturma anı; API geçmiş görünürlük değişikliklerini güvenilir biçimde göstermiyor.
  - Bu yüzden 17 Kasım öncesi ön kayıtlar (T39–T55) **kamuya açık değil, yalnızca GitHub sunucu zaman damgalıdır**. T56 ve CAL1 sonrası kayıtlar kamuya açık depoda.
  - Kullanılacak ifade: *Ön kayıtlar GitHub sunucu zaman damgalarıyla veriden önce kaydedildi; depo 17 Kasım 2026'da kamuya açıldı.*
- **T56'nın adı ve konumu.**
  - 17 Kasım planı yeni hipotez testlerini durdurmuş ve "T56" adıyla planlanan piyasa testini rafa kaldırmıştı.
  - 28 Kasım'da aynı adla farklı bir test çalıştırıldı.
  - Ön kaydı ve kanıtı 10 dakika arayla, T49 düzeltmesiyle aynı commit'te push edildi.
  - Bir hakem bunu soracaktır; makalede açıkça anlatılmalı.

## D. "15/15 ay-hedef" iddiası
3 hedef × 5 ay (Ağustos–Aralık) olarak okunduğunda doğru:
- **Teksas alanı 5/5:** Ağustos 15,6 → 12,2; Eylül–Aralık 14,5 → 8,4, 15,1 → 8,3, 14,3 → 7,6, 14,3 → 7,9.
- **Teksas üretimi 5/5** ve **ABD üretimi 5/5** (T56).

Ama bu betimsel bir sayı:
- **Anlamlılık:** yalnızca alan hücreleri ön kayıtlı testlerde anlamlı. Üretimdeki birleşik p'ler 0,071–0,078; tek başına p < 0,05 olan üretim hücresi yalnızca ikisi (TX Ekim, ABD Ağustos) ve bunlar çoklu karşılaştırma için düzeltilmedi.
- **Bağımsızlık:** Kasım ve Aralık alan hücreleri bağımsız değil (bölüm B2).
- **Dışarıda kalanlar:** Oklahoma+Kansas'ta Ağustos ayı hem alanda hem üretimde USDA'dan kötü.

E-postada "15/15" yerine birleşik ve ön kayıtlı sonuçlar verilmeli.

## %45 rakamı
%45, 14,6 → 8,0 standart MAPE'sinden geliyor. Bu ölçüt, T51 Amendment 1'de getirilen paydadan çıkıyor:
- İlk betik yüzde hatayı kesin değere değil USDA tahminine bölüyordu.
- Repodaki diğer bütün puanlayıcılar ve aynı betiğin üretim kısmı kesin değere bölüyor.
- Bu bir hata düzeltmesi, ama sonuç görüldükten sonra yapıldı.

Eski ölçütle sonuç 11,4 → 7,0, yani yaklaşık %39. İki ölçütte de p 0,0003–0,0005 ve karar değişmiyor. Rakam doğru, ama düzeltme geçmişiyle birlikte verilmeli.

## E. İletişimden önce düzeltilmesi gereken ifadeler
1. **Teksas keşif eyaleti.** p = 0,0003 gerçek zamanlı ve kayan pencereli bir gösterimdir. Ama sabitlenme hipotezi aynı 2012–2025 Teksas verisinden çıkarıldı. T49 ön kaydı bunu açıkça yazıyor ("not confirmation"). Makalenin özeti ve 3. bölümü ise "bütün ön kayıtlar veriden önce" izlenimi veriyor. Doğru çerçeve: *Teksas'ta gerçek zamanlı gösterim; bağımsız kanıt OK/KS (sınırda) ve 2026 ileri kilitleri.*
2. **OK/KS "doğruluyor" değil, "sınırda destekliyor".**
   - İlk sonuç p = 0,056 (kaldı) idi. Sonuç görüldükten sonra bir ayrıştırma hatası düzeltildi; QuickStats'in atladığı %0 satırları geri eklendi ve p 0,045'e indi. Düzeltme meşru ve belgelenmiş, ama kararı tersine çevirdi.
   - Kesim tarihi duyarlılığında p = 0,050.
   - Test leave-one-season-out, yani gerçek zamanlı değil.
   - 1 Ağustos OK/KS alan testi (T56 A2) başarısız (p = 0,33).
3. **T56 ölçeklendirme mekanizması kendi kuralını geçmedi.** Ön kayıt, "kuru tarım verim oranıyla ölçeklenen düzeltme, ölçeksiz alan düzeltmesinden iyi olmalı" koşulunu koymuştu. Erken aylarda ölçeksiz düzeltme daha iyi: TX 12,98'e karşı 13,29; ABD 5,52'ye karşı 5,66. Teksas ve ABD'de kazancı ölçekleme değil, alan düzeltmesinin kendisi sağlıyor. Ölçekleme bu iki hedefte yalnızca Aralık'ta işe yarıyor. Oklahoma+Kansas'ta ise erken aylarda birleşik olarak ölçekleme biraz daha iyi: 19,51'e karşı 19,64. Makale özeti bunun tersini ima ediyor.
4. **Tek hücre p değerleri özetten çıkmalı.** "1 Aug US p = 0.024" 15 hücreden seçilmiş, düzeltilmemiş bir değer. Özette yalnızca ön kayıtlı birleşik p'ler (0,071 / 0,078) kalmalı.
5. Makale başlığındaki `claude/hls-move3` dalı ve PR #78 bağlantıları eski; `main`'e çevrilmeli.

## F. Dokunulmayanlar
- Kanıt dosyaları değiştirilmedi.
- Yeni hipotez testi yapılmadı.
- Monitör ve kilitler olduğu gibi duruyor.

## G. Uygulanan düzeltmeler (1 Aralık 2026, 2. aşama)
E bölümündeki maddeler ile 6. ve 7. maddeler şu dosyalarda uygulandı:
- `docs/paper/WORKING_PAPER.md`
- `README.md`
- `docs/README.md`
- `docs/portfolio/cottonlens-sunum.html` (canlı site)
- `docs/portfolio/cotton-usda-research.html`
- `docs/portfolio/cottonlens-mulakat.html`

Bu dosyalarda yapılan değişiklikler:
- "%45" ve "15/15" ifadeleri kaldırıldı, yerlerine mutlak sayılar yazıldı.
- Teksas "keşif eyaleti, bağımsız test değil" olarak tanımlandı.
- Oklahoma/Kansas sonucu "sınırda destek" olarak yazıldı.
- T56'nın kendi kuralında başarısız olduğu belirtildi.
- "1 Aug US p = 0.024" özetten çıkarıldı.
- USDA'nın Kasım ve Aralık Teksas alanının aynı olduğu notu eklendi.
- Görünürlük ifadesi düzeltildi: "Ön kayıtlar GitHub sunucu zaman damgalarıyla veriden önce kaydedildi; depo 17 Kasım 2026'da kamuya açıldı."

Kalanlar:
- `docs/research_package/` belgeleri ve deney kaydı (`CROP_NOWCAST_TRIALS.md`) eski ifadeleri koruyor. Bunlar tarihsel kayıt; iletişimde makale ve site esas alınmalı.
- Canlı site, sayfanın yeniden yayımlanmasıyla güncellenir.
