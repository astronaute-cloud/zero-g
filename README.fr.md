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

[**Installation**](#-installation) · [**Commandes**](#-commandes) · [**Missions**](#-missions) · [**Benchmark**](#-benchmark)

</div>

<br>

<p align="center">
  <img src="assets/demo.svg" alt="/zero-g review dans un terminal : quatre problèmes classés, trois corrigés, rien de poussé" width="740">
</p>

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

#### ❌ Avant : 229 mots

> Merci de partager ça ! Le cache de build Docker peut vraiment être déroutant,
> alors voyons ensemble ce qui se passe ici.
>
> Quand Docker construit une image, il traite ton Dockerfile instruction par
> instruction, et chaque instruction crée une couche. Docker met ces couches en
> cache pour pouvoir les réutiliser aux builds suivants. Mais il y a une règle
> importante : si une couche change, toutes les couches qui viennent après
> doivent aussi être reconstruites.
>
> Dans ton Dockerfile, tu as `COPY . .` avant
> `RUN pip install -r requirements.txt`. Cela veut dire que dès que tu modifies
> un fichier de ton projet, même une seule ligne de code, la couche `COPY . .`
> change. Et comme l'installation vient après, Docker doit relancer
> `pip install` depuis zéro.
>
> La bonne nouvelle, c'est que c'est facile à corriger ! L'approche habituelle
> est de copier d'abord uniquement ton fichier de dépendances, de les installer,
> puis de copier le reste de ton code. Ainsi, la couche des dépendances n'est
> reconstruite que si `requirements.txt` change vraiment.
>
> Voici à quoi ça pourrait ressembler :
>
> ```dockerfile
> COPY requirements.txt .
> RUN pip install -r requirements.txt
> COPY . .
> ```
>
> Après ce changement, tes builds devraient être beaucoup plus rapides quand tu
> ne modifies que le code de ton application.
>
> J'espère que ça t'aide ! N'hésite pas si tu as d'autres questions sur Docker
> ou si quelque chose n'est pas clair.

#### ✅ Après `/zero-g` : 49 mots

> Place `COPY . .` après l'étape d'installation dans ton `Dockerfile`. Pour
> l'instant, chaque modification du code invalide la couche `pip install`.
>
> 1. `COPY requirements.txt .`
> 2. `RUN pip install -r requirements.txt`
> 3. `COPY . .`
>
> ~2 min. Ensuite : lance `docker build .` deux fois et vérifie que le second affiche `CACHED`.

Même correction, mêmes infos. Presque cinq fois plus court, et la première ligne est l'action.
(Nombre de mots mesuré sur la version anglaise.)

D'autres exemples côte à côte dans [examples/](examples/before-after.md).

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
Toi :   /zero-g park ajouter une limite de requêtes sur la route de connexion
Agent : Mis de côté (#3). Retour à : tests de l'export des commandes.

Toi :   fini pour aujourd'hui
Agent : Un debrief avant de partir ?
Toi :   /zero-g debrief
Agent : Noté dans specs/LOG.md · Prochaine action : lancer `npm test -- export.test.ts`
        La prochaine fois : /zero-g resume

(le lendemain matin)
Toi :   /zero-g resume
Agent : Dernière session (2026-12-05) : l'export CSV marche pour 10k commandes
        Où : Mission 7/8 · VERIFY · critères 2/3
        Prochaine action : lancer `npm test -- export.test.ts`, corriger l'erreur de format de date
        Mises de côté : 3 idées · /zero-g parked pour les voir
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
