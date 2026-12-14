# RA1 · Serveis de resolució de noms (DNS)

> **RA1.** Administra serveis de resolució de noms, analitzant-los i garantint la seguretat del servei.

!!! tip "Teoria genèrica"
    La teoria completa d'aquest RA, ordenada amb els títols oficials del currículum i independent del laboratori, és a [Teoria (continguts oficials)](teoria/ra1.md).

!!! abstract "A1 · Servei DNS amb domini propi (12 h)"
    - **Pt1.1** Primari BIND 9 a `us1` amb les zones directa i inversa del domini propi i tots els equips del projecte.
    - **Pt1.2** Reexpedidors (DNS del centre `172.30.5.6` i `8.8.8.8`), memòria cau i secundari a `us2` amb transferència protegida amb TSIG.
    - **Pt1.3** Delegació del subdomini `windows.<domini>` al DNS de Windows Server i proves des dels clients.
    - **Pt1.4** Registres d'Internet del domini (`casa`, `amazon`, `amazon6`) i DNS dinàmic: router domèstic, no-ip i script per l'API del registrador.
    - **D1** Documentació en Markdown al repositori Git.

## 1. Per què cal resoldre noms

Els equips es comuniquen amb adreces IP (`192.168.150.10`, `2001:db8::10`), però les persones
recordem millor noms (`www.asix2.lan`). A més, una IP pot canviar (canvi de proveïdor, migració
al núvol, balanceig de càrrega) i el nom ha de continuar funcionant. Un **servei de resolució de
noms** tradueix noms a adreces i a l'inrevés.

Escenaris típics:

- Accedir a un web o a un servei sense conèixer-ne la IP.
- Trobar el servidor de correu d'un domini (registre `MX`).
- Localitzar serveis d'una xarxa corporativa (controladors de domini amb registres `SRV`).
- Repartir la càrrega entre diversos servidors amb el mateix nom.

## 2. Mecanismes de resolució

| Mecanisme | Tipus | Àmbit | Exemple |
| --- | --- | --- | --- |
| Fitxer `hosts` | Pla, estàtic | Un sol equip | `/etc/hosts`, `C:\Windows\System32\drivers\etc\hosts` |
| NetBIOS / WINS | Pla | Xarxa local Windows (llegat) | `\\EQUIP01` |
| mDNS / LLMNR | Pla, multidifusió | Xarxa local sense servidor | `impressora.local` |
| **DNS** | Jeràrquic, distribuït | Internet i xarxes corporatives | `www.asix2.lan` |

Un **sistema pla** té un sol espai de noms sense estructura: els noms no es poden repetir i no
escala. Un **sistema jeràrquic** organitza els noms en un arbre i delega cada branca a un
administrador diferent: escala a tot Internet.

L'ordre en què Linux consulta les fonts és a `/etc/nsswitch.conf`:

```text
hosts: files mdns4_minimal [NOTFOUND=return] dns
```

Primer `files` (`/etc/hosts`), després mDNS i finalment DNS. A Ubuntu, `systemd-resolved` fa de
resolutor local a `127.0.0.53`; consulta'l amb `resolvectl status`.

## 3. Estructura del DNS

### Espai de noms

```text
                          . (arrel)
          ┌───────────────┼────────────────┐
         com             cat              lan
          │               │                │
       google           xtec             asix2
          │               │          ┌─────┼──────┐
         www             ioc        us1   us2   www
```

- **Arrel (`.`)**: la gestionen 13 identificadors de servidors arrel (`a.root-servers.net` …
  `m.root-servers.net`), replicats amb *anycast* en centenars de llocs.
- **Dominis de primer nivell (TLD)**: genèrics (`.com`, `.org`, `.net`), territorials (`.es`,
  `.fr`), d'una comunitat (`.cat`) o nous gTLD (`.app`, `.dev`).
- **Dominis de segon nivell i subdominis**: `xtec.cat`, `ioc.xtec.cat`.
- **FQDN** (*Fully Qualified Domain Name*): nom complet acabat en punt, `www.asix2.lan.`.

Límits: cada etiqueta té fins a 63 caràcters i el nom complet fins a 253.

### Domini i zona

- Un **domini** és una branca de l'arbre (tot el que hi ha sota `asix2.lan`).
- Una **zona** és la part del domini que gestiona un servidor concret. Si `asix2.lan` delega
  `dev.asix2.lan` a un altre servidor, la zona `asix2.lan` no inclou `dev`.
