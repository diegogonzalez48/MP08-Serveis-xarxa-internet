# 4. Instal·lació i administració de serveis de transferència de fitxers

> **RA4.** Administra serveis de transferència de fitxers assegurant i limitant l'accés a la informació.

!!! info "Com s'organitza aquesta pàgina"
    Els apartats numerats segueixen literalment els **continguts orientatius** del currículum (0375, ICA1).
    El currículum es va escriure pensant en FTP; aquí s'explica FTP perquè encara apareix i perquè els seus
    conceptes (modes actiu i passiu, tipus de transferència) surten als criteris, però sempre al costat de les
    alternatives segures actuals (SFTP, SCP, FTPS, WebDAV sobre HTTPS). La pràctica és a la
    [guia del laboratori de l'RA4](../ra4-transferencia.md).

## Introducció: utilitat del servei i protocols

Un servei de transferència de fitxers permet **pujar, descarregar i gestionar fitxers** en un servidor remot
(criteri 4.1). Usos habituals: publicar un lloc web, intercanviar fitxers amb clients o proveïdors, distribuir
programari i imatges, recollir còpies de seguretat, o automatitzar l'enviament de dades entre empreses (EDI,
bancs, administracions).

| Protocol | Transport i port | Xifrat | Observacions |
| --- | --- | --- | --- |
| **FTP** (RFC 959) | TCP 21 (control) + un canal de dades | No | Credencials i dades en clar; en desús |
| **FTPS** (RFC 4217) | FTP dins de TLS: explícit (21 + `AUTH TLS`) o implícit (990) | Sí | Conserva els dos canals i els problemes amb tallafocs |
| **SFTP** | Subsistema d'SSH, TCP 22 | Sí | Un sol canal; el més recomanable avui |
| **SCP** | Sobre SSH, TCP 22 | Sí | Còpia simple; les versions modernes d'OpenSSH ja fan servir SFTP per sota |
| **rsync** | Sobre SSH o dimoni propi (TCP 873) | Amb SSH | Sincronització incremental; ideal per a còpies |
| **WebDAV** | HTTP/HTTPS, TCP 443 | Amb TLS | Unitat de xarxa via web; travessa bé els tallafocs |
| **TFTP** | UDP 69 | No | Sense autenticació; només per a arrencada per xarxa i equips de xarxa |
| SMB / NFS | TCP 445 / 2049 | Opcional | Compartició de fitxers en xarxa local (es treballa a 0374) |

!!! warning "FTP i FTPS en context"
    FTP envia l'usuari, la contrasenya i els fitxers sense xifrar. Els navegadors principals n'han retirat el suport
    (Chrome i Firefox des del 2021). Avui només té sentit l'**FTP anònim de només lectura** per distribuir fitxers públics,
    o FTPS quan un client o un sistema antic ho exigeix. Per a la resta, SFTP.

### Com triar el servei adequat

| Necessitat | Opció recomanada | Per què |
| --- | --- | --- |
| Usuaris interns que pugen i baixen fitxers d'un servidor Linux | SFTP amb OpenSSH | Ja hi és, xifrat, un sol port, claus públiques |
| Intercanvi amb clients externs sense comptes al sistema | SFTP amb usuaris virtuals (SFTPGo) o portal web | Aïllament i gestió d'usuaris sense tocar el sistema |
| Distribució pública de fitxers (imatges ISO, documents) | HTTPS amb llistat de directori o mirall | Compatible amb navegadors, memòria cau i CDN |
| Sistema antic o soci que només admet FTP | FTPS amb TLS obligatori | Compatibilitat sense credencials en clar |
| Còpies de seguretat i sincronització entre servidors | rsync sobre SSH | Només transfereix els canvis |
| Arrencada per xarxa o firmware d'equips | TFTP en una xarxa aïllada | És el que admeten els equips |
| Carpetes compartides en xarxa local | SMB o NFS | Accés transparent des del sistema de fitxers |

Abans de triar, cal respondre: qui són els usuaris (interns, externs, anònims), quin volum es mou, si cal automatitzar,
quins requisits de seguretat i auditoria hi ha, i què admeten els clients.

