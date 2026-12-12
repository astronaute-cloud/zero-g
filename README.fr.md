<div align="center">

<img src="assets/banner.svg" alt="zero-g : l'apesanteur pour ton agent de code" width="100%">

<p>
  <a href="LICENSE"><img alt="Licence MIT" src="https://img.shields.io/badge/license-MIT-58a6ff?style=flat-square"></a>
  <img alt="version 1.2.0" src="https://img.shields.io/badge/version-1.2.0-58a6ff?style=flat-square">
  <a href="#-installation"><img alt="Plugin Claude Code" src="https://img.shields.io/badge/Claude%20Code-plugin-d97757?style=flat-square"></a>
  <a href="integrations/"><img alt="Cursor, Codex, Gemini, Copilot, Windsurf" src="https://img.shields.io/badge/also-Cursor%20%C2%B7%20Codex%20%C2%B7%20Gemini%20%C2%B7%20Copilot-30363d?style=flat-square"></a>
</p>

[English](README.md) · **Français**

### Deux fois moins de tokens. Aucune info perdue. Des fonctionnalités livrées avec un go/no-go.

zero-g est un skill pour agents de code qui enlève le superflu de chaque réponse,<br>
garde ta concentration d'une session à l'autre, et emmène un cahier des charges jusqu'à la production.

