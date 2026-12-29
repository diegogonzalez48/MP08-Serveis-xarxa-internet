"""Genera els dibuixos de MP08.

    python3 eines/dibuixos/genera.py    ->  docs/assets/images/*.svg

Els SVG es desen al repositori: el web no carrega cap script ni cap CDN.
Per canviar un dibuix, edita aquest fitxer i torna'l a executar; no retoquis
els SVG a mà. L'estil (estil.py) és el mateix que el de MP07.
"""
import pathlib
from estil import *


def zona(d, x, y, w, h, nom, color, fons, ratlla=""):
    d.caixa(x, y, w, h, fons, color, 12, 1.6, ratlla)
    d.text(x + 14, y + 23, nom, 15, color, "start", 700)


def nota(d, y, *linies):
    d.caixa(28, y, 744, 18 + 22 * len(linies), GRIS_C, VORA, 8)
    for i, l in enumerate(linies):
        d.text(44, y + 24 + i * 22, l, 14, anc="start")


def mur(d, cx, cy, color=VERMELL):
    d.caixa(cx - 9, cy - 27, 18, 54, FONS, color, 2, 2)
    d._(f'<path d="M{cx-9} {cy-14}h18M{cx-9} {cy}h18M{cx-9} {cy+14}h18M{cx} {cy-27}v13M{cx-4} {cy-14}v14M{cx+4} {cy}v14M{cx} {cy+14}v13" stroke="{color}" stroke-width="1.8"/>')


def creu(d, cx, cy):
    d._(f'<circle cx="{cx}" cy="{cy}" r="14" fill="{VERMELL}"/><path d="M{cx-5} {cy-5}l10 10m0-10l-10 10" stroke="#fff" stroke-width="3" stroke-linecap="round"/>')


def laboratori():
    d = Dibuix("laboratori", 546, "L'empresa simulada",
        "Internet arriba a IPFire, que separa dues zones. A la verda, la xarxa interna, hi ha us1, us2, Windows Server i els "
        "clients. A la taronja, la DMZ, hi ha Zentyal i FreePBX.")
    d.nuvol(400, 92); d.text(398, 98, "Internet", 13, pes=600)
    d.text(452, 86, "DNS del professorat · OVH", 14, SUAU, "start"); d.text(452, 106, "Amazon EC2 · casa (DDNS)", 14, SUAU, "start")
    d.linia([(400, 110), (400, 158)], TINTA, 3)
    zona(d, 28, 226, 450, 236, "Zona verda · xarxa interna", TEAL, TEAL_C)
    zona(d, 502, 226, 270, 236, "Zona taronja · DMZ", TARONJA, TARONJA_C)
    d.linia([(380, 185), (253, 185), (253, 226)], TEAL, 3); d.linia([(420, 185), (637, 185), (637, 226)], TARONJA, 3)
    mur(d, 400, 185); d.etiqueta(340, 158, "IPFire", VERMELL, FONS, 14)
    for x, y, n, a, b in ((78, 300, "us1", "DNS primari", "Kea · Apache"), (294, 300, "us2", "DNS secundari", "Nginx"), (78, 400, "Windows Server", "DNS del subdomini", "IIS")):
        d.servidor(x, y, TEAL); d.text(x + 34, y - 10, n, 15, anc="start", pes=700); d.text(x + 34, y + 10, a, 14, SUAU, "start"); d.text(x + 34, y + 29, b, 14, SUAU, "start")
    d.pc(294, 400, BLAU); d.text(328, 390, "Clients", 15, anc="start", pes=700); d.text(328, 410, "Windows 11 · Ubuntu", 14, SUAU, "start"); d.text(328, 429, "telèfons IP", 14, SUAU, "start")
    for y, n, a, b in ((300, "Zentyal 8.1", "correu · SOGo · Jabber", "domini"), (400, "FreePBX 17", "telefonia IP", "")):
        d.servidor(544, y, TARONJA); d.text(578, y - 10, n, 15, anc="start", pes=700); d.text(578, y + 10, a, 14, SUAU, "start"); d.text(578, y + 29, b, 14, SUAU, "start")
    nota(d, 478, "El que es publica a Internet va a la DMZ: si algú hi entra, encara no és a la xarxa interna.")
    return d