- **Zona directa**: nom → IP. **Zona inversa**: IP → nom, sota `in-addr.arpa` (IPv4) o
  `ip6.arpa` (IPv6). La xarxa `192.168.150.0/24` correspon a la zona `150.168.192.in-addr.arpa`.

### Tipus de servidors

| Tipus | Funció |
| --- | --- |
| **Primari (mestre)** | Té la còpia original de la zona; s'hi fan els canvis. |
| **Secundari (esclau)** | Obté una còpia de la zona del primari per **transferència de zona**. Dona redundància. |
| **Només caché** | No és autoritatiu de cap zona; resol consultes i en guarda les respostes. |
| **Reexpedidor (*forwarder*)** | Envia les consultes que no sap resoldre a un altre servidor en lloc de recórrer l'arbre. |
| **Autoritatiu** | Respon amb autoritat (*flag* `aa`) per a les zones que té. |

### Consultes recursives i iteratives

- **Recursiva**: el client demana la resposta final. El resolutor del client sempre fa consultes recursives.
- **Iterativa**: el servidor respon amb la millor referència que té ("pregunta a aquest altre").

```text
client ──(1) www.xtec.cat? recursiva──► resolutor (us1)
                                          │(2) iterativa ──► servidor arrel  → "pregunta a .cat"
                                          │(3) iterativa ──► servidors .cat  → "pregunta a xtec.cat"
                                          │(4) iterativa ──► servidors xtec.cat → 83.247.151.214
client ◄──(5) resposta (i es desa a la caché amb el seu TTL)
```

### Caché i TTL

Cada registre té un **TTL** (*Time To Live*) en segons. Els resolutors desen la resposta durant
aquest temps. Un TTL alt redueix trànsit; un TTL baix fa que els canvis es propaguin abans. Abans
d'una migració es redueix el TTL uns dies abans. Les respostes negatives (el nom no existeix)
també es desen, durant el temps indicat al darrer camp del registre `SOA`.

## 4. Registres de recursos

| Tipus | Significat | Exemple |
| --- | --- | --- |
| `SOA` | Inici d'autoritat: servidor primari, correu de l'administrador, temporitzadors | vegeu el fitxer de zona |
| `NS` | Servidors de noms de la zona | `asix2.lan. IN NS us1.asix2.lan.` |
| `A` | Nom → IPv4 | `us1 IN A 192.168.150.10` |
| `AAAA` | Nom → IPv6 | `us1 IN AAAA fd00:80::10` |
| `CNAME` | Àlies d'un altre nom | `www IN CNAME us1` |
| `MX` | Servidor de correu, amb prioritat (menor = preferent) | `@ IN MX 10 us2` |
| `PTR` | IP → nom (zona inversa) | `10 IN PTR us1.asix2.lan.` |
| `TXT` | Text lliure: SPF, DKIM, DMARC, verificacions | `@ IN TXT "v=spf1 mx -all"` |
| `SRV` | Localització de serveis | `_xmpp-client._tcp IN SRV 0 5 5222 us2` |
| `CAA` | Autoritats que poden emetre certificats | `@ IN CAA 0 issue "letsencrypt.org"` |

!!! note "Regles importants"
    - Un `CNAME` no pot conviure amb cap altre registre amb el mateix nom, i el vèrtex de la zona (`@`) no pot ser un `CNAME`.
    - `MX` i `NS` han d'apuntar a noms amb registre `A`/`AAAA`, mai a un `CNAME`.
    - En un fitxer de zona, un nom **sense punt final** s'hi afegeix l'origen (`us1` → `us1.asix2.lan.`). Oblidar el punt és l'error més comú.

## 5. Instal·lació de BIND 9

=== "Ubuntu 26.04"

    ```bash
    sudo apt update
    sudo apt install bind9 bind9-utils bind9-dnsutils
    systemctl status named
    ```

    Fitxers: `/etc/bind/named.conf.options`, `/etc/bind/named.conf.local`, zones a `/var/lib/bind/` o `/etc/bind/`.

=== "AlmaLinux 10 (ampliació)"

    ```bash
    sudo dnf install bind bind-utils
    sudo systemctl enable --now named
    sudo firewall-cmd --permanent --add-service=dns && sudo firewall-cmd --reload
    ```

    Fitxers: `/etc/named.conf` (tot en un), zones a `/var/named/`. Per defecte només escolta a `127.0.0.1`:
    canvia `listen-on` i `allow-query`.

### Opcions generals: caché i reexpedidors

