<div align="center">

<img src="assets/banner.svg" alt="zero-g : l'apesanteur pour ton agent de code" width="100%">

<p>
  <a href="LICENSE"><img alt="Licence MIT" src="https://img.shields.io/badge/license-MIT-58a6ff?style=flat-square"></a>
  <img alt="version 1.2.1" src="https://img.shields.io/badge/version-1.2.1-58a6ff?style=flat-square">
  <a href="#-démarrer"><img alt="Plugin Claude Code" src="https://img.shields.io/badge/Claude%20Code-plugin-d97757?style=flat-square"></a>
  <a href="integrations/"><img alt="Cursor, Codex, Gemini, Copilot, Windsurf" src="https://img.shields.io/badge/also-Cursor%20%C2%B7%20Codex%20%C2%B7%20Gemini%20%C2%B7%20Copilot-30363d?style=flat-square"></a>
</p>

[English](README.md) · **Français**

### Des réponses plus courtes. Le bon modèle à chaque étape. Des fonctionnalités livrées avec ton accord.

zero-g est un plugin gratuit pour Claude Code, et un skill pour les autres agents de code.<br>
Tape `/zero-g`, puis travaille comme d'habitude.

[**Démarrer**](#-démarrer) · [**Avant / après**](#-avant--après) · [**Le bon modèle**](#-le-bon-modèle-à-chaque-étape) · [**Missions**](#-missions) · [**Commandes**](#-toutes-les-commandes) · [**Benchmark**](#-benchmark)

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

**3. Tape `/zero-g`**, puis demande ce dont tu as besoin :

```text
> /zero-g
  Zero-g activé, niveau standard. On travaille sur quoi ?
```

Il reste activé jusqu'à `/zero-g off`. Il répond dans ta langue. Tu utilises un
autre agent ? [Codex, Gemini, Cursor, Copilot…](#-autres-agents)

## ✦ Tu veux faire quoi ?

| Tu veux… | Tape |
|---|---|
| Des réponses courtes et claires | `/zero-g` |
| Vérifier tes changements avant un commit | `/zero-g review` |
| Corriger un bug, avec un test qui le prouve | `/zero-g fix <ton bug>` |
| Créer une fonctionnalité à partir d'une idée ou d'un document | `/zero-g mission <idée ou fichier>` |
| Que le modèle change à chaque message | `/auto-model on` |
| Donner chaque tâche d'une mission au bon modèle | `/zero-g crew auto` |
| Arrêter ce soir, reprendre demain | `/zero-g debrief`, puis `/zero-g resume` |

Chacune avec une vraie réponse : **[les exemples](examples/examples.fr.md)**.

## ✦ Avant / après

**Tu demandes :** *« Mon build Docker réinstalle tous les paquets pip à chaque fois
que je change une ligne de code. Pourquoi ? »*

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

#### ❌ Sans zero-g : 199 mots

<details>
<summary>Voir la réponse longue</summary>
<br>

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

</details>

Même correction, et la première ligne est l'action. `/zero-g max` répond en 56
mots. Ce sont de vraies réponses de Claude Opus 5.5, traduites de l'anglais (les
mots sont comptés en anglais). Les plus courtes peuvent laisser tomber une
remarque : ici, le `.dockerignore` manquant.

## ✦ Le bon modèle à chaque étape

Une petite question n'a pas besoin de ton modèle le plus fort. Un changement sur
les paiements, si. zero-g a deux interrupteurs. Les deux sont éteints tant que tu
ne les actives pas, et ils marchent ensemble.

| | `/auto-model on` | `/zero-g crew auto` |
|---|---|---|
| **Ce qui change** | Le modèle de ta session | Qui fait la tâche : un agent avec son propre modèle |
| **Quand** | À chaque message que tu envoies | À chaque étape d'une mission, ou pour une grosse tâche |
| **Utile pour** | Tous les jours | Les longues missions, les grosses recherches |

### Selon ton besoin : `/auto-model on`

```text
> /auto-model on
  auto-model on · quick haiku · question sonnet · code opus
```

| Tu demandes | Il répond avec |
|---|---|
| « C'est quoi la capitale du Canada ? » | **Haiku** |
| « Explique ce que fait `calc.py` » | **Sonnet** |
| « Corrige le bug dans `add` et ajoute un test » | **Opus** |
| « go », « oui », « defaults » | Le même que pour le message d'avant |

- Si une question finit en modification de code, la suite passe sur Opus.
- Choisis toi-même : `/auto-model question=opus quick=sonnet`.
- Au-delà de 100 000 tokens de conversation, il s'efface et ton modèle habituel répond.
- Il reste activé dans toutes tes sessions jusqu'à `/auto-model off`.

### Selon l'étape : `/zero-g crew auto`

| Étape | Qui | Modèle |
|---|---|---|
| Lecture du besoin, spec, plan | Ta session | Le tien, ou Opus avec `/auto-model on` |
| Chercher dans le code, lire les logs, lancer de longs tests | 🛰️ scout | **Haiku** |
| Coder une petite tâche (environ 20 lignes) | Ta session | Le tien, ou Opus avec `/auto-model on` |
| Coder une tâche plus grosse | 🔧 builder | **Sonnet** |
| Coder une tâche risquée : paiement, connexion, données personnelles, migration | 🔧 builder | **Opus** |
| Relecture et sécurité | 🔭 inspector | **Opus** |

- C'est le risque qui décide, pas la taille. `/zero-g crew eco` dépense moins, `max` prend des modèles plus forts.
- Après deux échecs, la consigne est de passer au modèle au-dessus.
- Dans une mission, le plan montre qui fait quoi avant ton go.

Les deux sont pour Claude Code (testé avec la version 2.1.345). **Ils ne
font pas toujours économiser :** [voir les chiffres](#est-ce-quauto-model-fait-économiser-).

## ✦ Missions

Donne-lui une idée ou un cahier des charges. Il travaille en 8 étapes et attend
ton accord à 3 d'entre elles.

| Étape | Ce qui se passe | Tu dis |
|---|---|---|
| 1. Intake | Lit tout, pose 5 questions maximum avec des réponses proposées | `defaults` |
| 2. Spec | Écrit ce que « fini » veut dire, sous forme de critères | 🟢 `go` |
| 3. Plan | Découpe le travail en petites tâches, avec les durées | 🟢 `go` |
| 4. Build | Une tâche à la fois, avec ses tests | |
| 5. Review | Compare le code à la spec, corrige les bloquants | |
| 6. Security | Secrets, dépendances, connexion et données reçues | |
| 7. Verify | Tous les tests, lint, types, build | |
| 8. Launch | Liste de contrôle, pull request, changelog, plan de retour arrière | 🚀 `launch` |

Une vraie mission, raccourcie et traduite :

```text
> /zero-g mission ajoute des codes promo à total() : WELCOME10 enlève 10 %, VIP25 enlève 25 % …
  Mission 1/8 · INTAKE · Codes promo
  Questions ouvertes (réponds "defaults" pour accepter mes choix) …

> defaults
  Mission 2/8 · SPEC · Codes promo
  GO / NO-GO · spec
    [ ] total([10, 20], "WELCOME10") renvoie 27.0
    [ ] total([10, 20], "BOGUS") renvoie 30, sans erreur …

> go
  Mission 3/8 · PLAN · Codes promo
  GO / NO-GO · plan
  1 tâche + relecture, sécurité, vérification, lancement · ~15 min · couvre 7/7 critères …

> go, fais-le
  Mission 4/8 · BUILD · Codes promo …
  Mission 5/8 · REVIEW · 0 bloquant · 2 à corriger …
  Mission 6/8 · SECURITY · 0 corrigé · 0 ouvert …
```

Les specs, les plans et les rapports restent dans `specs/`, dans ton projet.

> [!IMPORTANT]
> Rien n'est poussé, fusionné ou déployé sans ton oui clair.

## ✦ Ne jamais perdre le fil

```text
> /zero-g park ajouter une limite de requêtes sur la route de connexion
  Mis de côté (#1). Retour à : corriger #3 …

> /zero-g debrief
  Noté dans specs/LOG.md · Ensuite : dans `total` (`api/orders.py`), lever `ValueError` quand `qty < 1` …

(le lendemain, dans une nouvelle session)

> /zero-g resume
  Dernière session (2026-12-12) : les deux bloquants de la relecture sont corrigés. …
  Mis de côté : 1 idée · `/zero-g parked` pour la voir
```

## ✦ Toutes les commandes

| Commande | Ce qu'elle fait |
|---|---|
| `/zero-g` · `lite` · `max` | Activé · structure seulement · réponses les plus courtes |
| `/zero-g review` | Relecture et sécurité de tes changements |
| `/zero-g fix <bug>` | Trouve la cause, corrige, le prouve avec un test |
| `/zero-g mission <idée ou fichier>` | De l'idée à la production |
| `/zero-g crew auto` · `eco` · `max` · `off` | Le bon modèle pour chaque tâche |
| `/auto-model on` · `off` | Le bon modèle pour chaque message |
| `/zero-g park <idée>` · `parked` | Met une idée de côté · les affiche |
| `/zero-g done #2` · `drop #2` | Ferme une idée · l'abandonne |
| `/zero-g debrief` · `resume` | Note où tu t'arrêtes · reprend à cet endroit |
| `/zero-g always` · `always max` · `always off` | Activé tout seul dans chaque session |
| `/zero-g status` · `help` | Où tu en es · toutes les commandes |
| `/zero-g off` | Arrêté |

## ✦ Benchmark

<p align="center">
  <img src="assets/benchmark.svg" alt="Benchmark zero-g : -51 % de tokens de réponse avec /zero-g max, 100 % des infos requises conservées" width="760">
</p>

12 questions de développeur, 3 essais chacune, sur Claude Opus 5.5.

- **`/zero-g max`** : des réponses 51 % plus courtes, toutes les infos requises gardées.
- **`/zero-g`** : 31 % plus courtes. Un simple « Be concise. » fait à peu près pareil (30 %).
  Ce que zero-g ajoute, c'est l'ordre : l'action d'abord, puis les étapes.

### Est-ce qu'auto-model fait économiser ?

<p align="center">
  <img src="assets/auto-model.svg" alt="Benchmark auto-model : coût par conversation -52 % avec seulement des questions, +9 % quand on mélange questions et code" width="760">
</p>

Oui si tu poses surtout des questions, non si tu mélanges avec du code.

| Conversation de 10 messages | Tout sur Opus | auto-model | Coût | Temps |
|---|---:|---:|---:|---:|
| Questions seulement | 0,233 $ | 0,112 $ | **−52 %** | 26 s → 36 s |
| Questions et code | 0,320 $ | 0,349 $ | **+9 %** | 42 s → 50 s |

Les 200 réponses ont passé leur vérification. Avec du code, le coût monte parce
que chaque modèle relit la conversation quand il arrive. C'étaient des
conversations courtes sur un tout petit projet. Les économies de `crew` ne sont
pas mesurées.

Méthode et réponses brutes : [bench/](bench/).

## ✦ Autres agents

**Codex, Gemini CLI, OpenCode**, et tout agent qui lit les skills :

```bash
npx skills add astronaute-cloud/zero-g
```

**Cursor, Copilot, Windsurf :** un fichier à copier, voir [integrations/](integrations/README.md).

**À la main :** copie `skills/zero-g/` dans `~/.claude/skills/`, et `agents/` dans
`~/.claude/agents/` pour l'équipage.

`/auto-model` et `/zero-g always` demandent le plugin Claude Code.

## ✦ FAQ

<details>
<summary><b>Comment le mettre à jour ?</b></summary>
<br>

```bash
claude plugin marketplace update zero-g
claude plugin update zero-g@zero-g
```

Puis relance Claude Code.

</details>

<details>
<summary><b>Les réponses seront-elles trop courtes ?</b></summary>
<br>

Demande « explique » et tu as la réponse complète. Le code, les chemins, les
nombres et les messages d'erreur ne sont jamais coupés. Les alertes de sécurité
et les questions qu'il te pose restent en phrases complètes.

</details>

<details>
<summary><b>Est-ce que chaque tâche devient une mission ?</b></summary>
<br>

Non. Les questions et les petites modifications passent directement. Il propose
une mission seulement pour une fonctionnalité qui touche 3 fichiers ou plus, ou
quand le besoin n'est pas clair.

</details>

<details>
<summary><b>Je peux l'activer pour un seul projet ?</b></summary>
<br>

Oui. Mets `standard`, `lite`, `max` ou `off` dans un fichier `.claude/zero-g`
dans ce projet. Il passe avant ton réglage personnel.

</details>

<br>

<div align="center">

Si zero-g t'aide, une ⭐ aide les autres à le trouver.

MIT © [astronaute-cloud](https://github.com/astronaute-cloud)

</div>