def dns():
    d = Dibuix("dns-resolucio", 610, "Qui sap on és www.example.com?",
        "El client pregunta al resolutor. El resolutor pregunta a l'arrel, que l'envia a .com; pregunta a .com, que l'envia als "
        "servidors d'example.com, i aquests donen l'adreça 192.0.2.80. El resolutor respon al client i ho desa a la caché.")
    d.pc(90, 300, BLAU); d.text(90, 344, "Client", 15, pes=700)
    d.servidor(330, 300, TEAL); d.text(330, 348, "Resolutor", 15, pes=700); d.text(330, 368, "us1, amb caché", 14, SUAU)
    d.linia([(122, 286), (296, 286)], BLAU, 3, fletxa=True); d.linia([(296, 314), (122, 314)], TEAL, 3, fletxa=True)
    d.numero(208, 262, 1, BLAU); d.text(208, 238, "consulta recursiva", 14, BLAU, pes=600)
    d.numero(208, 340, 8); d.text(208, 372, "192.0.2.80", 14, TEAL, pes=700, mono=True)
    for y, nom, qui, resp, a, b, c in ((120, "Arrel ( . )", "sap qui porta .com", "«Pregunta a .com»", 2, 3, LILA), (300, ".com", "domini de primer nivell", "«Pregunta a example.com»", 4, 5, TARONJA), (470, "example.com", "servidor autoritari", "«És la 192.0.2.80»", 6, 7, VERMELL)):
        d.servidor(620, y, c); d.text(652, y - 4, nom, 15, c, "start", 700); d.text(652, y + 15, qui, 12, SUAU, "start")
        dy = (y - 300) * .62
        x0, y0 = 366, 300 + (y - 300) * .16
        d.linia([(x0, y0 - 9), (586, y - 9)], SUAU, 2.2, fletxa=True); d.linia([(586, y + 9), (x0, y0 + 9)], c, 2.2, fletxa=True)
        recta = lambda px, d0: y0 + d0 + (y - y0) * (px - x0) / (586 - x0)
        d.numero(440, recta(440, -9) - 22, a, SUAU); d.numero(510, recta(510, 9) + 22, b, c)
        d.text(786, y + 44, resp, 14, c, "end", 600)
    nota(d, 536, "El client fa una sola pregunta i vol la resposta final. El resolutor va seguint pistes (consultes iteratives).",
         "La pròxima vegada, si el TTL no ha caducat, respon de la caché: només els passos 1 i 8.")
    return d


def dora():
    d = Dibuix("dhcp-dora", 700, "Com rep una adreça un equip nou",
        "Quatre missatges: DISCOVER i REQUEST del client per difusió; OFFER i ACK del servidor. La concessió dura una hora: al 50 % "
        "es renova amb el mateix servidor, al 87,5 % amb qualsevol, i al 100 % es perd l'adreça.")
    d.pc(120, 92, BLAU); d.servidor(680, 92, TARONJA)
    d.text(120, 134, "Client", 15, pes=700); d.text(120, 154, "0.0.0.0", 14, SUAU, mono=True)
    d.text(680, 138, "Servidor (Kea)", 15, pes=700); d.text(680, 158, "192.168.150.10", 14, SUAU, mono=True)
    for x in (120, 680): d.linia([(x, 168), (x, 478)], VORA, 2, "4 5")
    for i, (m, f, tipus, torna) in enumerate((("DISCOVER", "Hi ha cap servidor?", "difusió: ho sent tothom", 0), ("OFFER", "T'ofereixo la 192.168.150.105", "", 1), ("REQUEST", "Accepto l'oferta d'aquest servidor", "difusió: així els altres servidors la retiren", 0), ("ACK", "Confirmat, durant 1 hora", "", 1))):
        y = 206 + i * 80; c, fc = (TARONJA, TARONJA_C) if torna else (BLAU, BLAU_C)
        d.numero(60, y, i + 1, c); a, b = (668, 132) if torna else (132, 668)
        d.linia([(a, y), (b, y)], c, 2.5, "" if torna else "9 5", True); d.etiqueta(400, y, m, c, fc, 14)
        d.text(400, y - 22, "«" + f + "»", 14, c, pes=600); d.text(400, y + 29, tipus, 13, SUAU)
    d.text(28, 516, "I després? L'adreça és de lloguer", 16, TEAL, "start", 700)
    x = lambda p: 28 + p * 7.44
    for a, b, c, f, t in ((0, 50, TEAL, TEAL_C, "la fa servir"), (50, 87.5, BLAU, BLAU_C, "demana renovar"), (87.5, 100, VERMELL, VERMELL_C, "corre!")):
        d.caixa(x(a), 534, x(b) - x(a), 34, f, c, 0); d.text((x(a) + x(b)) / 2, 556, t, 14, c, pes=600)
    for p, t, a in ((0, "0 min", "start"), (50, "T1 · 30 min", "middle"), (87.5, "T2 · 52,5 min", "middle"), (100, "60 min", "end")):
        d.text(x(p) if p != 100 else 772, 590, t, 13, TINTA, a, 600)
    nota(d, 612, "T1 (50 %): demana renovar al mateix servidor. T2 (87,5 %): ho demana a qualsevol, per difusió.", "Si arriba al 100 % sense resposta, perd l'adreça i torna a començar amb un DISCOVER.")
    return d