### Funcionament de SFTP

SFTP no és «FTP sobre SSH», sinó un protocol diferent que funciona com un **subsistema d'SSH**:

1. El client obre una connexió TCP al port 22 i es negocia el canal SSH xifrat (intercanvi de claus, verificació
   de la clau del servidor, que el client guarda a `known_hosts`).
2. L'usuari s'autentica amb contrasenya o amb clau pública.
3. El client demana el subsistema `sftp` i, dins del canal, envia operacions binàries (obrir, llegir, escriure,
   llistar, canviar permisos) que el servidor executa amb la identitat de l'usuari.

Com que tot va per una sola connexió xifrada, no hi ha modes actiu o passiu ni problemes amb el NAT. La primera
connexió mostra l'**empremta** de la clau del servidor: s'ha de comprovar per un canal fiable, perquè és el que
protegeix contra un atac de l'home del mig.

## 4.1 Configuració del servei de transferència de fitxers. Permisos i quotes

### Elements de configuració comuns

Tant si el servidor és FTP (vsftpd, ProFTPD, Pure-FTPd, el servei FTP d'IIS) com SFTP (OpenSSH, SFTPGo), cal
decidir les mateixes coses (criteri 4.2):

| Aspecte | Preguntes que cal respondre |
| --- | --- |
| Escolta | En quines interfícies i ports? IPv4 i IPv6? |
| Usuaris | Comptes del sistema, usuaris virtuals o anònims? |
| Directori arrel | Cada usuari veu tot el sistema o només la seva carpeta (engabiat)? |
| Permisos | Llegir, escriure, esborrar, crear carpetes? |
| Límits | Quantes connexions, quina velocitat, quin espai? |
| Xifratge | Es permet trànsit en clar? Quins algorismes? |
| Registres | Es registren les connexions i cada fitxer transferit? |

### Engabiament (*chroot*)

**Engabiar** un usuari vol dir que el servidor li presenta una carpeta com si fos l'arrel `/`: no pot pujar més
amunt ni veure la resta del sistema. És la primera mesura per limitar l'accés a la informació.

- A **vsftpd**: `chroot_local_user=YES`. Per seguretat, el directori engabiat no ha de ser modificable per l'usuari;
  es crea una subcarpeta on sí que pot escriure.
- A **OpenSSH**: `ChrootDirectory`, combinat amb `ForceCommand internal-sftp` per oferir només SFTP sense terminal.
  El directori engabiat ha de ser propietat de `root` i no modificable per ningú més.

Exemple per a un grup d'usuaris només SFTP:

```text
# /etc/ssh/sshd_config.d/sftp.conf
Match Group sftpusers
    ChrootDirectory /srv/sftp/%u
    ForceCommand internal-sftp
    AllowTcpForwarding no
    X11Forwarding no
```

### Permisos

Els permisos efectius d'un usuari són la combinació de dues capes:

1. **Permisos del servidor**: què permet el programa (per exemple, `write_enable=NO` a vsftpd impedeix escriure
   a tothom; SFTPGo permet definir permisos per carpeta i per usuari).
2. **Permisos del sistema de fitxers**: propietari, grup i altres (`rwx`), o ACL. El procés del servidor actua amb
   la identitat de l'usuari (o d'un usuari de servei, en el cas dels usuaris virtuals).

La **màscara de creació** (`umask`, `local_umask` a vsftpd) decideix els permisos dels fitxers pujats. Amb una màscara
`022` els fitxers queden `644`; amb `027`, `640` (el grup pot llegir, la resta no).

Patró habitual per a una carpeta d'intercanvi on tothom pot deixar fitxers però no veure els dels altres:
directori amb permís d'escriptura i execució però **sense lectura** per als altres (`-wx`), de manera que es pot
pujar però no llistar. És el patró de les **bústies de lliurament** (*drop box*).

### Quotes

Les quotes limiten l'**espai** o el **nombre de fitxers** d'un usuari o grup:

