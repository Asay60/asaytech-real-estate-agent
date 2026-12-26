# ASAYTECH Emlak Kısa Listesi

Türkiye'de kiralık ve satılık konut aramalarında kanıta dayalı listeleme. **v0.2 yerel karar destek aracı**, Python standart kütüphanesiyle çevrimdışı ve deterministik çalışır. Hermes/Codex ajan talimatı bulunmaktadır. [İngilizce README](README.md) | [Kurgusal rapor](examples/sample-report.md)

## Ücretsiz demo

Python 3.11 ve üzeri. Komutları depo dizininden çalıştırın.
```powershell
python -X utf8 estate.py --demo --lang tr --out demo-tr
python -X utf8 estate.py --demo --lang en --out demo-en
python -X utf8 -m unittest discover -s tests -v
```

Demo, depodaki `SYN-*` kayıtlarını ve sabit `2026-12-24` değerlendirme tarihini kullanır. Tarihler, bedeller ve müsaitlikler kurgusaldır. Her durumda iki kayıt ve kuyrukta iki doğrulama adımı bulunur. `SYN-04` kaydının müsaitlik gözlemi güncel değildir. `SYN-05` kaydında asansör kanıtı eksiktir. Her çalıştırmada yeni bir çıktı dizini seçin. Komut mevcut bir yolu kabul etmez.

## CSV çıktıları

Demo `shortlist.json`, `shortlist.md`, `shortlist.csv` ve `verification-queue.csv` dosyalarını üretir. Bir JSON dosyası verildiğinde iki CSV çıktısı için `--csv` seçeneğini ekleyin. Varsayılan çıktılar JSON ve Markdown'dır. JSON raporunun şeması ve `version` değeri korunur. Girdi dosyasıyla çalışırken `--as-of` verilmezse yerel tarih kullanılır.

- `shortlist.csv`, tüm ilan kimliklerini rapordaki sırayla listeler. Durum sütununda `eligible` (uygun), `verify` (doğrulama gerekli) veya `rejected` (uygun değil) yer alır. Koşul özetleri seçilen dilde gösterilir, tercihler ayrı işaretlenir ve `verify` kayıtları için sonraki adım yazılır. Zorunlu bir koşul güncel kanıtla karşılanmıyorsa kayıt `rejected` olur.
- `verification-queue.csv`, `verify` durumundaki her eksik veya eski zorunlu gözlem için bir satır içerir. Kira ve aidat birlikte değerlendiriliyorsa hangi kalemin doğrulanacağı belirtilir. Varsa kaynak, gözlem tarihi ve gün cinsinden veri yaşı gösterilir. Her satırda ilgili alan için doğrulama adımı yer alır. İsteğe bağlı tercihler kuyruğa girmez.
- İlan bedeli ile kiralık konutun aidatı için ayrı güncellik sütunları vardır. Tutarlar yalnızca güncel gözleme dayanıyorsa gösterilir. Aidatın sıfır olduğu kaydedildiyse `0` yazılır. Karşılaştırılabilir TL tutarı için işlem türünün güncel ve kriterle uyumlu olması gerekir. `budget_mode` seçimine göre ilan bedeli veya güncel kira ile güncel aidatın toplamı kullanılır. Tutar boşsa gösterilecek güncel ve uygulanabilir bir değer yoktur.
- CSV dosyaları konum değerlerini ve kaynak metinlerini içermez. `synthetic-4` gibi kaynak kodları bir çalıştırmada iki CSV için ortaktır. Özgün kaynağı bulmak için `shortlist.json` içinde ilan kimliğini ve gözlem alanını kullanın. Kurgusal satırlar seçilen dilde etiketlenir.
- Dosyalar virgülle ayrılır ve BOM içeren UTF-8 kodlaması kullanır. Baştaki sıfırları ve sayıya benzeyen kimlikleri korumak için ilan kimliği sütununu metin olarak içe aktarın. Tireyle başlayan kimlikler dahil, formül olarak yorumlanabilecek metnin başına kesme işareti eklenir. Denetim karakterleri boşluğa çevrilir.

## Nasıl çalışır?

- Açık kriter belirle: il, ilçe, kiralık/satılık, maksimum TL bedeli, asgari oda ve alan, gerekli fiziksel özellikler, veri yaşı.
- Her alanı değer, kaynak ve tarih ile kaydet. Bilinmeyen null ya da alan yokluğu; false olumsuz kanıt. Kaynak verilen atıftır, bağımsız doğrulama değildir.
- Tüm şartları sağlayanlar Uygun; güncel olumsuz eşleşme yok fakat belirsiz/eski veri varsa Doğrulama gerekli; güncel kanıtla şartı karşılamıyorsa Uygun değil.
- Yalnızca uygun kayıtlar sırasıyla doğrulanmış tercih eşleşmesi (çok), karşılaştırılabilir fiyat (az), ilan kimliği ile sıralanır. Diğer gruplar kimlikle listelenir.
- Rapor her koşul için kaynak ve tarihi gösterir.

## Veri ve sınırlar

Ayrıntılı şema [English README](README.md#input-contract) ve examples/synthetic-listings.json. Zorunlu kriterler city, transaction (rent/sale), max_price_try, max_age_days. İsteğe bağlı districts, kinds, min_rooms, min_area_m2, required_features, preferred_features, budget_mode. Konut türleri apartment, house, studio. Fiziksel özellikler elevator, balcony, parking, step_free_access, storage. Kayıtlar id ve fields içerir; her alan value, source ve observed_on anahtarları taşır.

Bütçe varsayılan olarak ilan bedelidir; aylık kira + aidat için rent_plus_maintenance seçilir. Depozito, komisyon, vergi, fatura dahil değildir. Oda (ör. 2+1) ve net/brüt alanı aynı tanıma göre manuel gir; otomatik dönüşüm yok. Veri yaşı sınır günü dahil, ileri tarih hata verir.

Kişisel veri, açık adres, telefon, kimlik, etnik köken, din, cinsiyet ve diğer korunan özelliklere göre filtreleme yapılmaz. Bölge ve fiziksel erişilebilirlik gibi mülk şartlarını kullanıcı seçer. Deprem güvenliği, tapu, hukuki durum, piyasa değeri veya getiri doğrulanmaz. Herhangi bir harici mesaj, teklif veya ödeme otomatik yapılmaz.

## Kaynak

[Awesome LLM Apps AI Real Estate Agent Team](https://github.com/Shubhamsaboo/awesome-llm-apps/tree/4e7cb56c5d241f000c744a4cbb7246666c8b5f09/advanced_ai_agents/multi_agent_apps/agent_teams/ai_real_estate_agent_team) yapısından esinlenmiş özgün ASAYTECH uygulamasıdır. Orijinal kaynak Agno/Firecrawl/Streamlit ve Gemini veya Ollama kullanır; bu uygulama bunları kullanmaz. [NOTICE](NOTICE), [LICENSE](LICENSE).
