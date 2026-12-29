# RA4 · Serveis de transferència de fitxers

> **RA4.** Administra serveis de transferència de fitxers assegurant i limitant l'accés a la informació.

!!! tip "Teoria genèrica"
    La teoria completa d'aquest RA, ordenada amb els títols oficials del currículum i independent del laboratori, és a [Teoria (continguts oficials)](teoria/ra4.md).

!!! abstract "A4 · Transferència segura de fitxers (5 h)"
    - **Pt4.1** SFTP engabiat a Amazon per a dos usuaris (`Match Group`, `ChrootDirectory`, `internal-sftp`) amb accés als seus llocs virtuals.
    - **Pt4.2** vsftpd amb FTPS: usuaris locals engabiats, anònim de només lectura, rang passiu, quotes i captura dels modes actiu i passiu.
    - **Pt4.3** Proves amb `sftp`, `lftp`, FileZilla i WinSCP, i amb un client web (SFTPGo o WebDAV).
    - **Q2 i PP2** Qüestionari i prova pràctica del bloc RA3-RA4.

## 1. Utilitat i protocols

Un servei de transferència de fitxers permet **pujar i descarregar fitxers** d'un servidor remot:
publicar webs, distribuir programari, intercanviar documents amb clients, fer còpies de seguretat.

| Protocol | Port | Xifrat | Característiques |
| --- | --- | --- | --- |
| **FTP** | 21 (control) + dades | No | Clàssic, dues connexions, usuaris locals o anònims |
| **FTPS** | 21 (explícit, `AUTH TLS`) o 990 (implícit) | Sí (TLS) | FTP amb TLS; mateixos problemes de ports |
| **SFTP** | 22 | Sí (SSH) | Subsistema d'SSH, **una sola connexió**, no té res a veure amb FTP |
| SCP | 22 | Sí (SSH) | Còpia simple; OpenSSH el fa anar per SFTP internament |
| **TFTP** | 69/UDP | No | Sense autenticació; arrencada per xarxa i firmware de dispositius |
| **WebDAV** | 80/443 | Amb HTTPS | Extensió d'HTTP per gestionar fitxers; integrable amb el navegador i el sistema |
| rsync | 873 o per SSH | Per SSH | Sincronització incremental |

!!! info "Estat actual"
    FTP sense xifrar envia usuari i contrasenya **en clar**. Els navegadors Chrome i Firefox ja no
    admeten `ftp://`. Avui l'opció recomanada és **SFTP**; FTP es manté per a repositoris públics
    anònims i sistemes antics.

## 2. Funcionament de FTP

FTP fa servir **dues connexions TCP**:

- **Control** (port 21): ordres i respostes de text (`USER`, `PASS`, `LIST`, `RETR`, `STOR`, `QUIT`).
- **Dades**: per a cada llistat o fitxer s'obre una connexió nova.

### Mode actiu i mode passiu

<figure markdown="span">
  [![En mode actiu el tallafoc del client bloqueja la connexió de dades; en mode passiu totes dues surten del client](assets/images/ftp-modes.svg){ width="800" loading=lazy }](assets/images/ftp-modes.svg)
  <figcaption>La diferència és qui obre la connexió de dades.</figcaption>
</figure>

- **Actiu**: falla si el client és darrere d'un NAT o tallafoc, perquè el servidor no hi pot entrar.
- **Passiu**: el més usat. El servidor ha de tenir oberts al tallafoc el 21 **i el rang de ports
  passius**, i si és darrere d'un NAT ha d'anunciar la seva IP pública.

Codis de resposta: `1xx` preliminar, `2xx` correcte (`226 Transfer complete`), `3xx` falten dades
(`331 Password required`), `4xx` error temporal, `5xx` error permanent (`530 Login incorrect`).

**Tipus de transferència**: ASCII (converteix salts de línia) o **binari** (`TYPE I`, byte a byte;
és el que cal per a qualsevol fitxer que no sigui text pla).

## 3. Tipus d'accés

| Accés | Descripció |
| --- | --- |
| **Usuaris locals** | Comptes del sistema; accedeixen al seu directori personal |
| **Usuaris virtuals** | Comptes que només existeixen per al servei (fitxer, BD o LDAP), sense shell |
| **Anònim** | Usuari `anonymous` o `ftp`, sense contrasenya real; normalment només lectura |

Limitacions habituals:

- **Engabiar** (*chroot*) els usuaris al seu directori perquè no vegin la resta del sistema.
- Quotes de disc, nombre màxim de connexions per IP i ample de banda.
- Permisos de només lectura, o directori de pujada sense llistat (*incoming*).

### Permisos i quotes

Els permisos del sistema de fitxers manen sobre el que digui el servidor: un usuari amb
`write_enable=YES` no pot escriure en un directori sense permís d'escriptura.

| Permís | Fitxer | Directori |
| --- | --- | --- |
| `r` (4) | Llegir / descarregar | Llistar el contingut |
| `w` (2) | Modificar | Crear, esborrar i reanomenar fitxers |
| `x` (1) | Executar | Entrar-hi (`cd`) |

L'`umask` del servidor (`local_umask=022`) decideix els permisos dels fitxers pujats
(`666 − 022 = 644`). Per a carpetes compartides, el bit setgid i les **ACL**
(`setfacl -m g:projecte:rwx /srv/ftp/projecte`).

Les **quotes de disc** limiten l'espai de cada usuari o grup:

```bash
sudo apt install quota                       # AlmaLinux: sudo dnf install quota
# /srv ha de ser un volum propi (aquí, /dev/vg0/srv). A ext4, una sola vegada i desmuntat:
sudo umount /srv && sudo tune2fs -O quota /dev/vg0/srv
# a /etc/fstab, opcions usrquota,grpquota (en XFS: uquota,gquota, i sense tune2fs)
sudo mount /srv && sudo quotaon -p /srv               # ha de dir «is on»
sudo setquota -u anna 900000 1000000 0 0 /srv         # límit tou ~900 MB, dur ~1 GB (blocs d'1 KB)
sudo repquota -s /srv                                 # informe d'ús
```

Ubuntu 26.04 avisa que els fitxers de quota externs (`quotacheck` i `aquota.user`) són obsolets a ext4: la quota s'activa **dins** del sistema de fitxers.

Quan l'usuari arriba al límit dur, el servidor respon amb un error en pujar (`552` a FTP).

## 4. SFTP amb OpenSSH (mètode recomanat)

SFTP ja ve amb el servidor SSH. Per tenir usuaris que **només** puguin fer SFTP, engabiats:

```bash
sudo groupadd sftponly
sudo useradd -m -G sftponly -s /usr/sbin/nologin pere && sudo passwd pere
sudo chown root:root /home/pere && sudo chmod 755 /home/pere
sudo mkdir /home/pere/pujades && sudo chown pere: /home/pere/pujades
```

```text title="/etc/ssh/sshd_config.d/50-sftp.conf"
Subsystem sftp internal-sftp

Match Group sftponly
    ChrootDirectory %h
    ForceCommand internal-sftp
    AllowTcpForwarding no
    X11Forwarding no
    PasswordAuthentication yes
```

```bash
sudo sshd -t && sudo systemctl reload ssh      # sshd a AlmaLinux
```

!!! note "SFTP a Amazon EC2"
    El **grup de seguretat** de la instància ha de permetre el port 22, idealment només des de les
    IP conegudes. Per publicar fitxers en un lloc virtual, el directori del lloc pot quedar dins de la
    gàbia (per exemple, `/home/pere/web` com a `DocumentRoot`, propietat de `pere`).

`ChrootDirectory` exigeix que el directori i tots els seus pares siguin propietat de `root` i no
modificables per altres; si no, la connexió es tanca. Per a més seguretat, autenticació amb
**claus** (`ssh-keygen`, `ssh-copy-id`) en lloc de contrasenya.

## 5. Servidor FTP: vsftpd (mètode antic)

=== "Ubuntu 26.04"

    ```bash
    sudo apt install vsftpd
    sudo cp /etc/vsftpd.conf /etc/vsftpd.conf.orig
    sudo ufw allow 21/tcp && sudo ufw allow 40000:40100/tcp
    ```

=== "AlmaLinux 10 (ampliació)"

    ```bash
    sudo dnf install vsftpd
    sudo systemctl enable --now vsftpd
    sudo firewall-cmd --permanent --add-service=ftp
    sudo firewall-cmd --permanent --add-port=40000-40100/tcp && sudo firewall-cmd --reload
    sudo setsebool -P ftpd_full_access on     # permet als usuaris escriure als seus directoris
    ```

    El fitxer és `/etc/vsftpd/vsftpd.conf` i la llista d'usuaris a `/etc/vsftpd/`.

