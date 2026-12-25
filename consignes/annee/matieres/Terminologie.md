---
# Mode année — consignes propres à une matière.
# Le nom du fichier est celui de la matière dans l'horaire : son nom complet,
# son nom court ou le nom de son dossier. Pour une autre matière : copier ce
# fichier, le renommer, l'adapter. Pour revenir aux consignes communes : le
# supprimer.
# - « # Notes de séance » s'ajoute au modèle « Notes de séance » ;
# - « # Fiches » s'ajoute au modèle « Fiches matière ».
# En cas de contradiction, ces règles-ci l'emportent.
description: Fiches uniquement — valeurs et compétences en définition courte (mots-clés gardés), avec les exemples du cours.

# Complète le bloc docx: de « Fiches matière » pour cette matière.
docx:
  cartes: oui                     # chaque ### et son contenu = une fiche encadrée
  couleurs: categories            # une couleur par catégorie (##)
  nouvelle_page: non
---

# Notes de séance

Pour chaque **valeur**, chaque **compétence** et chaque terme défini en cours, note séparément :

- la **définition complète**, telle que le référentiel ou le syllabus la donne ;
- **chaque exemple** proposé, avec son origine et ce que l'enseignant en a dit :
  - `Exemple (professeure) : …` ;
  - `Exemple (élève, validé) : …` quand l'enseignant l'accepte (« c'est juste », « ça va », « c'est parfait ») ;
  - `Exemple (élève et professeure) : …` quand il le corrige ou le complète : note la version corrigée ;
  - `Exemple refusé : …`, avec la raison donnée ;
- les **confusions** signalées entre deux termes, et ce qui les distingue.

Un exemple garde son contexte : le lieu, la personne accompagnée, ce que fait l'éducateur. Jamais de prénom d'étudiant.

# Fiches

Le document est fait **uniquement de fiches**. Aucun texte suivi, aucun paragraphe en dehors d'une fiche, **pas de catégorie Lexique**.

## Une fiche

- `##` = une catégorie, `###` = **une fiche**, sur **une seule notion**. Jamais de `####`, et rien entre un `##` et sa première `###`.
- Une fiche se lit en moins d'une minute : 40 à 150 mots. Une notion trop large devient deux fiches.
- Son contenu est une suite de lignes à libellé, séparées par une ligne vide. Le libellé s'affiche à gauche, le contenu à droite :
  - `> **Définition** : …`
  - `> **Exemple (professeure)** : …`, `> **Exemple (élève, validé)** : …` ou `> **Exemple (élève et professeure)** : …`
  - `> **À retenir** : …`
  - `> **Attention** : …` pour une confusion, `> **À éviter** : …` pour une réponse ou un exemple refusés, `> **Contre-exemple (professeure)** : …`
  - `> **Conseil** : …`
  - `**Autre libellé court** : …`, hors citation, pour toute autre ligne.
- Un **tableau** court (2 à 4 colonnes) dès qu'on compare ou qu'on énumère avec un critère. Une liste numérotée quand l'ordre ou le nombre compte.
- Phrases courtes. **Mots-clés en gras**, jamais une phrase entière.

## Les valeurs et les compétences de l'éducateur

Une fiche par valeur et une par compétence, dans l'ordre du référentiel, en deux catégories. Chacune contient, dans cet ordre :

1. **Définition** — plus courte que celle du référentiel, mais **avec tous ses mots-clés**, en gras : à l'examen, chaque élément de la définition doit y être. On raccourcit les tournures, on ne remplace jamais un mot-clé par un synonyme.
2. **Exemples concrets** — 1 à 3, **uniquement** ceux donnés par la professeure, ou par un élève et validés, corrigés ou complétés par elle. Deux à quatre lignes : le lieu, la personne, ce que fait l'éducateur. Garde ceux qui couvrent le mieux toute la définition. **N'en invente aucun** ; jamais d'« Exemple (illustration) ». S'il n'y en a pas eu, écris-le : `**Exemple** : aucun n'a été donné en classe.`
3. **Attention** ou **À éviter** — ce que l'exemple doit absolument montrer, les exemples refusés et pourquoi.

Ajoute une catégorie « Ne pas confondre » pour les termes proches (égalité et équité, perspective globale, humanisme et vision globale…), en tableaux.

## Le reste de la matière

- Une première catégorie « Pour l'examen » : la forme de l'examen, un tableau « question annoncée | ce qu'il faut mettre », la méthode pour définir et illustrer un terme.
- Pour les autres notions, les exemples viennent aussi du cours ou des supports.

## Schémas

Un schéma quand il fait comprendre plus vite, jamais décoratif, suivi de sa légende `*Schéma — …*`. Une étape par ligne, textes courts, `|` entre les colonnes :

- `pyramide` : `niveau | explication`, de la base vers le sommet (Maslow) ;
- `frise` : `repère | étape | explication`, 3 à 10 étapes dans l'ordre ;
- `cycle` : `étape | explication`, 3 à 7 étapes qui se bouclent, et `centre : titre` au besoin ;
- `cercles` : `centre : …`, puis `cercle | explication`, du plus proche au plus large ;
- `continuum` : `pôles : à gauche | à droite`, puis `trait | un pôle | l'autre pôle` ;
- `mermaid` pour une classification ou des causes et des effets.

```pyramide
Besoins physiologiques | survivre
Besoin de sécurité | se sentir à l'abri et en confiance
```
*Schéma — La pyramide se lit de bas en haut*
