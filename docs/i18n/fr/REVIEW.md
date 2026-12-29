# Examen avant publication de RC1

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)

[Accueil en français](../README.fr.md) · [Recompilation et simulation](STATUS.md) · [Reconstitution à partir des sources d’origine](RECONSTRUCT.md) · [Portée des licences](LICENSE.md)

**29 décembre 2026 — Garder le dépôt complet et les pièces jointes précompilées privés en attendant l’examen des conditions de redistribution.** Envisager une distribution de correctifs et d’outils sans les arbres complets d’origine ni le noyau compilé. Décider séparément de l’ouverture des sources et de la qualification de l’installateur comme stable. La préparation ou la traduction des guides ne demande aucune écriture sur les partitions.

## Constats et prochaines étapes

| Domaine | Vérifications effectuées | Avant publication |
| --- | --- | --- |
| Outils et documentation d’origine | Les outils indépendants originaux sont sous MIT. La documentation originale et ses traductions sont sous CC BY 4.0. Noyau, correctifs et code de tiers gardent leurs conditions. | Inclure la [portée des licences](LICENSE.md), les textes complets applicables, les mentions de tiers et les crédits dans le prochain paquet. Les anciennes copies évoquent encore une décision en attente. |
| Fichiers et historique | Une recherche par motifs dans 70 458 objets Git de type blob distincts des 3 commits précédant cet examen n’a trouvé aucun des chemins personnels, identifiants d’appareil, clés privées ou formats de jetons courants recherchés. L’adresse de confidentialité GitHub du contributeur a été vérifiée. | Examiner les derniers commits, branches, étiquettes, pièces jointes et échanges de collaboration. La recherche ne couvre que les motifs choisis. |
| Provenance | Quatre archives d’origine ont passé les contrôles. Six groupes de correctifs portant sur 147 chemins ont reproduit 70 841 entrées pour le noyau et 2 815 pour le WLAN conformes aux sources fixées. | Vérifier pour chaque fichier la provenance, les conditions, la mention de modification et sa date. Conserver le [tableau des sources](SOURCES.md) et le code correspondant. |
| Fichiers joints | Les six tailles et empreintes SHA-256 concordaient avec GitHub. Les inventaires des quatre ZIP ont passé les contrôles et le kit Developer extrait correspondait à Git. | Maintenir la cohérence entre l’étiquette, la [liste des empreintes](../../../releases/v1.0.0-rc1/SHA256SUMS) et les pièces jointes d’origine. Préserver les fichiers associés aux liens de téléchargement existants. |
| Installateur | La recompilation hors ligne depuis Installer-Source et le ZIP Prebuilt fixé a produit un ZIP Magisk identique. | La description courte du module et les contrôles préalables divergent sur le moment de l’export. Suivre le [guide](MAGISK.md) et vérifier une copie externe avant le premier redémarrage. Corriger la description courte et refaire les essais pour le prochain paquet. |
| Matériel | Le mainteneur a confirmé le démarrage de MIUI et le fonctionnement quotidien du noyau RC1 sur un Mi 9. L’écriture et le retour en arrière avec la révision 2 de l’installateur ont été testés uniquement en simulation. | Conserver la mention expérimentale. Utiliser la [liste de contrôle](CHECKLIST.md) pour consigner installation, démarrage à froid, restauration et régressions matérielles de la version précise. |

## Compilation à partir du kit de correctifs séparé

Nous sommes partis d’un kit candidat indépendant dans un système de fichiers en mémoire vive, sans copie Git préexistante du noyau ou du WLAN. Les deux archives GitHub ont été contrôlées par leur empreinte intégrale. Nous avons récupéré de nouveaux instantanés AOSP. Nous avons lancé dans l’ordre l’[outil de reconstitution](../../../tools/reconstruct.py), `bash build.sh check` et une compilation complète, sans brancher de téléphone.