```ini title="/etc/vsftpd.conf (usuaris locals engabiats + anònim de només lectura)"
listen=YES
listen_ipv6=NO

# --- Usuaris locals ---
local_enable=YES
write_enable=YES
local_umask=022
chroot_local_user=YES
# L'arrel de la gàbia no ha de ser modificable
allow_writeable_chroot=NO
user_sub_token=$USER
local_root=/srv/ftp/usuaris/$USER

# Només els usuaris de la llista poden entrar
userlist_enable=YES
userlist_deny=NO
userlist_file=/etc/vsftpd.user_list

# --- Accés anònim ---
anonymous_enable=YES
anon_root=/srv/ftp/public
anon_upload_enable=NO
anon_mkdir_write_enable=NO
no_anon_password=YES

# --- Mode passiu ---
pasv_enable=YES
pasv_min_port=40000
pasv_max_port=40100
# Si el servidor és darrere d'un NAT:
# pasv_address=IP_PÚBLICA

# --- Límits ---
max_clients=50
max_per_ip=3
# 1 MB/s per usuari local i 256 kB/s per a anònims
local_max_rate=1048576
anon_max_rate=262144
idle_session_timeout=300

# --- Registre ---
xferlog_enable=YES
xferlog_std_format=YES
ftpd_banner=Servidor FTP ASIX2 - accés restringit
```

!!! warning "vsftpd no perdona"
    Cap espai al voltant del `=` ni cap comentari al final d'una línia: el servei no arrenca, i
    `systemctl status vsftpd` tot just diu que ha fallat. Per veure la línia culpable:
    `sudo /usr/sbin/vsftpd /etc/vsftpd.conf`.

```bash
# Usuari només per a FTP, sense shell interactiva
sudo useradd -m -d /srv/ftp/usuaris/anna -s /usr/sbin/nologin anna
sudo passwd anna
# Amb userlist_deny=NO, l'accés anònim també ha de ser a la llista
printf 'anna\nanonymous\nftp\n' | sudo tee -a /etc/vsftpd.user_list
grep -q nologin /etc/shells || echo /usr/sbin/nologin | sudo tee -a /etc/shells   # PAM ho exigeix

# Gàbia: arrel no modificable i subdirectori de treball
sudo chown root:root /srv/ftp/usuaris/anna && sudo chmod 755 /srv/ftp/usuaris/anna
sudo mkdir /srv/ftp/usuaris/anna/fitxers && sudo chown anna: /srv/ftp/usuaris/anna/fitxers

sudo mkdir -p /srv/ftp/public && echo "Benvinguts" | sudo tee /srv/ftp/public/LLEGEIX.txt
sudo systemctl restart vsftpd
```

!!! note "Grups"
    Per donar accés compartit, crea un grup (`groupadd projecte`), afegeix-hi els usuaris
    (`usermod -aG projecte anna`) i dona permisos al directori compartit
    (`chgrp projecte /srv/ftp/projecte && chmod 2775 /srv/ftp/projecte`). El bit **setgid** (2)
    fa que els fitxers nous heretin el grup.

### FTPS (FTP amb TLS)

```ini
ssl_enable=YES
rsa_cert_file=/etc/ssl/certs/ftp.crt
rsa_private_key_file=/etc/ssl/private/ftp.key
force_local_logins_ssl=YES
force_local_data_ssl=YES
allow_anon_ssl=NO
# TLS 1.2 i 1.3. A Ubuntu l'opció es diu així; a AlmaLinux, ssl_tlsv1_2
ssl_tlsv12=YES
```

## 6. Clients

=== "Línia d'ordres"

    ```bash
    ftp 192.168.150.10              # client clàssic (paquet ftp / tnftp)
    lftp -u anna 192.168.150.10     # més complet: FTPS, mirror, reintents
    lftp -e "set ftp:passive-mode off" -u anna 192.168.150.10   # força mode actiu
    sftp pere@192.168.150.10
    scp informe.pdf pere@192.168.150.10:pujades/
    curl -u anna ftp://192.168.150.10/fitxers/ -l         # llistat amb curl
    curl --ssl-reqd -u anna ftp://192.168.150.10/          # FTPS explícit
    ```

    Ordres bàsiques dins de `ftp`/`sftp`: `ls`, `cd`, `lcd`, `get`, `put`, `mget`, `mput`,
    `binary`, `passive`, `bye`.

