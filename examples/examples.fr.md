# Exemples

[English](examples.md) · **Français**

Chaque bloc montre ce que tu tapes (`>`) et ce que tu reçois. Ce sont de vraies
réponses de Claude Opus 5.5 dans Claude Code, sur un petit projet de boutique en
Python. Les exemples 1 à 5 et 7 sont traduits de l'anglais. `…` marque une coupe.

## 1. Lancer

Dans ton terminal, va dans ton projet et ouvre Claude Code :

```bash
cd shop
claude
```

Puis, dans Claude Code :

```text
> /zero-g
  Zero-g activé, niveau standard. On travaille sur quoi ?
```

Il reste activé pendant toute la session. `/zero-g off` l'arrête.

## 2. Poser une question

**Tu tapes :** `Mon build Docker réinstalle tous les paquets pip à chaque fois que je change une ligne de code. Pourquoi ?`

**Sans zero-g** (199 mots en anglais)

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

**Avec `/zero-g`** (119 mots en anglais)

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

**Avec `/zero-g max`** (56 mots en anglais)

> `COPY . .` vient sûrement avant `pip install` dans ton Dockerfile. Chaque
> changement de code invalide cette couche et toutes les suivantes, installation
> comprise.
>
> Correction : copie d'abord seulement les dépendances.
>
> ```dockerfile
> COPY requirements.txt .
> RUN pip install -r requirements.txt
> COPY . .
> ```
>
> `pip install` n'est alors relancé que si `requirements.txt` ou une couche
> précédente change.

## 3. Corriger un bug

**Tu tapes :** `/zero-g fix parse_discount("12.5%") plante`

> Cause : `api/discounts.py:3` utilise `int()`, qui refuse le texte `12.5`.
>
> ```diff
>  def parse_discount(text):
>      """'10%' -> 0.10"""
> -    return int(text.strip("%")) / 100
> +    return float(text.strip("%")) / 100
> ```
>
> Preuve : le test échouait avant · il passe maintenant · suite 4/4
>
> Les tests sont dans `tests/test_discounts.py`. Rien n'est commité. …

## 4. Relire tes changements

**Tu tapes :** `/zero-g review`

> Review · changements non commités (`api/orders.py`, …) · 2 bloquants · 3 à corriger · 1 détail
>
> 1. critique · `api/orders.py:10` · La vérification du propriétaire a été
>    retirée : n'importe qui peut lire n'importe quelle commande en changeant
>    l'id. … · Remettre la vérification de `user_id` et
>    `raise PermissionError("not your order")`.
> 2. bloquant · `api/orders.py:14` · Au-dessus de 99, `qty` est ignoré :
>    `total([10], 99)` donne 990, `total([10], 100)` donne 10. · Retirer la
>    branche `if qty > 99`. …
> 3. à corriger · `api/orders.py:13` · `qty` peut être nul ou négatif :
>    `total([10], -1)` renvoie -10. · Lever `ValueError` quand `qty < 1`.
>
> …
>
> Corriger les bloquants ? (oui / numéros / non)

**Tu tapes :** `oui`

> Les deux bloquants sont corrigés dans `api/orders.py`, non commités.
>
> - **#1 :** `get_order` vérifie de nouveau le propriétaire. `get_order(1, 9)` lève `PermissionError`.
> - **#2 :** la branche `qty > 99` a disparu. `total([10], 100)` renvoie 1000.
>
> Preuve : 2 nouveaux tests dans `tests/test_orders.py` échouaient avant · passent maintenant · suite 6/6. …

Rien ne change tant que tu n'as pas répondu. `1 3` corrige seulement ces deux-là.

## 5. Arrêter ce soir, reprendre demain

```text
> /zero-g park ajouter une limite de requêtes sur la route de connexion
  Mis de côté (#1). Retour à : corriger #3 avec une `ValueError` quand `qty < 1` …

> /zero-g debrief
  Noté dans specs/LOG.md · Ensuite : dans `total` (`api/orders.py`), lever `ValueError` quand `qty < 1` …
  La prochaine fois : /zero-g resume
```

Dans une nouvelle session :

```text
> /zero-g resume
  Dernière session (2026-12-12) : les deux bloquants sont corrigés. `get_order` vérifie le propriétaire, …
  Ensuite : confirmer que `total` doit refuser `qty < 1`, rien ne le vérifie aujourd'hui. …
  Mis de côté : 1 idée · `/zero-g parked` pour la voir
```

## 6. Le laisser choisir le modèle

Plugin Claude Code seulement. Tape-le une fois, puis pose tes questions
normalement. Le modèle entre crochets est celui qui a répondu ; on l'a ajouté ici.

```text
> /auto-model on
  auto-model on · quick haiku · question sonnet · code opus

> Salut ! Comment on dit merci en japonais ? Une ligne.
  [haiku]   ありがとう (arigatō, familier) ou ありがとうございます (arigatō gozaimasu, poli).

> Explique en 2 phrases ce que fait calc.py, sans rien changer.
  [sonnet]  calc.py définit une seule fonction, add(a, b), … Elle renvoie pourtant a - b, … ce qui ressemble à un bug.

> Corrige le bug dans add et ajoute un petit test.
  [opus]    J'ai corrigé add : elle renvoie maintenant a + b au lieu de a - b (calc.py:2). …

> /auto-model off
  auto-model off · every prompt uses your /model choice
```

## 7. Créer une fonctionnalité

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

Chaque étape attend ton accord jusqu'à la validation du plan. Rien n'a été poussé.

Avec `/auto-model on` et `/zero-g crew auto`, cette mission a tourné sur Opus, et
la relecture est partie sur un autre agent Opus. Le changement était petit, donc
pas besoin d'un agent Sonnet pour coder : le plan le disait avant de commencer.