- Rétablissement de 73 648 fichiers ordinaires, 45 liens symboliques et 404 permissions d’exécution. Neuf catégories d’entrées invalides ont été rejetées comme prévu, couvrant les répertoires existants, les mauvais emplacements, les modifications de contenu ou de permissions, les chemins en double, les liens, les chemins hors limites, les archives modifiées et les correctifs modifiés.
- Sous Ubuntu 22.04, avec Clang / LLD 14 et `JOBS=9`, la compilation intégrale a pris 555 secondes. Les empreintes de 34 modules et 4 index correspondaient au Prebuilt. Les contrôles ont couvert 3 243 imports, 12 744 exports, 4 DTB et la création d’une image boot synthétique.
- Le journal comportait 847 occurrences de `warning:`, répétitions comprises, sans dédoublonnage ni classement par gravité. Les empreintes du volume des pilotes et de `Image-dtb` différaient du Prebuilt. Cela ne prouve ni la reproduction à l’octet près ni le démarrage du téléphone. Conservez intact le contenu à empreinte fixe. Voir les [résultats de compilation](STATUS.md).

| Comparaison | SHA-256 |
| --- | --- |
| ZIP local du kit candidat de correctifs, jamais joint à RC1 | `7ccf88bbe7610da19c7eb288ca7a484c3cf5392a3cdb2bdac453307d04bf6a4f` |
| `Image-dtb` recompilé à partir de ce kit | `96637b1edb36a38a454e0b8d6c8917f41895510c55b0e1f80c2f4f152718500f` |
| `Image-dtb` précompilé de RC1 | `ce451a70034a4717581569419c9430b31f25157143658293a4f456e616906bf8` |

## Examiner l’inventaire des correctifs

La [comparaison des 147 chemins](../../../docs/PATCHES.tsv) énumère les ajouts et modifications par rapport au noyau de référence, les empreintes initiales et finales ainsi que les fichiers identiques trouvés dans d’autres projets aux révisions fixées. `kernel` désigne la base SM8150. `dtc` et `libufdt` désignent les sous-arbres AOSP. Les autres origines sont MiCode Android R, MiCode audio-kernel et linux-exfat-oot du [tableau des révisions](SOURCES.md).

| Groupe de correctifs | Ajouts | Modifications | Fichiers identiques à l’octet près à une autre référence |
| --- | ---: | ---: | ---: |
| 01 · Compilation | 0 | 7 | 0 |
| 02 · Conteneurs et systèmes de fichiers | 16 | 7 | 16 |
| 03 · Audio | 32 | 17 | 33 |
| 04 · Affichage | 1 | 4 | 0 |
| 05 · Volume des pilotes | 7 | 2 | 0 |
| 06 · Plateforme | 37 | 17 | 42 |
| Total | 93 | 54 | 91 |

- Les correspondances portent sur les fichiers finaux complets. Certains Makefiles existent à l’identique dans plusieurs répertoires, d’où la présence de chemins alternatifs dans le tableau. L’absence de correspondance ne prouve pas la paternité d’un fichier. La colonne SPDX indique seulement la présence d’un identifiant.
- Quatre ajouts ont des fichiers homonymes ou équivalents dont le contenu diffère. Examiner les modifications et les mentions relatives au Kconfig exFAT, au Kbuild tas256x, à la file de messages audio et au capteur de proximité. Par exemple, [le fichier xlogchar.c de MiCode](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/0c9888aa2373958ae38787ed84b803701f73f0a1/drivers/char/xlogchar.c) crédite son auteur. L’[implémentation locale](../../../source/kernel/drivers/char/xlogchar.c) diffère et porte la mention GPL-2.0-only. Vérifier dans l’historique du portage si d’autres attributions sont dues.
- Les huit autres ajouts concernent surtout le volume des pilotes, le chargement précoce et l’affichage lié au lecteur d’empreintes. Les examiner avec les modifications du noyau. Ne pas les classer parmi les outils indépendants sous MIT.
- La date 2026-12-29 correspond à l’examen et à l’assemblage. Il faut consigner séparément les dates réelles de chaque modification.

## Fichiers ayant une incidence sur la distribution

Ces points soulèvent des questions sur les conditions de distribution, sans constat d’infraction. L’origine est [kmou424 SM8150 `073dc077f092`](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098). Les fichiers ci-dessous sont identiques à ceux de l’archive initiale. Les six groupes de correctifs ne les ont pas modifiés.