- **Quotes del sistema de fitxers** (paquet `quota` a ext4, quotes de projecte a XFS; administrador de recursos del
  servidor de fitxers a Windows). Tenen dos llindars: **tou** (*soft*, avís i període de gràcia) i **dur** (*hard*,
  límit infranquejable).
- **Quotes del servidor de transferència**: alguns servidors (SFTPGo, ProFTPD) porten comptadors propis per usuari
  virtual, sense dependre del sistema de fitxers.

Per comprovar-les: `quota -u usuari`, `repquota -a`.

## 4.2 Tipus d'usuaris i accessos al servei

Hi ha tres tipus d'usuaris (criteris 4.3 i 4.4):

| Tipus | Qui és | Avantatges | Riscos |
| --- | --- | --- | --- |
| **Anònim** | Qualsevol, amb usuari `anonymous` o `ftp` i sense contrasenya real | Distribució pública de fitxers | Si permet escriure, el servidor s'omple de contingut il·legal o maliciós |
| **Local** (del sistema) | Compte del sistema operatiu (o del domini) | Integrat amb els permisos i les quotes del sistema | Un compte compromès pot servir per entrar al servidor per altres vies |
| **Virtual** | Usuari que només existeix per al servei (fitxer, base de dades, LDAP) | No té accés al sistema; es gestionen sense crear comptes | Cal una configuració més elaborada |

Bones pràctiques per a cada tipus:

- **Anònim**: només lectura (`anon_upload_enable=NO`), carpeta pròpia, límits de velocitat i de connexions.
  Si cal recollir fitxers de desconeguts, una carpeta de pujada sense lectura i revisada abans de publicar-la.
- **Local**: engabiats; sense terminal si només han de transferir fitxers (intèrpret `/usr/sbin/nologin` i
  `ForceCommand internal-sftp`); llistes d'usuaris permesos o denegats (`userlist_enable`, `AllowGroups`).
- **Virtual**: compte de sistema únic sense privilegis com a propietari dels fitxers; contrasenyes guardades amb
  resum segur; possibilitat d'autenticar contra LDAP o el Directori Actiu.

A SFTP l'autenticació pot ser amb **contrasenya** o amb **clau pública** (més segura i automatitzable). Per a
transferències automàtiques entre servidors, es fa servir una clau dedicada, restringida a l'ordre necessària.

## 4.3 Modes de connexió del client

Aquest apartat és específic d'FTP, que fa servir **dues connexions** (criteri 4.6):

- **Connexió de control**: el client es connecta al port 21 del servidor i envia ordres de text
  (`USER`, `PASS`, `LIST`, `RETR`, `STOR`, `QUIT`). Les respostes porten un codi de tres xifres
  (`220` benvinguda, `230` sessió iniciada, `530` accés denegat).
- **Connexió de dades**: es crea per a cada llistat o fitxer. Hi ha dos modes per establir-la.

<figure markdown="span">
  [![En mode actiu el tallafoc del client bloqueja la connexió de dades; en mode passiu totes dues surten del client](../assets/images/ftp-modes.svg){ width="800" loading=lazy }](../assets/images/ftp-modes.svg)
  <figcaption>La diferència és qui obre la connexió de dades.</figcaption>
</figure>

### Mode actiu

```text
 Client                                         Servidor
   │ control: ordre PORT 192,0,2,7,195,80       │
   │  (escolto al 192.0.2.7, port 195·256+80)   │
   │───────────────────────────────────────────▶│ :21
   │                                             │
   │◀──────────── dades: connexió des del port 20│
   │ :50000                                      │
```

El **servidor** obre la connexió de dades cap al client (des del port 20). Problema: el tallafoc o el NAT del client
bloquegen les connexions entrants, i el client sovint té una adreça privada que el servidor no pot assolir.

### Mode passiu

```text
 Client                                         Servidor
   │ control: ordre PASV                         │
   │───────────────────────────────────────────▶│ :21
   │◀── 227 Entering Passive Mode (198,51,100,21,│
   │        156,64)  → port 156·256+64 = 40000   │
   │ dades: connexió cap al port 40000           │
   │───────────────────────────────────────────▶│ :40000
```

