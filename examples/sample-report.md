# ASAYTECH Emlak Kısa Listesi

**KURGUSAL VERİ İÇERİR — gerçek ilan olarak kullanma.**

Değerlendirme tarihi: 2026-12-24
Veriler yalnızca girilen kayıt ve kaynaklara dayanır; gerçek ilan doğrulaması yapılmaz. Her koşulu, müsaitliği ve maliyeti karar vermeden önce doğrula.
Bu çıktı yatırım, değerleme veya hukuki tavsiye değildir; ücretler ve depozito bütçeye otomatik dahil değildir.

Uygun: 2 | Doğrulama gerekli: 2 | Uygun değil: 2

## Kriterler

- city: Bursa
- districts: \["Nilüfer"\]
- transaction: rent
- kinds: \["apartment"\]
- max\_price\_try: 25000
- budget\_mode: rent\_plus\_maintenance
- min\_rooms: 3
- min\_area\_m2: 80
- required\_features: \["elevator"\]
- preferred\_features: \["balcony"\]
- max\_age\_days: 7

## SYN\-01 — Uygun
Tercih eşleşmesi: 1

| Koşul | Sonuç | Gözlem | Kaynak | Tarih |
|---|---|---|---|---|
| İl (Bursa) | uygun | Bursa | synthetic:fictional\-record\-1 | 2026\-12\-22 |
| İşlem türü (rent) | uygun | rent | synthetic:fictional\-record\-1 | 2026\-12\-22 |
| İlçe (\["Nilüfer"\]) | uygun | Nilüfer | synthetic:fictional\-record\-1 | 2026\-12\-22 |
| Konut türü (\["apartment"\]) | uygun | apartment | synthetic:fictional\-record\-1 | 2026\-12\-22 |
| Müsaitlik (true) | uygun | true | synthetic:fictional\-record\-1 | 2026\-12\-22 |
| İlan bedeli (TL) (\{"max": 25000\}) | uygun | 21000 | synthetic:fictional\-record\-1 | 2026\-12\-22 |
| Kira + aidat (TL) (\{"max": 25000\}) | uygun | 22500 | \["synthetic:fictional\-record\-1", "synthetic:fictional\-record\-1"\] | \["2026\-12\-22", "2026\-12\-22"\] |
| Oda sayısı (\{"min": 3\}) | uygun | 3 | synthetic:fictional\-record\-1 | 2026\-12\-22 |
| Alan (m²) (\{"min": 80\}) | uygun | 92 | synthetic:fictional\-record\-1 | 2026\-12\-22 |
| Asansör (true) | uygun | true | synthetic:fictional\-record\-1 | 2026\-12\-22 |
| Balkon (true) | uygun | true | synthetic:fictional\-record\-1 | 2026\-12\-22 |

## SYN\-02 — Uygun
Tercih eşleşmesi: 0

| Koşul | Sonuç | Gözlem | Kaynak | Tarih |
|---|---|---|---|---|
| İl (Bursa) | uygun | Bursa | synthetic:fictional\-record\-2 | 2026\-12\-22 |
| İşlem türü (rent) | uygun | rent | synthetic:fictional\-record\-2 | 2026\-12\-22 |
| İlçe (\["Nilüfer"\]) | uygun | Nilüfer | synthetic:fictional\-record\-2 | 2026\-12\-22 |
| Konut türü (\["apartment"\]) | uygun | apartment | synthetic:fictional\-record\-2 | 2026\-12\-22 |
| Müsaitlik (true) | uygun | true | synthetic:fictional\-record\-2 | 2026\-12\-22 |
| İlan bedeli (TL) (\{"max": 25000\}) | uygun | 17500 | synthetic:fictional\-record\-2 | 2026\-12\-22 |
| Kira + aidat (TL) (\{"max": 25000\}) | uygun | 19000 | \["synthetic:fictional\-record\-2", "synthetic:fictional\-record\-2"\] | \["2026\-12\-22", "2026\-12\-22"\] |
| Oda sayısı (\{"min": 3\}) | uygun | 3 | synthetic:fictional\-record\-2 | 2026\-12\-22 |
| Alan (m²) (\{"min": 80\}) | uygun | 92 | synthetic:fictional\-record\-2 | 2026\-12\-22 |
| Asansör (true) | uygun | true | synthetic:fictional\-record\-2 | 2026\-12\-22 |
| Balkon (true) | uygun değil | false | synthetic:fictional\-record\-2 | 2026\-12\-22 |

## SYN\-04 — Doğrulama gerekli
Tercih eşleşmesi: 1

| Koşul | Sonuç | Gözlem | Kaynak | Tarih |
|---|---|---|---|---|
| İl (Bursa) | uygun | Bursa | synthetic:fictional\-record\-4 | 2026\-12\-22 |
| İşlem türü (rent) | uygun | rent | synthetic:fictional\-record\-4 | 2026\-12\-22 |
| İlçe (\["Nilüfer"\]) | uygun | Nilüfer | synthetic:fictional\-record\-4 | 2026\-12\-22 |
| Konut türü (\["apartment"\]) | uygun | apartment | synthetic:fictional\-record\-4 | 2026\-12\-22 |
| Müsaitlik (true) | güncel değil | true | synthetic:fictional\-record\-4 | 2026\-12\-03 |
| İlan bedeli (TL) (\{"max": 25000\}) | uygun | 19000 | synthetic:fictional\-record\-4 | 2026\-12\-22 |
| Kira + aidat (TL) (\{"max": 25000\}) | uygun | 19900 | \["synthetic:fictional\-record\-4", "synthetic:fictional\-record\-4"\] | \["2026\-12\-22", "2026\-12\-22"\] |
| Oda sayısı (\{"min": 3\}) | uygun | 3 | synthetic:fictional\-record\-4 | 2026\-12\-22 |
| Alan (m²) (\{"min": 80\}) | uygun | 92 | synthetic:fictional\-record\-4 | 2026\-12\-22 |
| Asansör (true) | uygun | true | synthetic:fictional\-record\-4 | 2026\-12\-22 |
| Balkon (true) | uygun | true | synthetic:fictional\-record\-4 | 2026\-12\-22 |

