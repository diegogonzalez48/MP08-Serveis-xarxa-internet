# 1. Instal·lació i administració de serveis de noms de dominis

> **RA1.** Administra serveis de resolució de noms, analitzant-los i garantint la seguretat del servei.

!!! info "Com s'organitza aquesta pàgina"
    Els apartats numerats segueixen literalment els **continguts orientatius** del currículum (0375, ICA1).
    La teoria és genèrica: no depèn del laboratori ni d'un producte concret. Els exemples fan servir els
    noms i les adreces reservats per a documentació (`example.com`, `192.0.2.0/24`, `2001:db8::/32`).
    La posada en pràctica amb BIND 9 i Windows Server és a la [guia del laboratori de l'RA1](../ra1-dns.md).

## 1.1 Sistemes de noms plans i jeràrquics

### Per què cal un servei de noms

Les màquines es comuniquen amb adreces numèriques (IPv4 de 32 bits, IPv6 de 128 bits), però les persones
recorden millor noms. A més, el nom és **estable** i l'adreça no ho ha de ser: un servei pot canviar de
servidor, de proveïdor o de país, i si el nom continua apuntant al lloc correcte, cap usuari ho nota.
Un servei de noms dona, doncs, tres coses:

- **Comoditat**: `www.example.com` és més fàcil de recordar que `192.0.2.80` o `2001:db8::80`.
- **Indirecció**: el nom desacobla el servei de la màquina que el presta (migracions, balanceig, alta disponibilitat).
- **Informació addicional**: a més d'adreces, el servei publica on s'ha de lliurar el correu d'un domini,
  quins servidors són autoritaris, polítiques de seguretat (SPF, DMARC, CAA), etc.

Escenaris típics on apareix la necessitat (criteri 1.1):

| Escenari | Què es resol |
| --- | --- |
| Navegar per Internet | Nom d'un lloc web → adreça IP del servidor |
| Enviar correu | Domini del destinatari → servidor de correu que l'accepta (registre MX) |
| Xarxa d'empresa amb directori actiu | Nom d'equip i serveis del domini (controladors de domini, Kerberos, LDAP) per registres SRV |
| Serveis al núvol | Noms que apunten a balancejadors o CDN que canvien d'adreça sovint |
| Diagnòstic i registres | Adreça IP → nom (resolució inversa) per fer llegibles els registres |
| Validació de certificats | Comprovar que qui demana un certificat controla el domini (repte DNS-01, registre CAA) |

### Sistemes de noms plans

En un sistema **pla** tots els noms viuen en un únic espai sense estructura: cada nom ha de ser únic a tot
el sistema i no hi ha manera de repartir-ne l'administració. Exemples:

- **El fitxer `hosts`** (`/etc/hosts` a Linux, `C:\Windows\System32\drivers\etc\hosts` a Windows). Va ser l'origen
  de tot: a ARPANET hi havia un únic `HOSTS.TXT` mantingut per l'SRI-NIC que tothom descarregava. Quan la xarxa
  va créixer, aquest model va deixar de funcionar: conflictes de noms, fitxer cada cop més gran i còpies
  desactualitzades.
- **NetBIOS** a les xarxes Microsoft antigues: noms de 15 caràcters, sense jerarquia, resolts per difusió o per un
  servidor WINS.
- **Resolució multicast local**: mDNS (`.local`, RFC 6762, l'usa Bonjour/Avahi) i LLMNR (Windows). Funcionen
  sense servidor dins d'un mateix segment, preguntant a tothom.

Avantatges: senzillesa i funcionament sense infraestructura. Inconvenients: no escalen, no permeten
delegar l'administració i, en el cas de la resolució per difusió, són fàcils d'enverinar (un equip
maliciós pot contestar abans que el legítim).

### Sistemes de noms jeràrquics

En un sistema **jeràrquic** l'espai de noms és un arbre. Cada node té una **etiqueta** i el nom complet
s'obté llegint les etiquetes des del node fins a l'arrel. El DNS (*Domain Name System*, RFC 1034 i 1035,
1987) és el sistema jeràrquic d'Internet.

```text
                         . (arrel)
          ┌──────────────┼───────────────┐
         com            org             cat ...
          │              │               │
       example        wikipedia        gencat
       ┌──┴──┐                            │
     www    mail                       xtec ...
```

Regles de nomenclatura (criteri 1.3):

- Cada **etiqueta** té d'1 a 63 octets; el nom complet, com a màxim 255 octets.
- Per als noms de màquina es recomana la regla LDH: lletres, dígits i guió, sense començar ni acabar amb guió.
  Els **noms internacionalitzats** (amb accents o lletres com la `ç`) es codifiquen en ASCII amb *Punycode* (prefix
  `xn--`): `barça.example` viatja com a `xn--bara-2oa.example`.
- No es distingeix entre majúscules i minúscules: `WWW.Example.COM` i `www.example.com` són el mateix nom.
- Un nom **complet** (FQDN, *Fully Qualified Domain Name*) acaba, formalment, amb un punt que representa l'arrel:
  `www.example.com.`. Als fitxers de zona aquest punt és obligatori; si falta, el servidor hi afegeix el nom de la zona.

La clau de l'escalabilitat és la **delegació**: qui administra un node pot cedir l'administració d'un subarbre a
algú altre. L'ICANN/IANA gestiona l'arrel, cada registre gestiona el seu domini de primer nivell, i cada
organització gestiona el seu domini i els subdominis que vulgui crear.

| Característica | Sistema pla | Sistema jeràrquic (DNS) |
| --- | --- | --- |
| Estructura | Llista única | Arbre d'etiquetes |
| Unicitat | Global, difícil de garantir | Només entre germans del mateix node |
| Administració | Centralitzada | Delegada per dominis |
| Escalabilitat | Baixa | Milers de milions de noms |
| Exemples | `hosts`, NetBIOS, mDNS | DNS |

## 1.2 Resolució de noms. Procés de resolució de noms de domini

### Mecanismes de resolució i ordre de consulta

Un equip pot resoldre un nom per diversos mecanismes (criteri 1.2). L'ordre en què els prova el decideix el
sistema operatiu:

- **Linux**: el fitxer `/etc/nsswitch.conf` (línia `hosts:`) fixa l'ordre, per exemple `files` (el fitxer `hosts`),
  després `mdns4_minimal` i finalment `dns`. Moltes distribucions fan servir `systemd-resolved` com a
  resolutor local (escolta a `127.0.0.53`) i el fitxer `/etc/resolv.conf` hi apunta.
- **Windows**: consulta la memòria cau del client DNS (que inclou el fitxer `hosts`), després el DNS configurat i,
  si falla, LLMNR i NetBIOS.

| Mecanisme | Àmbit | Necessita servidor | Observació |
| --- | --- | --- | --- |
| Fitxer `hosts` | Local | No | Té prioritat; útil per a proves, perillós si algú el modifica |
| Memòria cau local | Local | No | Respostes recents, fins que expira el TTL |
| DNS unicast | Global | Sí | El mecanisme principal |
| mDNS / LLMNR | Segment local | No | Pensat per a xarxes petites sense servidor |
| NetBIOS / WINS | Xarxa Microsoft | Opcional | Herència; convé desactivar-lo |

### Components: resolutor, servidors recursius i autoritaris

- **Resolutor *stub*** (client): la part del sistema operatiu que fa la pregunta i espera una resposta completa.
  No sap recórrer l'arbre.
- **Servidor recursiu** (o *resolver*): rep la pregunta del client i fa tota la feina de trobar la resposta,
  consultant els servidors que calgui. Guarda les respostes en **memòria cau**. És el servidor que
  configurem als clients (per DHCP o manualment).
- **Servidor autoritari**: té la informació original d'una o més zones i respon amb autoritat (marca `aa` a la
  resposta). No cal que faci recursió; de fet, un autoritari exposat a Internet **no** l'ha de fer.
- **Reexpedidor** (*forwarder*): un servidor recursiu que, en lloc de recórrer l'arbre ell mateix, passa les
  preguntes a un altre servidor recursiu (el del proveïdor, un servei públic o un servidor central de
  l'empresa). És el que demana el criteri 1.5.

### Consultes recursives i iteratives

- **Recursiva**: el client demana «dona'm la resposta final». El servidor ha de tornar la resposta o un error.
  Les fan els clients cap al seu servidor recursiu (bit `RD`, *recursion desired*).
- **Iterativa**: el servidor que rep la pregunta respon el millor que sap; si no té la resposta, retorna una
  **referència** («pregunta a aquests altres servidors»). Les fa el servidor recursiu quan recorre l'arbre.

Procés complet per resoldre `www.example.com` amb la memòria cau buida:

```text
 Client                 Recursiu                 Arrel        .com          example.com
   │ 1. www.example.com? (RD) │                       │             │                 │
   │─────────────────────────▶│ 2. www.example.com?   │             │                 │
   │                          │──────────────────────▶│             │                 │
   │                          │ 3. Referència: NS de .com           │                 │
   │                          │◀──────────────────────│             │                 │
   │                          │ 4. www.example.com?                 │                 │
   │                          │────────────────────────────────────▶│                 │
   │                          │ 5. Referència: NS d'example.com     │                 │
   │                          │◀────────────────────────────────────│                 │
   │                          │ 6. www.example.com?                                   │
   │                          │──────────────────────────────────────────────────────▶│
   │                          │ 7. Resposta autoritària: A 192.0.2.80                 │
   │                          │◀──────────────────────────────────────────────────────│
   │ 8. A 192.0.2.80          │  (desa a la memòria cau cada resposta i referència)   │
   │◀─────────────────────────│                       │             │                 │
```

Detalls importants:

- Per començar, el recursiu necessita conèixer les adreces dels servidors arrel. Les té en un fitxer de
  **pistes** (*root hints*), que es pot actualitzar consultant l'arrel (*priming*).
- Quan una referència apunta a servidors que són dins del mateix domini delegat (per exemple
  `ns1.example.com` per a `example.com`), el pare inclou les seves adreces a la secció addicional: són els
  **registres de cola** (*glue records*). Sense ells, hi hauria una dependència circular.
- Els servidors recursius moderns envien només la part del nom necessària a cada nivell (**minimització de
  QNAME**, RFC 9156). Així l'arrel no sap quin nom complet estem buscant, cosa que millora la privadesa.

### Memòria cau, TTL i memòria cau negativa

Cada registre porta un **TTL** (*Time To Live*) en segons: indica quant de temps el pot guardar un servidor
recursiu. Un TTL alt redueix el trànsit i accelera les respostes; un TTL baix permet que els canvis es vegin
abans. Abans d'un canvi planificat (una migració, per exemple) es baixa el TTL uns dies abans.

Les respostes negatives també es guarden (**memòria cau negativa**, RFC 2308): si un nom no existeix
(`NXDOMAIN`), el recursiu ho recorda durant el temps que indica el registre SOA de la zona. Aquesta és la funció
que demana el criteri 1.6: el servei emmagatzema les respostes d'altres servidors i les distribueix als seus clients.

!!! note "Un servidor només de memòria cau"
    És un servidor recursiu que no té cap zona pròpia: només resol i recorda. És la configuració habitual en una
    xarxa local petita, sovint combinada amb un reexpedidor cap al DNS del proveïdor.

### Transport i format dels missatges

- Port **53**, per **UDP** en la majoria de consultes i per **TCP** quan la resposta no hi cap o en les
  transferències de zona. L'extensió **EDNS(0)** permet respostes UDP més grans de 512 octets.
- Un missatge DNS té una capçalera (identificador, indicadors `QR`, `AA`, `TC`, `RD`, `RA`, codi de resposta)
  i quatre seccions: **pregunta**, **resposta**, **autoritat** i **addicional**.
- Codis de resposta habituals: `NOERROR` (correcte; pot no haver-hi dades del tipus demanat, la resposta
  anomenada *NODATA*), `NXDOMAIN` (el nom no existeix), `SERVFAIL` (el servidor no ha pogut respondre, per
  exemple per una validació DNSSEC fallida) i `REFUSED` (el servidor no vol atendre la consulta).
- Transports xifrats: **DoT** (DNS sobre TLS, port 853), **DoH** (DNS sobre HTTPS, port 443) i **DoQ**
  (DNS sobre QUIC). Protegeixen el tram entre el client i el recursiu.

### Eines de consulta

| Eina | Sistemes | Ús típic |
| --- | --- | --- |
| `dig` | Linux, macOS | Diagnòstic detallat: `dig www.example.com A`, `dig +trace`, `dig -x 192.0.2.80` |
| `host` | Linux, macOS | Consulta ràpida i llegible |
| `nslookup` | Tots | Consulta bàsica, interactiva o no |
| `Resolve-DnsName` | Windows (PowerShell) | Consulta amb objectes: `Resolve-DnsName example.com -Type MX` |
| `resolvectl` | Linux amb systemd | Estat del resolutor local, memòria cau i servidors per interfície |

## 1.3 Servidors arrel i dominis de primer nivell i successius

### L'arrel

L'arrel és el node superior de l'arbre. La zona arrel la gestiona l'**IANA** (funció de l'ICANN) i la serveixen
**13 identitats** de servidor, de `a.root-servers.net` a `m.root-servers.net`, operades per 12 organitzacions.
Cada identitat no és una màquina: amb **anycast**, la mateixa adreça s'anuncia des de centenars d'ubicacions,
de manera que hi ha més de mil instàncies arreu del món. El límit de 13 noms ve de l'època en què la resposta
amb totes les adreces havia de cabre en un paquet UDP de 512 octets.

La zona arrel només conté les delegacions dels dominis de primer nivell: per a cada TLD, quins servidors el
serveixen i, si cal, les seves adreces de cola.

### Dominis de primer nivell (TLD)

| Tipus | Exemples | Observacions |
| --- | --- | --- |
| Genèrics (gTLD) | `.com`, `.org`, `.net`, `.info` | Oberts a tothom |
| Genèrics restringits o patrocinats | `.edu`, `.gov`, `.int`, `.museum` | Per a un col·lectiu concret |
| Nous gTLD | `.academy`, `.shop`, `.barcelona` | Creats a partir del 2013 |
| De codi de país (ccTLD) | `.es`, `.fr`, `.ad` | Dos caràcters, segons la ISO 3166 |
| Comunitaris | `.cat`, `.eus`, `.gal` | `.cat` va ser el primer domini per a una comunitat lingüística i cultural (2005) |
| Infraestructura | `.arpa` | Resolució inversa (`in-addr.arpa`, `ip6.arpa`) i altres usos tècnics |
| Reservats | `.example`, `.test`, `.invalid`, `.localhost` | No es delegaran mai (RFC 2606); útils per a proves |

Per a xarxes internes, el més recomanable és un subdomini d'un domini propi (per exemple `intern.example.com`), que
permet obtenir certificats públics. Si no se'n té cap, hi ha `home.arpa` per a xarxes domèstiques (RFC 8375) i `.internal`,
que l'ICANN va reservar el 2024 per a ús privat. Inventar-se altres TLD (`.lan`, `.corp`) pot xocar amb futurs TLD reals, i
`.local` xoca amb mDNS.

### Dominis de segon nivell i successius

Els dominis de segon nivell (`example.com`) es contracten a un **registrador** acreditat, que els inscriu al
**registre** del TLD. El titular indica quins servidors DNS són autoritaris per al domini, i el registre ho
publica com a delegació (registres NS a la zona del TLD). A partir d'aquí, el titular pot crear tots els nivells
que vulgui (`www.example.com`, `intranet.bcn.example.com`) i delegar-ne alguns a altres servidors.

Termes que convé distingir:

- **Domini**: un subarbre de l'espai de noms (`example.com` i tot el que penja).
- **Zona**: la part d'un domini que administra un conjunt concret de servidors. Si `example.com` delega
  `bcn.example.com` a uns altres servidors, la zona `example.com` ja no inclou res per sota de `bcn`.
- **Delegació**: registres NS a la zona pare que apunten als servidors de la zona filla.

## 1.4 Zones primàries i secundàries. Transferències de zona

### Tipus de servidor segons la zona

| Rol | Descripció |
| --- | --- |
| **Primari** (*primary*, abans *master*) | Té la còpia original de la zona: s'edita aquí, en un fitxer de zona o en una base de dades |
| **Secundari** (*secondary*, abans *slave*) | Obté una còpia de la zona del primari per transferència i la serveix amb autoritat |
| **Ocult** (*hidden primary*) | Primari que no apareix als registres NS: només alimenta els secundaris públics |
| **Integrat al directori** | Al Directori Actiu, la zona es guarda a l'AD i es replica entre controladors de domini; tots poden ser editables (multimestre) |
| **De memòria cau** | No té zones; només resol i recorda |

Cada zona ha de tenir **com a mínim dos servidors autoritaris**, idealment en xarxes diferents, perquè la caiguda
d'un no deixi el domini sense resposta.

### El registre SOA

Cada zona comença amb un registre **SOA** (*Start of Authority*), que governa la sincronització entre primari i
secundaris:

```text
example.com.  3600  IN  SOA  ns1.example.com. hostmaster.example.com. (
                      2026121401  ; número de sèrie (AAAAMMDDnn)
                      7200        ; refresh: cada quant el secundari comprova el sèrie
                      3600        ; retry: si la comprovació falla, quan torna a provar
                      1209600     ; expire: si no contacta amb el primari en aquest temps, deixa de respondre
                      3600 )      ; TTL negatiu (memòria cau de NXDOMAIN)
```

- El segon camp és l'adreça de correu del responsable, amb el primer `@` substituït per un punt.
- El **número de sèrie** s'ha d'incrementar cada cop que es modifica la zona; si no, els secundaris no
  descarreguen els canvis. El format data + comptador és un conveni molt estès.

### Transferències de zona

- **AXFR** (*full transfer*): el secundari descarrega la zona sencera, per TCP.
- **IXFR** (*incremental*, RFC 1995): només descarrega les diferències des del seu número de sèrie.
- **NOTIFY** (RFC 1996): el primari avisa els secundaris que la zona ha canviat, perquè no hagin d'esperar el
  *refresh*.

Seqüència típica: canvi al primari → s'incrementa el sèrie → el primari envia NOTIFY → el secundari demana el SOA,
veu que el sèrie és més gran i fa IXFR o AXFR.

Seguretat de les transferències (criteri 1.9 i el «garantint la seguretat» de l'RA):

- Una transferència oberta permet a qualsevol descarregar la llista completa de noms d'una organització
  (reconeixement per a un atac). Cal **limitar-les** a les adreces dels secundaris.
- Millor encara, autenticar-les amb **TSIG** (RFC 8945): una clau compartida signa cada missatge amb HMAC
  (per exemple HMAC-SHA256).
- Per xifrar-les en trànsit hi ha **XoT** (*zone transfer over TLS*, RFC 9103).

### Resolució inversa

Per obtenir el nom a partir d'una adreça s'usen zones especials sota `.arpa`, amb registres **PTR**:

- IPv4: els octets s'escriuen al revés. L'adreça `192.0.2.80` es busca com a `80.2.0.192.in-addr.arpa.`, i la
  zona de la xarxa `192.0.2.0/24` és `2.0.192.in-addr.arpa.`
- IPv6: cada dígit hexadecimal (*nibble*) és una etiqueta, al revés, sota `ip6.arpa.`

Les zones inverses de les adreces públiques les delega qui té assignat el bloc (el proveïdor o el registre regional).
A les xarxes privades (RFC 1918) cada organització crea les seves. La resolució inversa és important per al correu:
molts servidors rebutgen missatges d'adreces sense PTR o amb un PTR que no coincideix.

## 1.5 Tipus de registre

Cada registre de recurs (RR) té cinc camps: **nom**, **TTL**, **classe** (gairebé sempre `IN`, Internet),
**tipus** i **dades**.

| Tipus | Funció | Exemple de dades |
| --- | --- | --- |
| `SOA` | Inici d'autoritat de la zona | Vegeu l'apartat 1.4 |
| `NS` | Servidor autoritari de la zona o d'una delegació | `ns1.example.com.` |
| `A` | Adreça IPv4 d'un nom | `192.0.2.80` |
| `AAAA` | Adreça IPv6 d'un nom | `2001:db8::80` |
| `CNAME` | Àlies: el nom és un altre nom canònic | `www → web1.example.com.` |
| `MX` | Servidor de correu del domini, amb preferència (menor = preferit) | `10 mail.example.com.` |
| `PTR` | Resolució inversa: adreça → nom | `mail.example.com.` |
| `TXT` | Text lliure; usat per SPF, DKIM, DMARC i verificacions de domini | `"v=spf1 mx -all"` |
| `SRV` | Localització d'un servei: prioritat, pes, port i màquina | `_sip._udp 10 60 5060 sip.example.com.` |
| `CAA` | Quines autoritats de certificació poden emetre certificats per al domini | `0 issue "letsencrypt.org"` |
| `HTTPS` / `SVCB` | Paràmetres de connexió a un servei (ALPN, ports, pistes d'adreça) | `1 . alpn="h2,h3"` |
| `DS`, `DNSKEY`, `RRSIG`, `NSEC`/`NSEC3` | Registres de DNSSEC | Vegeu els complements |

Regles que generen errors freqüents (criteri 1.7, registres de correu i àlies):

- Un nom amb `CNAME` **no pot tenir cap altre registre**. Per això no es pot posar un CNAME a l'àpex de la zona
  (`example.com`), on hi ha SOA i NS. Alguns proveïdors ofereixen pseudoregistres (`ALIAS`, `ANAME`) per resoldre-ho.
- Un `MX` i un `NS` han d'apuntar a un nom amb registre `A`/`AAAA`, **mai** a un CNAME ni a una adreça IP.
- Diversos `MX` amb preferències diferents donen redundància: si el preferit no respon, el remitent prova el següent.
- Els noms dels registres `SRV` segueixen el patró `_servei._protocol.nom`. Els fan servir el Directori Actiu
  (`_ldap._tcp`, `_kerberos._udp`), la telefonia IP (`_sip._udp`) i la missatgeria XMPP (`_xmpp-client._tcp`).

Exemple d'una zona mínima completa, en el format estàndard de fitxer de zona (RFC 1035):

```text
$ORIGIN example.com.
$TTL 3600
@        IN SOA  ns1 hostmaster 2026121401 7200 3600 1209600 3600
@        IN NS   ns1
@        IN NS   ns2
@        IN MX   10 mail
@        IN TXT  "v=spf1 mx -all"
ns1      IN A    192.0.2.53
ns2      IN A    198.51.100.53
mail     IN A    192.0.2.25
web1     IN A    192.0.2.80
web1     IN AAAA 2001:db8::80
www      IN CNAME web1
```

`@` representa l'origen de la zona, i els noms sense punt final es completen amb l'origen (`ns1` → `ns1.example.com.`).

## 1.6 Servidors de noms en adreces IP dinàmiques

Moltes connexions domèstiques i de petites empreses reben una **adreça pública dinàmica**: el proveïdor la pot
canviar en qualsevol moment. Si hi ha un servidor publicat (web, VPN, càmeres), el nom ha de seguir l'adreça.
Hi ha dues famílies de solucions (criteri 1.8).

### DNS dinàmic de proveïdor (DDNS)

Un servei extern manté un registre `A`/`AAAA` i ofereix una petita API HTTP per actualitzar-lo. Un client
(l'encaminador de casa, un contenidor o un guió amb `curl`) detecta l'adreça pública i la comunica quan canvia:

```text
Client DDNS ──HTTPS (usuari + token)──▶ API del proveïdor ──▶ actualitza «casa.example.com A 203.0.113.17»
```

Funciona amb serveis gratuïts (subdominis d'un domini del proveïdor) o amb el domini propi si el registrador
ofereix l'API. Bones pràctiques: token amb permisos només sobre aquell registre, TTL baix (60–300 s) i
comprovació periòdica, no només a l'arrencada.

### Actualitzacions dinàmiques estàndard (RFC 2136)

El protocol DNS té una operació **UPDATE** que permet afegir i esborrar registres d'una zona sense editar el
fitxer. La fan servir:

- **Els servidors DHCP**, per registrar el nom de cada equip quan li assignen una adreça (registres `A`/`AAAA` i `PTR`).
- **Els clients Windows** d'un domini, que registren el seu propi nom (actualitzacions segures amb Kerberos).
- **Eines d'administració** com `nsupdate`.

Les actualitzacions s'han d'**autenticar**: amb claus TSIG o, en entorns Microsoft, amb actualitzacions dinàmiques
segures (GSS-TSIG). Una zona oberta a actualitzacions anònimes permet a qualsevol segrestar noms.

Conseqüències per a l'administració: una zona amb actualitzacions dinàmiques la modifica el servidor mentre
funciona, per tant no s'ha d'editar el fitxer a mà sense congelar-la abans; i els registres caducats s'han de
netejar (*scavenging* a Windows), perquè els equips que desapareixen no els esborren.

## Complements (criteris sense contingut orientatiu específic)

### Seguretat del servei DNS

L'RA demana «garantir la seguretat del servei». Les amenaces principals i les mesures corresponents:

| Amenaça | En què consisteix | Mesura |
| --- | --- | --- |
| Resolutor obert | Un recursiu que respon a tothom s'usa per a atacs d'amplificació (DDoS) | Recursió només per a les xarxes pròpies; separar autoritari i recursiu |
| Enverinament de la memòria cau | Injectar una resposta falsa perquè el recursiu la guardi (atac de Kaminsky, 2008) | Port d'origen i identificador aleatoris, DNSSEC |
| Transferència oberta | Descàrrega de la zona sencera | Limitar per adreça i TSIG |
| Actualitzacions no autoritzades | Canviar registres via UPDATE | TSIG o actualitzacions segures |
| Segrest del domini | Canvi de delegació al registrador | Autenticació forta i bloqueig de transferència al registrador |
| Espionatge de consultes | Qui veu el trànsit sap quins llocs es visiten | DoT/DoH entre client i recursiu, minimització de QNAME |
| Denegació de servei | Saturar els autoritaris | Diversos servidors, anycast, limitació de taxa de respostes (RRL) |

**DNSSEC** (RFC 4033–4035) afegeix **autenticitat i integritat** a les respostes, no confidencialitat:

- Cada conjunt de registres es signa i la signatura es publica en un `RRSIG`.
- Les claus públiques de la zona es publiquen en registres `DNSKEY`. Sovint n'hi ha dues: la KSK (signa les claus)
  i la ZSK (signa les dades).
- La zona pare publica un `DS` (resum de la KSK de la filla). Així es forma una **cadena de confiança** des de
  l'arrel, que el recursiu valida amb l'ancoratge de confiança de l'arrel.
- `NSEC`/`NSEC3` permeten demostrar que un nom **no** existeix.
- Si la validació falla, el recursiu retorna `SERVFAIL`; si és correcta, marca la resposta amb el bit `AD`.

Altres bones pràctiques: mantenir el programari actualitzat, amagar la versió del servidor, registrar les consultes
i els errors, i vigilar la caducitat del domini i de les signatures.

### Documentació del servei

El criteri 1.10 demana documentar la instal·lació i la configuració. Una bona documentació del DNS recull:
mapa de servidors i rols (primari, secundaris, recursius, reexpedidors); zones i qui les administra; polítiques
(qui pot fer recursió, transferències, actualitzacions); claus TSIG i DNSSEC (on són, sense copiar-ne el
secret, i quan es renoven); procediment per afegir registres i incrementar el sèrie; i proves de verificació.

## Aprofundiment

### Llegir una resposta de `dig`

Saber llegir la capçalera estalvia hores. Quatre consultes al mateix servidor autoritari (sortides reals, retallades):

```text
$ dig @ns1.example.com www.example.com A
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 29502
;; flags: qr aa rd; QUERY: 1, ANSWER: 2, AUTHORITY: 0, ADDITIONAL: 1
;; WARNING: recursion requested but not available
www.example.com.    3600  IN  CNAME  web1.example.com.
web1.example.com.   3600  IN  A      192.0.2.80
```

- `aa`: resposta **autoritària**. Un recursiu que contesta de la memòria cau no la porta.
- `rd` sense `ra`: s'ha demanat recursió i el servidor no l'ofereix. És el que ha de fer un autoritari públic.
- Dues respostes: el servidor segueix el CNAME perquè el nom canònic és a la mateixa zona.

```text
$ dig @ns1.example.com intranet.bcn.example.com A
;; flags: qr rd; QUERY: 1, ANSWER: 0, AUTHORITY: 1, ADDITIONAL: 2
;; AUTHORITY SECTION:
bcn.example.com.      3600  IN  NS  ns1.bcn.example.com.
;; ADDITIONAL SECTION:
ns1.bcn.example.com.  3600  IN  A   198.51.100.53
```

Aquí **no hi ha `aa` ni resposta**: és una **referència**. El servidor diu qui ho sap i, a la secció addicional, hi posa la cola.

| Resultat | `status` | `ANSWER` | Què significa |
| --- | --- | --- | --- |
| Resposta | `NOERROR` | 1 o més | El nom i el tipus existeixen |
| *NODATA* | `NOERROR` | 0, amb el SOA a l'autoritat | El nom existeix, però no té aquest tipus (per exemple, no té `AAAA`) |
| Referència | `NOERROR` | 0, amb NS a l'autoritat | Cal preguntar a uns altres servidors |
| Nom inexistent | `NXDOMAIN` | 0, amb el SOA | El nom no existeix amb cap tipus |
| Rebutjat | `REFUSED` | 0 | El servidor no serveix aquesta zona ni fa recursió per a tu |
| Fallada | `SERVFAIL` | 0 | El recursiu no ha pogut resoldre: autoritari caigut o DNSSEC trencat |

Confondre *NODATA* amb `NXDOMAIN` és una errada clàssica: en el primer cas el nom està bé i falta un registre.

### Delegar un subdomini pas a pas

L'organització vol que la seu de Barcelona administri `bcn.example.com` al seu servidor `198.51.100.53`.

1. **A la zona filla** (servidor de Barcelona) es crea la zona amb el seu SOA i els seus NS.
2. **A la zona pare** s'afegeix la delegació i la cola:

    ```text
    bcn      IN NS  ns1.bcn
    ns1.bcn  IN A   198.51.100.53
    ```

3. S'incrementa el sèrie del pare i es recarrega.
4. Es comprova en tres passos: el pare dona la **referència**; el fill respon amb `aa`; un recursiu ho resol de punta a punta.

Els NS del pare i els del fill han de coincidir. Si el pare apunta a un servidor que no serveix la zona, es parla de
**delegació coixa** (*lame delegation*): algunes consultes fallen i d'altres no, segons el servidor que toqui.

### Protegir les transferències amb TSIG

La mateixa clau, creada amb `tsig-keygen -a hmac-sha256 xfer`, es posa als dos servidors:

```text
// Primari
key "xfer" { algorithm hmac-sha256; secret "********"; };
zone "example.com" { type primary; file "example.com.zone";
    allow-transfer { key xfer; };  also-notify { 198.51.100.53; }; };

// Secundari
key "xfer" { algorithm hmac-sha256; secret "********"; };
server 192.0.2.53 { keys { xfer; }; };
zone "example.com" { type secondary; file "example.com.sec"; primaries { 192.0.2.53; }; };
```

Comprovació: `dig @192.0.2.53 example.com AXFR` ha de dir `; Transfer failed.`, i la mateixa ordre amb `-k xfer.key` ha de mostrar la
zona. Els rellotges dels dos servidors han d'anar sincronitzats: TSIG porta una marca de temps i, per defecte, admet 300 segons de
diferència.

Per confirmar que el secundari està al dia es compara el sèrie dels dos: `dig @servidor example.com SOA +short`.

### Vistes: respostes diferents a dins i a fora

Amb **DNS dividit** (*split DNS*), `www.example.com` dona l'adreça privada als equips interns i la pública a Internet. A BIND es fa amb
**vistes** (`view`), que trien la zona segons l'adreça de qui pregunta. Evita dependre del *NAT loopback* i no publica noms
interns. A canvi, hi ha **dues zones per mantenir**: l'errada habitual és actualitzar-ne només una.

### Errades que detecta el validador

`named-checkzone` troba els problemes abans de recarregar. Missatges reals:

| Errada al fitxer | Missatge |
| --- | --- |
| CNAME a l'àpex | `example.com: CNAME and other data` i la zona **no es carrega** |
| MX cap a un àlies | `example.com/MX 'www.example.com' is a CNAME (illegal)`: avisa, però la zona es carrega |
| Falta el punt final | **Cap avís**. `www IN CNAME web1.example.com` es converteix en `web1.example.com.example.com.` |

El tercer és el més traïdor. Es veu amb `named-checkzone -D zona fitxer`, que mostra els noms ja completats.

### DNSSEC a la pràctica

Amb les versions actuals de BIND no cal gestionar les claus a mà: `dnssec-policy default;` i `inline-signing yes;` a la zona fan que el
servidor generi les claus, signi i renovi les signatures. L'únic pas manual és **donar el registre DS al registrador**.

```text
example.com.       IN DS     23542 13 2 EEDB4E25…CAAC1298
web1.example.com.  3600 IN A 192.0.2.80
                   3600 RRSIG A 13 3 3600 20270123092648 20261224092648 18615 example.com. yu29g8JE…
```

`23542` i `18615` són els identificadors de la KSK i de la ZSK; `13` és l'algorisme (ECDSA P-256 amb SHA-256); les dues dates són la
**caducitat** i l'inici de la signatura. Una signatura caducada fa que **tots els recursius que validen** responguin `SERVFAIL`,
mentre que els que no validen continuen funcionant: el servei falla només per a una part dels usuaris.

!!! info "El canvi de clau de l'arrel"
    L'11 d'octubre de 2026 la zona arrel va passar a signar-se amb la clau **KSK-2024** (identificador 38696), i la clau anterior es
    revoca el gener de 2027. Els recursius actualitzats l'aprenen sols (RFC 5011). Un recursiu antic o restaurat d'una còpia vella pot
    no tenir-la i respondre `SERVFAIL` a tot. Font: [ICANN](https://www.icann.org/resources/pages/ksk-rollover-en).

### Mètode de diagnòstic

| Símptoma | Prova | Causa probable |
| --- | --- | --- |
| No resol res | `ping` a una IP; `dig @IP-del-recursiu example.com` | Xarxa o servidor DNS mal configurat al client |
| Resol fora però no els noms interns | `dig @recursiu nom.intern` | El client fa servir un DNS públic |
| Un canvi no es veu | `dig` a l'autoritari i al recursiu, i es comparen valor i TTL | Memòria cau, o sèrie no incrementat |
| `SERVFAIL` | Repetir amb `+cd` (sense validar) | Si amb `+cd` funciona, DNSSEC trencat |
| Falla de manera intermitent | Preguntar el SOA a cada NS | Un servidor desactualitzat o delegació coixa |
| `dig` funciona i el navegador no | `getent hosts nom`, fitxer `hosts` | Memòria cau local, `hosts` o DoH del navegador |

## Exercicis resolts

??? example "1. Planificar una migració amb TTL"
    `www` té un TTL de 86400 s (un dia) i divendres a les 20:00 canvia de servidor. Quan s'ha de baixar el TTL perquè el canvi es vegi en
    cinc minuts?

    El TTL nou (300) s'ha de publicar **almenys 86400 s abans**: dijous abans de les 20:00. Fins aleshores hi ha recursius que
    guarden el valor vell amb el TTL vell. Divendres es canvia l'adreça i, a les 20:05, tothom hauria de tenir la nova. El servidor antic es
    deixa en marxa uns dies, i després es torna a pujar el TTL.

??? example "2. Escriure la zona inversa"
    La xarxa és `198.51.100.0/24`; `mail` és `.25` i `web1`, `.80`.

    ```text
    $ORIGIN 100.51.198.in-addr.arpa.
    $TTL 3600
    @   IN SOA ns1.example.com. hostmaster.example.com. 2026122401 7200 3600 1209600 3600
    @   IN NS  ns1.example.com.
    25  IN PTR mail.example.com.
    80  IN PTR web1.example.com.
    ```

    Tots els noms de la dreta porten punt final: sense, quedarien com `mail.example.com.100.51.198.in-addr.arpa`.

??? example "3. El secundari continua amb dades velles"
    El primari té el sèrie `2026122402` i el secundari, `2026122410`. Has editat la zona i el secundari no s'actualitza. Per què?

    El secundari només transfereix si el sèrie del primari és **més gran**. Algú va posar un número massa alt i després el va abaixar.
    Solució: posar un sèrie superior a `2026122410`, o esborrar la còpia del secundari i forçar la transferència.

## Glossari

| Terme | Definició breu |
| --- | --- |
| FQDN | Nom de domini complet, fins a l'arrel |
| Zona | Part de l'espai de noms administrada per uns servidors concrets |
| Delegació | Cessió d'un subdomini a uns altres servidors, amb registres NS |
| Glue | Adreces dels servidors d'una delegació publicades a la zona pare |
| TTL | Temps que un registre pot estar a la memòria cau |
| Recursiu | Servidor que resol completament les consultes dels clients |
| Autoritari | Servidor que té les dades originals d'una zona |
| Reexpedidor | Recursiu que passa les consultes a un altre recursiu |
| AXFR / IXFR | Transferència de zona completa / incremental |
| TSIG | Autenticació de missatges DNS amb clau compartida |
| DNSSEC | Signatura digital de les dades del DNS |

## Autoavaluació

??? question "1. Per què no es pot crear un registre CNAME per a `example.com`?"
    Perquè un nom amb CNAME no pot tenir cap altre registre, i l'àpex de la zona sempre té SOA i NS.

??? question "2. Un servidor secundari no rep els canvis que heu fet al primari. Quines són les dues causes més probables?"
    Que no s'ha incrementat el número de sèrie del SOA, o que el primari no permet la transferència a l'adreça
    del secundari (o la clau TSIG no coincideix).

??? question "3. Quina diferència hi ha entre una consulta recursiva i una d'iterativa?"
    En la recursiva el client exigeix la resposta final; en la iterativa el servidor pot respondre amb una
    referència a altres servidors, i qui pregunta continua el recorregut.

??? question "4. Què aporta DNSSEC i què no aporta?"
    Aporta autenticitat i integritat de les respostes (no es poden falsificar). No aporta confidencialitat:
    per amagar les consultes calen DoT o DoH.

??? question "5. Per què un servidor autoritari publicat a Internet no ha d'oferir recursió?"
    Perquè seria un resolutor obert: es podria usar per a atacs d'amplificació i seria més exposat a
    l'enverinament de la memòria cau.

??? question "6. Quin nom s'ha de consultar per obtenir el nom de l'adreça 198.51.100.7?"
    `7.100.51.198.in-addr.arpa.`, de tipus PTR.

## Relació amb els criteris d'avaluació

| Criteri | On es treballa |
| --- | --- |
| 1.1 Identifica i descriu escenaris en els quals sorgeix la necessitat d'un servei de resolució de noms | 1.1 |
| 1.2 Classifica els principals mecanismes de resolució de noms | 1.1 i 1.2 |
| 1.3 Descriu l'estructura, la nomenclatura i funcionalitat dels sistemes de noms jeràrquics | 1.1 i 1.3 |
| 1.4 Instal·la i configura serveis jeràrquics de resolució de noms | 1.4 i 1.5 (teoria); laboratori |
| 1.5 Prepara el servei per reenviar consultes de recursos externs a un altre servidor de noms | 1.2 (reexpedidors) |
| 1.6 Prepara el servei per emmagatzemar i distribuir les respostes procedents d'altres servidors | 1.2 (memòria cau) |
| 1.7 Afegeix registres de noms corresponents a una zona nova, amb opcions relatives a servidors de correu i àlies | 1.5 |
| 1.8 Implementa solucions de servidors de noms en adreces IP dinàmiques | 1.6 |
| 1.9 Realitza transferències de zona entre dos o més servidors | 1.4 |
| 1.10 Documenta els procediments d'instal·lació i configuració | Complements |

## Per saber-ne més

- RFC 1034 i 1035: conceptes i especificació del DNS. RFC 2136: actualitzacions dinàmiques. RFC 8945: TSIG.
- RFC 4033–4035: DNSSEC. RFC 9156: minimització de QNAME. RFC 8375: `home.arpa`.
- [IANA – Root Servers](https://www.iana.org/domains/root/servers) i [base de dades de la zona arrel](https://www.iana.org/domains/root/db).
- [Documentació de BIND 9 (ISC)](https://bind9.readthedocs.io/) i [DNS a Windows Server (Microsoft Learn)](https://learn.microsoft.com/windows-server/networking/dns/dns-top).
