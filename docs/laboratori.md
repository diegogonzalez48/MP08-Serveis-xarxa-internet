# Laboratori

## L'entorn de les pràctiques

Les pràctiques simulen la infraestructura d'una empresa real amb un **domini propi** registrat pel
centre a OVH (per exemple `diego.academy`). Una part es fa al laboratori del centre, una part a casa
(router domèstic, DDNS, servidor web) i una part al núvol (Amazon EC2).

| Element | Què és | Qui el treballa |
| --- | --- | --- |
| Proxmox VE 9.3 i IsardVDI | Virtualització del centre | ASO (0374) |
| IPFire | Tallafoc amb **zona verda** (xarxa interna) i **zona taronja** (DMZ, serveis publicats) | PAX (0370) |
| `us1`, `us2` | Ubuntu Server 26.04 LTS: DNS primari/secundari, DHCP (Kea), Apache i Nginx | MP08 |
| Windows Server 2025 | DNS (subdomini delegat) i IIS | ASO (0374) i MP08 |
| Zentyal 8.1 (Ubuntu 24.04) | Correu, webmail SOGo, Jabber, controlador de domini, a la zona taronja | MP08 i ASO |
| FreePBX 17 (Debian 12) | Centraleta de telefonia IP a la zona taronja, amb telèfons Cisco | MP08 i PAX |
| Amazon EC2 | Servidor web i SFTP públics | MP08 |
| Clients | Windows 11, Ubuntu Desktop, portàtils, telèfons IP | — |

<figure markdown="span">
  [![IPFire separa la zona verda (us1, us2, Windows Server i clients) de la zona taronja (Zentyal i FreePBX)](assets/images/laboratori.svg){ width="800" loading=lazy }](assets/images/laboratori.svg)
  <figcaption>Dues zones: el que és intern i el que es publica.</figcaption>
</figure>

Zentyal i FreePBX van en màquines virtuals pròpies perquè depenen d'una versió concreta del
sistema (Ubuntu 24.04 i Debian 12). La seguretat dels serveis la treballa també el mòdul C037 i
l'auditoria, el C038, a partir de la infraestructura que munta l'MP08.

### Per què no és tot a la mateixa versió

La regla és fer servir **l'última versió LTS**, i només una d'anterior quan el producte no n'admet cap altra.

| Sistema | Ús | Actualitzacions de seguretat |
| --- | --- | --- |
| Ubuntu Server 26.04 LTS | Base de tots els serveis | Fins a l'abril de 2031 |
| AlmaLinux 10 | Ampliació opcional | Fins al 31/5/2035 |
| Ubuntu 24.04 LTS | Només Zentyal 8.1, que es basa en aquesta versió | Fins al 2029 |
| Debian 12 | Només FreePBX 17: l'instal·lador oficial rebutja qualsevol altra versió | LTS fins al 30/6/2028 |

!!! warning "LTS vol dir amb pedaços, no segur"
    Debian 12 és a la fase LTS des del juliol de 2026: el manté un altre equip i no cobreix tots els paquets. Per això FreePBX va aïllat a la
    zona taronja, amb accés per VPN i sense publicar-ne l'administració web. FreePBX 18 anirà sobre Debian 13: quan en surti la versió
    estable, cal migrar-hi.

## Laboratori dels exemples

Perquè els exemples siguin reproduïbles, els apunts fan servir aquest laboratori mínim.
**A les pràctiques, canvia `asix2.lan` pel teu domini propi i les IP per les del teu esquema.**

```text
   xarxa d'aula 192.168.150.0/24 (passarel·la .254) · domini de proves asix2.lan
   ┌────────────┬────────────┬──────────────┬──────────────┐
 us1 .10      us2 .11      alma1 .12       client (DHCP)
 Ubuntu 26.04 Ubuntu 26.04 AlmaLinux 10.3  Ubuntu Desktop / Windows 11
                           (opcional)
```

| Màquina | IP | Rols als exemples |
| --- | --- | --- |
| `us1.asix2.lan` | 192.168.150.10 | DNS primari, DHCP (Kea), Apache, Icecast, MediaMTX |
| `us2.asix2.lan` | 192.168.150.11 | DNS secundari, Nginx, correu i missatgeria (equivalent manual de Zentyal) |
| `alma1.asix2.lan` | 192.168.150.12 | **Ampliació opcional**: repetir pràctiques a la família Red Hat |
| `gw` | 192.168.150.254 | Porta d'enllaç (IPFire) |

## Diferències bàsiques Ubuntu ↔ AlmaLinux (ampliació)

| Tasca | Ubuntu 26.04 | AlmaLinux 10 |
| --- | --- | --- |
| Gestor de paquets | `apt` | `dnf` |
| Repositori extra | *universe* | EPEL (`dnf install epel-release`) |
| Tallafoc | `ufw` (sobre nftables) | `firewalld` |
| Control d'accés obligatori | AppArmor | SELinux (mode *enforcing*) |
| Xarxa | Netplan (`/etc/netplan/*.yaml`) | NetworkManager (`nmcli`) |
| Nom del servei web | `apache2` | `httpd` |
| Nom del servei DNS | `named` (paquet `bind9`) | `named` (paquet `bind`) |

### IP fixa

=== "Ubuntu 26.04"

    ```yaml title="/etc/netplan/50-asix2.yaml"
    network:
      version: 2
      ethernets:
        enp1s0:
          addresses: [192.168.150.10/24]
          routes:
            - to: default
              via: 192.168.150.254
          nameservers:
            addresses: [192.168.150.10, 192.168.150.11]
            search: [asix2.lan]
    ```

    ```bash
    sudo chmod 600 /etc/netplan/50-asix2.yaml
    sudo netplan try      # aplica i torna enrere si perds la connexió
    ```

=== "AlmaLinux 10 (ampliació)"

    ```bash
    sudo nmcli con mod enp1s0 ipv4.method manual \
      ipv4.addresses 192.168.150.12/24 ipv4.gateway 192.168.150.254 \
      ipv4.dns "192.168.150.10 192.168.150.11" ipv4.dns-search asix2.lan
    sudo nmcli con up enp1s0
    ```

### Obrir un port al tallafoc

=== "Ubuntu 26.04"

    ```bash
    sudo ufw allow OpenSSH
    sudo ufw allow 53        # exemple: DNS (TCP i UDP)
    sudo ufw enable
    sudo ufw status verbose
    ```

=== "AlmaLinux 10 (ampliació)"

    ```bash
    sudo firewall-cmd --permanent --add-service=dns
    sudo firewall-cmd --reload
    sudo firewall-cmd --list-all
    ```

!!! warning "SELinux"
    A AlmaLinux, si un servei no arrenca o no pot llegir fitxers i els permisos són correctes,
    revisa SELinux abans de desactivar-lo:
    `sudo ausearch -m avc -ts recent` i `sudo restorecon -Rv /ruta`.
    Desactivar SELinux no és una solució acceptable en producció.

## Eines de diagnòstic comunes

| Eina | Per a què serveix |
| --- | --- |
| `systemctl status <servei>` | Estat del servei i darrers missatges |
| `journalctl -u <servei> -f` | Registre en temps real |
| `ss -tulpn` | Ports oberts i procés que els escolta |
| `tcpdump -i enp1s0 port 53` | Captura de trànsit en terminal |
| Wireshark | Anàlisi gràfica de protocols |
| `curl -v`, `openssl s_client` | Proves de serveis HTTP i TLS |
