
# ---------------------------------------------------------------- K9 fon islem defteri (v1.3): KAP portfoy dagilim raporlari
FI_TASFIYE_RE = r"^\s*(TERA|PUSULA|HEDEF|ATLAS|A1|PARDUS|BULLS)( CAP[İI]TAL)?( PORTF.*)?\s*$"   # v1.6: sirket adinin tamami (alt dizgi degil)
FI_FON_SIRKET = ("TERA PORTF", "PUSULA PORTF", "HEDEF PORTF", "ATLAS PORTF", "A1 CAPITAL PORTF", "A1 PORTF", "PARDUS PORTF", "BULLS PORTF")
_FI_KAP = "https://www.kap.org.tr"


def _fi_kap_oturum():
    import requests
    s = requests.Session()
    s.headers.update({"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36",
                      "Accept": "application/json, text/plain, */*", "Content-Type": "application/json;charset=UTF-8",
                      "Origin": _FI_KAP, "Referer": _FI_KAP + "/tr/bildirim-sorgu"})
    try:
        s.get(_FI_KAP + "/tr/bildirim-sorgu", timeout=30)
    except Exception as ex:
        filog.warning("KAP acilis sayfasi: %s", ex)
    return s


def _fi_kap_istek(s, yontem: str, url: str, deneme: int = 4, **kw):
    """KAP istegi; 403/429/5xx ve ag hatasinda artan beklemeyle tekrar. Basarisizsa None."""
    for i in range(deneme):
        try:
            r = s.request(yontem, url, timeout=60, **kw)
            if r.status_code == 200:
                return r
            filog.warning("KAP %s %s -> HTTP %s (deneme %d)", yontem, url[-60:], r.status_code, i + 1)
            if r.status_code == 404:
                return None
        except Exception as ex:
            filog.warning("KAP %s %s -> %s (deneme %d)", yontem, url[-60:], str(ex)[:100], i + 1)
            r = None
        time.sleep((20 if r is not None and r.status_code == 429 else 3) * (i + 1))   # 429: KAP hiz siniri, uzun bekle
    return None


FI_K9_SURUM = "v1.5"   # ayristirici surumu: degisirse eski raporlar (metni varsa) yeniden ayristirilir
FI_K9_HARIC = ("PARA PİYASASI", "PARA PIYASASI", "BORÇLANMA ARAÇLARI", "KISA VADELİ", "ALTIN", "GÜMÜŞ", "KIYMETLİ MADEN", "EUROBOND",
               "DÖVİZ", "KİRA SERTİFİKA", "FON SEPETİ", "GİRİŞİM SERMAYESİ", "GAYRİMENKUL", "LİKİT")   # BIST hissesi tasimayan fon turleri