[**Démarrer**](#-démarrer) · [**Installation**](#-installation) · [**Commandes**](#-commandes) · [**Missions**](#-missions) · [**Benchmark**](#-benchmark)

</div>

<br>

<p align="center">
  <img src="assets/demo.svg" alt="Lancer claude, taper /zero-g, puis /zero-g review : problèmes classés, deux bloquants corrigés, rien de commité" width="740">
</p>

## ✦ Démarrer

**1. Installe-le une seule fois.** Dans ton terminal :

```bash
claude plugin marketplace add astronaute-cloud/zero-g
claude plugin install zero-g@zero-g
```

**2. Ouvre Claude Code dans ton projet :**

```bash
cd mon-projet
claude
```

**3. Tape `/zero-g`** dans Claude Code, puis parle-lui normalement :

```text
> /zero-g
  Zero-g activé, niveau standard. On travaille sur quoi ?

> Mon build Docker réinstalle tous les paquets pip à chaque ligne de code changée. Pourquoi ?
  Copie `requirements.txt` et installe avant de copier le reste du code. …
```

Il reste activé jusqu'à `/zero-g off`. Quatre choses à essayer ensuite :

| Tape ça | Tu obtiens |
|---|---|
| `/zero-g review` | Tes changements non commités vérifiés, le pire problème en premier |
| `/zero-g fix <ton bug>` | La cause, la correction, et un test qui le prouve |
| `/zero-g mission <ton idée>` | Une spec et un plan à valider, puis le code |
| `/auto-model on` | Haiku, Sonnet ou Opus choisi pour chaque message |

Chaque commande en action dans [les exemples](examples/examples.fr.md). Pas sur
Claude Code ? Voir [les autres agents](#-installation).

## ✦ Pourquoi

Les agents parlent trop. Introductions, question reformulée, résumés, « n'hésite pas si… ».
Tu paies chaque token, et tu te perds dans le mur de texte.

| | Sans zero-g | Avec zero-g |
|---|---|---|
| 🎯 **L'essentiel d'abord** | Intro, question reformulée, résumé | La solution en ligne 1, le code exact intact |
| ⚡ **Élan** | Mur de texte, tu perds le fil | Étapes numérotées, repères `[2/4]`, vraies estimations de temps |
| 🛰️ **Missions** | L'agent devine, saute la relecture | Brief → spec → plan → code → relecture → sécurité → vérification → lancement |
| 🔍 **Relecture et correction** | « Ça m'a l'air bon » | Problèmes classés avec `fichier:ligne`, bugs corrigés avec un test de non-régression |
| 🌙 **Orbite** | Les idées annexes te distraient, le lendemain tu oublies | Mets une idée de côté en une ligne, reprends n'importe quelle session en 10 secondes |

## ✦ Avant / après

**Tu demandes :** *« Mon build Docker réinstalle tous les paquets pip à chaque fois
que je change une ligne de code. Pourquoi ? »*

#### ❌ Sans zero-g : 199 mots

> Ton `Dockerfile` copie tout ton code avant d'installer les paquets :
>
> ```dockerfile
> COPY . .                              # ligne 3
> RUN pip install -r requirements.txt   # ligne 4
> ```
>
> Docker met chaque étape en cache dans une couche, et quand une couche change,
> il reconstruit toutes les suivantes. Modifier n'importe quel fichier invalide
> `COPY . .`, donc `pip install` est relancé même si `requirements.txt` n'a pas
> changé.
>
> Pour corriger, copie `requirements.txt` et installe d'abord, puis copie le reste :
>
> ```dockerfile
> FROM python:3.12-slim
> WORKDIR /app
> COPY requirements.txt .
> RUN pip install -r requirements.txt
> COPY . .
> CMD ["python", "-m", "api.server"]
> ```
>
> Le premier build après ce changement réinstallera encore tout. Ensuite, pip
> n'est relancé que si `requirements.txt` ou l'image de base change, ou si le
> cache de build est vidé.
>
> J'ai remarqué deux autres choses :
> - **Pas de `.dockerignore` :** `COPY . .` copie aussi `.git`, `__pycache__` et
>   un éventuel virtualenv local dans l'image. Ajoute un `.dockerignore` qui les
>   liste, pour que les commits et les fichiers qui traînent n'invalident pas
>   cette couche et n'alourdissent pas l'image.
> - **`api.server` manquant :** `CMD` lance `api.server`, mais il n'y a pas de
>   `api/server.py` dans les fichiers suivis. S'il n'est pas généré ailleurs, le
>   conteneur plantera au démarrage.
>
> Tu veux que je réorganise le `Dockerfile` et que j'ajoute le `.dockerignore` ?

#### ✅ Avec `/zero-g` : 119 mots

> Copie `requirements.txt` et installe avant de copier le reste du code. Dans
> ton `Dockerfile`, `COPY . .` (ligne 3) passe avant `pip install` (ligne 4).
> Chaque fichier modifié invalide la couche `COPY`, et Docker reconstruit
> ensuite toutes les couches suivantes.
>
> ```diff
>  WORKDIR /app
> -COPY . .
> +COPY requirements.txt .
>  RUN pip install -r requirements.txt
> +COPY . .
>  CMD ["python", "-m", "api.server"]
> ```
>
> Maintenant, pip n'est relancé que si `requirements.txt` ou l'image de base change.
>
> Vérifie : fais un build, modifie une ligne dans `api/orders.py`, refais un
> build. L'étape `pip install` doit afficher `CACHED`.
>
> Remarqué aussi : `CMD` lance `api.server`, mais il n'y a pas de
> `api/server.py` suivi dans le dépôt, donc le conteneur plantera sûrement au
> démarrage. On le fait ensuite, ou on le met de côté ?

Même correction, et la première ligne est l'action. `/zero-g max` répond en 56 mots.

Vraies réponses de Claude Opus 5.5 dans Claude Code, sur le même petit projet,
traduites de l'anglais (les mots sont comptés en anglais). Trois essais à chaque
fois : 199 à 208 mots sans zero-g, 100 à 119 avec, 56 à 69 avec `max`. Les
réponses courtes peuvent laisser tomber des remarques annexes, comme le
`.dockerignore` manquant ici. D'autres dans [les exemples](examples/examples.fr.md).

## ✦ Benchmark

<p align="center">
  <img src="assets/benchmark.svg" alt="Benchmark zero-g : -51 % de tokens de réponse avec /zero-g max, 100 % des infos requises conservées" width="760">
</p>

12 questions de développeur, 3 essais chacune, sur Claude Opus 5.5 via Claude Code.
Chaque réponse est vérifiée pour les infos qu'elle doit contenir (`git revert`,
`CREATE INDEX`, rotation de clé…) : plus court ne veut jamais dire faux.

- **`/zero-g max`** divise la longueur des réponses par deux et garde toutes les infos requises.
- **Le niveau standard** est à peu près aussi court qu'un simple « Be concise. » (−31 % contre −30 %).
  Ce qu'il apporte, c'est la forme : la prochaine action d'abord, des étapes numérotées, rien d'oublié.

### Est-ce qu'auto-model fait économiser ?

<p align="center">
  <img src="assets/auto-model.svg" alt="Benchmark auto-model : coût par conversation -52 % avec seulement des questions, +9 % quand on mélange questions et code" width="760">
</p>

Oui si tu poses surtout des questions, non si tu mélanges avec du code. Les
mêmes conversations, avec tous les messages sur Opus ou avec `/auto-model on` :

| Conversation de 10 messages | Tout sur Opus | auto-model | Coût | Temps | Vérifications réussies |
|---|---:|---:|---:|---:|---:|
| Questions seulement | 0,233 $ | 0,112 $ | **−52 %** | 26 s → 36 s | 50/50 des deux côtés |
| Questions et code | 0,320 $ | 0,349 $ | **+9 %** | 42 s → 50 s | 50/50 des deux côtés |

Chaque modèle a son propre cache : la première fois qu'il entre dans la
conversation, il doit tout relire. Avec du code, Sonnet et Opus paient tous les
deux ce prix d'entrée. Ce sont des conversations courtes sur un tout petit
projet : ce prix d'entrée y pèse plus que dans une longue.

Les réponses brutes et la méthode sont dans [bench/](bench/). Lance-le sur ton
propre modèle et tes propres tâches.

## ✦ Installation

**Claude Code**

```bash
claude plugin marketplace add astronaute-cloud/zero-g
claude plugin install zero-g@zero-g
```

**Tout agent qui lit les skills** (Codex, Gemini CLI, OpenCode…)

```bash
npx skills add astronaute-cloud/zero-g
```

<details>
<summary><b>Cursor, Copilot, Windsurf, ou un agent sans skills</b></summary>
<br>

Un fichier de règle par agent, qui pointe vers le skill. Mise en place dans
[integrations/](integrations/README.md).

</details>

<details>
<summary><b>Manuelle</b></summary>
<br>

Copie `skills/zero-g/` dans le dossier de skills de ton agent (Claude Code :
`~/.claude/skills/`).

</details>

Puis tape `/zero-g`. C'est tout.

## ✦ Commandes

| Commande | Ce qu'elle fait |
|---|---|
| `/zero-g` | Activé, niveau standard |
| `/zero-g lite` · `max` | Structure seulement · le plus dense |
| `/zero-g mission <idée ou fichier>` | Du cahier des charges à la production, 3 validations |
| `/zero-g review` | Relecture et contrôle sécurité de tes changements en cours, classés |
| `/zero-g fix <bug>` | Reproduit, trouve la cause, corrige, le prouve avec un test |
| `/auto-model on` | Ta session change de modèle toute seule, question par question |
| `/zero-g crew auto` | Chaque tâche sur le bon modèle (`auto`, `eco`, `max`, `off`) |
| `/zero-g park <idée>` | Met une idée de côté, tu restes sur ta tâche |
| `/zero-g parked` · `done #2` · `drop #2` | Voir, terminer ou abandonner les idées mises de côté |
| `/zero-g debrief` | Note où tu t'es arrêté et ta prochaine action |
| `/zero-g resume` | Reprend exactement là où tu t'étais arrêté |
| `/zero-g always max` | Activé à chaque session (`lite`, `standard`, `max`, `off`) |
| `/zero-g status` · `help` | Niveau et phase en cours · toutes les commandes |
| `/zero-g off` | Retour sur Terre |

## ✦ Missions

Donne-lui un cahier des charges (PRD, brief, spec, ticket) ou une idée en une
ligne. Il enchaîne 8 phases et s'arrête à 3 étapes où c'est toi qui décides.

| # | Phase | Ce qui se passe | Toi |
|:-:|---|---|---|
| 1 | **Intake** | Lit chaque page, liste les fonctionnalités, pose jusqu'à 5 questions avec ses réponses recommandées | `defaults` |
| 2 | **Spec** | Une spec par fonctionnalité, des critères vérifiables, chaque exigence suivie | 🟢 **go** |
| 3 | **Plan** | Plan de vol en petites tâches, chacune liée à ses critères, avec estimations | 🟢 **go** |
| 4 | **Build** | Tâche par tâche, avec tests et un commit par tâche | tu regardes |
| 5 | **Review** | Relit le diff par rapport à la spec, corrige les bloquants | |
| 6 | **Security** | Secrets, audit des dépendances, injections, auth, entrées | |
| 7 | **Verify** | Tous les tests, lint, types, build | |
| 8 | **Launch** | Checklist avant décollage, PR, changelog, plan de retour arrière | 🚀 **launch** |

À quoi ressemble une mission, en raccourci :

```text
Toi :   /zero-g mission docs/cahier-des-charges.pdf
Agent : Mission 1/8 · INTAKE · Boutique v2
        Fonctionnalités : 1. Export des commandes · M   2. Codes promo · M
        Questions ouvertes (réponds "defaults") : …
Toi :   defaults
Agent : Mission 2/8 · SPEC · 2 specs · exigences couvertes 14/14
        GO / NO-GO · spec
Toi :   go
Agent : Mission 3/8 · PLAN · 9 tâches · ~6 h · couvre 11/11 critères
        GO / NO-GO · plan
Toi :   fais le todo
Agent : tâche 1/9 · migration orders.exported_at … tâche 9/9
        Review · 1 bloquant corrigé · 2 à corriger
        Security · 1 élevé corrigé (contrôle de propriétaire manquant) · npm audit propre
        Verify · critères 11/11 · tests 64/64 · build ok
        LAUNCH · Boutique v2 · pré-vol 9/9 · réponds "launch" pour pousser
```

Tout est écrit dans `specs/` dans ton dépôt : les specs, les plans de vol avec
les rapports de relecture et de sécurité, et le journal de mission. La session
suivante, ou un collègue, sait ce qui a été promis, ce qui a été vérifié, et
comment revenir en arrière.

> [!IMPORTANT]
> Rien n'est poussé, fusionné ou déployé sans ton oui explicite, une étape à
> la fois. Jamais de force push. La relecture et la sécurité ne sont sautées
> que si tu le demandes, et c'est écrit dans la PR.

## ✦ Auto-model : tu demandes, il choisit le modèle

Tape `/auto-model on` une seule fois. Ensuite, pose tes questions normalement.
Un petit modèle trie chaque message, et ta session répond avec celui qui
convient :

| Tu écris | Il répond avec |
|---|---|
| « Merci ! C'est quoi la capitale du Japon ? » | **Haiku** |
| « Explique-moi ce que fait `calc.py` » | **Sonnet** |
| « Corrige le bug dans `add` et ajoute un test » | **Opus** |

- **Il reste activé** dans toutes tes sessions. `/auto-model off` te remet sur
  ton choix `/model`.
- **Tes propres choix :** `/auto-model question=opus quick=sonnet`.
- **Si une question devient une modification de code,** la suite de la réponse
  passe au modèle de code.
- **Dans une longue conversation, il s'efface.** Au-delà de 100 000 tokens, ton
  modèle habituel répond : un nouveau modèle devrait tout relire sans le cache.

Plugin Claude Code seulement, testé avec la version 2.1.345. Le tri ajoute une
petite requête Haiku par message, avec le début de ton message et du précédent.
Les réponses
prennent un peu plus de temps, et c'est moins cher seulement si tu poses surtout
des questions : voir le [benchmark](#-benchmark).

## ✦ Équipage : le bon modèle pour chaque tâche

Chercher dans un dépôt ne demande pas ton modèle le plus fort. Modifier un
paiement, si. `/zero-g crew auto` confie chaque travail à l'agent adapté :

| Rôle | Ce qu'il fait | Modèle |
|---|---|---|
| 🛰️ **scout** | Cherche, lit les logs, lance les tests | Haiku |
| 🔧 **builder** | Code une tâche prévue, avec ses tests | Sonnet, ou Opus si c'est risqué |
| 🔭 **inspector** | Relit le diff, contrôle la sécurité | Opus |

- **Le risque décide, pas la taille.** Connexion, paiements, données
  personnelles et migrations ont toujours le meilleur modèle, même en `eco`.
- **Il monte d'un cran.** Deux échecs sur un modèle : le suivant prend le
  relais, avec l'erreur et les pistes déjà écartées.
- **Le petit travail reste sur place.** Un agent démarre sans contexte, donc
  les petites modifications et les questions restent dans ta session.

Désactivé par défaut. Dans une mission, le plan montre l'équipage avant ton
go. L'équipage ne change jamais le modèle de ta session ; c'est
`/auto-model` qui le fait. Les trois agents viennent
avec le plugin Claude Code ; en installation manuelle, copie aussi `agents/`
dans `~/.claude/agents/`.

## ✦ Orbite : ne jamais perdre le fil

```text
> /zero-g park ajouter une limite de requêtes sur la route de connexion
  Mis de côté (#1). Retour à : corriger #3 avec une `ValueError` quand `qty < 1` …

> /zero-g debrief
  Noté dans specs/LOG.md · Ensuite : dans `total` (`api/orders.py`), lever `ValueError` quand `qty < 1` …
  La prochaine fois : /zero-g resume

(le lendemain, dans une nouvelle session)

> /zero-g resume
  Dernière session (2026-12-12) : les deux bloquants de la relecture sont corrigés. …
  Ensuite : confirmer que `total` doit refuser `qty < 1`, rien ne le vérifie aujourd'hui. …
  Mis de côté : 1 idée · `/zero-g parked` pour la voir
```

Du Markdown simple dans ton dépôt : `specs/LOG.md` et `specs/PARKED.md`.

## ✦ Toujours activé

`/zero-g always` enregistre ton niveau dans `~/.claude/zero-g`. Le hook de
démarrage du plugin active zero-g à chaque nouvelle session, et propose
`/zero-g resume` quand le projet a un journal de mission. Un fichier
`.claude/zero-g` dans un dépôt a la priorité pour ce projet (`off` marche aussi).

Sans le plugin, ajoute cette ligne à ton `CLAUDE.md` ou `AGENTS.md` :

```text
Use the zero-g skill at standard level in every session.
```

## ✦ Jamais raccourci

Les alertes de sécurité, les commandes destructrices (il demande d'abord), les
questions qu'il te pose, et tout ce qu'il écrit sur le disque : code,
commentaires, commits, docs, specs. Le code, les chemins, les nombres, les
messages d'erreur et les mots comme *pas* ou *seulement* ne sont jamais coupés.

## ✦ FAQ

<details>
<summary><b>C'est seulement pour le TDAH ?</b></summary>
<br>

Non. Il est conçu autour de la façon dont un lecteur facilement distrait lit un
texte, et ça aide toute personne qui lit les réponses d'un agent entre deux
autres tâches.

</details>

<details>
<summary><b>Est-ce que chaque tâche devient une mission ?</b></summary>
<br>

Non. Les questions et les petites modifications passent directement, les bugs
vont dans `/zero-g fix`. Il ne propose une mission que pour les fonctionnalités
qui touchent 3 fichiers ou plus, ou dont le besoin est flou.

</details>

<details>
<summary><b>Ça marche en dehors de Claude Code ?</b></summary>
<br>

Oui. Tout agent qui lit les skills l'obtient avec `npx skills add`. Cursor,
Copilot, Windsurf et les agents qui lisent `AGENTS.md` ou `GEMINI.md` ont un
fichier de règle dans [integrations/](integrations/README.md). Le mode
« toujours activé » ne marche qu'avec Claude Code.

</details>

<details>
<summary><b>Les réponses ne vont-elles pas être trop courtes pour être utiles ?</b></summary>
<br>

Demande « explique » ou « détaille » et il répond en entier pour cette réponse.
Les alertes de sécurité et les questions qu'il te pose sont toujours en phrases
complètes. Le benchmark vérifie que les infos requises survivent à la coupe.

</details>

<details>
<summary><b>Il répond en français ?</b></summary>
<br>

Oui. Il répond dans la langue dans laquelle tu écris, et comprend « go »,
« fais le todo » ou « à demain » comme leurs équivalents anglais.

</details>

<br>

<div align="center">

Si zero-g t'économise des tokens ou t'aide à rester concentré, une ⭐ aide les autres à le trouver.

MIT © [astronaute-cloud](https://github.com/astronaute-cloud)

</div>