## SYN\-05 — Doğrulama gerekli
Tercih eşleşmesi: 1

| Koşul | Sonuç | Gözlem | Kaynak | Tarih |
|---|---|---|---|---|
| İl (Bursa) | uygun | Bursa | synthetic:fictional\-record\-5 | 2026\-12\-22 |
| İşlem türü (rent) | uygun | rent | synthetic:fictional\-record\-5 | 2026\-12\-22 |
| İlçe (\["Nilüfer"\]) | uygun | Nilüfer | synthetic:fictional\-record\-5 | 2026\-12\-22 |
| Konut türü (\["apartment"\]) | uygun | apartment | synthetic:fictional\-record\-5 | 2026\-12\-22 |
| Müsaitlik (true) | uygun | true | synthetic:fictional\-record\-5 | 2026\-12\-22 |
| İlan bedeli (TL) (\{"max": 25000\}) | uygun | 22000 | synthetic:fictional\-record\-5 | 2026\-12\-22 |
| Kira + aidat (TL) (\{"max": 25000\}) | uygun | 22500 | \["synthetic:fictional\-record\-5", "synthetic:fictional\-record\-5"\] | \["2026\-12\-22", "2026\-12\-22"\] |
| Oda sayısı (\{"min": 3\}) | uygun | 3 | synthetic:fictional\-record\-5 | 2026\-12\-22 |
| Alan (m²) (\{"min": 80\}) | uygun | 92 | synthetic:fictional\-record\-5 | 2026\-12\-22 |
| Asansör (true) | bilinmiyor | — | — | — |
| Balkon (true) | uygun | true | synthetic:fictional\-record\-5 | 2026\-12\-22 |

## SYN\-03 — Uygun değil
Tercih eşleşmesi: 1

| Koşul | Sonuç | Gözlem | Kaynak | Tarih |
|---|---|---|---|---|
| İl (Bursa) | uygun | Bursa | synthetic:fictional\-record\-3 | 2026\-12\-22 |
| İşlem türü (rent) | uygun | rent | synthetic:fictional\-record\-3 | 2026\-12\-22 |
| İlçe (\["Nilüfer"\]) | uygun | Nilüfer | synthetic:fictional\-record\-3 | 2026\-12\-22 |
| Konut türü (\["apartment"\]) | uygun | apartment | synthetic:fictional\-record\-3 | 2026\-12\-22 |
| Müsaitlik (true) | uygun | true | synthetic:fictional\-record\-3 | 2026\-12\-22 |
| İlan bedeli (TL) (\{"max": 25000\}) | uygun | 24000 | synthetic:fictional\-record\-3 | 2026\-12\-22 |
| Kira + aidat (TL) (\{"max": 25000\}) | uygun değil | 26000 | \["synthetic:fictional\-record\-3", "synthetic:fictional\-record\-3"\] | \["2026\-12\-22", "2026\-12\-22"\] |
| Oda sayısı (\{"min": 3\}) | uygun | 3 | synthetic:fictional\-record\-3 | 2026\-12\-22 |
| Alan (m²) (\{"min": 80\}) | uygun | 92 | synthetic:fictional\-record\-3 | 2026\-12\-22 |
| Asansör (true) | uygun | true | synthetic:fictional\-record\-3 | 2026\-12\-22 |
| Balkon (true) | uygun | true | synthetic:fictional\-record\-3 | 2026\-12\-22 |

## SYN\-06 — Uygun değil
Tercih eşleşmesi: 1

| Koşul | Sonuç | Gözlem | Kaynak | Tarih |
|---|---|---|---|---|
| İl (Bursa) | uygun değil | İzmir | synthetic:fictional\-record\-6 | 2026\-12\-22 |
| İşlem türü (rent) | uygun | rent | synthetic:fictional\-record\-6 | 2026\-12\-22 |
| İlçe (\["Nilüfer"\]) | uygun değil | Konak | synthetic:fictional\-record\-6 | 2026\-12\-22 |
| Konut türü (\["apartment"\]) | uygun | apartment | synthetic:fictional\-record\-6 | 2026\-12\-22 |
| Müsaitlik (true) | uygun | true | synthetic:fictional\-record\-6 | 2026\-12\-22 |
| İlan bedeli (TL) (\{"max": 25000\}) | uygun | 14000 | synthetic:fictional\-record\-6 | 2026\-12\-22 |
| Kira + aidat (TL) (\{"max": 25000\}) | uygun | 14800 | \["synthetic:fictional\-record\-6", "synthetic:fictional\-record\-6"\] | \["2026\-12\-22", "2026\-12\-22"\] |
| Oda sayısı (\{"min": 3\}) | uygun | 3 | synthetic:fictional\-record\-6 | 2026\-12\-22 |
| Alan (m²) (\{"min": 80\}) | uygun | 92 | synthetic:fictional\-record\-6 | 2026\-12\-22 |
| Asansör (true) | uygun | true | synthetic:fictional\-record\-6 | 2026\-12\-22 |
| Balkon (true) | uygun | true | synthetic:fictional\-record\-6 | 2026\-12\-22 |

Sıralama: yalnızca tüm zorunlu koşulları geçenler; taze tercih eşleşmesi, düşük karşılaştırılabilir bedel, ilan kimliği.
Temas kurma, randevu veya ödeme otomatik yapılmaz.