=== "Gràfics"

    - **FileZilla** (Linux, Windows, macOS): FTP, FTPS i SFTP; permet triar el mode actiu o passiu.
    - **WinSCP** (Windows): SFTP, SCP, FTP, WebDAV.
    - Gestors de fitxers: Nautilus/Dolphin (`sftp://`, `ftp://`, `davs://`) i l'Explorador de Windows.

=== "Navegador"

    Els navegadors actuals no fan FTP. Per accedir-hi des del navegador es fa servir un servidor
    amb interfície web:

    - **SFTPGo**: servidor SFTP/FTP/WebDAV amb client web i administració per navegador.
    - **WebDAV amb Apache** (`mod_dav`, `mod_dav_fs`) i HTTPS, amb un llistat web dels fitxers.
    - Aplicacions com Nextcloud o FileBrowser.

## 7. TFTP

TFTP (UDP 69) no té autenticació ni llistat: només lectura i escriptura de fitxers concrets. S'usa
per a l'**arrencada PXE** (vegeu [RA2](ra2-dhcp.md#opcions-addicionals-arrencada-per-xarxa-pxe))
i per copiar configuracions i firmware de routers i commutadors (`copy running-config tftp`).

```bash
sudo apt install tftpd-hpa          # Ubuntu: arrel a /srv/tftp
sudo dnf install tftp-server        # AlmaLinux: arrel a /var/lib/tftpboot
tftp 192.168.150.10 -c get pxelinux.0
```

## 8. Verificació i registres

```bash
ss -tlpn | grep -E ':21|:22'
sudo tail -f /var/log/vsftpd.log /var/log/xferlog
sudo journalctl -u ssh -f                         # connexions SFTP
sudo tcpdump -ni enp1s0 port 21 -A                # mostra USER i PASS en clar (FTP sense TLS)
```

Amb Wireshark i el filtre `ftp || ftp-data` es veuen les ordres `PORT`/`PASV` i, si no hi ha TLS,
les credencials.

## Autoavaluació

??? question "Per què el mode actiu falla quan el client és darrere d'un NAT?"
    Perquè és el servidor qui obre la connexió de dades cap al client, i el NAT/tallafoc del client bloqueja les connexions entrants.

??? question "Quina diferència hi ha entre FTPS i SFTP?"
    FTPS és FTP amb TLS (dues connexions, ports 21 i passius). SFTP és un protocol diferent que funciona dins d'SSH per una sola connexió al port 22.

??? question "Per què vsftpd es queixa si l'arrel de la gàbia és modificable per l'usuari?"
    Per seguretat: un usuari que pot escriure a l'arrel de la gàbia podria crear-hi fitxers del sistema (per exemple `etc/`) i escapar o escalar privilegis.

??? question "Com accediries al servei des d'un navegador actual?"
    Amb un servidor que ofereixi interfície web o WebDAV sobre HTTPS (SFTPGo, Apache amb mod_dav, Nextcloud), perquè els navegadors ja no admeten `ftp://`.

## Criteris d'avaluació treballats

Els criteris amb asterisc (*) estan contextualitzats o afegits a la programació; entre parèntesis, com es concreten a les pràctiques.

| Criteri | Apartat |
| --- | --- |
| 4.1 Estableix la utilitat i el mode d'operació del servei de transferència de fitxers. | 1, 2 |
| 4.2* Instal·la i configura servidors de transferència de fitxers (OpenSSH amb SFTP i vsftpd amb FTPS). | 4 (SFTP), 5 (FTP i FTPS) |
| 4.3 Crea usuaris i grups per a l'accés remot al servidor. | 3, 4, 5 |
| 4.4 Configura l'accés anònim. | 3, 5 |
| 4.5* Estableix limitacions en els diferents modes d'accés (engabiament i quotes). | 3, 4, 5 |
| 4.6 Comprova l'accés al servidor, tant en manera activa com en manera passiva. | 2, 6 |
| 4.7 Realitza proves amb clients en línia d'ordres i amb clients en manera gràfica. | 6 |
| 4.8* Utilitza el navegador com a client del servei de transferència de fitxers (client web SFTP o WebDAV, atès que els navegadors no suporten ftp://). | 6 |
| 4.9 Elabora documentació relativa a la instal·lació, configuració i recomanacions d'ús del servei. | Informe de la pràctica (D) |