def llocs():
    d = Dibuix("web-llocs-virtuals", 500, "Un servidor, una IP i tres webs",
        "Tres noms diferents resolen a la mateixa adreça 192.168.150.10. El servidor mira la capçalera Host i envia cada petició a la "
        "carpeta del seu lloc virtual. Si cap nom coincideix, respon el primer lloc.")
    d.text(122, 78, "El navegador demana", 14, SUAU); d.text(400, 78, "Una sola adreça", 14, SUAU); d.text(660, 78, "Cada lloc, la seva carpeta", 14, SUAU)
    files = (("intranet.asix2.lan", "/var/www/intranet", BLAU, BLAU_C), ("botiga.asix2.lan", "/var/www/botiga", LILA, LILA_C), ("192.168.150.10", "el primer lloc", TARONJA, TARONJA_C))
    for i, (h, carpeta, c, f) in enumerate(files):
        y = 128 + i * 100
        d.caixa(28, y - 32, 218, 64, FONS, c, 9, 2); d._(f'<path d="M28 {y-12}h218" stroke="{c}" stroke-width="1.6"/>')
        for k in range(3): d._(f'<circle cx="{42+k*12}" cy="{y-22}" r="3.4" fill="{c}"/>')
        d.text(137, y + 14, h, 14, c, pes=700, mono=True)
        d.linia([(246, y), (300, y), (340, 228)], c, 2.6, fletxa=True)
        d.linia([(460, 228), (500, y), (548, y)], c, 2.6, fletxa=True)
        d.caixa(550, y - 26, 222, 52, f, c, 9, 2); d.text(661, y + 5, carpeta, 14, c, pes=700, mono=i < 2)
    d.caixa(340, 158, 120, 140, FONS, TEAL, 12, 2.4); d.servidor(400, 206, TEAL); d.text(400, 252, "us1", 15, pes=700); d.text(400, 274, "mira «Host»", 14, SUAU)
    d.text(400, 322, "192.168.150.10", 14, TEAL, pes=700, mono=True)
    nota(d, 386, "GET / HTTP/1.1   +   Host: intranet.asix2.lan   →   ServerName d'Apache, server_name de Nginx.", "Amb HTTPS, el nom també va al començament de TLS (SNI): el servidor ha de triar el certificat", "abans de llegir la petició. Sense cap coincidència, surt el primer lloc: deixa-hi una pàgina buida.")
    return d


