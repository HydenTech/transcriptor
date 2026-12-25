---
# Mode année — consignes propres à une matière.
# Le nom du fichier est celui de la matière dans l'horaire : son nom complet,
# son nom court ou le nom de son dossier. Pour une autre matière : copier ce
# fichier, le renommer, l'adapter. Pour revenir aux consignes communes : le
# supprimer.
# - « # Notes de séance » s'ajoute au modèle « Notes de séance » ;
# - « # Fiches » s'ajoute au modèle « Fiches matière ».
# En cas de contradiction, ces règles-ci l'emportent.
description: Fiches uniquement — une notion par fiche, avec des schémas (systèmes, stades, cycles, traits).

# Complète le bloc docx: de « Fiches matière » pour cette matière.
docx:
  cartes: oui                     # chaque ### et son contenu = une fiche encadrée
  couleurs: categories            # une couleur par catégorie (##)
  nouvelle_page: non
---

# Notes de séance

- Décris chaque **schéma** montré ou dessiné : ses éléments, leur ordre, ce qui relie quoi, l'exemple placé à chaque niveau.
- Pour un **cas pratique** corrigé en classe : la situation, puis la réponse retenue, système par système ou notion par notion, et les pistes d'action.
- Garde l'origine des exemples : cours ou support.

# Fiches

Le document est fait **uniquement de fiches**. Aucun texte suivi, aucun paragraphe en dehors d'une fiche, **pas de catégorie Lexique**.

## Une fiche

- `##` = une catégorie, `###` = **une fiche**, sur **une seule notion** (un auteur, un stade, un système, un concept). Jamais de `####`, et rien entre un `##` et sa première `###`.
- Une fiche se lit en une minute : 40 à 180 mots, tableau ou schéma compris. Une notion trop large devient deux fiches.
- Son contenu est une suite de lignes à libellé, séparées par une ligne vide. Le libellé s'affiche à gauche, le contenu à droite :
  - `> **Définition** : …` d'abord, courte, avec les mots-clés du cours ;
  - `> **Exemple** : …` pour un exemple du cours, `> **Exemple (support)** : …` pour un exemple du support. **N'en invente aucun** ; jamais d'« Exemple (illustration) » ;
  - `> **À retenir** : …`, `> **Attention** : …` pour une confusion, `> **À éviter** : …` pour une réponse refusée, `> **Conseil** : …` ;
  - `**Autre libellé court** : …`, hors citation, pour toute autre ligne (« Question », « Pistes pour l'éducateur »…).
- Un **tableau** court (2 à 4 colonnes) dès qu'on compare des styles, des stades ou des auteurs.
- Phrases courtes. **Mots-clés en gras**, jamais une phrase entière.
- Première catégorie « Pour l'évaluation » : la forme (vignette clinique), un tableau « question possible | ce qu'il faut mettre », la façon de répondre par hypothèses.

## Schémas

N'hésite pas : un schéma dès qu'une notion a des **niveaux**, des **étapes**, un **cycle**, des **pôles** ou des **liens**. Il se place dans la fiche, après la définition, suivi de sa légende `*Schéma — …*`. Une ligne par élément, textes courts, `|` entre les colonnes :

- `cercles` pour des systèmes emboîtés, du plus proche au plus large ;
- `frise` pour des stades ou des étapes dans l'ordre : `âge ou numéro | nom | explication`, 3 à 10 étapes (Piaget, Freud, Erikson, Situation étrange, démarche de l'éducateur) ;
- `cycle` pour des étapes qui se bouclent : `étape | explication`, 3 à 7 étapes, et `centre : titre` au besoin ;
- `continuum` pour des traits entre deux pôles : `pôles : à gauche | à droite`, puis `trait | un pôle | l'autre pôle` ;
- `pyramide` pour des niveaux superposés, de la base vers le sommet : `niveau | explication` ;
- `mermaid` (`flowchart LR` ou `TD`) pour une classification ou des causes et des effets.

Les **systèmes de Bronfenbrenner** ont leur propre catégorie : une vue d'ensemble en `cercles`, une fiche par système (définition, question à se poser, exemples), puis chaque cas corrigé en classe, lui aussi en `cercles`.

```cercles
centre : La personne | son âge, sa santé, son tempérament
Microsystème | son environnement **direct** : famille, école, pairs
Mésosystème | les **liens** entre ces milieux
Exosystème | ce qui l'influence **sans qu'elle y participe** : travail des parents
Macrosystème | la **société** : culture, valeurs, économie
temps : Chronosystème | l'âge, les événements de vie, l'époque
```
*Schéma — Du plus proche au plus large*

```frise
0-2 ans | Sensori-moteur | connaît le monde par les **sens** et les **actions**
2-7 ans | Préopératoire | pensée **symbolique**, langage
```
*Schéma — Les stades de Piaget*