1. L’[en-tête QCA6390](../../../source/kernel/drivers/staging/fw-api/hw/qca6390/v1/tlv_tag_def.h) commence à la fois par une autorisation de copie et de distribution et par une restriction de divulgation. La [copie du projet d’origine](https://github.com/kmou424/android_kernel_xiaomi_sm8150/blob/073dc077f092daafa947b85fd87b0a5516339098/drivers/staging/fw-api/hw/qca6390/v1/tlv_tag_def.h) contient elle aussi les deux mentions. Demander au projet d’origine quelles conditions appliquer ou choisir une distribution qui exclut le fichier et son historique. Retirer les mentions ne résoudrait pas la question.
2. Le [répertoire des micrologiciels de l’écran tactile](../../../source/kernel/firmware/) contient `st_fts_f1.ftb.ihex`, `goodix_gt9886_cfg_f11.bin.ihex` et `goodix_gt9886_fw_f11.bin.ihex`. Les [règles de compilation](../../../source/kernel/firmware/Makefile) et la [configuration](../../../source/configs/cepheus.config) activent ST FTS et laissent Goodix GTX8 désactivé. La reconstitution du format Intel HEX par adresse a permis de retrouver les 109 012 octets complets de données ST dans le `Image-dtb` commun aux paquets Magisk et Prebuilt. L’empreinte SHA-256 est `d36f5b2eee2b2a5faa2720f41ba187cc42933ed88f86392f135891089dc77dc6`. Aucune des deux séquences Goodix complètes n’a été retrouvée d’un seul tenant. Le répertoire d’origine ne précisait pas de conditions de distribution distinctes pour ces trois fichiers.
3. D’autres données intégrées comprennent le [tableau du micrologiciel FTS](../../../source/kernel/drivers/input/touchscreen/fts_521/fts_fw.h), les [données de test tactile](../../../source/kernel/drivers/input/touchscreen/fts_521/fts_limits.h) et les [données du contrôleur de charge sans fil](../../../source/kernel/drivers/power/supply/rx1618.h). Les examiner également. Un paquet sans ROM MIUI ni image boot personnelle peut contenir un micrologiciel matériel.

Consulter les [règles de licence du noyau](https://docs.kernel.org/process/license-rules.html) et les articles 2 et 3 de la [GPL version 2](https://spdx.org/licenses/GPL-2.0-only.html) lors du contrôle des mentions et dates de modification, des sources correspondantes et des éléments de compilation. La licence MIT des outils indépendants ne s’étend pas à ces fichiers tiers. Pour les questions de périmètre restantes, se reporter aux conditions effectives et aux titulaires des droits.

## Options de distribution

**Commencer par des correctifs et des outils revus.** Assembler le paquet dans un répertoire vide à partir d’une liste de fichiers. Écarter l’historique Git existant, les étiquettes RC1, les arbres complets du noyau et du WLAN, les binaires et les données locales. Inclure les configurations, correctifs, outils de reconstitution, licences, origines et manifestes. Les destinataires se procurent séparément les entrées d’origine fixées et suivent le [guide de reconstitution](RECONSTRUCT.md). Examiner le code référencé, les conditions et les relevés de modification. Inspecter séparément l’archive finale avant de la rendre publique.

**Pour un dépôt complet**, établir le droit de distribuer les fichiers ci-dessus ou préparer une nouvelle édition sans ces fichiers ni leur historique. Répéter les contrôles des sources et des binaires. Supprimer un fichier dans le dernier commit laisse subsister les versions antérieures et les pièces jointes existantes. Lire les [conseils de GitHub sur la visibilité](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility) avant de modifier les accès.

**Pour un installateur stable**, utiliser exactement le noyau et l’installateur prévus pour documenter sur appareil physique les contrôles préalables, la sauvegarde externe, l’écriture avec relecture vérifiée, le démarrage à froid, les pilotes MIUI, les conteneurs et la restauration externe. Garder l’avertissement expérimental jusqu’à la fin de ces essais. Éviter les écritures d’essai sur un téléphone d’usage quotidien dans le seul but de remplir la documentation.

---

Suite · [Portée des licences](LICENSE.md)

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)
