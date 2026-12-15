#!/usr/bin/env python3
"""Builds elite/index.html (Ansoneri Elite product preview) in the Par mani look.

It takes the <head> styles of par-mani.html as they are (so chapters, cards, transitions and
grain match that page exactly), rewrites their asset paths for the elite/ folder, and adds the
page's own components (calendar, plan pages, weekly report, chat, chart, library) under `x-`.
Rerun after par-mani.html changes its styles:  python3 tools/build_elite.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
src = (ROOT / "par-mani.html").read_text(encoding="utf-8")
head = src[: src.find("<body")]
script = src[src.rfind("<script>") : src.rfind("</script>") + 9]

# ---- head: par-mani styles with paths for one folder down -------------------------------
head = re.sub(r"<title>.*?</title>", "<title>Ansoneri Elite - kas ir iekšā</title>", head, flags=re.S)
head = re.sub(r'<meta name="description"[^>]*>', '<meta name="description" content="Ansoneri Elite no iekšpuses: 4 konsultācijas mēnesī, iknedēļas atskaite, personalizēts treniņu plāns, uztura vadlīnijas, atbalsts un uzziņas materiāli.">\n<meta name="robots" content="noindex">', head)
head = re.sub(r'<link rel="canonical"[^>]*>\n?', "", head)
head = re.sub(r'<meta property="og:[^>]*>\n?', "", head)
head = head.replace('href="favicon.svg"', 'href="../favicon.svg"')
head = head.replace('href="assets/', 'href="../assets/').replace("url(assets/", "url(../assets/").replace("url('assets/", "url('../assets/")

X = (ROOT / "tools" / "elite-extra.css").read_text(encoding="utf-8")
head = head.replace("</head>", "<style>\n" + X + "\n</style>\n</head>")

CHECK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>'
A = "../assets/par-mani/img/"
E = "../assets/elite/"


def steps(items):
    return '<ol class="steps steps--row">' + "".join(
        f'<li class="rv"><span class="steps__n">{i+1:02d}</span><b>{t}</b><p>{p}</p></li>' for i, (t, p) in enumerate(items)
    ) + "</ol>"


def chh(no, h2):
    return f'<header class="chh rv "><span class="chh__no" aria-hidden="true">{no}</span><div class="chh__txt"><h2 class="disp">{h2}</h2></div></header>'


def fig(img, alt, pos="50% 50%", cap=None):
    c = f"<figcaption>{cap}</figcaption>" if cap else ""
    return f'<figure class="ph rv"><img src="{img}" alt="{alt}" loading="lazy" style="object-position:{pos}">{c}</figure>'


ME = f'<span class="x-me rv"><img src="{E}avatar.webp" alt=""><span>Šeit esmu es personīgi</span></span>'

# ---- calendar ------------------------------------------------------------------------------
W = [
    [["k:Sākuma saruna", "x:Testi"], ["t:Treniņš A"], [], ["t:Treniņš B"], [], ["t:Treniņš A"], ["a:Atskaite"]],
    [["p:Korekcija"], ["t:Treniņš B"], ["k:Treniņš kopā"], ["t:Treniņš A"], [], ["t:Treniņš B"], ["a:Atskaite"]],
    [["p:Korekcija"], ["t:Treniņš A"], [], ["t:Treniņš B", "k:Galva un ieradumi"], [], ["t:Treniņš A"], ["a:Atskaite"]],
    [["p:Korekcija"], ["t:Treniņš B"], [], ["t:Treniņš A"], ["k:Pārskats", "x:Testi"], ["t:Treniņš B"], ["a:Atskaite"]],
]
cal = '<div class="x-cal" role="img" aria-label="Mēneša kalendārs: konsultācija katru nedēļu, treniņi 3 reizes nedēļā, atskaite svētdienās, plāna korekcija pirmdienās, testi pirmajā un ceturtajā nedēļā"><span></span>'
cal += "".join(f'<span class="dh">{d}</span>' for d in ["P", "O", "T", "C", "PK", "S", "SV"])
for n, wk in enumerate(W):
    cal += f'<span class="wk">{n+1}. ned.</span>'
    for day in wk:
        cal += '<div class="d">' + "".join(f'<i class="t-{e[0]}">{e[2:]}</i>' for e in day) + "</div>"
cal += "</div>"
legend = '<div class="x-legend">' + "".join(
    f'<span><i class="t-{k}"></i>{v}</span>'
    for k, v in [("k", "Konsultācija ar mani"), ("t", "Treniņš pēc plāna"), ("a", "Svētdienas atskaite"), ("p", "Plāna korekcija"), ("x", "Testēšana")]
) + "</div>"

# ---- chart -----------------------------------------------------------------------------------
pts = [(34, 180), (68, 172), (102, 168), (136, 158), (170, 150), (204, 141), (238, 134), (272, 124), (306, 112), (340, 100), (374, 92), (406, 82)]
line = " ".join(f"{'M' if i == 0 else 'L'}{x} {y}" for i, (x, y) in enumerate(pts))
chart = f'''<div class="x-card x-chart rv"><header><strong>Pietupiens, aprēķinātais maksimums</strong><span>Parauga dati</span></header>
<div class="x-big"><div><b>+14 kg</b><span>12 nedēļās</span></div><div><b class="w">3</b><span>testu punkti</span></div></div>
<svg viewBox="0 0 420 200" role="img" aria-label="Līnija aug no 70 kg 1. nedēļā līdz 84 kg 12. nedēļā"><defs><linearGradient id="la" x1="0" x2="1"><stop offset="0" stop-color="#c8281c"/><stop offset=".6" stop-color="#ff6b1a"/><stop offset="1" stop-color="#f6ceb4"/></linearGradient><linearGradient id="lf" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#ff6b1a" stop-opacity=".22"/><stop offset="1" stop-color="#ff6b1a" stop-opacity="0"/></linearGradient></defs>
<g stroke="rgba(245,243,238,.08)"><line x1="30" y1="30" x2="410" y2="30"/><line x1="30" y1="80" x2="410" y2="80"/><line x1="30" y1="130" x2="410" y2="130"/><line x1="30" y1="170" x2="410" y2="170"/></g>
<g font-family="Manrope,sans-serif" font-weight="700" font-size="10" fill="#8a857e"><text x="0" y="34">85</text><text x="0" y="84">80</text><text x="0" y="134">75</text><text x="0" y="174">71</text><text x="30" y="194">1.</text><text x="164" y="194">4.</text><text x="300" y="194">8.</text><text x="398" y="194">12.</text></g>
<path d="{line} L406 180 L34 180 Z" fill="url(#lf)"/><path d="{line}" fill="none" stroke="url(#la)" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>
<g fill="#030303" stroke="#ff6b1a" stroke-width="2.5"><circle cx="34" cy="180" r="5"/><circle cx="170" cy="150" r="5"/><circle cx="306" cy="112" r="5"/></g><circle cx="406" cy="82" r="6" fill="#f5f3ee"/></svg></div>'''

wave = '<svg viewBox="0 0 140 22" aria-hidden="true">' + "".join(
    f'<rect x="{i*6}" y="{11-h/2}" width="3" height="{h}" rx="1.5" fill="{"#ff6b1a" if i < 15 else "rgba(245,243,238,.3)"}"/>'
    for i, h in enumerate([6, 12, 18, 10, 16, 8, 14, 20, 10, 6, 14, 18, 8, 12, 6, 14, 8, 16, 6, 12, 6, 10, 6])
) + "</svg>"

tiles = [
    ("img", f"{E}uzturs-edienreizes.webp", "Uzturs", "Uztura gids un receptes", "Šķīvja modelis, pamatprodukti no veikala un ēdienreizes ar gramiem."),
    ("img", f"{E}dienasgramata.webp", "Ieradumi", "Ieradumu dienasgrāmata", "8 nedēļas, trīs ieradumi dienā. Telefonā vai izdrukāta uz ledusskapja."),
    ("txt", "1-10", "Ārpus mājām", "Tavu restorānu ceļvedis", "Tavas iecienītās vietas, katrs ēdiens novērtēts pēc tava mērķa."),
    ("ico", '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m10 9 5 3-5 3z"/>', "Tehnika", "Vingrinājumu video", "Katram vingrinājumam īss video un galvenās norādes, plus iesildīšanās un atsildīšanās."),
    ("ico", '<path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/>', "Atjaunošanās", "Miegs un atjaunošanās", "Vakara rutīna, pirts un aukstums, un kā plānot vieglas nedēļas."),
    ("ico", '<circle cx="12" cy="12" r="8"/><path d="M12 7v5l3 2"/>', "Galva", "Mentālās prasmes", "Mērķu izvirzīšana, fokuss un ko darīt, kad motivācija pazūd."),
]
lib = '<div class="x-lib">'
for kind, a, k, h, p in tiles:
    top = (f'<div class="x-tile__img"><img src="{a}" alt="" loading="lazy"></div>' if kind == "img"
           else f'<div class="x-tile__art" aria-hidden="true"><span>{a}</span></div>' if kind == "txt"
           else f'<div class="x-tile__art" aria-hidden="true"><svg viewBox="0 0 24 24">{a}</svg></div>')
    lib += f'<article class="x-tile rv">{top}<div class="x-tile__b"><p>{k}</p><strong>{h}</strong><span>{p}</span></div></article>'
lib += "</div>"

NAV = [("menesis", "Mēnesis", "Ritms"), ("konsultacijas", "Konsultācijas", "4 mēnesī"), ("plans", "Plāns", "Tev"), ("atskaite", "Atskaite", "Svētdienās"),
       ("uzturs", "Uzturs", "Vadlīnijas"), ("atbalsts", "Atbalsts", "24 h"), ("progress", "Progress", "Testi"), ("materiali", "Materiāli", "Paliek tev")]
nav = '<nav class="tnav" id="tnav"><div class="tnav__in">' + "".join(
    f'<a href="#{k}" data-k="{k}"><span>{i+1:02d}</span><b>{b}</b><i>{s}</i></a>' for i, (k, b, s) in enumerate(NAV)
) + '<em class="tnav__bar"></em></div></nav>'

page = f'''<body>
<header class="hero5 hero9 hero12 x-hero" id="hero" data-v="v" data-c="a">
  <div class="h9__stage hv" aria-hidden="true">
    <div class="hv__frame"><img src="{E}portrets.webp" alt=""></div>
    <div class="h9__grain"></div>
  </div>
  <a class="pm-home" href="../index.html" aria-label="Uz sākumlapu"><b>Ansons<i></i></b>Sākumlapa</a>
  <div class="hero5__in">
    <span class="kl hero6__lock"><span class="kl__first">Ansoneri</span><span class="kl__last">Elite<span class="kl__sq"></span></span></span><span class="hero8__line"></span>
    <p class="lead">Personalizēts koučings pēc manas metodes: <span class="hl">četras konsultācijas</span> mēnesī, <span class="hl">iknedēļas atskaite,</span> plāns, kas mainās līdz ar tevi, un <span class="hl">atbalsts starp sarunām.</span></p>
    <p class="lead">Paskaties produktu no iekšpuses - ko tu saņem pirmajā mēnesī un kuros brīžos es esmu klāt <span class="hl">personīgi.</span></p>
    <a class="hero8__more" href="#menesis">Skaties, kas ir iekšā<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4v15.5M6 13.5l6 6 6-6"/></svg></a>
  </div>
</header>

{nav}
<main>

<section class="ch lite" id="menesis"><div class="wrap">{chh("01", '<span class="grad-dark">Tavs mēnesis</span><br>vienā skatā')}
<div class="beat beat--fit x-month"><div class="beat__t"><h3 class="h3 rv">Vienkāršs <span class="hl">ritms</span></h3>
<p class="lead rv">Tu trenējies pēc plāna, svētdien atsūti atskaiti, pirmdien plāns jau ir pielāgots. Reizi nedēļā mēs sēžamies kopā.</p>
<p class="lead rv">Viss ir sakārtots tā, lai tev <b class="hl">nav jādomā, ko darīt tālāk.</b> Tu dari, es pieskatu.</p></div>
<div class="beat__m"><div class="x-card rv">{cal}{legend}</div></div></div>
{steps([("Svētdiena · atskaite", "Divas minūtes: enerģija, miegs, treniņi, uzturs un viens teikums par nedēļu."), ("Pirmdiena · korekcija", "Izlasu tavu atskaiti un nosūtu, kas šonedēļ mainās un kāpēc."), ("Nedēļā · treniņi", "Tu izpildi plānu. Reizi nedēļā satiekamies klātienē Rīgā vai tiešsaistē."), ("Jebkad · jautājumi", "Ja kaut kas nesanāk vai mainās, raksti WhatsApp. Pielāgojam uzreiz.")])}
</div></section>

<section class="ch dark" id="konsultacijas"><div class="wrap">{chh("02", 'Četras konsultācijas<br><span class="gk">katru mēnesi</span>')}
<div class="beat beat--card beat--fill"><div class="beat__t"><h3 class="h3 rv">Satiekamies <span class="hl">katru nedēļu</span></h3>
<p class="lead rv">Katrai sarunai ir savs uzdevums, lai mēnesis veido pilnu ciklu: <b class="hl">saprotam, mācāmies, noturam, izmērām.</b></p>
<p class="lead rv">Tieši šajās sarunās plāns pārvēršas no lapas par tavu ikdienu. Tu jautā, es paskaidroju mehānismu, un kopā izlemjam nākamo soli.</p>{ME}</div>
<div class="beat__m"><div class="beat__stick">{fig(A+"offer-mentor2.webp", "Kristers sarunā ar klientu", "55% 45%")}</div></div></div>
{steps([("Sākuma saruna", "Mērķi, vēsture un ierobežojumi. Aizpildām tavu profilu un izdarām kustību pārbaudi, lai plāns sākas no tavas realitātes."), ("Treniņš kopā", "Tehnika galvenajos vingrinājumos un slodzes izjūta. Tu zini, kā izskatās labs atkārtojums un kad pievienot svaru."), ("Galva un ieradumi", "Motivācija, stress, miegs un tavs grafiks. Mentālās prasmes, kas notur ritmu brīžos, kad motivācija pazūd."), ("Pārskats un testi", "Izmērām progresu, salīdzinām ar sākumu un kopā izlemjam, kur nākamajā mēnesī liekam fokusu.")])}
<div class="cl-intro rv"><h3 class="h3">Klātienē Rīgā vai <span class="gk">tiešsaistē</span></h3><p class="lead">Treniņš kopā zālē, saruna kafejnīcā vai video zvans. <b class="hl">Formātu pielāgojam tavai nedēļai,</b> nevis otrādi.</p></div>
<div class="clients">{"".join(f'<figure class="ph cl rv"><img src="{A}client-{i}.webp" alt="Kristers ar klientu" loading="lazy"></figure>' for i in range(1, 7))}</div>
</div></section>

<section class="ch lite" id="plans"><div class="wrap">{chh("03", '<span class="grad-dark">Treniņu plāns,</span><br>kas veidots tev')}
<div class="beat beat--fit"><div class="beat__t"><h3 class="h3 rv">Tavs grafiks, tavs <span class="hl">mērķis</span></h3>
<p class="lead rv">Plāns ir vizuāls un skaidrs, un katru nedēļu es to pielāgoju pēc tavas atskaites. Tavs aprīkojums, tavs laiks, tavs līmenis.</p>
<ul class="ticks rv"><li>Treniņi ar sērijām, atkārtojumiem, atpūtu un slodzes skalu.</li><li>Video katram vingrinājumam, treniņi arī lietotnē Hevy.</li><li>Spēks, kardio un funkcionālie treniņi vienā nedēļā.</li><li>12 nedēļu karte: kur esi tagad un kas sekos.</li></ul>
<p class="x-cap rv">Plāna paraugs · uzspied uz lapas, lai to apskatītu tuvāk</p></div>
<div class="beat__m"><div class="x-fan rv">
<button type="button" data-full="{E}plan-05.webp" aria-label="Atvērt lapu: Nedēļa"><img src="{E}plan-05.webp" alt="Plāna lapa: nedēļas sadalījums un 12 nedēļu karte" loading="lazy"></button>
<button type="button" data-full="{E}plan-01.webp" aria-label="Atvērt lapu: Vāks"><img src="{E}plan-01.webp" alt="Plāna vāks: individuālā programma" loading="lazy"></button>
<button type="button" data-full="{E}plan-06.webp" aria-label="Atvērt lapu: Gym A"><img src="{E}plan-06.webp" alt="Plāna lapa: treniņš Gym A ar vingrinājumiem" loading="lazy"></button>
</div></div></div>
<div class="blend rv"><img src="{A}desk-pdf.webp" alt="Kristers pie datora veido treniņu plānu" loading="lazy"><div class="blend__card"><h3 class="blend__h">Katrs plāns<br><span class="gk">iet caur manām</span><br>rokām</h3>
<div class="x-log"><header><span>Šīs nedēļas izmaiņas · 6. nedēļa</span></header>
<div class="row"><em class="up">Slodze</em><span>Pietupiens 3×8 → 4×6, jo pēdējās divas nedēļas RPE bija 6-7.</span></div>
<div class="row"><em class="chg">Laiks</em><span>Treniņš C saīsināts līdz 40 minūtēm. Šonedēļ tev ir garas darba dienas.</span></div>
<div class="row"><em class="add">Ieradums</em><span>10 minūšu pastaiga pēc vakariņām. Miegs atskaitē krities otro nedēļu.</span></div>
<div class="row"><em class="up">Tehnika</em><span>Rumānijas vilkme: jauns video ar trim norādēm no mūsu treniņa.</span></div>
<p class="x-cap">Parauga dati</p></div></div></div>
</div></section>

<section class="ch dark" id="atskaite"><div class="wrap">{chh("04", 'Iknedēļas<br><span class="gk">atskaite</span>')}
<div class="beat beat--fit"><div class="beat__t"><h3 class="h3 rv">Svētdien, <span class="hl">divas minūtes</span></h3>
<p class="lead rv">Tu atzīmē, kā gāja, es izlasu un pirmdienas rītā atsūtu korekciju. Tā es <b class="hl">laicīgi pamanu, kad tev nesanāk,</b> nevis uzzinu to pēc mēneša.</p>
<div class="stats stats--duo"><div class="rv"><b>2 min</b><span>tavs laiks svētdienā</span></div><div class="rv"><b>52</b><span>atskaites gadā, katru lasu pats</span></div></div></div>
<div class="beat__m"><div class="x-phone rv" aria-label="Atskaites forma telefonā"><div class="x-phone__in">
<p class="m">Svētdiena · 6. nedēļa</p><h4>Kā gāja šonedēļ?</h4>
<div class="fld"><div class="top"><span>Enerģija</span><b>7 / 10</b></div><div class="bar"><i style="width:70%"></i></div></div>
<div class="fld"><div class="top"><span>Miegs vidēji</span><b>6,4 h</b></div><div class="bar"><i style="width:52%"></i></div></div>
<div class="fld"><div class="top"><span>Stress</span><b>6 / 10</b></div><div class="bar"><i style="width:60%"></i></div></div>
<div class="fld"><div class="top"><span>Treniņi</span><b>3 / 3</b></div><div class="dots"><i class="on">A</i><i class="on">B</i><i class="on">C</i></div></div>
<div class="fld"><div class="top"><span>Uzturs pēc plāna</span><b>5 / 7 dienas</b></div><div class="dots"><i class="on"></i><i class="on"></i><i class="on"></i><i class="on"></i><i class="on"></i><i></i><i></i></div></div>
<div class="note">Darbā traka nedēļa. Treniņi notika, bet vakaros ēdu vēlu un aizmiegu pēc pusnakts.</div>
<div class="send">Nosūtīt Kristeram</div></div></div></div></div>
<div class="cblend rv"><img src="{A}desk-curved.webp" alt="Kristers pie monitora pārskata klienta atskaiti" loading="lazy"><div class="cblend__t">
<h3 class="h3 rv">Pirmdienas <span class="hl">rīts</span></h3>
<div class="x-reply rv"><div class="x-reply__head"><img src="{E}avatar.webp" alt="Kristers Ansons"><div><strong>Kristers</strong><span>Korekcija · 6. nedēļa</span></div></div>
<p>Treniņi visi trīs, pat šādā nedēļā. Tas ir galvenais, un tas ir tavs nopelns.</p>
<p>Miegs ir tas, kas tagad bremzē atjaunošanos, tāpēc treniņš C šonedēļ ir īsāks un vakarā pievienojam vienu ieradumu: pēdējā ēdienreize līdz 20:00. Uzraksti trešdien, kā sanāk.</p></div>
<p class="lead rv">Atskaite ir <b class="hl">saruna, kas notiek katru nedēļu,</b> arī tajās nedēļās, kad mēs netiekamies.</p></div></div>
</div></section>

<section class="ch lite" id="uzturs"><div class="wrap">{chh("05", '<span class="grad-dark">Uztura</span><br>vadlīnijas')}
<div class="beat beat--flip beat--fit"><div class="beat__t"><h3 class="h3 rv">Bez diētas, kas beidzas <span class="hl">pēc trim nedēļām</span></h3>
<p class="lead rv">Tavi pieci skaitļi, šķīvja modelis, parauga diena un ēdienreizes no parasta Latvijas veikala.</p>
<ul class="ticks rv"><li>Kalorijas un olbaltumvielas, aprēķinātas tieši tev.</li><li>Treniņa dienas ēšanas ritms.</li><li>Receptes ar gramiem un makroelementiem.</li><li>Kā ēst ārpus mājām un neizjaukt nedēļu.</li></ul></div>
<div class="beat__m"><div class="beat__stick">{fig(A+"food.webp", "Kristers virtuvē gatavo ēdienu", "50% 35%", "Receptes, ko gatavoju pats")}</div></div></div>
<div class="prog rv"><h3 class="h3">Lapas no <span class="hl">plāna</span></h3><div class="prog__row x-pages">
<figure class="prog__f rv" data-full="{E}plan-10.webp"><div class="ph prog__i"><img src="{E}plan-10.webp" alt="Plāna lapa: uzturs, pieci skaitļi" loading="lazy"></div><figcaption><b>Pieci skaitļi</b><span>Kalorijas, olbaltumvielas, ogļhidrāti, tauki un ūdens tavam mērķim.</span></figcaption></figure>
<figure class="prog__f rv" data-full="{E}plan-11.webp"><div class="ph prog__i"><img src="{E}plan-11.webp" alt="Plāna lapa: parauga diena" loading="lazy"></div><figcaption><b>Parauga diena</b><span>No brokastīm līdz vakariņām, ar gramiem un laikiem.</span></figcaption></figure>
<figure class="prog__f rv" data-full="{E}uzturs-edienreizes.webp"><div class="ph prog__i"><img src="{E}uzturs-edienreizes.webp" alt="Uztura gids: ēdienreizes un labākais no veikala" loading="lazy"></div><figcaption><b>Ēdienreizes</b><span>Vienkārši, garšīgi un no parasta veikala.</span></figcaption></figure>
</div></div>
</div></section>

<section class="ch dark" id="atbalsts"><div class="wrap">{chh("06", 'Atbalsts<br><span class="gk">starp sarunām</span>')}
<div class="beat beat--fit"><div class="beat__t"><h3 class="h3 rv">Jautājums <span class="hl">nepaliek bez atbildes</span></h3>
<p class="lead rv">Raksti vai iesūti balss ziņu, un darba dienās es atbildu <b class="hl">24 stundu laikā.</b> Aizņemts aprīkojums, komandējums vai smaga nedēļa - atrodam risinājumu tajā pašā dienā.</p>
<div class="stats stats--duo"><div class="rv"><b>24 h</b><span>atbilde darba dienās</span></div><div class="rv"><b>1</b><span>čats ar mani, ne ar asistentu</span></div></div></div>
<div class="beat__m"><div class="x-chat rv" aria-label="Sarakstes piemērs"><div class="x-chat__top"><img src="{E}avatar.webp" alt=""><div><strong>Kristers Ansons</strong><span>Ansoneri Elite</span></div></div><div class="x-chat__b">
<div class="msg you">Zālē aizņemts pietupienu statīvs. Ko darīt?<small>18:42</small></div>
<div class="msg me">Šodien bulgāru izklupieni, 3×10 katrai kājai, RPE 8. Stimuls tas pats. Video ir Hevy pie vingrinājuma.<small>18:49</small></div>
<div class="msg you">Rīt lidoju uz Viļņu, zāles nebūs.<small>18:51</small></div>
<div class="msg me"><div class="voice"><i></i>{wave}</div><small>0:41 · 18:58</small></div>
<div class="msg me">Ieliku Hevy 25 minūšu viesnīcas treniņu ar savu svaru. Svētdien atskaitē atzīmē, kā gāja.<small>18:59</small></div>
<div class="msg you">Super, paldies<small>19:02</small></div></div></div></div></div>
<div class="blend rv"><img src="{A}recovery-sauna.webp" alt="Kristers ar draugiem pēc pirts" loading="lazy" style="object-position:50% 40%"><div class="blend__card"><h3 class="blend__h">Atbalsts<br><span class="gk">ķermenim un galvai</span></h3>
<div class="sci4"><div><span class="sci4__n">01</span><b>Fiziski</b><p>Aizvietojam vingrinājumu, pielāgojam slodzi sāpošam plecam vai saīsinām treniņu.</p></div><div><span class="sci4__n">02</span><b>Mentāli</b><p>Kad motivācija pazūd vai dzīvē ir smaga nedēļa, runājam par to, kas tiešām notiek.</p></div><div><span class="sci4__n">03</span><b>Kad dzīve mainās</b><p>Ceļojums, slimība vai jauns darbs. Plāns mainās tajā pašā nedēļā.</p></div><div><span class="sci4__n">04</span><b>Atjaunošanās</b><p>Miegs, pirts un vieglās nedēļas ir ieplānotas tāpat kā treniņi.</p></div></div></div></div>
</div></section>

<section class="ch lite" id="progress"><div class="wrap">{chh("07", '<span class="grad-dark">Testēšana</span><br>un progress')}
<div class="beat beat--fit"><div class="beat__t"><h3 class="h3 rv">Ko mēra, to var <span class="hl">vadīt</span></h3>
<p class="lead rv">Pirmajā nedēļā nosakām tavu sākumpunktu, un ik pēc četrām nedēļām salīdzinām. Tu redzi progresu skaitļos, ne tikai spogulī.</p>
<ul class="cred x-cred">{"".join(f'<li class="rv"><span class="cred__k">{k}</span><div><b>{b}</b><span>{s}</span></div></li>' for k, b, s in [("01", "Kustību pārbaude", "Mobilitāte, stabilitāte un asimetrijas."), ("02", "Spēka testi", "Aprēķinātais maksimums galvenajos vingrinājumos."), ("03", "Kardio tests", "Izturība un pulss: cik ātri tu atjaunojies."), ("04", "Mērījumi un foto", "Apkārtmēri, svars un foto vienādā gaismā."), ("05", "Atskaišu tendences", "Miegs, enerģija un stress nedēļu pa nedēļai.")])}</ul></div>
<div class="beat__m"><div class="beat__stick">{chart}</div></div></div>
<div class="prog rv"><h3 class="h3">Progress foto: <span class="hl">mans piemērs</span></h3><div class="prog__row">
<figure class="prog__f rv"><div class="ph prog__i"><img src="{A}prog-1-youth.webp" alt="Kristers 2014. gadā" loading="lazy"></div><figcaption><b>2014</b><span>Muskuļi redzami galvenokārt zemā tauku procenta dēļ. Lielākais fokuss - izturība.</span></figcaption></figure>
<figure class="prog__f rv"><div class="ph prog__i"><img src="{A}prog-2-after-cycling.webp" alt="Kristers 2024. gadā" loading="lazy"></div><figcaption><b>2024</b><span>Ļoti zems tauku procents no profesionālās riteņbraukšanas, bet bez muskuļu apjoma.</span></figcaption></figure>
<figure class="prog__f rv"><div class="ph prog__i"><img src="{A}prog-3-now.webp" alt="Kristers 2026. gadā" loading="lazy" class="prog__zoom"></div><figcaption><b>2026</b><span>Vispusīga attīstība, īpaši ķermeņa augšdaļā. To pašu salīdzināšanu darām ar tavām bildēm.</span></figcaption></figure>
</div></div>
<div class="blend rv"><img src="{A}rsu-blazer.webp" alt="Kristers diskusijā RSU" loading="lazy"><div class="blend__card"><h3 class="blend__h">Zinātne<br><span class="gk">aiz katra testa</span></h3>
<div class="sci4"><div><span class="sci4__n">01</span><b>Sporta zinātne</b><p>Periodizācija un progresīvā slodze. Forma aug posmos, nevis tiek iztērēta.</p></div><div><span class="sci4__n">02</span><b>Pētniecība</b><p>Doktorants sporta zinātnē un jaunais pētnieks RSU. Testēšana ir mans ikdienas darbs.</p></div><div><span class="sci4__n">03</span><b>Psiholoģija</b><p>Ko tu jūti, ir tikpat svarīgi kā tas, ko rāda svari.</p></div><div><span class="sci4__n">04</span><b>Godīgi skaitļi</b><p>Vienādi apstākļi katru reizi, lai salīdzinājums kaut ko nozīmē.</p></div></div></div></div>
</div></section>

<section class="ch dark" id="materiali"><div class="wrap">{chh("08", 'Materiāli,<br><span class="gk">kas paliek tev</span>')}
<div class="cl-intro rv"><h3 class="h3">Mērķis ir <span class="gk">neatkarība</span></h3><p class="lead">Viss, ko iemācies, paliek tev arī pēc sadarbības. <b class="hl">Ar laiku tu proti vadīt savu formu pats</b> - tā es mēru savu darbu.</p></div>
{lib}
</div></section>

<section class="offer"><div class="wrap">
  <div class="close7 rv"><p class="close7__q">Ansoneri<br>Elite</p><span class="close7__sub">300 € mēnesī · 4 konsultācijas · plāns, kas mainās līdz ar tevi</span><a class="cta" href="../index.html#mentor">Uz sākumlapu</a></div>
</div></section>
</main>
<footer class="foot5"><div class="wrap">
  <div class="foot6__lock"><span class="kl foot6__kl"><span class="kl__first">Kristers</span><span class="kl__last">Ansons<span class="kl__sq"></span></span></span><div class="foot5__line"></div></div>
  <p class="foot5__copy">© 2026 Ansoneri, Rīga</p>
</div></footer>
<dialog id="lb"><form method="dialog"><button aria-label="Aizvērt">×</button></form><img alt=""></dialog>
{script}
<script>
(function(){{var lb=document.getElementById('lb'),im=lb.querySelector('img');
document.querySelectorAll('[data-full]').forEach(function(b){{b.addEventListener('click',function(){{im.src=b.dataset.full;im.alt=b.querySelector('img').alt;if(lb.showModal)lb.showModal();else window.open(b.dataset.full,'_blank')}})}});
lb.addEventListener('click',function(e){{if(e.target===lb)lb.close()}});}})();
</script>
</body></html>
'''

out = ROOT / "elite" / "index.html"
out.write_text(head + page, encoding="utf-8")
print("wrote", out, len(head + page))