def tls():
    d = Dibuix("https-tls", 640, "Què passa abans que surti el cadenat",
        "El client i el servidor es presenten i pacten claus. El servidor envia el certificat i el client comprova la cadena fins a una CA "
        "de confiança, el nom i la data. Després, tot va xifrat.")
    d.pc(110, 90, BLAU); d.servidor(690, 90, TEAL); d.text(110, 132, "Navegador", 15, pes=700); d.text(690, 136, "Servidor web", 15, pes=700)
    for x in (110, 690): d.linia([(x, 146), (x, 398)], VORA, 2, "4 5")
    for y, n, dreta, m, det, c, f in ((178, 1, 1, "Hola! Vull intranet.asix2.lan", "ClientHello: versions, clau efímera i SNI. Encara es pot llegir.", BLAU, BLAU_C), (246, 2, 0, "Aquí tens el meu certificat", "ServerHello amb la seva clau. El certificat ja va xifrat.", TEAL, TEAL_C)):
        a, b = (122, 678) if dreta else (678, 122)
        d.linia([(a, y), (b, y)], c, 2.6, fletxa=True); d.etiqueta(400, y, m, c, f, 14); d.text(400, y + 29, det, 13, SUAU); d.numero(60, y, n, c)
    d.numero(60, 314, 3, LILA); d.caixa(92, 294, 300, 40, LILA_C, LILA, 8); d.text(242, 319, "El navegador comprova el certificat", 14, LILA, pes=600)
    d.numero(60, 372, 4)
    d.caixa(122, 356, 556, 32, TEAL, TEAL, 16); d.text(400, 377, "GET /  ·  contrasenyes  ·  galetes: tot xifrat", 14, "#ffffff", pes=600)
    zona(d, 28, 414, 744, 146, "Pas 3: tres preguntes", LILA, LILA_C)
    for i, (t, a, b) in enumerate((("Qui el signa?", "Una cadena que arriba", "a una CA de confiança"), ("És per a aquest nom?", "El nom ha de ser a", "subjectAltName"), ("És vigent?", "Entre les dues dates", "i sense revocar"))):
        x = 44 + i * 242; d.caixa(x, 448, 228, 96, FONS, LILA, 8); d.text(x + 114, 474, t, 15, LILA, pes=700); d.text(x + 114, 500, a, 14); d.text(x + 114, 521, b, 14)
    nota(d, 574, "Un sol «no» i surt l'avís. Acceptar-lo per costum és treure el pany: a l'aula, instal·la la CA.")
    return d


def ftp():
    d = Dibuix("ftp-modes", 640, "FTP: qui obre la segona connexió?",
        "A tots dos modes, el client obre el control cap al port 21. En mode actiu, el servidor obre la connexió de dades cap al client i el "
        "tallafoc la bloqueja. En mode passiu, el client obre també la de dades, cap a un port alt del servidor.")
    for k, (nom, c, f) in enumerate((("Mode actiu", VERMELL, VERMELL_C), ("Mode passiu", TEAL, TEAL_C))):
        y = 62 + k * 226
        d.caixa(28, y, 744, 210, FONS, c, 12, 1.8); d.text(44, y + 27, nom, 17, c, "start", 700)
        d.text(756, y + 27, ("Falla darrere d'un tallafoc o un NAT", "Funciona: totes dues surten del client")[k], 14, SUAU, "end")
        d.pc(84, y + 104, BLAU); d.text(84, y + 146, "Client", 15, pes=700); mur(d, 190, y + 108, SUAU); d.text(190, y + 156, "tallafoc", 13, SUAU)
        d.servidor(716, y + 104, TARONJA); d.text(716, y + 150, "Servidor", 15, pes=700)
        d.linia([(116, y + 84), (676, y + 84)], BLAU, 2.8, fletxa=True); d.etiqueta(410, y + 84, ("control · port 21 · «PORT: escolto al 50000»", "control · port 21 · «PASV: on em connecto?»")[k], BLAU, BLAU_C, 13)
        if k == 0:
            d.linia([(676, y + 130), (214, y + 130)], VERMELL, 2.8, "9 5", True); d.etiqueta(440, y + 130, "dades · del port 20 al 50000", VERMELL, VERMELL_C, 13); creu(d, 190, y + 122)
        else:
            d.linia([(116, y + 130), (676, y + 130)], TEAL, 2.8, fletxa=True); d.etiqueta(410, y + 130, "dades · cap al port 40001", TEAL, TEAL_C, 13)
        d.text(44, y + 192, ("El servidor intenta entrar a casa del client, i ningú li ha obert la porta.", "El servidor ha de tenir obert el 21 i el rang passiu (40000–40100).")[k], 14, anc="start")
    nota(d, 518, "SFTP ho resol tot amb una sola connexió xifrada al port 22: no té modes, ni rang de ports.", "Per això és l'opció recomanada. FTP sense TLS envia la contrasenya en clar.")
    d.text(28, 610, "Línia discontínua: connexió que no arriba.", 14, SUAU, "start")
    return d


