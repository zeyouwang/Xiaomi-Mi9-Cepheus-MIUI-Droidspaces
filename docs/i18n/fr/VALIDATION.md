# Validation du kit de sources RC1

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)

| Contrôle | Résultat |
| --- | --- |
| Ubuntu 22.04.5, Clang et LLD 14 | Avec un compte ordinaire, les étapes `build.sh kernel` et `build.sh finish` ainsi que l’édition de liens du noyau ont abouti. |
| Configuration | Résultat de `olddefconfig`, `.config` final et IKCONFIG intégré conformes à la configuration fournie. |
| Reconstitution à partir d’une base propre | Les quatre empreintes d’archives ont été validées. Six groupes de correctifs couvrent 147 entrées. Le noyau compte 70 841 entrées dont 45 liens, le WLAN en compte 2 815. Contenus, bits d’exécution et cibles des liens concordent. |
| Modules | Contrôle individuel de 12 744 exports, 34 modules sélectionnés et 3 243 imports versionnés. Version WLAN séparée `5.2.022.3Y`. |
| Volume des pilotes en lecture seule | Vérification ext4 hors ligne réussie. Relecture de 38 fichiers et contrôle des permissions et étiquettes des répertoires. Concordance de l’arbre de 266 240 octets produit séparément par avbtool de l’AOSP et de son empreinte racine. |
| Arbres de périphériques et noyau | Quatre DTB, deux versions pour chacune des plateformes 339 et 361. Paramètres `wait,avb` de vendor préservés. Nouveau nœud conforme à l’empreinte du volume, présence des deux jeux de propriétés de forte luminosité du lecteur d’empreintes. |
| Création locale d’image | Essais de l’en-tête v1, du renommage, du remplissage et de la relecture avec un noyau recompilé, une ligne de commande simulée et un ramdisk synthétique. Vérification du pied de page AVB non signé et rejet de trois catégories de modèles invalides. |
| Déploiement | Syntaxe Python et shell validée. Aucune installation ni aucun redémarrage sur un nouveau téléphone. |

## Essais restant à effectuer

- Les sources d’origine et les portages entraînent des avertissements du compilateur. Les mesures Qualcomm RTIC correspondantes n’ont pas été générées. D’autres chaînes de démarrage peuvent réagir différemment.
- Les essais sur ordinateur ne permettent pas de confirmer l’ordre réel de chargement sous MIUI, la veille prolongée, les amplificateurs audio, les appels SIM et les données mobiles, le comportement thermique, l’absence de régression du lecteur d’empreintes ou la restauration. Une image synthétique ne permet pas de conclure qu’un vrai modèle Magisk démarrera.
- La compilation de développement diffère par l’identifiant de version, la génération du volume et certains réglages de déploiement. Le modèle VNC publié n’écoute que sur l’interface de bouclage du conteneur. L’utilisateur gère l’authentification SSH, l’autorisation Droidspaces, le démarrage automatique, le rootfs et Mesa sur l’appareil.
- La recompilation indépendante a réussi. Le mainteneur a testé le démarrage et l’utilisation quotidienne du noyau RC1 publié sur un Mi 9. La reproductibilité binaire entre ordinateurs et l’écriture par l’installateur Magisk sur un téléphone restent à vérifier.

## Confidentialité

La distribution couvre les sources, la configuration, les correctifs, les outils, les licences et les guides. Gardez hors de Git les répertoires de développement, disques WSL, journaux Android, numéros de série, adresses, identifiants d’accès, chemins personnels, clés privées, vrais fichiers boot, ramdisks et images générées. Les certificats de test publics et les crédits de tiers des sources d’origine du noyau font partie de ces sources. Inspectez une copie de travail propre avant soumission.

---

Suite · [Debian et Docker aux côtés de MIUI sur un Xiaomi Mi 9](FIELD.md)

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)
