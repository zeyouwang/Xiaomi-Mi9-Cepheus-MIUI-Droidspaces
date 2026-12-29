# Portée des licences

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)

Ce dépôt réunit des travaux de plusieurs origines. Vérifiez la provenance de chaque fichier. Les autorisations ci-dessous s’appliquent **uniquement aux contributions originales que zeyouwang est en droit de placer sous licence**. Le code d’autres projets, les marques, les micrologiciels, les données et les autres œuvres de tiers conservent leurs conditions respectives.

## Outils et documentation originaux

| Périmètre | Licence |
| --- | --- |
| Script original indépendant `build.sh` à la racine, programmes et scripts originaux sous `tools/`, outils et exemples originaux indépendants sous `source/scripts/`, `source/deploy/` et `source/tests/` | [MIT](../../../LICENSES/MIT.txt) · Copyright (c) 2026 zeyouwang |
| Textes et schémas originaux des présentations du projet et de leurs traductions, guides, notes de terrain, rapports de validation, consignes de maintenance et de contribution | [CC BY 4.0](../../../LICENSES/CC-BY-4.0.txt) · © 2026 zeyouwang |

Les exemples de code originaux et indépendants de la documentation sont également sous MIT. Conservez la mention de droit d’auteur et l’autorisation. Pour réutiliser la documentation, créditez l’auteur, ajoutez des liens vers l’original et la licence, indiquez vos modifications et conservez les mentions applicables. Une traduction d’extraits pourrait porter la mention « zeyouwang, [Debian sur le Mi 9](../README.fr.md), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), traduction d’extraits choisis. » Décrivez les modifications que vous avez effectivement réalisées.

## Noyau et œuvres de tiers

- Le [noyau Linux](../../../source/kernel/COPYING) dans son ensemble relève de GPL-2.0-only. Les conditions et exceptions propres à chaque fichier, les pilotes WLAN, les portages et les [correctifs](../../../source/patches/series) gardent leurs dispositions applicables. Ils ne font pas partie des outils indépendants sous MIT.
- L’[inventaire des sources](SOURCES.md), la [licence AVB](../../../source/third_party/avb/LICENSE) et les [mentions des dépendances de l’installateur](../../../tools/magisk/licenses/) préservent les informations d’origine. Les paquets tiers, bibliothèques statiques, extraits ou adaptations de code tiers, textes de licence et citations sont exclus du tableau ci-dessus.
- Consultez l’[examen avant publication](REVIEW.md) pour les micrologiciels du matériel et certains en-têtes de pilotes. La disponibilité d’un fichier dans le projet d’origine ne donne pas au mainteneur le droit de changer sa licence. Les applications et images système externes sont fournies par leurs projets respectifs.
- Ces dispositions s’appliquent également aux contributions originales ci-dessus distribuées dans `v1.0.0-rc1`. Les archives, manifestes et étiquettes d’origine sont conservés pour préserver la cohérence des empreintes. Une mention de licence en attente décrit la situation lors de la création de RC1. Joignez les licences et mentions applicables en cas de redistribution.

---

Suite · [Contribuer au projet](CONTRIBUTING.md)

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)