def cami():
    d = Dibuix("correu-cami", 560, "El viatge d'un correu, d'Anna a Pere",
        "Anna envia el missatge al seu servidor pel port 587. El servidor pregunta al DNS el registre MX d'altre.cat i lliura el missatge "
        "pel port 25. Dovecot el desa a la bústia i Pere el llegeix per IMAP, port 993.")
    zona(d, 28, 62, 300, 330, "asix2.lan", BLAU, BLAU_C); zona(d, 472, 62, 300, 330, "altre.cat", TARONJA, TARONJA_C)
    d.pc(178, 128, BLAU); d.text(214, 126, "Anna", 15, anc="start", pes=700); d.text(214, 145, "Thunderbird", 13, SUAU, "start")
    d.servidor(178, 306, BLAU); d.text(178, 352, "Postfix", 15, pes=700); d.text(178, 372, "MTA de sortida", 13, SUAU)
    d.linia([(178, 154), (178, 276)], BLAU, 3, fletxa=True); d.etiqueta(178, 214, "587 · amb contrasenya i TLS", BLAU, FONS, 13); d.numero(48, 214, 1, BLAU)
    d.servidor(400, 150, LILA); d.text(400, 114, "DNS", 15, LILA, pes=700)
    d.linia([(208, 284), (372, 180)], LILA, 2.4, "6 4", False, True); d.numero(400, 200, 2, LILA); d.text(400, 232, "MX d'altre.cat?", 13, LILA, pes=600)
    d.linia([(206, 318), (524, 318)], TARONJA, 3, fletxa=True); d.etiqueta(400, 318, "25 · SMTP", TARONJA, FONS, 13); d.numero(400, 284, 3, TARONJA)
    d.servidor(554, 306, TARONJA); d.text(554, 352, "Postfix", 15, pes=700); d.text(554, 372, "MTA d'entrada", 13, SUAU)
    d.servidor(700, 306, TARONJA); d.text(700, 352, "Dovecot", 15, pes=700); d.text(700, 372, "bústia Maildir", 13, SUAU)
    d.linia([(580, 306), (674, 306)], TARONJA, 3, fletxa=True); d.text(627, 294, "LMTP", 13, TARONJA, pes=600); d.numero(627, 268, 4, TARONJA)
    d.pc(700, 128, TARONJA); d.text(664, 126, "Pere", 15, anc="end", pes=700); d.text(664, 145, "Thunderbird", 13, SUAU, "end")
    d.linia([(700, 276), (700, 154)], TARONJA, 3, fletxa=True); d.etiqueta(664, 214, "993 · IMAP amb TLS", TARONJA, FONS, 13); d.numero(568, 214, 5, TARONJA)
    d.text(28, 424, "Cada port, la seva feina", 16, TEAL, "start", 700)
    nota(d, 438, "587: el client d'Anna. Sempre amb usuari, contrasenya i TLS.", "25: només entre servidors. Un servidor que hi accepta correu de tothom i per a tothom és un open relay.", "993: llegir. Els missatges es queden al servidor i es veuen iguals al mòbil i a l'ordinador.")
    return d