```c title="/etc/bind/named.conf.options (Ubuntu)"
acl lan { 192.168.150.0/24; 127.0.0.1; };

options {
    directory "/var/cache/bind";

    recursion yes;                 // resol per als clients (servidor caché)
    allow-recursion { lan; };      // però només per a la xarxa interna
    allow-query { any; };          // les zones pròpies, per a tothom
    allow-transfer { none; };      // per defecte, cap transferència

    forwarders { 172.30.5.6; 8.8.8.8; };  // reexpedidors: DNS del centre i un DNS públic
    forward first;                 // si no responen, resol des de l'arrel

    dnssec-validation auto;
    listen-on { any; };
    listen-on-v6 { any; };
};
```

- Sense `forwarders`, BIND resol des dels servidors arrel (*hints*).
- `forward only` obliga a fer servir els reexpedidors; `forward first` els prova primer.
- **Mai** un servidor accessible des d'Internet amb `recursion yes` per a tothom: seria un
  *open resolver* aprofitable per a atacs d'amplificació.

### Zona directa primària

```c title="/etc/bind/named.conf.local (us1)"
zone "asix2.lan" {
    type primary;                       // abans: type master
    file "/var/lib/bind/db.asix2.lan";
    allow-transfer { 192.168.150.11; 192.168.150.12; };
    also-notify { 192.168.150.11; 192.168.150.12; };
    allow-update { key "ddns-key"; };   // per al DNS dinàmic (apartat 7)
};

zone "150.168.192.in-addr.arpa" {
    type primary;
    file "/var/lib/bind/db.192.168.150";
    allow-transfer { 192.168.150.11; 192.168.150.12; };
    allow-update { key "ddns-key"; };
};
```

```dns title="/var/lib/bind/db.asix2.lan"
$TTL 3600
@   IN  SOA us1.asix2.lan. admin.asix2.lan. (
            2026120401 ; serial (AAAAMMDDnn) – incrementa'l a cada canvi
            3600       ; refresh: cada quan el secundari comprova el serial
            900        ; retry: si falla, quan torna a provar
            1209600    ; expire: quan el secundari deixa de respondre sense el primari
            300 )      ; TTL negatiu
;
@       IN  NS    us1.asix2.lan.
@       IN  NS    us2.asix2.lan.
@       IN  MX 10 us2.asix2.lan.
@       IN  TXT   "v=spf1 mx -all"
;
us1     IN  A     192.168.150.10
us2     IN  A     192.168.150.11
alma1   IN  A     192.168.150.12
gw      IN  A     192.168.150.254
;
www     IN  CNAME us1
correu  IN  CNAME us2
ftp     IN  CNAME us1
```

El correu de l'administrador s'escriu canviant `@` per `.`: `admin.asix2.lan.` = `admin@asix2.lan`.

### Zona inversa

```dns title="/var/lib/bind/db.192.168.150"
$TTL 3600
@   IN  SOA us1.asix2.lan. admin.asix2.lan. ( 2026120401 3600 900 1209600 300 )
@   IN  NS  us1.asix2.lan.
@   IN  NS  us2.asix2.lan.
254 IN  PTR gw.asix2.lan.
10  IN  PTR us1.asix2.lan.
11  IN  PTR us2.asix2.lan.
12  IN  PTR alma1.asix2.lan.
```

### Comprovar i aplicar

```bash
sudo named-checkconf
sudo named-checkzone asix2.lan /var/lib/bind/db.asix2.lan
sudo named-checkzone 150.168.192.in-addr.arpa /var/lib/bind/db.192.168.150
sudo rndc reload            # o: sudo systemctl reload named
```

## 6. Servidor secundari i transferències de zona

```c title="/etc/bind/named.conf.local (us2)"
zone "asix2.lan" {
    type secondary;                  // abans: type slave
    primaries { 192.168.150.10; };    // abans: masters
    file "/var/lib/bind/db.asix2.lan";
};
zone "150.168.192.in-addr.arpa" {
    type secondary;
    primaries { 192.168.150.10; };
    file "/var/lib/bind/db.192.168.150";
};
```

Funcionament:

1. Quan canvies la zona al primari, **incrementes el serial** i recarregues.
2. El primari envia un **NOTIFY** als secundaris.
3. El secundari compara el serial del `SOA`; si és més gran, demana la zona.
4. **AXFR** transfereix la zona sencera; **IXFR** només els canvis. Les transferències van per **TCP 53**.

A AlmaLinux, el secundari desa les zones a `/var/named/slaves/` (directori on SELinux permet escriure).