def fi_k9_liste(A: FIAyar) -> pd.DataFrame:
    """KAP 'Portfoy Dagilim Raporu' listesi (butun fonlar). v1.5: konu suzgeciyle haftalik sorgu; 2000 kayit sinirina carpan
    aralik ikiye bolunur (v1.3 gun gun konusuz sorguda 13 ceyrek basi gunu sinira takiliyor, ayin 15'inden sonra yayimlanan
    raporlar hic taranmiyordu). Kaldigi yerden devam eder; liste.csv birlesik yazilir."""
    import json
    os.makedirs(A.kapfon, exist_ok=True)
    yol = os.path.join(A.kapfon, "liste.csv"); yol_h = os.path.join(A.kapfon, "liste_haftalar.txt")
    L = pd.read_csv(yol) if os.path.exists(yol) else pd.DataFrame()
    bitti = set(open(yol_h).read().split()) if os.path.exists(yol_h) else set()
    son = pd.Timestamp(A.kapfon_bit)
    haftalar = [b for b in pd.date_range(A.kapfon_bas, son, freq="7D")]
    s = _fi_kap_oturum(); t0 = time.time()

    def sorgu(a: pd.Timestamp, b: pd.Timestamp) -> List[Dict[str, Any]]:
        r = _fi_kap_istek(s, "POST", _FI_KAP + "/tr/api/disclosure/funds/byCriteria", deneme=6,
                          data=json.dumps({"fromDate": str(a.date()), "toDate": str(b.date()), "mkkMemberOidList": [],
                                           "subjectList": [A.kapfon_konu]}))
        if r is None:
            raise RuntimeError(f"KAP liste {a.date()}..{b.date()} alinamadi")
        J = r.json(); time.sleep(A.kapfon_bekle)
        if len(J) >= 2000:
            if a == b:
                raise RuntimeError(f"KAP liste {a.date()}: tek gunde 2000 rapor, sinir asilamiyor")
            m = a + pd.Timedelta(days=int((b - a).days // 2))
            return sorgu(a, m) + sorgu(m + pd.Timedelta(days=1), b)
        return J

    for no, bas in enumerate(haftalar, 1):
        bit = min(bas + pd.Timedelta(days=6), son)
        anahtar = f"{bas.date()}_{bit.date()}"
        if anahtar in bitti and bit < son - pd.Timedelta(days=45):   # son 45 gun her calistirmada yeniden (gec raporlar)
            continue
        try:
            J = sorgu(bas, bit)
        except Exception as ex:
            filog.error("%s; sonraki calistirmada tekrar denenecek", ex); continue
        yeni = [{"yayin": j.get("publishDate"), "fon": j.get("fundCode"), "unvan": j.get("kapTitle"),
                 "indeks": j.get("disclosureIndex"), "yil": j.get("year"), "donem": j.get("period"), "ek": j.get("attachmentCount"),
                 "duzeltme": j.get("modifyStatus"), "kural": j.get("ruleType")}
                for j in J if (j.get("subject") or "").strip() == "Portföy Dağılım Raporu"]
        if yeni:
            L = pd.concat([L, pd.DataFrame(yeni)], ignore_index=True).drop_duplicates("indeks", keep="last")
        bitti.add(anahtar)
        if no % 20 == 0 or no == len(haftalar):
            L.to_csv(yol, index=False)
            with open(yol_h, "w") as f:
                f.write("\n".join(sorted(bitti)))
            filog.info("KAP liste %d/%d hafta, %d rapor, %.0f sn", no, len(haftalar), len(L), time.time() - t0)
    L.to_csv(yol, index=False)
    return L


def _fi_muaf(metin: str) -> bool:
    """Nitelikli yatirimciya satilan fonun 'portfoy dagilim raporu hazirlama yukumlulugunden muaftir' bildirimi (satir kirilmasi olabilir)."""
    return "yükümlülüğünden muaf" in _fi_re.sub(r"\s+", " ", metin[:5000])


def fi_k9_secim(L: pd.DataFrame) -> pd.DataFrame:
    """Indirilecek raporlar: BIST hissesi tasiyabilecek fon turleri (FI_K9_HARIC disi); ayni fon-donemin yalniz son (duzeltilmis) raporu."""
    u = L.unvan.astype(str).str.upper()
    H = L[~u.apply(lambda x: any(k in x for k in FI_K9_HARIC))].copy()
    if "kural" in H:                                                   # tasfiyedeki fonlarin haftalik raporlari (aylik seriye girmez)
        H = H[~H.kural.fillna("").astype(str).str.contains("Hafta")]
    H["indeks"] = H.indeks.astype(int)
    H = H.sort_values("indeks").groupby(["fon", "yil", "donem"], as_index=False).tail(1)
    # indirme sirasi (KAP hiz siniri ~1 rapor/sn; yarida kalirsa eldeki fonlarin butun donemleri tam olsun): hedef sirketler,
    # hisse senedi fonlari, degisken/katilim/endeks, digerleri; her grupta fon fon
    uu = H.unvan.astype(str).str.upper()
    H["_oncelik"] = np.select([uu.str.contains("|".join(FI_FON_SIRKET)), uu.str.contains("HİSSE SENEDİ"),
                               uu.str.contains("DEĞİŞKEN|KATILIM|ENDEKS|ÇOKLU VARLIK")], [0, 1, 2], 3)
    return H.sort_values(["_oncelik", "fon", "indeks"]).drop(columns="_oncelik")


def _fi_metne(pdf: bytes, hedef_txt: str) -> int:
    """PDF baytlari -> duzen korumali metin dosyasi. Donus: karakter sayisi (0 = metin cikmadi)."""
    import subprocess, tempfile
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
        f.write(pdf); gecici = f.name
    try:
        t = subprocess.run(["pdftotext", "-layout", gecici, "-"], capture_output=True, timeout=120).stdout.decode("utf-8", "replace")
    except Exception:
        try:
            from pypdf import PdfReader
            t = "\n".join((p.extract_text(extraction_mode="layout") or "") for p in PdfReader(gecici).pages)
        except Exception:
            t = ""
    finally:
        os.unlink(gecici)
    with open(hedef_txt, "w", encoding="utf-8") as f:
        f.write(t)
    return len(t.strip())


def fi_k9_indir(L: pd.DataFrame, A: FIAyar) -> pd.DataFrame:
    """Secilen raporlari indirir ve metne cevirir (PDF tutulmaz; metin cikmayan PDF 'pdf/' altinda saklanir).
    Rapor sayfasindaki ekler; eki olmayan raporda bildirimin kendi PDF'i (BildirimPdf). Nitelikli yatirimciya satilan fonlarin
    'portfoy dagilim raporu hazirlama yukumlulugunden muaftir' bildirimi durum='muaf' yazilir.
    ekler.csv: indeks, dosya (metin yolu, ; ile birden fazla), durum (ok / muaf / bos / hata). Kaldigi yerden devam eder."""
    import re, threading
    from concurrent.futures import ThreadPoolExecutor, as_completed
    kt = os.path.join(A.kapfon, "txt"); kp = os.path.join(A.kapfon, "pdf")
    os.makedirs(kt, exist_ok=True); os.makedirs(kp, exist_ok=True)
    yol = os.path.join(A.kapfon, "ekler.csv")
    E = fi_k9_ekler_oku(A)
    tamam = set(E[E.durum.isin(["ok", "muaf", "bos"])].indeks.astype(int))
    H = fi_k9_secim(L); H = H[~H.indeks.isin(tamam)]
    yerel = threading.local(); kilit = threading.Lock(); sonuc: List[Dict[str, Any]] = []; t0 = time.time()

    def oturum():
        if not hasattr(yerel, "s"):
            yerel.s = _fi_kap_oturum()
        return yerel.s

    def bir(row) -> Dict[str, Any]:
        s = oturum(); ind = int(row.indeks)
        r = _fi_kap_istek(s, "GET", f"{_FI_KAP}/tr/Bildirim/{ind}", deneme=6); time.sleep(A.kapfon_bekle)
        if r is None:
            return {"indeks": ind, "dosya": "", "durum": "hata"}
        linkler = sorted(set(re.findall(r"https://www\.kap\.org\.tr/tr/api/file/download/[0-9a-f]+", r.text)))
        if not linkler:
            linkler = [f"{_FI_KAP}/tr/api/BildirimPdf/{ind}"]
        dosyalar, muaf = [], False
        for k, u in enumerate(linkler):
            d = _fi_kap_istek(s, "GET", u, deneme=6); time.sleep(A.kapfon_bekle)
            if d is None:
                return {"indeks": ind, "dosya": "", "durum": "hata"}
            b = d.content; i = b.find(b"%PDF"); b = b[i:] if i >= 0 else b
            txt = os.path.join(kt, f"{ind}__{row.fon}_{int(row.yil)}_{int(row.donem)}_{k}.txt")
            n = _fi_metne(b, txt)
            if n < 200:
                with open(os.path.join(kp, os.path.basename(txt)[:-4] + ".pdf"), "wb") as f:
                    f.write(b)
            with open(txt, encoding="utf-8") as f:
                muaf |= _fi_muaf(f.read())
            dosyalar.append(os.path.relpath(txt, A.kapfon))           # goreli yol: klasor tasinabilir (Drive, Colab, paket)
        durum = "muaf" if muaf else ("ok" if dosyalar else "bos")
        return {"indeks": ind, "dosya": ";".join(dosyalar), "durum": durum}

    with ThreadPoolExecutor(max_workers=A.kapfon_is) as ex:
        isler = [ex.submit(bir, row) for row in H.itertuples(index=False)]
        for no, f in enumerate(as_completed(isler), 1):
            try:
                x = f.result()
            except Exception as hata:
                filog.warning("KAP ek: %s", str(hata)[:150]); continue
            with kilit:
                sonuc.append(x)
                if no % 100 == 0 or no == len(isler):
                    E = pd.concat([E, pd.DataFrame(sonuc)], ignore_index=True).drop_duplicates("indeks", keep="last"); sonuc = []
                    E.to_csv(yol, index=False)
                    filog.info("KAP ek %d/%d rapor, %.0f sn", no, len(isler), time.time() - t0)
    if sonuc:
        E = pd.concat([E, pd.DataFrame(sonuc)], ignore_index=True).drop_duplicates("indeks", keep="last")
    E.to_csv(yol, index=False)
    return E


def fi_k9_ekler_oku(A: FIAyar) -> pd.DataFrame:
    """ekler.csv'yi okur; v1.3 bicimini (PDF yolu) cevirir; mutlak yollari A.kapfon'a goreli yapar (klasor tasinabilir olsun)."""
    yol = os.path.join(A.kapfon, "ekler.csv")
    E = pd.read_csv(yol) if os.path.exists(yol) else pd.DataFrame(columns=["indeks", "dosya", "durum"])
    if len(E) and "durum" not in E.columns:   # v1.3 ekler.csv (PDF yolu) -> v1.5 (metin yolu); eski PDF'ler bir kez metne cevrilir
        E = _fi_k9_eski_ekler(E, os.path.join(A.kapfon, "txt"))
    E["dosya"] = E.dosya.fillna("").astype(str).map(
        lambda s: ";".join(os.path.join("txt", os.path.basename(d)) for d in s.split(";") if d))
    return E


def _fi_k9_yol(d: str, A: FIAyar) -> str:
    """ekler.csv'deki metin yolu (goreli 'txt/...' ya da eski mutlak yol) -> mevcut dosya."""
    for aday in (d, os.path.join(A.kapfon, d), os.path.join(A.kapfon, "txt", os.path.basename(d))):
        if os.path.exists(aday):
            return aday
    raise FileNotFoundError(f"rapor metni yok: {d}")


def _fi_k9_eski_ekler(E: pd.DataFrame, kt: str) -> pd.DataFrame:
    """v1.3 ekler.csv'yi (indeks, PDF yolu) v1.5 bicimine cevirir. Eki olmayan eski kayitlar 'hata' sayilir -> yeniden indirilir."""
    sat = []
    for ind, g in E.groupby(E.indeks.astype(int)):
        yollar = [p for p in g.dosya.dropna().astype(str) if p and os.path.exists(p)]
        txtler = []
        for k, p in enumerate(yollar):
            with open(p, "rb") as f:
                b = f.read()
            txt = os.path.join(kt, f"{ind}__eski_{k}.txt")
            if _fi_metne(b, txt) >= 200:
                txtler.append(txt)
        sat.append({"indeks": ind, "dosya": ";".join(txtler), "durum": "ok" if txtler else "hata"})
    return pd.DataFrame(sat)


def _fi_pdf_metin(dosya: str) -> str:
    """PDF -> duz metin (sutun duzeni korunur). Once pdftotext, yoksa pypdf. Metin dosyasi verilirse oldugu gibi okunur."""
    import subprocess
    if dosya.endswith(".txt"):
        with open(dosya, encoding="utf-8", errors="replace") as f:
            return f.read()
    try:
        return subprocess.run(["pdftotext", "-layout", dosya, "-"], capture_output=True, timeout=60, check=True).stdout.decode("utf-8", "replace")
    except Exception:
        from pypdf import PdfReader
        return "\n".join((p.extract_text(extraction_mode="layout") or "") for p in PdfReader(dosya).pages)


import re as _fi_re
# v1.5 ayristirici. Iki bicim: 'S' = SPK sablonu (III-FON PORTFOY DEGERI TABLOSU, ISIN'li satir; VII-PORTFOYDEN SATISLAR /
# IX-PORTFOYE ALISLAR 'A) HISSE SENETLERI(ALISLAR)' satiri: kod .. gg/aa/yy fiyat deger nominal; Turk sayi bicimi 1.234,56)
# ve 'A' = Atlas bicimi (3- FON PORTFOY DEGERI TABLOSU 'A) HISSE SENETLERI' kod ihracci nominal rayic %; 8-PORTFOYDEN SATISLAR /
# 9- PORTFOYE ALISLAR 'Hisse KOD ihracci g-Aaa-yy nominal tutar'; ABD sayi bicimi 1,234.56). Her bolum raporun kendi TOPLAM
# satiriyla mutabakat yapilir (kontrol); mutabakati tutmayan bolum tabloya 'tutmadi' bayragiyla girer, sonuc hesabinda kullanilmaz.
_FI_TR_NUM = r"-?\d{1,3}(?:\.\d{3})+,\d+|-?\d+,\d+"
_FI_US_NUM = r"-?\d{1,3}(?:,\d{3})+\.\d+|-?\d+\.\d+"
_FI_AYLAR = {"OCA": 1, "ŞUB": 2, "SUB": 2, "MAR": 3, "NİS": 4, "NIS": 4, "MAY": 5, "HAZ": 6, "TEM": 7, "AĞU": 8, "AGU": 8,
             "EYL": 9, "EKİ": 10, "EKI": 10, "KAS": 11, "ARA": 12}
_FI_ISIN = _fi_re.compile(r"\b([A-Z]{2}[A-Z0-9]{9}\d)\b")
_FI_KOD = r"([A-Z][A-Z0-9]{2,5})"


def _fi_sayi(x: str, yerel: str = "tr") -> float:
    x = x.strip()
    return float(x.replace(".", "").replace(",", ".")) if yerel == "tr" else float(x.replace(",", ""))


def _fi_tarih(x: str) -> Optional[str]:
    """gg/aa/yy, gg/aa/yyyy, gg.aa.yyyy, g-Aaa-yy, gg.Aaa.yy -> 'yyyy-aa-gg'."""
    m = _fi_re.match(r"^(\d{1,2})[/.](\d{1,2})[/.](\d{2,4})$", x)
    if m:
        g, a, y = m.groups()
    else:
        m = _fi_re.match(r"^(\d{1,2})[-.]([^\W\d_]{3})[-.](\d{2,4})$", x)
        if not m or m.group(2).upper() not in _FI_AYLAR:
            return None
        g, a, y = m.group(1), str(_FI_AYLAR[m.group(2).upper()]), m.group(3)
    y = ("20" + y) if len(y) == 2 else y
    try:
        return str(pd.Timestamp(int(y), int(a), int(g)).date())
    except Exception:
        return None


def _fi_carpim(sayilar: List[float]) -> Optional[Tuple[float, float, float]]:
    """Uc sayidan fiyat x nominal = deger uclusunu bulur. Once SPK sablon sirasi (fiyat, deger, nominal) denenir; tutmazsa diger
    siralar (fiyat = deger oldugu 1 lotluk islemde sira tahmini yanlis lot uretiyordu: TTRAK 539,30 x 1). Donus (fiyat, deger, nominal)."""
    import itertools
    adaylar = [tuple(sayilar)] + [(a, c, b) for a, b, c in itertools.permutations(sayilar, 3)]   # once sablon sirasi: fiyat deger nominal
    for f, d, n in adaylar:
        if f > 0 and n > 0 and abs(f * n - d) <= max(0.05, 0.005 * abs(d)):
            return f, d, n
    return None


def _fi_esit(a: float, b: float) -> bool:
    return abs(a - b) <= max(1.0, 1e-4 * abs(b))


def fi_k9_ayristir(metin: str) -> Dict[str, Any]:
    """Portfoy dagilim raporu metni -> {'bicim', 'poz', 'islem', 'kontrol'}.
    poz: hisse pozisyonlari (kod, isin, nominal = pay adedi, deger). islem: hisse alis/satislari (kod, yon, tarih, fiyat, deger, lot).
    kontrol: bolum toplamlari ve raporun kendi toplam satirlari (poz_rapor/poz_ayr, alis_rapor/alis_ayr, satis_rapor/satis_ayr).
    Sira: SPK sablonu ('III-'), Atlas ailesi ('3- '), genel ISIN ayristiricisi (bankalarin sirket bicimleri). Pozisyon mutabakati
    tutan ilk ayristiricinin sonucu doner; hicbiri tutmazsa en cok satir bulan (kontrolde 'tutmadi' kalir)."""
    satirlar = metin.splitlines(); U = [s.upper() for s in satirlar]
    us = len(_fi_re.findall(r"\d,\d{3}\.\d\d\b", metin)); tr = len(_fi_re.findall(r"\d\.\d{3},\d\d\b", metin))
    yerel = "us" if us > tr else "tr"
    adaylar = []
    if any(_fi_re.match(r"^\s*III\s*-\s*FON PORTF", u) for u in U):
        adaylar.append(lambda: _fi_k9_spk(satirlar, U, yerel))
    if any(_fi_re.match(r"^\s*\d+\s*-\s*FON PORTF[ÖO]Y DE[ĞG]ER[İI] TABLOSU", u) for u in U):
        adaylar.append(lambda: _fi_k9_atlas(satirlar, U, yerel))
    adaylar.append(lambda: _fi_k9_genel(satirlar, U, yerel))
    sonuc = []
    for f in adaylar:
        r = f()
        if _fi_k9_poz_tuttu(r):
            if sonuc and sonuc[0]["islem"] and not r["islem"]:   # islemler ilk ayristiricida bulunduysa koru
                r = {**r, "islem": sonuc[0]["islem"], "kontrol": {**r["kontrol"], **{k: v for k, v in sonuc[0]["kontrol"].items()
                                                                                     if k.startswith(("alis", "satis", "atlanan"))}}}
            return r
        sonuc.append(r)
    return max(sonuc, key=lambda x: len(x["poz"]))


_FI_KATLA = str.maketrans("İIĞÜŞÖÇ", "IIGUSOC")


def _fi_sayi_belirtec(tok: str, yerel: str) -> Optional[float]:
    """Butun belirtec sayi mi (tarih, yuzde, tamsayi degil)? Turk: 1.234,56 / 12,5; ABD: 1,234.56 / 12.5."""
    if yerel == "tr":
        ok = _fi_re.fullmatch(r"-?\d{1,3}(?:\.\d{3})+,\d+|-?\d+,\d+", tok)
    else:
        ok = _fi_re.fullmatch(r"-?\d{1,3}(?:,\d{3})+\.\d+|-?\d+\.\d+", tok)
    return _fi_sayi(tok, yerel) if ok else None


def _fi_k9_genel(satirlar: List[str], U: List[str], yerel: str) -> Dict[str, Any]:
    """Genel ISIN ayristiricisi: portfoy tablosu ('... PORTFOY DEGERI TABLOSU' -> 'FON TOPLAM DEGER') icinde hisse grubu basligi
    ('A) HISSE SENETLERI', 'A.PAY', 'PAY', 'HISSE TURK') ile bir sonraki grup arasindaki ISIN'li satirlar. Nominal = ISIN'den sonraki
    ilk sayi (yuzde, tarih, tamsayi atlanir). Kod = ISIN'den hemen onceki kod bicimli belirtec, yoksa satirin ilk belirteci
    ('AKBNK.E' -> AKBNK). Mutabakat: iki toplam satiri arasindaki satirlar o toplamin ilk sayisina esit olmali."""
    poz: List[Dict[str, Any]] = []
    k: Dict[str, Any] = {"poz_rapor": np.nan, "poz_ayr": 0.0, "alis_rapor": 0.0, "alis_ayr": 0.0, "satis_rapor": 0.0, "satis_ayr": 0.0,
                         "alis_bolum": False, "satis_bolum": False, "atlanan_islem": 0, "poz_bolum": False, "hisse_baslik": False}
    bolum = False; hisse = False; parca: List[Dict[str, Any]] = []; rapor_t = ayr_t = 0.0; toplam_var = False; tutmayan = 0
    for s, u in zip(satirlar, U):
        f = u.translate(_FI_KATLA)
        if not bolum and "PORTF" in f and "DEGER" in f and "TABLO" in f and "TOPLAM" not in f:
            bolum = True; k["poz_bolum"] = True; continue
        if not bolum and f.strip() == "TABLOSU":                       # 'FON PORTFOY DEGERI' + alt satirda 'TABLOSU'
            bolum = True; k["poz_bolum"] = True; continue
        if bolum and "TOPLAM DEGER" in f and ("TABLO" in f or f.strip().startswith(("IV", "4"))):
            break
        if not bolum:
            continue
        g = f.strip().rstrip(":").strip()
        if _fi_re.fullmatch(r"(?:[A-Z][.)]\s*)?(?:HISSE SENETLERI|HISSE SENEDI|PAY SENETLERI|PAY|HISSE TURK|HISSE)", g):
            hisse = True; k["hisse_baslik"] = True; parca = []; continue
        if not hisse:
            continue
        if _fi_re.match(r"^(?:[B-Z][.)]\s*\S|[B-Z]\.\d)", g) or g in ("HISSE YABANCI",):
            hisse = False; continue
        if _fi_re.search(r"\bTOPLAM", f):
            sayilar = [x for x in (_fi_sayi_belirtec(tok, yerel) for tok in s.split()) if x is not None]
            if parca and sayilar:
                rapor_t += sayilar[0]; a = sum(x["nominal"] for x in parca); ayr_t += a; toplam_var = True
                tutmayan += not _fi_esit(a, sayilar[0]); poz += parca
            parca = []
            if _fi_re.search(r"ANA GRUP|GRUP TOPLAM|^\s*TOPLAM", f):
                hisse = False
            continue
        im = _FI_ISIN.search(s)
        if not im:
            continue
        sayilar = [x for x in (_fi_sayi_belirtec(tok, yerel) for tok in s[im.end():].split()) if x is not None]
        if not sayilar:
            continue
        once = s[:im.start()].split()
        kod = once[-1] if once and _fi_re.fullmatch(r"[A-Z][A-Z0-9]{2,6}", once[-1]) else (once[0].split(".")[0] if once else "")
        parca.append({"kod": kod, "isin": im.group(1), "nominal": sayilar[0], "fiyat": np.nan,
                      "deger": sayilar[1] if len(sayilar) > 1 else np.nan})
    if toplam_var:
        k["poz_rapor"] = rapor_t if tutmayan == 0 else np.nan; k["poz_ayr"] = ayr_t
    return {"bicim": "G", "poz": poz, "islem": [], "kontrol": k}


def _fi_k9_spk(satirlar: List[str], U: List[str], yerel: str = "tr") -> Dict[str, Any]:
    """SPK sablonu (III-FON PORTFOY DEGERI TABLOSU). Is, Istanbul gibi sirketler ayni sablonu ABD sayi bicimiyle basar."""
    N = _FI_TR_NUM if yerel == "tr" else _FI_US_NUM
    num = _fi_re.compile(N)
    poz, islem = [], []
    k: Dict[str, Any] = {"poz_rapor": np.nan, "poz_ayr": 0.0, "alis_rapor": 0.0, "alis_ayr": 0.0, "satis_rapor": 0.0, "satis_ayr": 0.0,
                         "alis_bolum": False, "satis_bolum": False, "atlanan_islem": 0, "poz_bolum": False, "hisse_baslik": False}
    # --- pozisyonlar (III ... IV). Hisse grubu 'Hisse Turk' / 'Hisse Yabanci' alt gruplarina ayrilabilir; her alt grubun satirlari
    # kendi GRUP TOPLAMI satiriyla karsilastirilir (parca = iki toplam satiri arasindaki satirlar). Yabanci alt grup tabloya girmez.
    bolum = False; hisse = False; alt = ""; parca: List[Dict[str, Any]] = []; rapor_t = 0.0; ayr_t = 0.0; toplam_var = False
    yabanci_var = False
    for s, u in zip(satirlar, U):
        if _fi_re.match(r"^\s*III\s*-\s*FON PORTF", u):
            bolum = True; k["poz_bolum"] = True; continue
        if _fi_re.match(r"^\s*IV\s*-", u):
            bolum = False; hisse = False
        if not bolum:
            continue
        if u.strip() in ("HİSSE SENETLERİ", "HISSE SENETLERI", "HİSSE SENETLERİ (TL)"):
            hisse = True; k["hisse_baslik"] = True; continue
        if not hisse:
            continue
        if _fi_re.match(r"^\s*H[İI]SSE\s+YABANCI", u):
            alt = "yabanci"; continue
        if _fi_re.match(r"^\s*H[İI]SSE\s+T[ÜU]RK", u):
            alt = "turk"; continue
        if u.strip().startswith("GRUP TOPLAMI"):
            n = num.findall(s)
            if parca and n:
                if alt != "yabanci":
                    rapor_t += _fi_sayi(n[0], yerel); ayr_t += sum(x["nominal"] for x in parca); poz += parca; toplam_var = True
                else:
                    yabanci_var = True
                parca = []
            if not s.startswith(" "):                       # sutun 0'daki GRUP TOPLAMI = hisse grubunun sonu
                hisse = False
            continue
        m = _fi_re.match(r"^\s*(?:Tem\.\s?Ver\.\s+)?([A-Z][A-Z0-9]{2,7})\b(?!\s+TOPLAM)", s)   # 'Tem.Ver.' = teminattaki pay
        para = _fi_re.match(r"^\s*(?:Tem\.\s?Ver\.\s+)?[A-Z][A-Z0-9]{2,7}\s+(?:TL|TRY|USD|EUR|GBP)\b", s)
        if not _fi_re.search(r"\b\d{2}/\d{2}/\d{2}\b", s) and not para:   # satir = kod/ISIN + alis tarihi ya da kod + doviz
            continue                                                          # (Istanbul: tarih ve ISIN alt satira tasar)
        im = _FI_ISIN.search(s)
        if not m and not (im and not s[:im.start()].strip()):                # kodsuz satir: yalniz ISIN (kod ISIN eslemesinden)
            continue
        n = [_fi_sayi(x, yerel) for x in num.findall(s[(im or m).end():])]   # ISIN bos olabilir (yeni halka arz, GEDZA Ara 2022)
        if not n:
            continue
        fiyat = deger = np.nan
        for j in range(len(n) - 1, 0, -1):          # borsa fiyati x nominal = toplam deger (sondan ara: alis fiyati degil borsa)
            for d in n[j + 1:]:
                if n[j] > 0 and abs(n[0] * n[j] - d) <= max(1.0, 0.005 * abs(d)):
                    fiyat, deger = n[j], d; break
            if not np.isnan(fiyat):
                break
        parca.append({"kod": m.group(1) if m else "", "isin": im.group(1) if im else "", "nominal": n[0], "fiyat": fiyat, "deger": deger})
    if toplam_var:
        k["poz_rapor"] = rapor_t; k["poz_ayr"] = ayr_t
    elif yabanci_var:                                                  # yalniz yabanci hisse tasiyan fon: BIST pozisyonu 0
        k["poz_rapor"] = 0.0; k["poz_ayr"] = 0.0
    # --- islemler (A) HISSE SENETLERI(ALISLAR)/(SATISLAR))
    yon = None
    for s, u in zip(satirlar, U):
        m = _fi_re.search(r"H[İI]SSE SENETLER[İI]\s*\((ALIŞLAR|SATIŞLAR|ALISLAR|SATISLAR)\)", u)
        if m:
            yon = "alis" if m.group(1).startswith("AL") else "satis"; k[f"{yon}_bolum"] = True; continue
        if yon is None:
            continue
        if _fi_re.match(r"^\s*[B-Z]\s?\)", u) or _fi_re.match(r"^\s*(V|VI|VII|VIII|IX|X|XI)\s*-", u):
            if not _fi_re.match(r"^\s*(VII|IX)\s*-\s*PORTF", u):   # sayfa basinda tekrar eden bolum basligi bolumu bitirmez
                yon = None; continue
        if "TOPLAMI:" in u:
            n = num.findall(s)
            if len(n) >= 2:
                k[f"{yon}_rapor"] += _fi_sayi(n[-1], yerel)       # 'Toplami: deger nominal' -> nominal
            continue
        # kod = satirin ilk alani (iki bosluga kadar): BIST kodu, '13X GF', 'ZS US', 'ALTINS1'. BIST disi kodlar mutabakata girer,
        # tabloda kalir; BIST evreni suzgeci sonuc asamasinda.
        r = _fi_re.match(r"^\s*(\S+(?: \S+)?)\s{2,}.*?(\d{2}/\d{2}/\d{2,4})\s+(" + N + r")\s+(" + N + r")\s+("
                         + N + r")\s*$", s)
        if not r:
            if _fi_re.match(r"^\s*\S+.*\d{2}/\d{2}/\d{2}", s):
                k["atlanan_islem"] += 1
            continue
        uc = _fi_carpim([_fi_sayi(r.group(3), yerel), _fi_sayi(r.group(4), yerel), _fi_sayi(r.group(5), yerel)])
        t = _fi_tarih(r.group(2))
        if uc is None or t is None:
            k["atlanan_islem"] += 1; continue
        fiyat, deger, lot = uc
        islem.append({"kod": r.group(1), "yon": yon, "tarih": t, "fiyat": fiyat, "deger": deger, "lot": lot})
        k[f"{yon}_ayr"] += lot
    return {"bicim": "S", "poz": poz, "islem": islem, "kontrol": k}


def _fi_k9_atlas(satirlar: List[str], U: List[str], yerel: str = "us") -> Dict[str, Any]:
    """Atlas ailesi: 2022-25 ABD sayi bicimi, 2026'dan itibaren Turk sayi bicimi ve '04.May.26' tarihi (ayni yerlesim)."""
    num = _FI_US_NUM if yerel == "us" else _FI_TR_NUM
    poz, islem = [], []
    k: Dict[str, Any] = {"poz_rapor": np.nan, "poz_ayr": 0.0, "alis_rapor": 0.0, "alis_ayr": 0.0, "satis_rapor": 0.0, "satis_ayr": 0.0,
                         "alis_bolum": False, "satis_bolum": False, "atlanan_islem": 0, "poz_bolum": False, "hisse_baslik": False}
    bolum = None; hisse = False; son_tur = None; bekleyen = ""
    for s, u in zip(satirlar, U):
        if _fi_re.match(r"^\s*\d+\s*-\s*FON PORTF[ÖO]Y DE[ĞG]ER[İI] TABLOSU", u):
            bolum = "poz"; k["poz_bolum"] = True; continue
        if _fi_re.match(r"^\s*\d+\s*-\s*FON TOPLAM DE", u):
            bolum = None; hisse = False; continue
        if _fi_re.match(r"^\s*\d+\s*-\s*PORTF[ÖO]YDEN SATI", u):
            bolum = "satis"; k["satis_bolum"] = True; son_tur = None; continue
        if _fi_re.match(r"^\s*\d+\s*-\s*PORTF[ÖO]YE ALI", u):
            bolum = "alis"; k["alis_bolum"] = True; son_tur = None; continue
        if bolum in ("alis", "satis") and _fi_re.match(r"^\s*1?\d\s*-\s*[A-ZÇĞİÖŞÜ]", u) and not _fi_re.match(r"^\s*\d+\s*-\s*PORTF", u):
            bolum = None; continue
        if bolum == "poz":
            if _fi_re.match(r"^\s*A\)\s*H[İI]SSE SENETLER", u):
                hisse = True; k["hisse_baslik"] = True; continue
            if hisse and _fi_re.match(r"^\s*[B-Z]\)", u):
                if not poz and np.isnan(k["poz_rapor"]):
                    k["poz_rapor"] = 0.0                            # bos hisse grubu: baslik var, satir yok
                hisse = False; continue
            if hisse and u.strip().startswith("TOPLAM:"):
                n = _fi_re.findall(num, s)
                if n:
                    k["poz_rapor"] = _fi_sayi(n[0], yerel)
                hisse = False; continue
            if hisse:
                girinti = len(s) - len(s.lstrip()); bas = s.split()[0] if s.split() else ""
                kodlu = girinti <= 15 and bool(_fi_re.match(r"^[A-Z0-9][A-Z0-9./-]{1,11}$", bas))   # ihracci devami ~33. sutunda
                m = _fi_re.search(r"(" + num + r")\s+(" + num + r")\s+(?:%(?:" + num + r")|(?:" + num + r")%)\s*$", s)   # %1.76 ya da 1.76%
                if kodlu and not m:
                    bekleyen = bas; continue
                if m and (kodlu or bekleyen):
                    kod = bas if kodlu else bekleyen; bekleyen = ""
                    n0 = _fi_sayi(m.group(1), yerel); d = _fi_sayi(m.group(2), yerel)
                    poz.append({"kod": kod, "isin": kod if _FI_ISIN.fullmatch(kod) else "", "nominal": n0,
                                "fiyat": d / n0 if n0 else np.nan, "deger": d})
                    k["poz_ayr"] += n0
        elif bolum in ("alis", "satis"):
            if u.strip().startswith("TOPLAM:"):
                n = _fi_re.findall(num, s)
                if son_tur == "Hisse" and n:
                    k[f"{bolum}_rapor"] += _fi_sayi(n[0], yerel)
                son_tur = None if n else son_tur
                continue
            r = _fi_re.match(r"^\s*(\S+)\s+" + _FI_KOD + r"\s+.*?(\d{1,2}[-.][^\W\d_]{3}[-.]\d{2,4})\s+(?:\d{1,2}[-.][^\W\d_]{3}[-.]\d{2,4}\s+)?("
                             + num + r")\s+(" + num + r")\s*$", s)
            if r:
                son_tur = r.group(1)
            if r and r.group(1) == "Hisse":
                t = _fi_tarih(r.group(3)); n0 = _fi_sayi(r.group(4), yerel); d = _fi_sayi(r.group(5), yerel)
                if t is None or n0 <= 0:
                    k["atlanan_islem"] += 1; continue
                islem.append({"kod": r.group(2), "yon": bolum, "tarih": t, "fiyat": d / n0, "deger": d, "lot": n0})
                k[f"{bolum}_ayr"] += n0
            elif _fi_re.match(r"^\s*Hisse\s", s):
                k["atlanan_islem"] += 1
    return {"bicim": "A", "poz": poz, "islem": islem, "kontrol": k}


def fi_k9_paketle(A: FIAyar, hedef: str, parca_mb: int = 45) -> Dict[str, Any]:
    """KAP fon verisini tasinabilir pakete yazar (artirimli guncellemenin baslangici): liste, ekler, ayristirilmis tablolar ve