def dmarc():
    d = Dibuix("correu-autenticacio", 640, "És de debò d'asix2.lan? SPF, DKIM i DMARC",
        "SPF mira si la IP que envia és autoritzada. DKIM mira si la signatura és vàlida. DMARC demana que almenys un dels dos passi i que "
        "el domini coincideixi amb el del From visible. Si no, s'aplica la política del domini.")
    d.caixa(200, 62, 400, 60, GRIS_C, SUAU, 10); d.text(400, 87, "Arriba un correu que diu:", 14, SUAU); d.text(400, 109, "From: anna@asix2.lan", 15, pes=700, mono=True)
    for x, nom, c, f, q, det, dom in ((28, "SPF · el sobre", BLAU, BLAU_C, "La IP que envia és a la llista", "TXT: v=spf1 mx -all", "És el domini del sobre"), (412, "DKIM · la signatura", LILA, LILA_C, "La signatura és vàlida", "clau a selector._domainkey", "És el domini que signa (d=)")):
        d.linia([(400, 122), (400, 140), (x + 180, 140), (x + 180, 158)], c, 2.6, fletxa=True)
        zona(d, x, 160, 360, 172, nom, c, f)
        d.text(x + 16, 214, "1. " + q + "?", 15, anc="start", pes=600); d.text(x + 34, 236, det, 13, SUAU, "start", mono=True)
        d.text(x + 16, 274, "2. Coincideix amb el del From?", 15, anc="start", pes=600); d.text(x + 34, 296, dom + ".", 14, SUAU, "start"); d.text(x + 34, 316, "D'això se'n diu alineament.", 14, SUAU, "start")
        d.linia([(x + 180, 332), (x + 180, 354), (400, 354), (400, 374)], c, 2.6, fletxa=True)
    d.caixa(130, 376, 540, 44, TEAL, TEAL, 10); d.text(400, 404, "DMARC: n'hi ha prou que una de les dues digui sí i sí", 16, "#ffffff", pes=700)
    d.linia([(240, 420), (240, 456)], TEAL, 3, fletxa=True); d.linia([(560, 420), (560, 456)], VERMELL, 3, fletxa=True)
    d.caixa(28, 458, 360, 84, TEAL_C, TEAL, 10); d.text(208, 486, "Sí: autèntic", 16, TEAL, pes=700); d.text(208, 509, "Ve del domini que diu. No vol dir", 14); d.text(208, 529, "que el contingut sigui de fiar.", 14)
    d.caixa(412, 458, 360, 84, VERMELL_C, VERMELL, 10); d.text(592, 486, "No: mana la política del domini", 16, VERMELL, pes=700); d.text(592, 512, "p=none · p=quarantine · p=reject", 14, pes=600, mono=True); d.text(592, 532, "res   ·   brossa   ·   rebutjat", 13, SUAU)
    nota(d, 560, "Exemple: un butlletí enviat des de mailer.example passa SPF, però per al domini mailer.example.", "Com que no és el del From, no compta: sense DKIM propi, DMARC falla.")
    return d


def xmpp():
    d = Dibuix("xmpp-federacio", 480, "Xat federat: funciona com el correu",
        "Anna es connecta al servidor d'asix2.lan pel port 5222. Els dos servidors parlen entre ells pel 5269 i Pere és connectat al "
        "d'altre.cat pel 5222. Cada servidor troba l'altre amb un registre SRV del DNS.")
    zona(d, 28, 62, 330, 230, "asix2.lan", BLAU, BLAU_C); zona(d, 442, 62, 330, 230, "altre.cat", TARONJA, TARONJA_C)
    for x, s, n, c in ((82, 292, "anna@asix2.lan", BLAU), (718, 508, "pere@altre.cat", TARONJA)):
        d.pc(x, 170, c); d.servidor(s, 170, c); e = -1 if x > 400 else 1
        d.linia([(x + 32 * e, 170), (s - 32 * e, 170)], c, 3, doble=True); d.etiqueta((x + s) / 2, 170, "5222", c, FONS, 14)
        d.text((x + s) / 2, 200, "client – servidor", 13, SUAU); d.text(x + (-34 if e == 1 else 34), 232, n, 14, c, "start" if e == 1 else "end", 700, True)
        d.text(s, 218, "Prosody" if e == 1 else "ejabberd", 14, pes=700)
    d.linia([(324, 170), (476, 170)], TEAL, 3.4, doble=True); d.etiqueta(400, 170, "5269", TEAL, TEAL_C, 14); d.text(400, 134, "entre", 13, TEAL, pes=600); d.text(400, 150, "servidors", 13, TEAL, pes=600)
    d.linia([(400, 186), (400, 316)], LILA, 2.2, "5 4")
    d.caixa(120, 318, 560, 44, LILA_C, LILA, 9); d.text(400, 345, "DNS: _xmpp-server._tcp.altre.cat  SRV  …  5269", 14, LILA, pes=600, mono=True)
    nota(d, 382, "TLS protegeix cada tram, però els servidors llegeixen el missatge. Perquè només el llegeixin", "l'Anna i en Pere cal xifratge d'extrem a extrem (OMEMO). En un servei tancat, en canvi,", "normalment només parles amb qui hi té compte.")
    return d