!!! danger "Protegeix les transferències"
    Una zona transferible per tothom revela tota l'estructura de la xarxa. Limita-ho amb
    `allow-transfer` per IP i, millor encara, amb una clau **TSIG**:

    ```bash
    tsig-keygen -a hmac-sha256 xfer-key | sudo tee /etc/bind/xfer.key
    ```

    ```c
    include "/etc/bind/xfer.key";
    zone "asix2.lan" { type primary; file "..."; allow-transfer { key xfer-key; }; };
    // al secundari:
    server 192.168.150.10 { keys { xfer-key; }; };
    ```

### Delegació d'un subdomini

Delegar vol dir que una altra organització o servidor administra una branca del domini. A la zona
pare només es posen els registres `NS` del subdomini i, si el servidor és dins del mateix subdomini,
un registre `A` de **cola** (*glue*) perquè es pugui trobar:

```dns title="A db.asix2.lan (us1): delegació a Windows Server"
windows      IN  NS  ws1.windows.asix2.lan.
ws1.windows  IN  A   192.168.150.20      ; registre de cola
```

Al Windows Server es crea la zona primària `windows.asix2.lan` (Administrador de DNS →
*Zona nova*, o amb PowerShell):

```powershell
Add-DnsServerPrimaryZone -Name "windows.asix2.lan" -ZoneFile "windows.asix2.lan.dns"
Add-DnsServerResourceRecordA -ZoneName "windows.asix2.lan" -Name "wc1" -IPv4Address "192.168.150.21"
```

```bash
dig @192.168.150.10 wc1.windows.asix2.lan      # us1 segueix la delegació i respon
dig @192.168.150.10 windows.asix2.lan NS
```

## 7. DNS dinàmic

Quan les IP canvien (clients per DHCP, connexió domèstica amb IP pública dinàmica), els registres
s'han d'actualitzar automàticament.

**DNS dinàmic intern (RFC 2136).** El servidor DHCP (Kea amb `kea-dhcp-ddns`) o el mateix client
envien actualitzacions signades amb TSIG:

```bash
tsig-keygen -a hmac-sha256 ddns-key | sudo tee /etc/bind/ddns.key
# inclou-la a named.conf.local i posa allow-update { key "ddns-key"; };

nsupdate -k /etc/bind/ddns.key <<'EOF'
server 192.168.150.10
zone asix2.lan
update add portatil01.asix2.lan. 600 A 192.168.150.150
send
EOF
```

!!! warning "Zones dinàmiques"
    Si una zona admet actualitzacions, BIND hi escriu un diari (`.jnl`). No editis el fitxer a mà
    sense congelar-la: `sudo rndc freeze asix2.lan` → edita → `sudo rndc thaw asix2.lan`.
    A Ubuntu, posa aquestes zones a `/var/lib/bind/`, on AppArmor permet escriure.

**DNS dinàmic extern (DDNS).** Una connexió domèstica sol tenir una IP pública que canvia. Un
client (al router o en un equip de casa) avisa el proveïdor de DNS quan canvia, i el nom continua
apuntant a casa. Tres maneres de fer-ho, de més senzilla a més flexible:

1. **Router domèstic + servei gratuït** (no-ip, DuckDNS): el router actualitza `elteunom.ddns.net` i
   al domini propi s'hi posa un àlies: `casa IN CNAME elteunom.ddns.net.`
2. **DynHost del registrador** (OVH): un nom del domini propi s'actualitza amb una petició HTTP
   autenticada (protocol compatible amb DynDNS, també amb `ddclient`).
3. **API del registrador**: un script crea o modifica qualsevol registre (`A`, `AAAA`) i es
   programa amb `cron` o un temporitzador de systemd.

```bash title="actualitza-casa.sh (esquema amb DynHost; comprova la URL i l'usuari a la documentació d'OVH)"
#!/bin/sh
IP=$(curl -s https://ifconfig.me)
curl -s -u "$DYNHOST_USER:$DYNHOST_PASS" \
  "https://www.ovh.com/nic/update?system=dyndns&hostname=casa.elteudomini.cat&myip=$IP"
```

Per a la instància d'Amazon, els registres `amazon` (`A`) i `amazon6` (`AAAA`) apunten a la IP
elàstica de la instància; si no és elàstica, cal actualitzar-los igual que `casa`.

!!! warning "Credencials"
    Les claus de l'API o de DynHost no es pugen mai al repositori Git: es guarden en un fitxer amb
    permisos `600` o en variables d'entorn.

## 8. Seguretat del servei

