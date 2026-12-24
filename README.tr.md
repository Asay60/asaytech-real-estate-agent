# ASAYTECH Emlak Kısa Listesi

Türkiye'de kiralık/satılık konut aramalarında kanıta dayalı listeleme. **v0.1 yerel karar destek prototipi**; bağımlılık, API anahtarı, ücretli çağrı, ilan sitesi kazıma veya otomatik yapay zekâ modeli gerektirmez. Hermes/Codex ajan talimatı bulunmaktadır. [İngilizce README](README.md) | [Kurgusal rapor](examples/sample-report.md)

## Ücretsiz demo

Python 3.11 ve üzeri.
```powershell
python -X utf8 estate.py examples/synthetic-listings.json --as-of 2026-12-24 --lang tr --out demo-tr
python -X utf8 -m unittest discover -s tests -v
```
Rapor: shortlist.json ve shortlist.md. Örnek kayıt, bedeller ve müsaitlikler tamamen kurgusaldır; piyasa fiyatı veya gerçek ilan değildir. Sabit tarih tekrarlanabilir demo sağlar.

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
