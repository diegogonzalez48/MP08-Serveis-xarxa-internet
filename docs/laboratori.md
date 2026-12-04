# Laboratori de referència

Tots els exemples dels apunts fan servir aquest entorn virtual. El pots muntar amb
Proxmox VE, KVM/virt-manager, IsardVDI o VirtualBox.

```text
                 Internet
                    │
             ┌──────┴──────┐
             │  Tallafoc   │  (IPFire / NAT de l'hipervisor)
             └──────┬──────┘
                    │  192.168.80.0/24  ·  domini asix2.lan
   ┌────────────┬───┴────────┬──────────────┐
   │            │            │              │
 us1          us2          alma1          client
 .10          .11          .12            DHCP
 Ubuntu 26.04 Ubuntu 26.04 AlmaLinux 10   Ubuntu Desktop / Windows 11
 DNS mestre   DNS esclau   DNS esclau,
 DHCP, web    web, correu  pràctiques RH
```

| Màquina | IP | Rols principals |
| --- | --- | --- |
| `us1.asix2.lan` | 192.168.80.10 | DNS mestre, DHCP (Kea), Apache |
| `us2.asix2.lan` | 192.168.80.11 | DNS esclau, Nginx, correu, missatgeria |
| `alma1.asix2.lan` | 192.168.80.12 | Repetició de les pràctiques a la família Red Hat |
| `client` | per DHCP | Clients gràfics (navegador, Thunderbird, VLC, OBS…) |

## Diferències bàsiques Ubuntu ↔ AlmaLinux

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
          addresses: [192.168.80.10/24]
          routes:
            - to: default
              via: 192.168.80.1
          nameservers:
            addresses: [192.168.80.10, 192.168.80.11]
            search: [asix2.lan]
    ```

    ```bash
    sudo chmod 600 /etc/netplan/50-asix2.yaml
    sudo netplan try      # aplica i torna enrere si perds la connexió
    ```

=== "AlmaLinux 10"

    ```bash
    sudo nmcli con mod enp1s0 ipv4.method manual \
      ipv4.addresses 192.168.80.12/24 ipv4.gateway 192.168.80.1 \
      ipv4.dns "192.168.80.10 192.168.80.11" ipv4.dns-search asix2.lan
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

=== "AlmaLinux 10"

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
