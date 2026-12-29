# RA2 · Serveis de configuració automàtica (DHCP)

> **RA2.** Administra serveis de configuració automàtica, identificant-los i verificant la correcta assignació dels paràmetres.

!!! tip "Teoria genèrica"
    La teoria completa d'aquest RA, ordenada amb els títols oficials del currículum i independent del laboratori, és a [Teoria (continguts oficials)](teoria/ra2.md).

!!! abstract "A2 · Configuració automàtica de xarxa i arrencada per xarxa (7 h)"
    - **Pt2.1** Kea DHCPv4 al rang assignat de la xarxa amfitriona (*host-only*): opcions bàsiques i reserves per MAC.
    - **Pt2.2** Opcions PXE (`next-server`, `boot-file-name`) i servei TFTP: arrencada per xarxa de Puppy Linux o netboot de Debian.
    - **Investigació** Modes d'arrencada d'un equip (BIOS, UEFI, PXE, iPXE, HTTP boot).
    - **Q1 i PP1** Qüestionari i prova pràctica del bloc RA1-RA2.

## 1. Per què configurar automàticament

Cada equip d'una xarxa IP necessita com a mínim: **adreça IP**, **màscara**, **porta d'enllaç** i
**servidors DNS**. Configurar-ho a mà en desenes d'equips provoca errors (IP duplicades, DNS
equivocats) i és impossible en dispositius mòbils que canvien de xarxa.

Mecanismes de configuració automàtica:

| Mecanisme | Protocol | Com funciona |
| --- | --- | --- |
| RARP / BOOTP | IPv4 (històrics) | Assignació estàtica per MAC, sense temps de concessió |
| **DHCP** | IPv4 (RFC 2131) | Concessions temporals des d'un servidor, amb moltes opcions |
| APIPA / *link-local* | IPv4 | Si no hi ha servidor, l'equip s'autoassigna `169.254.x.x` |
| **SLAAC** | IPv6 | L'equip genera la seva adreça a partir del prefix que anuncia el router (RA) |
| **DHCPv6** | IPv6 | Amb estat (assigna adreces) o sense estat (només opcions com el DNS) |
| Arrencada per xarxa (PXE) | DHCP + TFTP/HTTP | L'equip obté un sistema operatiu des de la xarxa |

## 2. Funcionament de DHCP

DHCP fa servir **UDP**: el servidor escolta al port **67** i el client al **68**.

### Procés DORA

```text
Client (0.0.0.0)                                   Servidor (192.168.150.10)
   │── DHCPDISCOVER (difusió 255.255.255.255) ──────────►│  "Hi ha cap servidor?"
   │◄──────────────────────────── DHCPOFFER ─────────────│  "T'ofereixo 192.168.150.105"
   │── DHCPREQUEST (difusió) ───────────────────────────►│  "Accepto l'oferta d'aquest servidor"
   │◄──────────────────────────── DHCPACK ───────────────│  "Confirmat, durant 1 hora"
```

El REQUEST va per difusió perquè la resta de servidors sàpiguen que la seva oferta s'ha rebutjat.
Altres missatges:

- **DHCPNAK**: el servidor rebutja la petició (per exemple, el client ve d'una altra xarxa).
- **DHCPDECLINE**: el client detecta (amb ARP) que l'adreça ja és en ús.
- **DHCPRELEASE**: el client allibera l'adreça (`ipconfig /release`).
- **DHCPINFORM**: el client ja té IP i només demana opcions.

### Concessió (*lease*) i renovació

L'adreça es concedeix durant un temps (*lease time*):

- Al **50 %** del temps (T1), el client demana renovació **directament** al seu servidor (unidifusió).
- Al **87,5 %** (T2), si no ha tingut resposta, ho demana **a qualsevol servidor** (difusió).
- Si arriba al 100 %, perd l'adreça i torna a començar amb un DISCOVER.

### Conceptes de configuració

| Concepte | Descripció |
| --- | --- |
| **Àmbit / subxarxa** | Rang de xarxa que gestiona el servidor (`192.168.150.0/24`) |
| **Pool / rang** | Adreces que es poden repartir dinàmicament (`.100`–`.199`) |
| **Exclusions** | Adreces de l'àmbit que no es reparteixen (servidors, impressores) |
| **Reserva** | Assignació **estàtica**: una MAC (o identificador de client) rep sempre la mateixa IP |
| **Opcions** | Paràmetres addicionals: porta d'enllaç (3), DNS (6), nom de domini (15), NTP (42), servidor TFTP (66), fitxer d'arrencada (67)… |
| **Agent de retransmissió (*relay*)** | Router que reenvia les difusions DHCP a un servidor d'una altra xarxa (`ip helper-address` a Cisco) |

!!! info "Per què cal un relay"
    Els routers no reenvien difusions. Si el servidor DHCP és en una altra VLAN, el router
    d'aquesta VLAN fa de relay: rep el DISCOVER, hi posa la seva IP al camp `giaddr` i l'envia en
    unidifusió al servidor, que així sap de quina subxarxa ha de donar l'adreça.

## 3. Servidor ISC Kea

El clàssic `isc-dhcp-server` ja no es manté: a Ubuntu 26.04 és a *universe* i a AlmaLinux 10 ja no
existeix. El substitut és **Kea**, del mateix fabricant (ISC). Diferències principals:

- La configuració és en **JSON**.
- DHCPv4, DHCPv6 i el DNS dinàmic són dimonis separats (`kea-dhcp4`, `kea-dhcp6`, `kea-dhcp-ddns`).
- Es pot reconfigurar en calent per API i guardar les concessions en fitxer o en base de dades.

=== "Ubuntu 26.04"

    ```bash
    sudo apt install kea-dhcp4-server
    # configuració: /etc/kea/kea-dhcp4.conf
    sudo systemctl enable --now kea-dhcp4-server
    sudo ufw allow 67/udp
    ```

=== "AlmaLinux 10 (ampliació)"

    ```bash
    sudo dnf install kea
    # configuració: /etc/kea/kea-dhcp4.conf
    sudo systemctl enable --now kea-dhcp4
    sudo firewall-cmd --permanent --add-service=dhcp && sudo firewall-cmd --reload
    ```

### Configuració bàsica amb opcions i reserves

```json title="/etc/kea/kea-dhcp4.conf"
{
  "Dhcp4": {
    "interfaces-config": { "interfaces": [ "enp1s0" ] },

    "lease-database": { "type": "memfile", "persist": true, "lfc-interval": 3600 },

    "valid-lifetime": 3600,
    "renew-timer": 1800,
    "rebind-timer": 3150,

    "option-data": [
      { "name": "domain-name-servers", "data": "192.168.150.10, 192.168.150.11" },
      { "name": "domain-name",         "data": "asix2.lan" },
      { "name": "domain-search",       "data": "asix2.lan" }
    ],

    "subnet4": [
      {
        "id": 1,
        "subnet": "192.168.150.0/24",
        "pools": [ { "pool": "192.168.150.100 - 192.168.150.199" } ],
        "option-data": [
          { "name": "routers",     "data": "192.168.150.254" },
          { "name": "ntp-servers", "data": "192.168.150.10" }
        ],
        "reservations": [
          {
            "hw-address": "52:54:00:aa:bb:cc",
            "ip-address": "192.168.150.50",
            "hostname": "impressora"
          }
        ]
      }
    ],

    "loggers": [
      {
        "name": "kea-dhcp4",
        "output-options": [ { "output": "syslog" } ],
        "severity": "INFO"
      }
    ]
  }
}
```

Punts clau:

- Les **exclusions** no existeixen com a tal a Kea: n'hi ha prou que el pool no inclogui les adreces fixes.
- Les **reserves** poden quedar fora del pool (recomanat) o dins.
- Les opcions es poden definir a nivell global, de subxarxa, de pool o de reserva; mana la més concreta.

```bash
sudo -u _kea kea-dhcp4 -t /etc/kea/kea-dhcp4.conf     # comprova la sintaxi
sudo systemctl restart kea-dhcp4-server               # kea-dhcp4 a AlmaLinux
```

!!! warning "«Unable to open file», i ets root"
    A Ubuntu, `/etc/kea` és de l'usuari `_kea` i AppArmor no deixa que Kea se salti els permisos ni
    amb `sudo`. Per això la comprovació es fa **com a `_kea`**. No treguis el perfil d'AppArmor ni
    posis permisos 777: el fitxer pot contenir contrasenyes.

### Opcions addicionals: arrencada per xarxa (PXE)

```json
"next-server": "192.168.150.10",
"boot-file-name": "pxelinux.0",
"option-data": [ { "name": "tftp-server-name", "data": "192.168.150.10" } ]
```

El client PXE rep IP i el nom del fitxer d'arrencada, el descarrega per **TFTP** (UDP 69) o HTTP
i arrenca. Per servir equips UEFI i BIOS alhora es fan servir **classes de client** segons
l'opció 93 (arquitectura del client).

#### Servei TFTP

```bash
sudo apt install tftpd-hpa            # arrel: /srv/tftp (fitxer /etc/default/tftpd-hpa)
sudo cp pxelinux.0 ldlinux.c32 /srv/tftp/
sudo systemctl restart tftpd-hpa
tftp 192.168.150.10 -c get pxelinux.0  # prova des d'un client
```

### Modes d'arrencada d'un equip

| Mode | Com arrenca | Què li cal de la xarxa |
| --- | --- | --- |
| **BIOS** (llegat) | Llegeix el sector d'arrencada del disc (MBR) | — |
| **UEFI** | Executa un fitxer `.efi` d'una partició EFI (taules GPT); pot exigir **Secure Boot** | — |
| **PXE** | El firmware de la targeta de xarxa demana IP per DHCP i descarrega un carregador per TFTP | DHCP + TFTP: `pxelinux.0` (BIOS) o `bootx64.efi` / `grubx64.efi` (UEFI) |
| **iPXE** | Carregador PXE millorat: arrenca per HTTP, iSCSI, amb scripts i menús | Es carrega per PXE (*chainloading*) i després baixa la resta per HTTP |
| **HTTP boot** | UEFI 2.5 o posterior descarrega l'imatge directament per HTTP(S), sense TFTP | DHCP amb una URL `http://` com a fitxer d'arrencada |

El client indica la seva arquitectura amb l'**opció 93**. Amb **classes de client**, Kea dona el
fitxer adequat a cada equip:

```json
"client-classes": [
  { "name": "bios",   "test": "option[93].hex == 0x0000", "boot-file-name": "pxelinux.0" },
  { "name": "uefi64", "test": "option[93].hex == 0x0007", "boot-file-name": "bootx64.efi" }
]
```

!!! tip "Per aprofundir: Arrencada per xarxa segura"
    La guia [Arrencada per xarxa segura](https://diegogonzalez48.github.io/NetBoot-Segur/) continua des d'aquí: la configuració de Kea per a BIOS, UEFI i HTTP Boot alhora ([L2](https://diegogonzalez48.github.io/NetBoot-Segur/l02-conviure/)), iPXE ([L4](https://diegogonzalez48.github.io/NetBoot-Segur/l04-ipxe/)) i el sistema sencer a la RAM ([L7](https://diegogonzalez48.github.io/NetBoot-Segur/l07-ram/)). Per practicar, el [lab 1](https://diegogonzalez48.github.io/NetBoot-Segur/labs/lab1-primera/). És opcional.

### Opcions per a telèfons IP

Els telèfons IP Cisco busquen el servidor TFTP on hi ha la seva configuració a l'**opció 150**,
que Kea no coneix per defecte i s'ha de definir (la fa servir l'[A7](ra7-audio.md)):

```json
"option-def": [
  { "name": "cisco-tftp", "code": 150, "type": "ipv4-address", "array": true, "space": "dhcp4" }
],
"option-data": [
  { "name": "cisco-tftp", "data": "192.168.150.10" }
]
```

### Integració amb el DNS dinàmic

Kea pot registrar al DNS els noms dels clients que reben IP (vegeu [RA1 §7](ra1-dns.md#7-dns-dinamic)):

```json
"dhcp-ddns": { "enable-updates": true },
"ddns-send-updates": true,
"ddns-qualifying-suffix": "asix2.lan.",
"ddns-replace-client-name": "when-not-present"
```

El dimoni `kea-dhcp-ddns` (`/etc/kea/kea-dhcp-ddns.conf`) rep aquestes peticions i envia les
actualitzacions a BIND signades amb la clau TSIG.

### DHCPv6 amb Kea

A IPv6 hi intervenen **dos** serveis: l'anunci d'encaminador (RA) diu als equips *com* s'han de
configurar i quina és la porta d'enllaç, i DHCPv6 dona l'adreça i el DNS. Sense RA, el client no
arriba a demanar res. Al laboratori els posem tots dos a `us1`, que abans necessita una adreça fixa:
afegeix `"fd00:80::10/64"` a `addresses` del Netplan.

!!! info "Quin prefix?"
    `fd00:80::/64` és fàcil d'escriure i només val per al laboratori. En una xarxa de veritat, el
    prefix privat (ULA) té 40 bits **a l'atzar** (RFC 4193), perquè no xoqui amb cap altre el dia que
    s'uneixin dues xarxes.

```bash
sudo apt install kea-dhcp6-server radvd
sudo ufw allow in on enp1s0 proto udp from fe80::/10 to any port 547
```

```text title="/etc/radvd.conf"
interface enp1s0
{
    AdvSendAdvert on;
    # M: l'adreça, per DHCPv6. O: la resta d'opcions, també
    AdvManagedFlag on;
    AdvOtherConfigFlag on;
    # us1 no és un encaminador: que ningú el faci servir de porta d'enllaç
    AdvDefaultLifetime 0;
    prefix fd00:80::/64
    {
        AdvOnLink on;
        AdvAutonomous off;
    };
};
```

```json title="/etc/kea/kea-dhcp6.conf"
{
  "Dhcp6": {
    "interfaces-config": { "interfaces": [ "enp1s0" ] },
    "lease-database": { "type": "memfile", "persist": true, "lfc-interval": 3600 },
    "preferred-lifetime": 3000,
    "valid-lifetime": 3600,
    "option-data": [
      { "name": "dns-servers",   "data": "fd00:80::10" },
      { "name": "domain-search", "data": "asix2.lan" }
    ],
    "subnet6": [
      {
        "id": 1,
        "subnet": "fd00:80::/64",
        "interface": "enp1s0",
        "pools": [ { "pool": "fd00:80::1000 - fd00:80::1fff" } ],
        "reservations": [
          { "hw-address": "52:54:00:aa:bb:cc", "ip-addresses": [ "fd00:80::50" ] }
        ]
      }
    ]
  }
}
```

```bash
sudo -u _kea kea-dhcp6 -t /etc/kea/kea-dhcp6.conf
sudo systemctl restart kea-dhcp6-server radvd
sudo tcpdump -ni enp1s0 'icmp6 or udp port 546 or udp port 547'   # Solicit, Advertise, Request, Reply
sudo cat /var/lib/kea/kea-leases6.csv
```

- La reserva per MAC funciona si Kea pot saber la MAC del client: al mateix segment la treu del DUID
  o de l'adreça *link-local*, però no sempre. El que identifica un client a DHCPv6 és el **DUID**.
- Android no fa DHCPv6 amb estat: en una xarxa amb mòbils, calen SLAAC i el DNS dins del RA.

## 4. Seguretat

| Risc | Mesura |
| --- | --- |
| **Servidor DHCP fals** (*rogue*): dona una porta d'enllaç o DNS maliciosos | **DHCP snooping** als commutadors: només els ports de confiança poden enviar OFFER/ACK |
| **Esgotament** (*starvation*): un atacant demana totes les adreces amb MAC falses | *Port security* (límit de MAC per port), DHCP snooping amb límit de peticions |
| **RA fals** (IPv6): qualsevol equip pot anunciar-se com a encaminador, també si creus que no fas servir IPv6 | **RA Guard** i **DHCPv6 Guard** als ports d'accés dels commutadors |
| Equips no autoritzats | Reserves i classes de client; 802.1X per autenticar els equips |
| Concessions massa llargues | Ajusta el *lease time* al tipus de xarxa (xarxa de convidats: curt) |

## 5. Verificació

=== "Client Linux"

    ```bash
    ip -4 addr show                              # IP rebuda
    ip route                                     # porta d'enllaç
    resolvectl status                            # DNS i domini rebuts
    sudo networkctl renew enp1s0                 # torna a demanar (Ubuntu Server)
    nmcli device reapply enp1s0                  # el mateix, amb NetworkManager (escriptori)
    ```

=== "Client Windows"

    ```powershell
    ipconfig /all
    ipconfig /release
    ipconfig /renew
    ```

=== "Servidor"

    ```bash
    sudo journalctl -u kea-dhcp4-server -f       # DHCPDISCOVER, DHCPOFFER, ...
    sudo cat /var/lib/kea/kea-leases4.csv        # concessions actives
    sudo tcpdump -ni enp1s0 -vvv port 67 or port 68
    ss -ulpn | grep 67
    ```

Amb **Wireshark** i el filtre `dhcp` es veuen els quatre missatges DORA i les opcions de cada un.

## Autoavaluació

??? question "Per què el DHCPREQUEST s'envia per difusió si el client ja coneix el servidor?"
    Perquè tots els servidors que han fet una oferta sàpiguen quina s'ha acceptat i puguin alliberar les adreces que havien reservat.

??? question "Què passa al 50 % i al 87,5 % del temps de concessió?"
    Al 50 % (T1) el client demana renovació al seu servidor; al 87,5 % (T2) ho demana a qualsevol servidor per difusió.

??? question "Què és una reserva i en quins equips la faries servir?"
    Una associació fixa entre una MAC i una IP. Per a impressores, punts d'accés, càmeres o qualsevol equip al qual s'accedeixi per IP.

??? question "Com rep IP un client si el servidor DHCP és en una altra VLAN?"
    Mitjançant un agent de retransmissió (relay) al router, que converteix la difusió en unidifusió cap al servidor.

## Criteris d'avaluació treballats

Els criteris amb asterisc (*) estan contextualitzats o afegits a la programació; entre parèntesis, com es concreten a les pràctiques.

| Criteri | Apartat |
| --- | --- |
| 2.1 Reconeix els mecanismes automatitzats de configuració dels paràmetres de xarxa i els avantatges que proporcionen. | 1 |
| 2.2 Il·lustra els procediments i les pautes que intervenen en una sol·licitud de configuració dels paràmetres de xarxa. | 2 |
| 2.3* Instal·la servidors de configuració dels paràmetres de xarxa (ISC Kea a Ubuntu Server 26.04). | 3 |
| 2.4 Prepara el servei per assignar la configuració bàsica als equips d'una xarxa local. | 3 |
| 2.5 Configura assignacions estàtiques i dinàmiques. | 2, 3 |
| 2.6* Integra en el servei opcions addicionals de configuració (arrencada per xarxa PXE: next-server i boot-file-name). | 3 (PXE, modes d'arrencada, telèfons IP, DDNS) |
| 2.7 Documenta els procediments realitzats. | Informe de la pràctica (D) |
