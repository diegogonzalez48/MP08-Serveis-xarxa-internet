# MP08 · Serveis de xarxa i internet (ASIX2)

**🌐 Web dels apunts: <https://diegogonzalez48.github.io/MP08-Serveis-xarxa-internet/>**

Apunts de teoria del mòdul **MP08 (0375) Serveis de xarxa i internet** del CFGS ASIX, organitzats
per resultats d'aprenentatge (RA1–RA8). Exemples per a **Ubuntu Server 26.04 LTS**, Zentyal 8.1 i FreePBX 17, amb AlmaLinux 10 com a ampliació opcional.

| RA | Tema |
| --- | --- |
| [RA1](docs/ra1-dns.md) | Resolució de noms (DNS) |
| [RA2](docs/ra2-dhcp.md) | Configuració automàtica (DHCP) |
| [RA3](docs/ra3-web.md) | Servidors web |
| [RA4](docs/ra4-transferencia.md) | Transferència de fitxers |
| [RA5](docs/ra5-correu.md) | Correu electrònic |
| [RA6](docs/ra6-missatgeria.md) | Missatgeria instantània, notícies i llistes |
| [RA7](docs/ra7-audio.md) | Àudio |
| [RA8](docs/ra8-video.md) | Vídeo |

## Web

El web es genera amb [MkDocs Material](https://squidfunk.github.io/mkdocs-material/) i es publica
a GitHub Pages automàticament amb cada `push` a `main`.

Per activar-ho la primera vegada: **Settings → Pages → Build and deployment → Source: GitHub Actions**.

## Treballar en local

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install --require-hashes -r requirements.txt
mkdocs serve            # http://127.0.0.1:8000
```

Les pàgines són fitxers Markdown a `docs/`; el menú es defineix a `mkdocs.yml`.

## Dependències

Les versions es fixen a `requirements.in` i `requirements.txt` es genera amb hashes:

```bash
pip install pip-tools
pip-compile --generate-hashes --strip-extras -o requirements.txt requirements.in
```

Dependabot proposa cada mes, amb una pull request, les actualitzacions de MkDocs i de les actions.