El **client** obre les dues connexions. És el mode per defecte dels clients actuals perquè funciona darrere de NAT.
Requisits al servidor:

- Definir un **rang de ports passius** (per exemple 40000–40100: `pasv_min_port` i `pasv_max_port` a vsftpd) i
  obrir-lo al tallafoc.
- Si el servidor és darrere d'un NAT, indicar l'**adreça pública** que ha d'anunciar (`pasv_address`).

Les variants **EPRT** i **EPSV** (RFC 2428) fan el mateix i admeten IPv6.

!!! note "Per què FTPS complica els tallafocs"
    Els tallafocs amb inspecció d'FTP llegeixen l'ordre `PASV`/`PORT` del canal de control per obrir el port de dades.
    Amb FTPS el canal de control va xifrat i no la poden llegir: cal obrir tot el rang passiu de manera estàtica.
    SFTP no té aquest problema perquè fa servir una sola connexió (port 22).

## 4.4 Tipus de transferència de fitxers

### Tipus de representació a FTP

FTP distingeix com s'han d'interpretar els octets del fitxer:

| Tipus | Ordre | Què fa | Quan s'usa |
| --- | --- | --- | --- |
| **ASCII** | `TYPE A` | Converteix els salts de línia entre sistemes (LF a Unix, CRLF a Windows) | Fitxers de text |
| **Binari** (imatge) | `TYPE I` | Copia els octets tal com són | Tota la resta: imatges, executables, comprimits |

Transferir un fitxer binari en mode ASCII el **corromp**, perquè canvia octets que s'assemblen a salts de línia.
Els clients actuals fan servir binari per defecte. SFTP i SCP sempre transfereixen en binari.

### Modes de transmissió i altres operacions

- Mode de **flux** (*stream*), el més habitual: els octets s'envien seguits i la connexió es tanca en acabar.
- **Represa** de transferències interrompudes (ordre `REST` a FTP; `reget`/`reput` a `sftp`), important per a fitxers grans.
- **Integritat**: comprovar amb un resum (`sha256sum`) que el fitxer rebut és idèntic a l'original.

### Transferència en un sentit o en l'altre, puntual o sincronitzada

| Operació | Ordre FTP | Ordre `sftp` | Altres eines |
| --- | --- | --- | --- |
| Descarregar | `get`, `mget` | `get`, `get -r` | `scp servidor:fitxer .`, `curl -O` |
| Pujar | `put`, `mput` | `put`, `put -r` | `scp fitxer servidor:` |
| Llistar | `ls`, `dir` | `ls -l` | |
| Canviar de carpeta (remota / local) | `cd` / `lcd` | `cd` / `lcd` | |
| Sincronitzar carpetes | — | — | `rsync -avz --delete origen/ servidor:destí/` |
| Server-to-server (FXP) | `PORT` cap a un tercer | — | Desactivat per defecte per seguretat |

## Complements (criteris sense contingut orientatiu específic)

### Límits en els modes d'accés

El criteri 4.5 demana establir límits. Els habituals:

| Límit | Exemple vsftpd | Exemple OpenSSH / SFTPGo |
| --- | --- | --- |
| Connexions totals | `max_clients=50` | `MaxStartups` |
| Connexions per IP | `max_per_ip=3` | Limitació per tallafoc o per usuari a SFTPGo |
| Velocitat | `anon_max_rate=102400`, `local_max_rate` | Límits de banda per usuari a SFTPGo |
| Temps d'inactivitat | `idle_session_timeout=300` | `ClientAliveInterval`, `ClientAliveCountMax` |
| Intents d'autenticació | `max_login_fails` | `MaxAuthTries` |
| Horari o adreces d'origen | Embolcalls TCP o tallafoc | `Match Address`, tallafoc |

Es complementen amb eines que bloquegen adreces després de diversos intents fallits, com **fail2ban**, i amb una
política de contrasenyes o, millor, l'ús de claus.

### Clients en línia d'ordres i gràfics

El criteri 4.7 demana provar amb clients de tots dos tipus:

| Tipus | Clients | Observacions |
| --- | --- | --- |
| Línia d'ordres | `ftp`, `lftp`, `sftp`, `scp`, `rsync`, `curl` | `lftp` admet FTP, FTPS i SFTP i té mode de mirall |
| Gràfics | FileZilla, WinSCP, Cyberduck | WinSCP i Cyberduck admeten SFTP, FTPS i WebDAV |
| Integrats al sistema | Gestors de fitxers (Nautilus: `sftp://`, Dolphin, Explorador de Windows per a WebDAV) | Munten el servidor com una carpeta |
| Muntatge | `sshfs`, `rclone mount` | El servidor remot es veu com un sistema de fitxers local |

### El navegador com a client

El criteri 4.8 parla d'usar el navegador com a client. Com que els navegadors actuals **ja no admeten FTP**, avui
aquesta funció la cobreixen:

- **Interfícies web** del servidor de fitxers: SFTPGo, Nextcloud, el client web d'un emmagatzematge al núvol.
- **WebDAV sobre HTTPS**: el navegador pot llistar i descarregar; per pujar, cal un client WebDAV o la interfície web.
- **Llistats de directori HTTP** per a distribució pública (equivalent a l'FTP anònim).

### Seguretat i registres

- Preferir SFTP; si cal FTP, només FTPS amb TLS obligatori (`force_local_logins_ssl=YES`, `force_local_data_ssl=YES`).
- Registrar cada transferència (`xferlog_enable` a vsftpd; `LogLevel VERBOSE` i registres del subsistema SFTP a OpenSSH)
  per poder auditar qui ha pujat o descarregat què.
- Aïllar el servei (engabiament, usuari sense privilegis, contenidor) i separar les dades del sistema.
- El bastionat dels serveis de transferència es treballa amb detall a C037.

### Documentació del servei

El criteri 4.9 demana documentar el servei: protocols oferts i ports; tipus d'usuaris i com es creen; estructura
de carpetes i permisos; quotes i límits; configuració del tallafoc (rang passiu si hi ha FTPS); clients
recomanats per als usuaris i instruccions de connexió; i on són els registres.

## Aprofundiment

### Una sessió FTP, ordre per ordre

Descàrrega anònima d'un fitxer (sessió real amb vsftpd; `<` és el servidor i `>`, el client):

```text
< 220 (vsFTPd 3.0.5)
> USER anonymous
< 331 Please specify the password.
> PASS ftp@example.com
< 230 Login successful.
> EPSV
< 229 Entering Extended Passive Mode (|||40061|)
  … el client obre la segona connexió, al port 40061 …
> TYPE I
< 200 Switching to Binary mode.
> RETR a.txt
< 150 Opening BINARY mode data connection for a.txt (5 bytes).
< 226 Transfer complete.
```

Es veuen les **dues connexions**: la de control continua oberta i la de dades s'obre al port anunciat, dins del rang 40000–40100 configurat. També es
veu que l'usuari i la contrasenya viatgen **en clar**.

| Família | Significat | Exemples |
| --- | --- | --- |
| 1xx | Comença, espera | 150 |
| 2xx | Correcte | 220, 226, 230 |
| 3xx | Falta informació | 331 (contrasenya) |
| 4xx | Error temporal | 425 (no pot obrir el canal de dades), 421 |
| 5xx | Error permanent | 530 (no autenticat), 550 (fitxer o permís) |

Un **425** apunta al tallafoc o al rang passiu; un **530**, a les credencials; un **550**, als permisos o a la ruta.

### Muntar un SFTP engabiat sense errades

L'ordre dels permisos és el que més falla:

```bash
groupadd sftpusers
useradd -G sftpusers -d /pujades -s /usr/sbin/nologin client1
install -d -o root    -g root      -m 755 /srv/sftp/client1            # la gàbia: de root i no escrivible
install -d -o client1 -g sftpusers -m 750 /srv/sftp/client1/pujades    # aquí sí que hi escriu
sshd -t && systemctl reload ssh
```

| Missatge | On surt | Causa |
| --- | --- | --- |
| `client_loop: send disconnect: Broken pipe` just després d'entrar | Client | Gàbia amb permisos incorrectes |
| `bad ownership or modes for chroot directory` | Registre del servidor | El mateix, ben explicat: algun directori del camí no és de `root` o és escrivible |
| `This service allows sftp connections only.` | Client amb `ssh` | Correcte: `ForceCommand` funciona |
| `Permission denied` en pujar a `/` | Client | Correcte: ha de pujar a `pujades` |

Tots els directoris **del camí** fins a la gàbia han de ser de `root`, no només l'últim.

### Claus limitades per a transferències automàtiques

Una còpia nocturna no pot escriure cap contrasenya. Es crea una clau **sense frase de pas i amb un sol ús**, i es limita a `authorized_keys`:

```text
restrict,from="192.0.2.10",command="internal-sftp -d /pujades" ssh-ed25519 AAAA… copia@erp
```

`restrict` desactiva terminal, túnels i reenviaments; `from` limita l'origen, i `command` fixa què pot fer. Si algú roba la clau, només pot pujar fitxers, des
d'una sola màquina.

### Quotes pas a pas (ext4)

```bash
umount /srv && tune2fs -O quota /dev/vg0/srv      # una sola vegada, amb el volum desmuntat
# /etc/fstab: opcions usrquota,grpquota
mount /srv && quotaon -p /srv                     # ha de dir «is on»
setquota -u client1 1000000 1200000 0 0 /srv      # tou 1 GB, dur 1,2 GB, en blocs d'1 KB; fitxers sense límit
repquota -s /srv
```

Ubuntu 26.04 avisa que els fitxers de quota externs (`quotacheck` i `aquota.user`) són obsolets a ext4: la quota s'activa **dins** del sistema de fitxers.

Quan l'usuari passa del límit **tou** comença el període de gràcia (set dies per defecte). Si no baixa abans que s'acabi, el tou actua com a dur. El límit
**dur** no es pot superar mai.

### Quant triga una transferència

Temps = mida en bits / velocitat efectiva. Un fitxer de 20 GB per una línia de 300 Mbit/s amb un rendiment del 85 %: 160·10⁹ / 255·10⁶ ≈ **627 s**, uns deu minuts i
mig.

Amb **molts fitxers petits** domina la latència, no l'amplada de banda. 50 000 fitxers de 4 KB amb 30 ms d'anada i tornada, i dues peticions per fitxer, són
50 000 × 0,06 = 3000 s, tot i que només són 200 MB. Solució: empaquetar-los amb `tar`, o `rsync`, que encadena les peticions.

### Comprovar que ha arribat bé

```bash
sha256sum *.iso > SHA256SUMS          # a l'origen
sha256sum -c SHA256SUMS               # al destí: «imatge.iso: OK»
```

El resum detecta **errors**. Contra una **manipulació** no serveix si l'atacant pot canviar també el fitxer de resums: aleshores cal una signatura (GPG).

### Taula de diagnòstic

| Símptoma | Causa probable | Prova |
| --- | --- | --- |
| Entra però no llista | Rang passiu tancat o mode actiu darrere de NAT | `curl -v`, i mirar a quin port vol connectar |
| Anuncia una adreça privada | Falta `pasv_address` | Resposta 227 |
| SFTP: tanca en entrar | Permisos de la gàbia | `journalctl -u ssh` |
| Fitxers pujats que el web no pot llegir | Màscara massa restrictiva | `ls -l`, `umask` |
| Text amb salts de línia estranys | Mode ASCII o binari mal triat | `file fitxer` |
| *Host key verification failed* | Clau del servidor canviada: reinstal·lació o atac | Comparar l'empremta per un altre canal |

## Exercicis resolts

??? example "1. Desxifrar un PASV"
    El servidor respon `227 Entering Passive Mode (10,0,0,21,195,149)`. A on connectarà el client i per què fallarà des d'Internet?

    A 10.0.0.21, port 195·256 + 149 = **50069**. És una adreça privada: cal `pasv_address` amb la pública. Alguns clients ho corregeixen sols fent
    servir l'adreça del canal de control.

??? example "2. Triar permisos"
    Tres proveïdors han de deixar factures en un servidor sense veure les dels altres, i Administració les ha de llegir i esborrar.

    Un usuari per proveïdor, engabiat a la seva carpeta, amb `pujades` propietat del proveïdor i grup `administracio`, mode `2770`. El bit *setgid* fa que els
    fitxers nous heretin el grup, i una màscara `007` deixa que Administració els gestioni.

??? example "3. FTPS o SFTP?"
    Un banc exigeix «FTP segur» i certificat X.509. Què vol?

    FTPS: els certificats X.509 són propis de TLS. SFTP fa servir claus SSH. Caldrà obrir el port de control i **tot** el rang passiu al tallafoc.

## Glossari

| Terme | Definició breu |
| --- | --- |
| Canal de control / dades | Les dues connexions d'FTP: ordres i contingut |
| Mode actiu / passiu | Qui obre la connexió de dades: el servidor o el client |
| Engabiament (*chroot*) | Limitar l'usuari a una carpeta que veu com a arrel |
| Usuari virtual | Usuari que només existeix per al servei de fitxers |
| Quota | Límit d'espai o de fitxers per usuari o grup |
| FTPS | FTP protegit amb TLS |
| SFTP | Protocol de transferència de fitxers sobre SSH |

## Autoavaluació

??? question "1. Un client darrere d'un encaminador domèstic no pot llistar un servidor FTP, però sí iniciar sessió. Què passa?"
    Probablement fa servir mode actiu: el servidor intenta obrir la connexió de dades cap al client i el NAT o el
    tallafoc ho bloquegen. La solució és usar mode passiu.

??? question "2. Per què un servidor FTPS darrere d'un tallafoc necessita un rang de ports passius fix i obert?"
    Perquè el canal de control és xifrat i el tallafoc no pot llegir quin port de dades s'ha negociat.

??? question "3. Quina diferència hi ha entre un usuari local i un usuari virtual?"
    El local és un compte del sistema operatiu; el virtual només existeix per al servei i no pot iniciar sessió al sistema.

??? question "4. Un fitxer ZIP descarregat per FTP arriba corromput. Quina és la causa més probable?"
    S'ha transferit en mode ASCII en lloc de binari.

??? question "5. Quins permisos tindrà un fitxer pujat amb una màscara 027?"
    `640`: lectura i escriptura per al propietari, lectura per al grup i res per als altres.

??? question "6. Per què el directori indicat a `ChrootDirectory` d'OpenSSH ha de ser propietat de root?"
    Perquè OpenSSH ho exigeix per evitar que l'usuari manipuli l'entorn engabiat i en pugui sortir.

## Relació amb els criteris d'avaluació

| Criteri | On es treballa |
| --- | --- |
| 4.1 Estableix la utilitat i el mode d'operació del servei de transferència de fitxers | Introducció i 4.3 |
| 4.2 Instal·la i configura servidors de transferència de fitxers | 4.1 (teoria); laboratori |
| 4.3 Crea usuaris i grups per a l'accés remot al servidor | 4.2 |
| 4.4 Configura l'accés anònim | 4.2 |
| 4.5 Estableix límits en els diferents modes d'accés | 4.1 (quotes) i complements |
| 4.6 Comprova l'accés al servidor, tant en mode actiu com en mode passiu | 4.3 |
| 4.7 Realitza proves amb clients en línia d'ordres i amb clients de manera gràfica | 4.4 i complements |
| 4.8 Utilitza el navegador com a client del servei de transferència de fitxers | Complements |
| 4.9 Elabora documentació relativa a la instal·lació, configuració i recomanacions d'ús del servei | Complements |

## Per saber-ne més

- RFC 959 (FTP), RFC 2428 (FTP amb IPv6 i NAT), RFC 4217 (FTPS), RFC 4251–4254 (SSH).
- [Manual de sshd_config (OpenBSD)](https://man.openbsd.org/sshd_config) i [documentació de SFTPGo](https://docs.sftpgo.com/).
- [Manual de vsftpd.conf](https://manpages.ubuntu.com/manpages/resolute/man5/vsftpd.conf.5.html).