| Amenaça | Mesura |
| --- | --- |
| *Open resolver* / amplificació | `allow-recursion` limitat a la xarxa interna; `rate-limit` |
| Filtratge de la zona | `allow-transfer` amb IP i TSIG |
| Actualitzacions falses | `allow-update` només amb clau TSIG |
| Enverinament de caché (*cache poisoning*) | Ports d'origen aleatoris, **DNSSEC** |
| Espionatge de les consultes | DNS sobre TLS (DoT, port 853) o HTTPS (DoH) |
| Informació de versió | `version "no disponible";` a `options` |

**DNSSEC** afegeix signatures digitals als registres (`RRSIG`, `DNSKEY`, `DS`). El resolutor
verifica la cadena de confiança des de l'arrel. Amb BIND 9.18 o posterior es pot signar una zona
automàticament:

```c
zone "asix2.lan" { type primary; file "..."; dnssec-policy default; inline-signing yes; };
```

Comprova la validació amb `dig +dnssec www.isc.org` (el *flag* `ad` indica resposta validada).

## 9. Verificació

```bash
dig @192.168.150.10 www.asix2.lan              # resposta i flags (aa = autoritativa)
dig @192.168.150.10 asix2.lan MX +short
dig @192.168.150.10 -x 192.168.150.11           # resolució inversa
dig @192.168.150.11 asix2.lan SOA +short       # el serial del secundari coincideix?
dig @192.168.150.10 asix2.lan AXFR             # ha de fallar des d'una IP no autoritzada
dig +trace www.xtec.cat                       # recorregut iteratiu des de l'arrel
host -t NS asix2.lan 192.168.150.10
resolvectl query www.asix2.lan                # a través de systemd-resolved
sudo journalctl -u named -f
sudo rndc querylog on                         # registre de consultes (només per depurar)
```

A Windows: `nslookup www.asix2.lan 192.168.150.10` i `Resolve-DnsName www.asix2.lan`.

## Autoavaluació

??? question "Quina diferència hi ha entre un domini i una zona?"
    El domini és una branca de l'espai de noms; la zona és la part d'aquesta branca que administra
    un servidor. Si es delega un subdomini, aquest queda fora de la zona del pare.

??? question "Per què s'ha d'incrementar el serial del SOA?"
    Perquè els secundaris només demanen la zona si el serial del primari és més gran que el que
    tenen. Si no l'incrementes, els secundaris continuen servint la versió antiga.

??? question "Què passa si escrius `MX 10 us2.asix2.lan` sense punt final?"
    S'hi afegeix l'origen i queda `us2.asix2.lan.asix2.lan.`, un nom que no existeix.

??? question "Quina diferència hi ha entre `forward first` i `forward only`?"
    Amb `first`, si els reexpedidors no responen el servidor resol des de l'arrel. Amb `only`, si no responen la consulta falla.

??? question "Per què les transferències de zona fan servir TCP?"
    Perquè transfereixen molts registres i superen la mida d'un datagrama UDP; TCP garanteix l'ordre i la fiabilitat.

## Criteris d'avaluació treballats

Els criteris amb asterisc (*) estan contextualitzats o afegits a la programació; entre parèntesis, com es concreten a les pràctiques.

| Criteri | Apartat |
| --- | --- |
| 1.1 Identifica i descriu escenaris en els quals sorgeix la necessitat d'un servei de resolució de noms. | 1 |
| 1.2 Classifica els principals mecanismes de resolució de noms. | 2 |
| 1.3 Descriu l'estructura, la nomenclatura i la funcionalitat dels sistemes de noms jeràrquics. | 3, 4 |
| 1.4* Instal·la i configura serveis jeràrquics de resolució de noms (BIND 9 a Ubuntu Server 26.04 amb el domini propi, primari a us1 i secundari a us2). | 5 |
| 1.5* Prepara el servei per reexpedir consultes de recursos externs a un altre servidor de noms (DNS del centre i DNS públics). | 5 |
| 1.6 Prepara el servei per emmagatzemar i distribuir les respostes procedents d'altres servidors. | 3, 5 |
| 1.7* Afegeix registres de noms corresponents a una zona nova, amb opcions relatives a servidors de correu i àlies (i delega subdominis a Windows Server). | 4, 5, 6 |
| 1.8* Implementa solucions de servidors de noms en adreces IP dinàmiques (DDNS al router domèstic i API del registrador). | 7 |
| 1.9 Realitza transferències de zona entre dos o més servidors. | 6 |
| 1.10 Documenta els procediments d'instal·lació i configuració. | Informe de la pràctica (D) |