def llista():
    d = Dibuix("llista-distribucio", 500, "Un correu, molts destinataris",
        "Anna escriu a docents@llistes.asix2.lan. El gestor comprova si en pot publicar, el passa per moderació si cal, hi afegeix les "
        "capçaleres de llista, l'arxiva i n'envia una còpia a cada subscriptor.")
    d.pc(82, 190, BLAU); d.text(82, 234, "Anna", 15, pes=700)
    d.linia([(116, 190), (222, 190)], BLAU, 3, fletxa=True); d.text(168, 176, "1 correu", 14, BLAU, pes=600)
    zona(d, 226, 62, 316, 292, "Gestor de llistes (Mailman)", TEAL, TEAL_C); d.text(240, 108, "docents@llistes.asix2.lan", 14, SUAU, "start", mono=True)
    for i, (a, b) in enumerate((("Pot publicar?", "és membre, mida correcta"), ("Cal moderar-lo?", "en espera fins que algú l'accepta"), ("Hi posa les capçaleres", "List-Id, List-Unsubscribe"), ("El guarda a l'arxiu", "públic, privat o cap"))):
        y = 146 + i * 54; d.numero(256, y, i + 1); d.text(280, y - 1, a, 15, anc="start", pes=600); d.text(280, y + 18, b, 13, SUAU, "start")
    for y, n in ((100, "Pau"), (170, "Marta"), (240, "Joan"), (310, "Laia")):
        d.linia([(542, 206), (590, 206), (590, y), (648, y)], TARONJA, 2.4, fletxa=True); d.pc(680, y, TARONJA); d.text(712, y + 5, n, 15, anc="start", pes=600)
    d.text(618, 382, "1 còpia per a cadascú", 14, TARONJA, pes=600)
    nota(d, 402, "Compte amb DMARC: la llista reenvia des d'una altra IP i sovint toca el missatge. Si no canvia el From", "o no respecta la signatura DKIM, el correu pot ser rebutjat.", "Una llista d'anuncis només deixa publicar els propietaris: és la que evita el «respon a tothom».")
    return d


def voip():
    d = Dibuix("voip-trucada", 620, "Una trucada són dues coses: avisar i parlar",
        "SIP, al port 5060, serveix per trucar, sonar, despenjar i penjar. La veu va a part, per RTP, en ports UDP alts. Si el tallafoc "
        "deixa passar SIP però no RTP, el telèfon sona i no se sent res.")
    xs = (110, 400, 690)
    d.pc(110, 92, BLAU); d.servidor(400, 92, TEAL); d.pc(690, 92, TARONJA)
    for x, a, b in zip(xs, ("Anna · 101", "FreePBX", "Pau · 102"), ("telèfon o Linphone", "centraleta", "telèfon o Linphone")):
        d.text(x, 138, a, 15, pes=700); d.text(x, 157, b, 13, SUAU); d.linia([(x, 168), (x, 470)], VORA, 2, "4 5")
    for i, (m, det, torna) in enumerate((("INVITE", "«Vull parlar amb 102»", 0), ("180 Ringing", "«Està sonant»", 1), ("200 OK", "«Ha despenjat»", 1), ("ACK", "«Rebut, comencem»", 0))):
        y = 198 + i * 50; c = LILA
        for a, b in (((688, 412), (388, 122)) if torna else ((122, 388), (412, 678))): d.linia([(a, y), (b, y)], c, 2.4, fletxa=True)
        d.etiqueta(255, y, m, c, LILA_C, 14); d.text(545, y - 10, det, 14, c, pes=600)
    d.caixa(122, 382, 556, 40, TEAL, TEAL, 20); d.text(400, 407, "La veu, als dos sentits: RTP (o SRTP, xifrada)", 15, "#ffffff", pes=700)
    y = 450
    for a, b in ((122, 388), (412, 678)): d.linia([(a, y), (b, y)], LILA, 2.4, fletxa=True)
    d.etiqueta(255, y, "BYE", LILA, LILA_C, 14); d.text(545, y - 10, "«Penjo»", 14, LILA, pes=600)
    d.caixa(28, 484, 360, 58, LILA_C, LILA, 9); d.text(208, 508, "SIP · senyalització", 15, LILA, pes=700); d.text(208, 529, "5060/UDP · amb TLS, 5061/TCP", 14)
    d.caixa(412, 484, 360, 58, TEAL_C, TEAL, 9); d.text(592, 508, "RTP · la veu", 15, TEAL, pes=700); d.text(592, 529, "10000–20000/UDP a la centraleta", 14)
    nota(d, 554, "Sona però no se sent res? SIP passa i RTP no: mira el tallafoc i el NAT.")
    return d


