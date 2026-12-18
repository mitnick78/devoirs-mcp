# devoirs-mcp

> Un serveur [MCP](https://modelcontextprotocol.io) qui transforme Claude en assistant pédagogique : il crée des exercices, des contrôles, des leçons et des fiches pratiques **en PDF**, du CP à la Terminale.

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![FastMCP](https://img.shields.io/badge/FastMCP-4.x-6E56CF)
![Typst](https://img.shields.io/badge/PDF-Typst-239DAD)
![Statut](https://img.shields.io/badge/statut-v1.0%20locale-success)

---

## Sommaire

- [Ce que fait le projet](#ce-que-fait-le-projet)
- [Démarrage rapide](#démarrage-rapide)
- [Utilisation](#utilisation)
- [Architecture](#architecture)
- [Ce qui a été fait](#ce-qui-a-été-fait)
- [Feuille de route](#feuille-de-route)
- [Prochaine mise à jour : planning de révision](#prochaine-mise-à-jour--planning-de-révision)
- [Mettre à jour les programmes officiels](#mettre-à-jour-les-programmes-officiels)
- [Dépannage](#dépannage)

---

## Ce que fait le projet

Un parent, un enseignant ou un élève écrit sa demande en français dans Claude Desktop. Claude rédige le contenu, et le serveur s'occupe de la structure et de la mise en page PDF.

| Besoin                         | Exemple de demande                                          | Résultat                                                            |
| ------------------------------ | ----------------------------------------------------------- | ------------------------------------------------------------------- |
| Trouver la classe d'une notion | « En quelle classe on apprend les fractions ? »             | Les niveaux concernés, du plus probable au moins probable           |
| Leçon → exercices              | « Voici ma leçon de CE1, crée 4 exercices avec le corrigé » | 2 PDF : la feuille et le corrigé                                    |
| Refaire un contrôle            | « Refais ce contrôle avec d'autres nombres » + photo        | 2 PDF : le contrôle (barème, durée) et le corrigé                   |
| Contrôle → leçon               | « Crée la leçon qui permet de réussir ce contrôle »         | 1 PDF : objectifs, sections, exemples, « À retenir »                |
| Leçon → fiche pratique         | « Fais une fiche pratique d'une page sur cette leçon »      | 1 PDF : l'essentiel, la méthode, un exemple, les erreurs fréquentes |

Les formules mathématiques (`$1/2$`, `$x^2$`, `$sqrt(2)$`) et le **gras** sont rendus correctement dans les PDF.

---

## Démarrage rapide

### Prérequis

- Python 3.11 ou plus
- [Claude Desktop](https://claude.ai/download) (macOS ou Windows)

### Installation

```bash
git clone https://github.com/TON_PSEUDO/devoirs-mcp.git
cd devoirs-mcp
python3 -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

### Tester avec le MCP Inspector (optionnel)

```bash
npx @modelcontextprotocol/inspector python main.py
```

L'Inspector s'ouvre dans le navigateur : tu peux y appeler chaque outil à la main.

### Brancher le serveur dans Claude Desktop

1. Récupère les deux chemins absolus, venv activé :
   ```bash
   which python   # ex. /Users/TON_NOM/dev/devoirs-mcp/.venv/bin/python
   pwd            # ex. /Users/TON_NOM/dev/devoirs-mcp
   ```
2. Dans Claude Desktop : **Claude → Settings… → Developer → Edit Config**.
3. Ajoute le serveur (voir aussi `claude_desktop_config.example.json`) :
   ```json
   {
     "mcpServers": {
       "devoirs": {
         "command": "/Users/TON_NOM/dev/devoirs-mcp/.venv/bin/python",
         "args": ["/Users/TON_NOM/dev/devoirs-mcp/main.py"],
         "env": {
           "DEVOIRS_OUTPUT_DIR": "/Users/TON_NOM/Documents/devoirs-mcp"
         }
       }
     }
   }
   ```
4. Quitte complètement Claude Desktop (`Cmd + Q`) et relance-le.
5. Le connecteur **devoirs** apparaît dans le menu **+** → **Connectors**.

---

## Utilisation

### En langage naturel

Il suffit de demander. Claude choisit l'outil tout seul.

```text
Crée une feuille d'exercices sur les fractions pour un élève de CE1, avec le corrigé.
Fais-moi une leçon sur l'accord du verbe avec le sujet pour un CE2.
Voici un contrôle de mon fils (photo). Refais-en un équivalent sur 20 points, 30 minutes.
À partir de cette leçon, fais une fiche pratique d'une page.
```

**Conseil :** précise toujours la classe (« pour un CE1 »). Le niveau que tu donnes passe toujours avant celui que propose `find_level`.

Le curriculum n'est pas une limite : Claude peut créer une leçon sur n'importe quelle notion et pour n'importe quelle classe. Il sert seulement à deviner le niveau quand tu ne le donnes pas.

### Les outils

| Outil                | Rôle                                                 | Sortie                                       |
| -------------------- | ---------------------------------------------------- | -------------------------------------------- |
| `find_level`         | Trouve la ou les classes où une notion est enseignée | Liste de niveaux                             |
| `create_exercises`   | Feuille d'exercices progressifs                      | `worksheet_pdf`, `answer_key_pdf`            |
| `create_test`        | Contrôle noté, avec barème et durée                  | `test_pdf`, `answer_key_pdf`, `total_points` |
| `create_lesson`      | Leçon structurée avec encadré « À retenir »          | `lesson_pdf`                                 |
| `create_cheat_sheet` | Fiche pratique d'une page                            | `cheat_sheet_pdf`                            |

### Les prompts (menu **+** → devoirs)

Des demandes toutes prêtes, à remplir comme un formulaire :

| Prompt                  | Usage                                 |
| ----------------------- | ------------------------------------- |
| `lesson_to_exercises`   | Une leçon → des exercices adaptés     |
| `redo_test`             | Un contrôle → un contrôle équivalent  |
| `test_to_lesson`        | Un contrôle → la leçon correspondante |
| `lesson_to_cheat_sheet` | Une leçon → une fiche pratique        |

### Les ressources

| URI                              | Contenu                                               |
| -------------------------------- | ----------------------------------------------------- |
| `curriculum://available`         | Les matières et classes disponibles                   |
| `curriculum://{subject}/{level}` | Les notions du programme, ex. `curriculum://math/CE1` |

### Où sont les PDF ?

Dans le dossier `DEVOIRS_OUTPUT_DIR` (par défaut `~/Documents/devoirs-mcp`) :

```bash
open ~/Documents/devoirs-mcp
```

---

## Architecture

```text
devoirs-mcp/
├── main.py                 # Serveur FastMCP : outils, ressources, prompts
├── models.py               # Modèles Pydantic (Worksheet, Test, Lesson, CheatSheet…)
├── pdf.py                  # Rendu PDF avec Typst
├── markup.py               # Conversion du texte ($maths$, **gras**) vers Typst
├── curriculum.py           # Recherche de niveau dans le programme
├── curriculum.json         # Notions officielles par matière et par classe
├── update_curriculum.py    # Script de mise à jour depuis les PDF du BO
├── templates/              # Mises en page Typst
│   ├── common.typ
│   ├── worksheet.typ
│   ├── lesson.typ
│   └── cheat_sheet.typ
└── claude_desktop_config.example.json
```

**Principe de conception :** le serveur ne contient pas de modèle d'IA. Claude, côté client, rédige le contenu pédagogique. Le serveur valide les données avec Pydantic et produit des PDF propres et reproductibles avec Typst. Le serveur reste ainsi simple, rapide et gratuit à faire tourner.

```text
Utilisateur ──▶ Claude Desktop ──(MCP / stdio)──▶ devoirs-mcp ──▶ Typst ──▶ PDF
                  rédige le contenu                valide + met en page
```

**Stack :** Python · [FastMCP](https://gofastmcp.com) · [Pydantic](https://docs.pydantic.dev) · [Typst](https://typst.app) · httpx + pdfplumber (mise à jour du programme)

---

## Ce qui a été fait

### v1.0 : serveur local (décembre 2026)

- [x] Serveur MCP FastMCP en mode stdio
- [x] `find_level` : recherche par mots-clés, insensible aux accents, résultats groupés par classe
- [x] Modèles Pydantic validés (niveaux CP → Terminale, exercices, barème)
- [x] Rendu PDF avec Typst : feuille d'exercices et corrigé séparé
- [x] Contrôles notés (points par exercice, total, durée)
- [x] Leçons (objectifs, sections, exemples, encadré « À retenir »)
- [x] Fiches pratiques d'une page
- [x] Formules mathématiques et gras dans tous les documents
- [x] Erreurs de rendu renvoyées à Claude pour qu'il corrige lui-même
- [x] Programme officiel extrait du BO n°41 du 31/10/2024 (cycle 2, maths et français : 411 notions)
- [x] Ressources MCP (programme par classe) et 4 prompts prêts à l'emploi
- [x] Intégration Claude Desktop, logs sur stderr
- [x] Priorité au niveau demandé par l'utilisateur sur `find_level`

---

## Feuille de route

| Version  | Contenu                                                                           | Statut       |
| -------- | --------------------------------------------------------------------------------- | ------------ |
| **v1.0** | Serveur local, 5 outils, PDF, Claude Desktop                                      | ✅ Terminé   |
| **v1.1** | Planning de révision (voir ci-dessous)                                            | 🔜 Prochaine |
| **v1.2** | Tests automatisés avec pytest, CI GitHub Actions                                  | 📋 Prévu     |
| **v2.0** | Serveur HTTP en ligne (VPS, ou Vercel + Vercel Blob pour les PDF)                 | 📋 Prévu     |
| **v2.1** | Lycée (Seconde → Terminale), nouvelles matières (histoire-géo, sciences, anglais) | 💡 Idée      |

---

## Prochaine mise à jour : planning de révision

**Objectif :** à partir d'une date d'examen ou d'une liste de leçons, générer un **planning de révision en PDF**, jour par jour, adapté à l'âge de l'élève.

### Exemple de demande

```text
Mon fils est en 6e, il a un contrôle de maths dans 10 jours sur les fractions
et les nombres décimaux. Fais-lui un planning de révision, 20 minutes par jour,
sans le mercredi.
```

### Ce qui est prévu

- Nouvel outil `create_revision_plan(level, subject, title, start_date, exam_date, sessions)`
- Nouveau modèle Pydantic `RevisionPlan` avec des `RevisionSession` (date, durée, notion, activité, case à cocher)
- Nouveau template `templates/revision_plan.typ` : un tableau par semaine, à imprimer et à cocher
- Répétition espacée : chaque notion revient plusieurs fois (J+1, J+3, J+7), avec une séance « contrôle blanc » la veille
- Prise en compte des jours sans révision et de la durée par séance
- Nouveau prompt `lesson_to_revision_plan` : une ou plusieurs leçons → un planning
- Option : lier chaque séance à une fiche pratique ou à une feuille d'exercices déjà créée

### Tâches

- [ ] Modèles `RevisionSession` et `RevisionPlan` (validation : date d'examen après la date de début, durée raisonnable selon l'âge)
- [ ] Template Typst du planning
- [ ] Outil `create_revision_plan` et son prompt
- [ ] Ligne dans le tableau des outils de ce README
- [ ] Test dans Claude Desktop sur un exemple CE1 et un exemple 6e

---

## Mettre à jour les programmes officiels

Les programmes changent régulièrement (maths et français ont changé à la rentrée 2025). Pour régénérer `curriculum.json` à partir des PDF officiels du Bulletin officiel :

```bash
python update_curriculum.py
```

À lancer une fois par an, avant la rentrée.

---

## Dépannage

| Symptôme                                           | Cause probable                               | Solution                                                       |
| -------------------------------------------------- | -------------------------------------------- | -------------------------------------------------------------- |
| `devoirs` n'apparaît pas dans Connectors           | JSON invalide ou appli pas vraiment relancée | `python -m json.tool` sur le fichier de config, puis `Cmd + Q` |
| `ModuleNotFoundError: fastmcp`                     | `command` pointe vers le Python du système   | Mets le chemin de `which python`, venv activé                  |
| Les PDF ne sont pas dans le bon dossier            | `DEVOIRS_OUTPUT_DIR` non transmis            | Vérifie la clé `env` de la config                              |
| Claude change le niveau demandé                    | Il a suivi `find_level`                      | Précise la classe dans ta demande                              |
| Les changements de code ne sont pas pris en compte | Le serveur tourne avec l'ancien code         | `Cmd + Q` et relance Claude Desktop                            |

Logs du serveur (macOS) :

```bash
tail -n 20 -F ~/Library/Logs/Claude/mcp*.log
```

---
