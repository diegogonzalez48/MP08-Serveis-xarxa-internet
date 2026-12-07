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

El web es genera amb [Zensical](https://zensical.org/) (successor de Material for MkDocs, que llegeix el mateix
`mkdocs.yml`) i es publica a GitHub Pages automàticament amb cada `push` a `main`.

Per activar-ho la primera vegada: **Settings → Pages → Build and deployment → Source: GitHub Actions**.

## Treballar en local

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install --require-hashes -r requirements.txt
zensical serve          # http://127.0.0.1:8000
```

Les pàgines són fitxers Markdown a `docs/`; el menú es defineix a `mkdocs.yml`.

## Manteniment

Revisat el 7/12/2026. El web és estàtic: el risc és a la cadena de construcció (Python, Zensical i les actions), no al servidor.

| Component | Versió fixada | Fi de suport | Font |
| --- | --- | --- | --- |
| Zensical (generador del web) | 0.1.5 (beta, MIT) | Sense data; el suport de `mkdocs.yml` es mantindrà sempre (fora del nucli més endavant) | [Documentació de Zensical](https://zensical.org/docs/setup/basics/) |
| Python (CI) | 3.14 | 31/10/2030 | [endoflife.date/python](https://endoflife.date/python) |
| Runner de GitHub Actions | `ubuntu-26.04` | 29/05/2031 (Ubuntu); GitHub manté les dues últimes versions | [endoflife.date/ubuntu](https://endoflife.date/ubuntu) |
| `actions/checkout`, `setup-python`, `upload-pages-artifact`, `deploy-pages` | v7.0.1, v7.1.0, v5.0.0, v5.0.1 (per SHA) | Node 24: 30/04/2028 | [endoflife.date/nodejs](https://endoflife.date/nodejs) |
| `pip-audit` (només CI) | 2.10.1 | — | [PyPI](https://pypi.org/project/pip-audit/) |
| `lycheeverse/lychee-action` (només CI) | v2.9.0 (per SHA) | — | [GitHub](https://github.com/lycheeverse/lychee-action) |
| Material for MkDocs (substituït) | — | 05/05/2027 | [PyPI](https://pypi.org/project/mkdocs-material/) |

**Automàtic**

- Dependabot obre cada dilluns una PR agrupada si hi ha versions noves de Zensical, de l'eina d'auditoria o de les actions (amb 7 dies d'espera per evitar versions retirades).
- El workflow *Auditoria de seguretat* passa `pip-audit` (PyPI i OSV) a cada *push*, a cada PR i el dia 1 de cada mes, i revisa els enllaços externs.
- Les alertes de Dependabot i el *secret scanning* amb *push protection* han d'estar actius a *Settings → Advanced Security*.

**Revisions manuals**

- Cada setembre, a l'inici de curs: fusionar les PR pendents de Dependabot i revisar aquesta taula.
- Abans de l'abril de 2028: comprovar que les actions ja fan servir Node 26 o posterior.
- Quan Zensical arribi a la 1.0: llegir les notes de versió abans d'actualitzar.
- Abans de l'octubre de 2030: passar a Python 3.15 o posterior (al workflow i en regenerar `requirements.txt`).
- Abans del maig de 2031: canviar el runner a la següent LTS d'Ubuntu.

### Actualitzar les dependències a mà

```bash
pip install pip-tools
pip-compile --generate-hashes --strip-extras --allow-unsafe -o requirements.txt requirements.in
pip-compile --generate-hashes --strip-extras --allow-unsafe -o .github/audit/requirements.txt .github/audit/requirements.in
```