def video():
    d = Dibuix("video-directe", 590, "Del teu OBS a dos-cents espectadors",
        "OBS envia el vídeo a MediaMTX per RTMP o SRT. El servidor el reparteix per WebRTC, amb menys de mig segon de retard, o per HLS, "
        "amb 6 a 30 segons de retard però fàcil de repartir a molta gent. Amb HLS adaptatiu, el reproductor tria la qualitat.")
    d.pc(84, 180, BLAU); d.text(84, 224, "OBS Studio", 15, pes=700); d.text(84, 243, "càmera i pantalla", 13, SUAU)
    d.linia([(118, 180), (308, 180)], BLAU, 3, fletxa=True); d.etiqueta(212, 180, "RTMP 1935", BLAU, BLAU_C, 14); d.text(212, 210, "o SRT 8890/UDP", 13, SUAU)
    d.text(212, 152, "1 flux de pujada", 14, BLAU, pes=600)
    d.caixa(310, 116, 140, 146, FONS, TEAL, 12, 2.4); d.servidor(380, 166, TEAL); d.text(380, 214, "MediaMTX", 15, pes=700); d.text(380, 236, "rep, converteix", 13, SUAU); d.text(380, 252, "i reparteix", 13, SUAU)
    for y, m, r, q, c, f in ((112, "WebRTC 8889", "menys de 0,5 s", "Preguntes en directe", LILA, LILA_C), (246, "HLS 8888", "de 6 a 30 s", "Molta gent alhora", TARONJA, TARONJA_C)):
        d.linia([(450, 188), (476, 188), (476, y), (648, y)], c, 3, fletxa=True); d.etiqueta(558, y, m, c, f, 14)
        d.text(558, y - 22, "retard: " + r, 13, SUAU); d.pc(682, y, c); d.text(682, y + 42, q, 14, c, pes=600)
    d.text(28, 326, "HLS adaptatiu: el vídeo a trossos i en diverses qualitats", 16, TEAL, "start", 700)
    tria = (2, 2, 0, 0, 1, 2)
    for r, (n, b) in enumerate((("1080p", "5 Mbit/s"), ("720p", "3 Mbit/s"), ("360p", "0,8 Mbit/s"))):
        y = 344 + r * 38; d.text(28, y + 20, n, 14, anc="start", pes=700); d.text(84, y + 20, b, 13, SUAU, "start")
        for k in range(6):
            on = 2 - tria[k] == r
            d.caixa(176 + k * 100, y, 92, 28, TARONJA if on else GRIS_C, TARONJA if on else VORA, 5); d.text(222 + k * 100, y + 19, f"tros {k+1}", 13, "#ffffff" if on else SUAU, pes=700 if on else 400)
    d.text(28, 480, "El Wi-Fi empitjora al tros 3: el reproductor baixa de qualitat en lloc d'aturar-se, i després torna a pujar.", 14, anc="start")
    nota(d, 498, "Qui paga la línia? 200 espectadors × 3 Mbit/s = 600 Mbit/s de sortida. Per a molta gent, HLS amb una CDN.", "Una contrasenya per emetre és imprescindible: sense, qualsevol podria sortir al teu canal.")
    return d


out = pathlib.Path(__file__).resolve().parents[2] / "docs/assets/images"
out.mkdir(parents=True, exist_ok=True)
for f in (laboratori, dns, dora, llocs, tls, ftp, cami, dmarc, xmpp, llista, voip, video):
    d = f()
    (out / f"{d.nom}.svg").write_text(d.svg(), encoding="utf-8")
