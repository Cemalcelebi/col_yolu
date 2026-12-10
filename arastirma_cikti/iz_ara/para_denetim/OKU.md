# Para hesabı (Ç393) denetim kodları — ana modelin kısa kodları (10 Aralık 2026)

Girdi: <scratchpad> (SCR) altındaki hazır dosyalar; hiçbiri repoya veri yazmaz. Çalıştırma: `python -I <dosya> <scratchpad>`;
`denet4.py`, `goster.py`, `bayat.py`, `temiz_kos.py` için `cd arastirma_cikti/iz_ara && SCR=<scratchpad> IA_SCR=<scratchpad>/iz_ara python -I para_denetim/<dosya>`.

- denet.py: para kuralının iş tanımından bağımsız ikinci yazımı (V0 / V1 / V2; rastgele sıra).
- denet2.py: rapor sayılarının satır dosyasından yeniden üretimi + alt modelin işlem günlüğünün yeniden oynatılması.
- denet3.py: 500 tohumla dağılım karşılaştırması.
- denet4.py: aynı aday sırasıyla iki hesabın eşitliği (36 koşu; fark 0).
- goster.py: işlem aritmetiği (kârlı / zararlı pay, ortalama, süre), 2024'te bir yuvanın işlem zinciri, COLL işlemleri.
- bayat.py: 'yeni alt bant teması olmadan yeniden giriş' (bayat) işlemlerinin sayımı; temiz işlem dosyasını scratch'e yazar.
- temiz_kos.py: para hesabı eski ve temiz işlem kümesiyle yan yana (V1; 200 sıra).
- fark.py: eşe göre fark (Ç386 birincil ölçüsü) hepsi / temiz / bayat.
