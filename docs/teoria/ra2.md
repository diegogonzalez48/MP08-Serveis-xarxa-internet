# 2. Instal·lació i administració de serveis de configuració automàtica de xarxa

> **RA2.** Administra serveis de configuració automàtica, identificant-los i verificant la correcta assignació dels paràmetres.

!!! info "Com s'organitza aquesta pàgina"
    Els apartats numerats segueixen literalment els **continguts orientatius** del currículum (0375, ICA1).
    La teoria és genèrica; els exemples fan servir adreces de documentació (`192.0.2.0/24`, `2001:db8::/32`).
    La pràctica amb ISC Kea, Windows Server i l'arrencada per xarxa és a la
    [guia del laboratori de l'RA2](../ra2-dhcp.md).

## 2.1 Funcionament del servei

### Per què cal configurar automàticament la xarxa

Perquè un equip pugui comunicar-se necessita, com a mínim, una **adreça IP**, la **màscara** (o longitud de
prefix), la **passarel·la per defecte** i els **servidors DNS**. Configurar-ho a mà en cada equip:

- no escala (centenars d'equips, portàtils que canvien de xarxa, telèfons, impressores, telèfons IP);
- provoca errors (adreces duplicades, màscares equivocades, DNS antics);
- fa molt costós qualsevol canvi (un DNS nou obligaria a passar per tots els equips).

Els mecanismes automàtics (criteri 2.1) centralitzen aquesta informació en un servidor: un canvi al servidor
arriba a tots els clients en la renovació següent. A més, permeten saber quin equip té cada adreça i reaprofitar
les adreces dels equips que ja no hi són.

| Mecanisme | Època | Què fa | Situació actual |
| --- | --- | --- | --- |
| RARP | 1984 | Dona una IP a partir de la MAC | Obsolet (només adreça, nivell d'enllaç) |
| BOOTP | 1985 | Adreça, servidor d'arrencada i fitxer; assignació fixa | Substituït per DHCP, que n'és compatible |
| **DHCP** (IPv4) | 1993; RFC 2131 (1997) | Adreça amb préstec temporal i tota la configuració | Estàndard a IPv4 |
| **SLAAC** (IPv6) | RFC 4862 | L'equip es construeix l'adreça a partir dels anuncis de l'encaminador | Habitual a IPv6 |
| **DHCPv6** | RFC 8415 | Adreces i opcions IPv6 des d'un servidor, amb estat o sense | Complementa SLAAC |
| APIPA / IPv4LL | RFC 3927 | Adreça `169.254.x.x` si no hi ha servidor | Indica que el DHCP ha fallat |

### Arquitectura client-servidor

- **Client DHCP**: el sistema operatiu o el dispositiu que demana configuració. Escolta al port **UDP 68**.
- **Servidor DHCP**: té els rangs d'adreces i les opcions, i porta el registre de **préstecs** (*leases*). Escolta al
  port **UDP 67**.
- **Agent de retransmissió** (*relay agent*): un encaminador o servidor que recull les difusions d'un segment i
  les envia, per unicast, a un servidor situat en una altra xarxa.

El client encara no té adreça quan comença, per això els primers missatges van per **difusió**
(`0.0.0.0` → `255.255.255.255`).

### El procés DORA

Una sol·licitud de configuració (criteri 2.2) segueix quatre passos:

```text
 Client (sense IP)                                     Servidor DHCP
     │ 1. DHCPDISCOVER  (difusió, «hi ha cap servidor?»)     │
     │──────────────────────────────────────────────────────▶│
     │ 2. DHCPOFFER     (oferta: 192.0.2.101, màscara, ...)   │
     │◀──────────────────────────────────────────────────────│
     │ 3. DHCPREQUEST   (difusió, «accepto l'oferta d'aquest │
     │                   servidor»; els altres la retiren)    │
     │──────────────────────────────────────────────────────▶│
     │ 4. DHCPACK       (confirmació i temps de préstec)      │
     │◀──────────────────────────────────────────────────────│
     │   (opcional) prova ARP per comprovar que l'adreça       │
     │   no la fa servir ningú; si està ocupada → DHCPDECLINE  │
```

- El **DHCPREQUEST** va per difusió perquè, si hi ha diversos servidors, tots sàpiguen quina oferta s'ha
  acceptat i alliberin les altres.
- El servidor pot respondre **DHCPNAK** si el client demana una adreça que no és vàlida en aquella xarxa
  (per exemple, un portàtil que torna d'una altra xarxa).
- Quan el client apaga la interfície de manera ordenada, pot enviar **DHCPRELEASE** per retornar l'adreça.
- **DHCPINFORM** serveix per demanar només opcions quan l'equip ja té l'adreça configurada a mà.

### Préstecs, renovació i rebinding

L'adreça no es dona per sempre, sinó en **préstec** durant un temps:

| Temporitzador | Valor per defecte | Què fa el client |
| --- | --- | --- |
| **T1** (*renewal*) | 50 % del préstec | Demana renovar al mateix servidor, per unicast |
| **T2** (*rebinding*) | 87,5 % del préstec | Si el servidor no ha contestat, ho demana a qualsevol servidor, per difusió |
| Fi del préstec | 100 % | Deixa d'usar l'adreça i torna a començar amb DISCOVER |

Triar la durada és un compromís: préstecs **curts** (minuts o poques hores) per a xarxes de convidats o amb molta
rotació, perquè les adreces es reaprofitin; préstecs **llargs** (dies) per a xarxes estables, per reduir el trànsit
i la dependència del servidor.

### Retransmissió entre xarxes (relay)

Les difusions no travessen els encaminadors. Per no posar un servidor DHCP a cada VLAN, l'encaminador de cada
segment fa d'agent de retransmissió (ordre `ip helper-address` en molts equips de xarxa):

1. Rep la difusió del client.
2. Omple el camp **`giaddr`** amb l'adreça de la seva interfície en aquell segment.
3. Envia el missatge per unicast al servidor.
4. El servidor fa servir `giaddr` per saber **de quina subxarxa** ha de donar l'adreça.

L'agent també pot afegir l'**opció 82** (*relay agent information*), amb el port o la VLAN d'on ve la petició.
El servidor la pot fer servir per assignar adreces segons el port físic.

## 2.2 Assignacions i tipus

Hi ha tres tipus d'assignació (criteri 2.5):

| Tipus | Com funciona | Ús habitual |
| --- | --- | --- |
| **Dinàmica** | L'adreça surt d'un rang (*pool*) i es presta durant un temps; pot canviar | Equips d'usuari, portàtils, mòbils, convidats |
| **Automàtica** | L'adreça surt del rang, però el préstec és indefinit | Poc habitual avui |
| **Manual o reservada** (*estàtica*) | El servidor dona sempre la mateixa adreça a un client identificat | Impressores, servidors, punts d'accés, càmeres |

### Com s'identifica un client

- Per l'adreça **MAC** (camp `chaddr`). És el més habitual, però alguns sistemes operatius fan servir MAC
  aleatòries per privadesa en xarxes sense fils, i aleshores una reserva per MAC deixa de funcionar.
- Per l'**identificador de client** (opció 61). En DHCPv6, pel **DUID**.
- Per dades de l'opció 82 (port o circuit), si hi ha agents de retransmissió que l'afegeixen.

### Reserves dins o fora del rang

Una reserva pot estar dins del rang dinàmic o fora. Si és dins, el servidor l'ha de tenir en compte per no
donar-la a un altre equip; si és fora, no hi ha risc de conflicte. Una política clara ajuda:

```text
192.0.2.0/24
  .1  –  .19    infraestructura amb IP fixa configurada a mà (encaminador, servidors)
  .20 –  .49    reserves DHCP (impressores, punts d'accés)
  .50 –  .199   rang dinàmic
  .200 – .254   lliures per a creixement
```

Equips com l'encaminador o el mateix servidor DHCP s'han de configurar **a mà**: no poden dependre del servei
que ells mateixos presten.

### Classes i assignacions condicionals

Els servidors permeten donar configuracions diferents segons el tipus de client, per exemple pel **Vendor Class
Identifier** (opció 60). Exemples: telèfons IP en un rang propi amb l'adreça del servidor de provisionament,
equips que arrenquen per xarxa (PXE) amb el fitxer d'arrencada, o clients desconeguts en un rang de quarantena.

### IPv6: SLAAC, DHCPv6 sense estat i amb estat

A IPv6 l'encaminador envia periòdicament **anuncis d'encaminador** (RA, ICMPv6). Uns indicadors del missatge diuen
als clients com s'han de configurar:

| Mode | Indicadors | Adreça | DNS i altres opcions |
| --- | --- | --- | --- |
| **SLAAC** | A=1, M=0, O=0 | La genera el client a partir del prefix | Opció RDNSS dins del mateix RA (RFC 8106) |
| **SLAAC + DHCPv6 sense estat** | A=1, O=1 | La genera el client | Del servidor DHCPv6 |
| **DHCPv6 amb estat** | M=1 | La dona el servidor DHCPv6 | Del servidor DHCPv6 |

Diferències rellevants amb DHCPv4: DHCPv6 fa servir els ports **UDP 546/547** i adreces multicast en lloc de
difusió; el procés és **Solicit – Advertise – Request – Reply**; la passarel·la per defecte **no** la dona DHCPv6,
sinó l'anunci de l'encaminador. A més, DHCPv6 pot delegar prefixos sencers a encaminadors (**prefix delegation**),
que és com els proveïdors donen un /56 o un /48 a cada client.

## 2.3 Paràmetres i declaracions de configuració

### Àmbits de la configuració

Tots els servidors DHCP organitzen la configuració en nivells, i el més concret té prioritat sobre el més general:

```text
Global  ──▶  Subxarxa (àmbit, scope)  ──▶  Rang / classe  ──▶  Reserva d'un client
(opcions comunes: DNS, domini)   (passarel·la, rang)           (adreça fixa, opcions pròpies)
```

Paràmetres del servidor (no són opcions que rep el client):

- **Interfícies** on escolta i subxarxes que serveix.
- **Rangs** dinàmics i **exclusions**.
- **Temps de préstec** per defecte i màxim.
- **Autoritat** (*authoritative*): el servidor és el responsable d'aquella xarxa i pot respondre DHCPNAK a
  peticions incorrectes. A Windows, l'equivalent és l'**autorització** del servidor al Directori Actiu, que impedeix
  que un servidor no autoritzat del domini doni adreces.
- **Base de dades de préstecs**: on es guarden (fitxer CSV o memòria, base de dades).

### Opcions principals

Les opcions viatgen dins del missatge DHCP i es numeren (RFC 2132). Les més habituals (criteris 2.4 i 2.6):

| Codi | Nom | Exemple de valor |
| --- | --- | --- |
| 1 | Màscara de subxarxa | `255.255.255.0` |
| 3 | Encaminador (passarel·la) | `192.0.2.1` |
| 6 | Servidors DNS | `192.0.2.53, 198.51.100.53` |
| 15 | Nom de domini | `example.com` |
| 119 | Llista de cerca de dominis | `example.com, intern.example.com` |
| 42 | Servidors NTP | `192.0.2.123` |
| 51 | Temps de préstec | `86400` |
| 66 / 67 | Servidor TFTP i fitxer d'arrencada | `192.0.2.69`, `pxelinux.0` |
| 43 | Informació específica del fabricant | Configuració de telèfons IP o punts d'accés |
| 121 | Rutes estàtiques sense classe | Xarxes addicionals i la seva passarel·la |
| 150 | Servidor TFTP (telefonia, específica d'alguns fabricants) | `192.0.2.69` |
| 252 | URL de configuració automàtica de proxy (WPAD) | `http://wpad.example.com/wpad.dat` |

Opcions de DHCPv6 equivalents: 23 (DNS), 24 (llista de dominis), 56 (NTP).

### Exemple de configuració

Amb el servidor **ISC Kea** (format JSON), una subxarxa amb rang, opcions i una reserva:

```json
{
  "Dhcp4": {
    "interfaces-config": { "interfaces": [ "eth0" ] },
    "valid-lifetime": 86400,
    "lease-database": { "type": "memfile", "persist": true },
    "option-data": [
      { "name": "domain-name-servers", "data": "192.0.2.53, 198.51.100.53" },
      { "name": "domain-name", "data": "example.com" }
    ],
    "subnet4": [ {
      "id": 1,
      "subnet": "192.0.2.0/24",
      "pools": [ { "pool": "192.0.2.50 - 192.0.2.199" } ],
      "option-data": [ { "name": "routers", "data": "192.0.2.1" } ],
      "reservations": [
        { "hw-address": "52:54:00:aa:bb:cc", "ip-address": "192.0.2.20", "hostname": "impressora" }
      ]
    } ]
  }
}
```

La mateixa estructura (opcions globals, subxarxa amb rang i passarel·la, reserva) apareix amb una altra sintaxi a
l'antic `dhcpd.conf` d'ISC, a `dnsmasq`, a la consola DHCP de Windows Server i als encaminadors.

### Integració amb el DNS

El servidor DHCP pot registrar automàticament el nom de cada client al DNS (**DDNS**, RFC 4702 i 4703) amb
actualitzacions dinàmiques autenticades. Així `portatil-07.example.com` sempre resol a l'adreça actual. Cal
decidir qui actualitza cada registre: el client actualitza el seu `A` i el servidor el `PTR`, o el servidor ho fa tot.

### Alta disponibilitat

Si el servidor DHCP cau, els clients no se n'adonen fins que han de renovar; però els equips nous no podran
entrar a la xarxa. Opcions:

- **Dos servidors amb rangs dividits** (per exemple 80/20) que no se solapen. Senzill, sense sincronització.
- **Failover o alta disponibilitat**: dos servidors que comparteixen l'estat dels préstecs, en mode càrrega
  repartida (*load balancing*) o actiu-passiu (*hot standby*). Ho ofereixen Kea (mòdul HA) i Windows Server
  (DHCP failover).

## 2.4 Ordres utilitzades per al funcionament del servei

### Al client

| Acció | Linux | Windows |
| --- | --- | --- |
| Veure la configuració obtinguda | `ip address`, `ip route`, `resolvectl status` | `ipconfig /all` |
| Alliberar i renovar | `networkctl renew <if>` (systemd-networkd), `nmcli connection up <con>` (NetworkManager); `dhclient -r` i `dhclient` en sistemes antics | `ipconfig /release` i `ipconfig /renew` |
| IPv6 | Les mateixes ordres; `ip -6 address` per veure el resultat | `ipconfig /release6`, `ipconfig /renew6` |
| Veure el préstec | Fitxers de préstec del client o `nmcli -f DHCP4 device show <if>` | `ipconfig /all` (obtingut i caduca) |

### Al servidor

| Acció | Exemples |
| --- | --- |
| Validar la configuració abans d'aplicar-la | `kea-dhcp4 -t /etc/kea/kea-dhcp4.conf` |
| Arrencar, aturar i veure l'estat | `systemctl status kea-dhcp4-server`; a Windows, `Get-Service DHCPServer` |
| Consultar els préstecs | Fitxer de préstecs (`/var/lib/kea/kea-leases4.csv`) o l'API de control; `Get-DhcpServerv4Lease` a Windows |
| Gestionar àmbits i reserves | `Add-DhcpServerv4Scope`, `Add-DhcpServerv4Reservation` (PowerShell) |
| Llegir els registres | `journalctl -u kea-dhcp4-server`; Visor d'esdeveniments a Windows |

### Verificació i diagnòstic

Per verificar la correcta assignació dels paràmetres, com demana l'RA:

1. **Al client**, comprovar adreça, màscara, passarel·la, DNS i domini rebuts, i que coincideixen amb el que
   s'esperava (reserva o rang).
2. **Al servidor**, comprovar que el préstec apareix a la base de dades amb la MAC i el nom correctes.
3. **A la xarxa**, capturar el trànsit per veure el procés DORA i les opcions:
   `tcpdump -n -v -i eth0 port 67 or port 68`, o Wireshark amb el filtre `dhcp` (`dhcpv6` per a IPv6).
4. **Errors típics**: el client rep una `169.254.x.x` (no arriba cap servidor: cable, VLAN, relay o servei aturat);
   adreça d'una altra xarxa (hi ha un servidor DHCP no autoritzat); sense resolució de noms (opció 6 incorrecta).

## Complements (criteris sense contingut orientatiu específic)

### Arrencada per xarxa (PXE)

L'opció d'arrencar per xarxa fa servir DHCP per dir a l'equip d'on ha de descarregar el carregador:

1. El firmware (BIOS o UEFI) envia un DHCPDISCOVER amb l'opció 60 `PXEClient` i l'arquitectura (opció 93).
2. El servidor DHCP respon amb l'adreça i amb el **servidor TFTP** (`next-server`/opció 66) i el **fitxer** (opció 67),
   diferent segons sigui BIOS (`pxelinux.0`) o UEFI (`grubx64.efi`, `ipxe.efi`).
3. L'equip descarrega el carregador per **TFTP** (UDP 69) i aquest descarrega el nucli i el sistema d'instal·lació,
   sovint per HTTP.

Es fa servir per a instal·lacions massives desateses, equips sense disc i eines de rescat. Les solucions
modernes (iPXE, arrencada HTTP d'UEFI) permeten descarregar per HTTP o HTTPS, més ràpid i segur que TFTP.

### Seguretat del servei

DHCP **no té autenticació**: qualsevol equip pot fer de servidor o demanar adreces. Atacs coneguts:

- **Servidor DHCP fals** (*rogue DHCP*): dona als clients una passarel·la o un DNS controlats per l'atacant (MITM).
- **Esgotament** (*DHCP starvation*): l'atacant demana totes les adreces amb MAC falses i deixa la xarxa sense.

Les defenses són sobretot de xarxa: **DHCP snooping** als commutadors (només els ports de confiança poden enviar
respostes DHCP), limitació de peticions per port, i **RA Guard** per a IPv6. Al servidor: autorització al directori,
registres de préstecs per a auditoria i rangs separats per a convidats. Al cicle, aquestes defenses es treballen
amb detall al mòdul de seguretat (C037) i els atacs, al de hacking ètic (C038).

### Documentació del servei

El criteri 2.7 demana documentar els procediments. Cal recollir: el pla d'adreçament de cada subxarxa (rang,
exclusions, reserves); els servidors i el seu mode d'alta disponibilitat; les opcions per àmbit; els agents de
retransmissió; la política de durada dels préstecs; i el procediment per afegir una reserva i verificar-la.

## Aprofundiment

### Una assignació real, vista des del client i des del servidor

Client amb una reserva a ISC Kea (sortida real, retallada):

```text
DHCPDISCOVER on eth0 to 255.255.255.255 port 67 (xid=0x3fc8a72b)
DHCPOFFER of 192.0.2.20 from 192.0.2.1
DHCPREQUEST for 192.0.2.20 on eth0 to 255.255.255.255 port 67
DHCPACK of 192.0.2.20 from 192.0.2.1 (xid=0x3fc8a72b)
bound to 192.0.2.20 -- renewal in 12751 seconds.
```

```text
DHCP4_LEASE_ADVERT [hwtype=1 52:54:00:aa:bb:cc]: lease 192.0.2.20 will be advertised
DHCP4_LEASE_ALLOC  [hwtype=1 52:54:00:aa:bb:cc]: lease 192.0.2.20 has been allocated for 28800 seconds
```

- El **xid** identifica la conversa: permet seguir un client concret en una captura amb molts equips.
- El préstec és de 28800 s (8 h) i T1, 14400 s. El client diu 12751: hi aplica una **variació aleatòria** perquè no renovin tots alhora.
- `ADVERT` és l'oferta i `ALLOC`, la concessió. Si al registre hi ha ofertes i cap concessió, el DHCPREQUEST no arriba.

### La vida d'un préstec

Un portàtil rep un préstec de 8 hores a les 9:00 i el servidor cau a les 10:00:

| Hora | Què passa |
| --- | --- |
| 9:00 | DHCPACK. T1 a les 13:00 i T2 a les 16:00 |
| 10:00 | El servidor cau. L'usuari **no nota res** |
| 13:00 (T1) | Demana renovar per unicast. Sense resposta, ho reintenta |
| 16:00 (T2) | Ho demana per difusió a qualsevol servidor |
| 17:00 | Fi del préstec: perd l'adreça i comença amb DISCOVER. Si no hi ha cap servidor, es posa una 169.254.x.x |

Conclusió pràctica: una avaria del DHCP es pot descobrir **hores després**. Per això el servei s'ha de monitorar, i els equips nous són
els primers a notar-ho.

### Com tria la subxarxa el servidor

| Cas | Què mira el servidor |
| --- | --- |
| Petició directa, sense relay (`giaddr` = 0.0.0.0) | La interfície per on ha entrat |
| Petició retransmesa | La subxarxa que conté l'adreça `giaddr` |
| Renovació per unicast | L'adreça actual del client (`ciaddr`) |

Amb relay, l'adreça que demana el client no serveix de res si `giaddr` no cau en cap subxarxa configurada: Kea ho registra com a subxarxa
no seleccionada i **no contesta**. A l'encaminador, el relay va a la interfície **dels clients**, no a la del servidor.

El servidor també comprova la coherència en arrencar. Amb un rang fora de la subxarxa, Kea no arrenca:

```text
a pool of type V4, with the following address range: 192.0.2.50-192.0.2.199
does not match the prefix of a subnet: 198.51.100.0/24 to which it is being added
```

### Dimensionar el rang i la durada

Regla: **adreces necessàries = equips diferents que es connecten durant un préstec**, no els que hi ha alhora.

Una biblioteca té 60 persones de mitjana, 400 al dia, amb un mòbil i un portàtil cadascuna. Amb préstecs de 24 h calen unes 800 adreces;
amb préstecs d'1 h i una estada mitjana de dues hores, n'hi ha prou amb unes 200. Escurçar el préstec és més barat que ampliar la xarxa. El
cost és més trànsit de renovació i més dependència del servidor.

### Delegació de prefix en IPv6

El proveïdor no dona una adreça a l'encaminador de casa, sinó un **bloc**:

1. L'encaminador demana un prefix per DHCPv6 (opció IA_PD) i rep, per exemple, `2001:db8:1200::/56`.
2. El divideix: un /56 dona 256 xarxes /64.
3. Anuncia un /64 a cada LAN amb RA, i els equips fan SLAAC.

Si el prefix canvia, canvien **totes** les adreces internes. Per als serveis interns es fan servir adreces ULA o noms al DNS.

### Taula de diagnòstic

| Símptoma | On mirar | Causa probable |
| --- | --- | --- |
| 169.254.x.x a tota una VLAN | Captura al servidor: arriba el DISCOVER? | Si no arriba, relay o VLAN; si arriba, subxarxa no configurada |
| 169.254.x.x només en un equip | Port, cable, filtre de MAC | Capa física o seguretat del port |
| Passarel·la desconeguda | Adreça del servidor al client (`ipconfig /all`) | **Servidor DHCP fals**: localitzar-lo per la MAC a la taula del commutador |
| Alguns equips sense adreça a mig matí | Nombre de préstecs actius | Rang esgotat |
| Conflicte d'adreces | Registre: DHCPDECLINE | Una IP fixa dins del rang dinàmic |
| La reserva no s'aplica | MAC o `client-id` que envia el client | MAC aleatòria, o el client s'identifica per l'opció 61 |
| DHCPNAK repetits | Àmbits dels servidors | Dos servidors amb configuracions diferents a la mateixa xarxa |

## Exercicis resolts

??? example "1. Dissenyar un àmbit"
    Xarxa `10.20.4.0/22` per a 700 equips d'usuari, 15 impressores i 10 equips amb IP fixa.

    Rang total: 10.20.4.1–10.20.7.254 (1022 adreces). Proposta: `.4.1–.4.20` fixes; `.4.21–.4.60` reserves (exclòs del rang dinàmic);
    `10.20.4.100–10.20.7.200` dinàmic, 869 adreces (156 a la .4, 256 a la .5, 256 a la .6 i 201 a la .7). Queden adreces per créixer, i el rang cobreix
    els 700 equips amb un 24 % de marge.

??? example "2. Interpretar una captura"
    A la captura del servidor es veuen DISCOVER i OFFER, però cap REQUEST. Què passa?

    L'oferta no arriba al client o el client n'ha triat una altra. Es mira si l'OFFER surt cap al relay correcte i si hi ha un segon servidor: el
    REQUEST porta l'opció 54 (identificador del servidor triat) i, com que és difusió, es veuria igualment des de la xarxa del client.

??? example "3. Repartiment 80/20"
    Rang de 200 adreces repartit 80/20 entre dos servidors. El principal cau 6 hores, amb préstecs de 8 h i 120 equips. N'hi ha prou amb les 40 del
    segon?

    Els equips amb préstec viu demanen renovar a T2 (7 h) i mantenen l'adreça fins a les 8 h. En 6 hores, com a molt els que ja portaven més
    de 2 h de préstec el perdran o necessitaran adreça nova. Si són més de 40, el segon s'esgota. Per això avui es prefereix l'alta disponibilitat
    amb préstecs compartits.

## Glossari

| Terme | Definició breu |
| --- | --- |
| Préstec (*lease*) | Període durant el qual un client pot usar una adreça |
| Àmbit (*scope*) | Configuració d'una subxarxa: rang, exclusions i opcions |
| Reserva | Adreça fixa per a un client identificat |
| DORA | Discover, Offer, Request, Acknowledge |
| Relay | Agent que retransmet les peticions DHCP entre xarxes |
| `giaddr` | Camp on el relay indica la xarxa d'origen |
| SLAAC | Autoconfiguració d'adreces IPv6 sense servidor |
| DUID | Identificador únic d'un client DHCPv6 |
| PXE | Arrencada d'un equip per xarxa |

## Autoavaluació

??? question "1. Per què el DHCPREQUEST es torna a enviar per difusió si el client ja sap quin servidor li ha fet l'oferta?"
    Perquè tots els servidors que han fet ofertes sàpiguen quina s'ha acceptat i puguin alliberar les adreces
    que havien reservat per a aquell client.

??? question "2. Un client rep l'adreça 169.254.33.10. Què indica i què revisaríeu?"
    Que no ha rebut resposta de cap servidor DHCP. Revisaria el cable o la connexió sense fils, la VLAN del port,
    l'agent de retransmissió i que el servei DHCP estigui en marxa i tingui adreces lliures.

??? question "3. Amb un préstec de 8 hores, quan intentarà renovar el client?"
    A les 4 hores (T1, 50 %) amb el mateix servidor; si no respon, a les 7 hores (T2, 87,5 %) amb qualsevol servidor.

??? question "4. Com sap un servidor DHCP central de quina VLAN ha de donar adreça a una petició retransmesa?"
    Pel camp `giaddr`, que l'agent de retransmissió omple amb l'adreça de la seva interfície en aquella VLAN.

??? question "5. A IPv6, quin missatge dona la passarel·la per defecte al client?"
    L'anunci d'encaminador (RA) d'ICMPv6; DHCPv6 no la dona.

??? question "6. Per què una reserva per MAC pot deixar de funcionar amb un mòbil modern?"
    Perquè molts sistemes fan servir una MAC aleatòria per a cada xarxa sense fils, i el servidor ja no reconeix l'equip.

## Relació amb els criteris d'avaluació

| Criteri | On es treballa |
| --- | --- |
| 2.1 Reconeix els mecanismes automatitzats de configuració dels paràmetres de xarxa i els avantatges que proporcionen | 2.1 |
| 2.2 Il·lustra els procediments i les pautes que intervenen en una sol·licitud de configuració dels paràmetres de xarxa | 2.1 (DORA, préstecs, relay) |
| 2.3 Instal·la servidors de configuració dels paràmetres de xarxa | 2.3 i 2.4 (teoria); laboratori |
| 2.4 Prepara el servei per assignar la configuració bàsica als equips d'una xarxa local | 2.3 |
| 2.5 Configura assignacions estàtiques i dinàmiques | 2.2 |
| 2.6 Integra en el servei opcions addicionals de configuració | 2.3 i complements (PXE) |
| 2.7 Documenta els procediments realitzats | Complements |

## Per saber-ne més

- RFC 2131 (DHCP), RFC 2132 (opcions), RFC 3046 (opció 82), RFC 8415 (DHCPv6), RFC 4862 (SLAAC).
- [Documentació d'ISC Kea](https://kea.readthedocs.io/).
- [DHCP a Windows Server (Microsoft Learn)](https://learn.microsoft.com/windows-server/networking/technologies/dhcp/dhcp-top).
