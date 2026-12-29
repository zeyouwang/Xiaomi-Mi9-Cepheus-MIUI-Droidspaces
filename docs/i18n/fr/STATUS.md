# Résultats des essais de RC1

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)

[Fichiers de la version](RELEASE.md) · [Empreintes](../../../releases/v1.0.0-rc1/SHA256SUMS) · [Notes sur le téléphone de développement](FIELD.md)

**Noyau RC1 testé sur un Xiaomi Mi 9.** Le mainteneur a testé le noyau publié `4.14.190-perf-mi9ds` sur un Mi 9 destiné au marché chinois (`cepheus`), sous MIUI `V12.5.6.0.RFACNXM`. MIUI a démarré normalement. Le déverrouillage par empreinte digitale, la réception du réseau mobile, le Wi-Fi et les appels vocaux ont fonctionné sans problème au quotidien.

La compilation à partir d’une copie Git propre a réussi. L’image de démarrage a été préparée et vérifiée sur ordinateur. L’installateur Magisk reste expérimental. L’écriture et le retour en arrière ont été testés uniquement en simulation. La restauration depuis une sauvegarde externe reste à vérifier sur le téléphone.

## Résultats de la recompilation

| Point | Résultat |
| --- | --- |
| Base des sources | Dans le [commit initial des sources](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/commit/63005fd8082f09fea0e7b992f17022c29094ad52), l’arbre `source` a pour identifiant `04c7e8939c4ad2249dda894231aad4817ce750f9`. |
| Inventaire | 73 648 fichiers ordinaires et 45 liens symboliques validés. Contrôle de 404 fichiers exécutables. Le manifeste lui-même est compté à part. |
| Point d’entrée | Ubuntu 22.04 x86_64, WSL 2, Clang 14.0.0, LLD 14. Un utilisateur ordinaire a lancé le `build.sh` de la racine dans une copie de travail neuve avec `JOBS=9`. |
| Noyau et pilotes | Vérification de `4.14.190-perf-mi9ds`, de 34 modules sélectionnés, de 12 744 exports et de 3 243 imports versionnés. |
| Comparaison | Les 34 modules recompilés et les 4 index correspondent aux SHA-256 de `dist/build.json` du Prebuilt. Les 4 DTB, le volume intégré et la configuration ont passé les contrôles. |
| Image | Seconde édition de liens et création d’une image boot synthétique réussies. L’empreinte globale de `Image-dtb` diffère du fichier précompilé. La reproductibilité à l’octet près reste à démontrer. |
| Windows | Le `Mi9Boot.exe` fourni et celui recompilé à partir du C# ont passé `--verify`. Le script facultatif d’export USB a fait l’objet de 9 tests de transfert simulé hors ligne. |
| Installateur | La recompilation hors ligne avec Installer-Source et le ZIP Prebuilt prévu a produit un ZIP Magisk identique à l’octet près au fichier joint. |

La compilation a émis des avertissements. L’UUID ext4, les horodatages et des champs comparables peuvent modifier le volume, l’arbre de hachage et l’empreinte de l’image finale. Les modules, les index, la configuration et les arbres de périphériques ont été contrôlés sans que chaque différence binaire ait été expliquée. Ne remplacez pas le noyau de l’installateur à empreinte fixe par une compilation locale. Consultez la [validation du kit de sources](VALIDATION.md) et le [guide de compilation](BUILD.md).

## Installateur Magisk révision 2

La révision 1 attendait à tort `4.14.190-perf` comme noyau d’origine et rejetait la véritable configuration d’usine. La révision 2 vérifie `4.14.180-perf-gb24d113` d’après l’image d’usine, une sauvegarde Magisk correspondante et le téléphone d’origine. La simulation a utilisé la version lue séparément sur un noyau d’usine vérifié. Elle a aussi couvert une version incorrecte et un noyau déjà remplacé. Seule la révision `versionCode=2` est distribuée.

QEMU ARM64 a fonctionné sans réseau ni accès direct aux périphériques physiques. Il utilisait une GPT virtuelle, des propriétés Android simulées, un ramdisk synthétique et un disque virtuel de données séparé. L’essai a remplacé l’interface Magisk et certains points d’entrée des appels système. Aucune image boot personnelle complète n’a servi de disque simulé.

| Scénario | Observation |
| --- | --- |
| Fonctionnement normal | Les contrôles préalables ont enregistré la sauvegarde. Le premier appui n’a rien écrit sur boot. La seconde confirmation a écrit la partition puis vérifié les 128 MiB relus. |
| Vérification indépendante | Les outils AOSP ont vérifié le descripteur interne non signé et l’empreinte. Le noyau et le ramdisk extraits ont été examinés. Les données immédiatement avant et après la partition sont restées intactes. |
| Entrées invalides | Les 16 essais de rejet du parcours normal ont réussi. L’auditeur en lecture seule a rejeté 12 autres entrées endommagées, dont des en-têtes, empreintes et contenus erronés et des fichiers tronqués. |
| Activation accidentelle | Un marqueur d’un autre démarrage ne permettait pas de confirmer l’écriture. Un appui après 90 secondes a simplement répété l’avertissement. Une confirmation altérée a été rejetée. |
| Erreur d’écriture ponctuelle | Une restauration suivie d’une relecture a été tentée. La comparaison hors ligne a confirmé la concordance des 128 MiB d’origine et les nouvelles écritures ont été bloquées. |
| Erreurs persistantes | L’installateur a signalé une restauration non vérifiée, conservé l’état et refusé une nouvelle tentative. Une coupure de courant, l’arrêt du processus ou une panne matérielle peuvent toujours empêcher la restauration. |

Le test sur appareil porte sur le démarrage normal et l’utilisation quotidienne. L’interface et les autorisations de Magisk, l’écriture sur mémoire UFS, les essais de régression matérielle et la restauration depuis une sauvegarde externe restent à vérifier séparément. Les mesures Qualcomm RTIC correspondantes n’ont pas été générées. La vérification interne ne fournit aucune signature du constructeur. Retirer un module n’annule pas l’écriture. Lisez le guide de [sauvegarde et restauration](MAGISK.md).

## Téléphone de développement

Sur un seul Mi 9, le projet initial a conservé MIUI et fait tourner Debian, Docker et XFCE en chinois dans Droidspaces. Le Wi-Fi, SSH, VNC, le démarrage automatique des services et la relecture de pixels sur GPU ont été vérifiés. Le propriétaire a ensuite signalé le bon fonctionnement du Bluetooth, du lecteur d’empreintes, de l’appareil photo, du son, des appels SIM, des données mobiles et une bonne stabilité au quotidien. Il n’y a pas de mesures comparables de consommation, de température ou de tenue à long terme avec des charges, durées et conditions normalisées.

RC1 modifie le suffixe du noyau, la préparation des paquets et certains réglages par défaut du déploiement. Le téléphone précédent ne permet pas d’établir que cette version démarre sur un autre appareil. Utilisez la [liste de vérification par étapes](CHECKLIST.md) pour chaque nouvel appareil ou version.

---

Suite · [Validation du kit de sources RC1](VALIDATION.md)

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)
