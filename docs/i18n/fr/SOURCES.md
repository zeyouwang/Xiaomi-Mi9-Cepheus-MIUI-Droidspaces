# Sources d’origine, correctifs et périmètre de distribution

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)

`kernel/` contient les sources intégrées de la version 4.14.190, y compris les deux sous-arbres des outils de compilation avec leur contenu. `wlan/` fournit le pilote compilé séparément. Ne réappliquez pas les correctifs à cet arbre. Les auteurs, droits d’auteur, adresses électroniques des projets d’origine et mentions de licence sont conservés.

| Composant | Révision fixée | Utilisation |
| --- | --- | --- |
| [kmou424 SM8150](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098) | `073dc077f092daafa947b85fd87b0a5516339098` | Base du noyau et prise en charge de cepheus |
| [AOSP dtc](https://android.googlesource.com/platform/external/dtc/+/b9548b70742ac3557a5dd3f71a18da5650c5dbed/) | `b9548b70742ac3557a5dd3f71a18da5650c5dbed` | `scripts/dtc-aosp/dtc` |
| [AOSP libufdt](https://android.googlesource.com/platform/system/libufdt/+/f8f692c41cf84097412c22ea4820b3a11f81facc/) | `f8f692c41cf84097412c22ea4820b3a11f81facc` | `scripts/ufdt/libufdt` |
| [MiCode WLAN](https://github.com/MiCode/vendor_qcom_opensource_wlan/tree/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) | `31ccc834535a82eaa9ef7134a8ee1d9eeafe8129` | fw-api, qca-wifi-host-cmn et qcacld-3.0. Le dossier utils séparé est exclu. |
| [MiCode Android R](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/0c9888aa2373958ae38787ed84b803701f73f0a1) | `0c9888aa2373958ae38787ed84b803701f73f0a1` | Sélection de changements concernant Trusty, l’interface de plateforme, IIO et l’affichage |
| [MiCode audio-kernel](https://github.com/MiCode/vendor_qcom_opensource_audio-kernel/tree/157b7d8774cd439ec1f45d02dd9c889e3c330d40) | `157b7d8774cd439ec1f45d02dd9c889e3c330d40` | Sources audio sélectionnées pour la même plateforme |
| [linux-exfat-oot](https://github.com/namjaejeon/linux-exfat-oot/tree/68072a2dc3bf9d73e8bda9b82fa3f93a7e9ff0a5) | `68072a2dc3bf9d73e8bda9b82fa3f93a7e9ff0a5` | Branche de compatibilité exFAT |
| [AOSP AVB](https://android.googlesource.com/platform/external/avb/) | avbtool 1.2.0 · SHA-256 `1f1fddd2764eba76dc659415406062251edcf2eb6b4e83b0f01d0224cd631281` | Uniquement pour la création locale facultative d’images et les essais. Fichier et licence d’origine conservés. |

## Lire les groupes de correctifs dans l’ordre

La série classe par répertoire les différences entre une base propre et l’arbre final. Elle n’invente ni historique de commits ni auteurs. Un groupe peut combiner des changements et dépendre des autres pour compiler.

| Ordre | Entrées | Principaux changements |
| --- | ---: | --- |
| 01 | 7 | Outils de compilation, édition de liens et règles de construction |
| 02 | 23 | Prise en charge du préfixe cpuset, interfaces du noyau et exFAT |
| 03 | 49 | Pilotes audio et fichiers Kbuild associés |
| 04 | 5 | Dalle DSI, forte luminosité du lecteur d’empreintes et chaîne d’affichage |
| 05 | 9 | Volume des pilotes en lecture seule, mappages et observation du chargement précoce |
| 06 | 54 | DTS de la carte, Trusty, capteurs, plateforme et modifications connexes |

La configuration se trouve dans `configs/cepheus.config`. Un manifeste structuré indique les noms des pilotes, les dépendances et les alias. Les scripts génèrent les modules, le volume compressé, les en-têtes C et les données en assembleur dans le répertoire de compilation en vue de la seconde édition de liens.

## Licences et contrôles avant distribution

Conservez le [fichier COPYING du noyau](../../../source/kernel/COPYING), les identifiants SPDX propres à chaque fichier, les exceptions, les crédits des auteurs, les mentions des tiers et la [licence AVB](../../../source/third_party/avb/LICENSE). Le code préexistant des correctifs garde ses conditions d’origine. Consultez les [licences actuelles](LICENSE.md) pour les outils et les documents originaux dont les conditions restaient à définir lors de la création de RC1.

Vérifiez les licences, l’attribution et la part des tiers pour les portages et les ajouts. Pour les binaires, identifiez les sources complètes correspondantes, la configuration et les outils de génération. Excluez les modèles personnels, les micrologiciels privés et données d’étalonnage, MIUI, Magisk, les images rootfs, les APK, les journaux et les identifiants d’accès. Consultez l’[examen des données intégrées aux sources d’origine](REVIEW.md).

Les sources d’origine incluent leurs propres fichiers `.gitignore` et `.gitattributes`. Sur un système de fichiers Linux propre, comparez chaque fichier ordinaire et chaque lien symbolique à l’inventaire. Exécutez `scripts/verify.py` après une nouvelle extraction depuis Git puis recompilez. Ne publiez jamais directement un répertoire de développement.

---

Suite · [Reconstituer les sources de RC1 à partir des archives d’origine](RECONSTRUCT.md)

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)
