<h1 align="center">Debian sur le Xiaomi Mi 9 avec MIUI</h1>

<p align="center"><strong>Xiaomi Mi 9 (cepheus) · MIUI 12.5 · Droidspaces · Debian ARM64</strong></p>

<p align="center">
  <a href="README.en.md">English</a> ·
  <a href="../../README.md">简体中文</a> ·
  <a href="README.tr.md">Türkçe</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.id.md">Bahasa Indonesia</a> ·
  <a href="README.pt-BR.md">Português</a> ·
  <strong>Français</strong>
</p>

Le téléphone démarre toujours sous MIUI. Debian fonctionne en arrière-plan dans Droidspaces. Depuis un ordinateur, vous pouvez administrer les services en SSH ou ouvrir le bureau XFCE en chinois via VNC. Ce dépôt regroupe le portage du noyau, le chargement des pilotes au démarrage, les correctifs, les outils de compilation et les notes de déploiement.

[Version RC1](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/tag/v1.0.0-rc1) · [Installation et restauration (anglais)](../../docs/MAGISK.en.md) · [Téléchargements complémentaires](#téléchargements-complémentaires) · [Compilation](../../source/docs/BUILD.md) · [Essais sur appareil](../../notes/README.md) · [Résultats des tests](../../docs/STATUS.md) · [Vérifications avant publication](../../docs/RELEASE-REVIEW.md)

> [!WARNING]
> **La RC1 est expérimentale.** Le prototype a fait fonctionner Debian, Docker et des applications OpenGL sur l’Adreno 640. Le noyau et l’installateur exacts de cette RC1 ont seulement été testés sur ordinateur. Le démarrage et la restauration sur un téléphone physique restent à vérifier. Écrire sur `boot` peut empêcher le démarrage. Arrêtez-vous si vous utilisez déjà un noyau personnalisé, si vous n’avez pas de sauvegarde vérifiée hors du téléphone ou si vous ne pouvez pas restaurer l’appareil via Fastboot par USB.

## Par où commencer

**Vous voulez simplement utiliser Debian ?** Vérifiez d’abord la compatibilité du noyau dans Droidspaces. Avec un accès root et un noyau compatible, passez aux [téléchargements complémentaires](#téléchargements-complémentaires). La plupart des documents techniques détaillés sont en chinois simplifié.

| Objectif | Fichier ou guide | Première étape |
| --- | --- | --- |
| Installer le noyau sur le téléphone | [ZIP Magisk · 20.70 MiB](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip) | [Vérifiez la compatibilité et les moyens de restauration](../../docs/MAGISK.en.md). Sélectionnez le ZIP intact. L’installateur lit l’image de démarrage du téléphone. |
| Compiler ou modifier hors ligne | [ZIP de développement · 212.45 MiB](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Developer.zip) | Extrayez uniquement le ZIP externe. Laissez l’archive des sources intacte et lancez `bash build.sh check` dans le répertoire du paquet. |
| Utiliser Droidspaces déjà opérationnel | [Configuration de Debian](../../source/docs/DEPLOY.md) · [Bureau et GPU](../../notes/docs/debian-notes.md) | Commencez par vérifier le conteneur et les services. |
| Préparer une image personnelle sur PC | [Kit précompilé pour Windows · 20.71 MiB](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip) | Utilisez [votre propre modèle Magisk](../../docs/WINDOWS.md) sur l’ordinateur. |

[Empreintes SHA-256](../../releases/v1.0.0-rc1/SHA256SUMS) · [Sources de l’installateur](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Installer-Source.zip) · [Export de sauvegarde pour Windows (facultatif)](../../tools/magisk/BackupOnly.ps1) · [Vérification des fichiers et liste des outils](../../tools/README.md)

## Conditions pour l’installateur Magisk

| Élément | Prérequis ou résultat |
| --- | --- |
| Téléphone | Xiaomi Mi 9 standard `cepheus`, Snapdragon 855. Les 9 SE et 9 Pro 5G sont exclus. |
| Système | MIUI Chine `V12.5.6.0.RFACNXM`, Android 11, ARM64, chargeur de démarrage déverrouillé |
| État initial | Noyau d’origine `4.14.180-perf-gb24d113` avec Magisk 31.1 officiel déjà fonctionnel |
| Partitions | Schéma sans A/B, `boot` de 128 MiB. Vérifiez la connexion Fastboot par USB sur votre ordinateur. |
| Résultat | Noyau RC1 `4.14.190-perf-mi9ds` avec conservation de MIUI et du ramdisk Magisk du téléphone |
| À obtenir séparément | MIUI, image de démarrage personnelle, Magisk, Droidspaces, rootfs Debian et APK tiers |

Sélectionner le ZIP dans les modules Magisk lance les contrôles et la sauvegarde. **Copiez `boot-before.img` sur l’ordinateur et vérifiez sa taille (134217728 octets) et son empreinte SHA-256 avant de redémarrer pour activer le module.** Un premier appui sur **Action** affiche un avertissement. Un second appui entre 3 et 90 secondes plus tard écrit sur `boot` si les contrôles réussissent. **Supprimer le module ne rétablit pas le noyau précédent.** Lisez d’abord le [guide de restauration](../../docs/MAGISK.en.md) et les [instructions originales en chinois](../../docs/MAGISK.md).

## Téléchargements complémentaires

Avec les droits root et un noyau compatible, commencez par Droidspaces et une seule image Debian. Ajoutez AVNC pour accéder à XFCE sur le téléphone. La RC1 ne contient aucun de ces APK ou images système. Cliquez sur le nom du projet pour accéder aux sources ou sur la version pour ouvrir la publication d’origine. Choisissez le fichier indiqué sous **Assets**. Toute autre version doit être testée séparément.

| Projet d’origine | Version relevée et fichier | Usage |
| --- | --- | --- |
| [Droidspaces](https://github.com/ravindu644/Droidspaces-OSS) | [7.6.0](https://github.com/ravindu644/Droidspaces-OSS/releases/tag/v7.6.0) · `Droidspaces-universal-v7.6.0.apk` | Gère les conteneurs sous Android. Suivez le [guide officiel](https://www.droidspaces.org/docs/installation-android.html) pour accorder les autorisations et installer le service en arrière-plan. |
| [Droidspaces rootfs](https://github.com/Droidspaces/Droidspaces-rootfs-builder) | [20261227-045649](https://github.com/Droidspaces/Droidspaces-rootfs-builder/releases/tag/v20261227-045649) · Debian 13 XFCE ARM64 | Importez l’image une seule fois. Passez cette étape si un conteneur Debian existe déjà. |
| [AVNC](https://github.com/gujjwal00/avnc) | [3.3.1](https://github.com/gujjwal00/avnc/releases/tag/v3.3.1) · `AVNC-3.3.1.apk` | Se connecte au serveur TigerVNC de Debian. Facultatif si vous utilisez seulement SSH. |
| [Magisk](https://github.com/topjohnwu/Magisk) | [31.1](https://github.com/topjohnwu/Magisk/releases/tag/v31.1) · `Magisk-v31.1.apk` | Les droits root doivent déjà être actifs. Installer l’APK seul ne suffit pas. Voir les [prérequis](../../docs/MAGISK.md). |
| [Anland](https://github.com/SuperTurtleDev/anland) | [5.24](https://github.com/SuperTurtleDev/anland/releases/tag/5.24) · `Anland-v5.24.apk` | Solution facultative pour [Wayland](https://www.droidspaces.org/docs/anland.html). Inutile pour XFCE via VNC. |
| [Tessera Linux](https://github.com/daryan044/tessera-linux) | [0.10.0](https://github.com/daryan044/tessera-linux/releases/tag/v0.10.0) · `tessera-v0.10.0.apk` | Environnement Linux indépendant. Ignorez-le pour conserver une seule installation Debian dans Droidspaces. |

Choisissez Debian 13 XFCE (`aarch64`) dans **Repository** ou importez manuellement le fichier ci-dessous. Utilisez une seule méthode. Le catalogue de l’application évolue. Pour reproduire l’environnement de référence, utilisez ce fichier.

```text
Debian-13-XFCE-Droidspaces-rootfs-aarch64-20261227-v20261227-045649.tar.xz
SHA-256  2166d5e4d64c6693c369c1e7b3b93b5271a3078af09d1721b6ca5da011c9c978
```

Une fois le conteneur démarré, suivez le [guide Debian](../../source/docs/DEPLOY.md) pour configurer SSH et le bureau. Sur ordinateur, vous pouvez utiliser [OpenSSH](https://www.openssh.com/) et [TigerVNC Viewer](https://github.com/TigerVNC/tigervnc/releases). Consultez les [notes de connexion](../../notes/docs/debian-notes.md).

## Compiler depuis Git

Utilisez Ubuntu 22.04 x86_64 ou WSL 2 avec Clang / LLD 14 et Python 3.10 ou ultérieur. Installez les [dépendances](../../source/docs/BUILD.md) et prévoyez au moins 12 GiB libres. Utilisez un compte ordinaire sur un système de fichiers Linux. Les sources contiennent des liens symboliques et des noms réservés sous Windows, dont `aux.c`. Sous WSL, clonez dans votre répertoire personnel Linux. Un dépôt privé nécessite une autorisation d’accès.

```bash
cd "$HOME"
git clone --branch v1.0.0-rc1 --depth 1 https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces.git mi9-rc1
cd mi9-rc1
bash build.sh check
JOBS=6 OUT="$HOME/mi9-rc1-out" bash build.sh
```

`check` contrôle le manifeste, les liens symboliques, les droits d’exécution et les dépendances. La compilation complète construit le noyau et le pilote WLAN séparé, crée le volume des pilotes, refait l’édition des liens et teste l’empaquetage avec un ramdisk simulé. Aucune connexion au téléphone. Le répertoire de sortie ne doit pas encore exister. Après modification, choisissez un nouveau `OUT` et lancez `bash build.sh edited`.

**Ne flashez jamais `dist/Image-dtb` directement.** Ce fichier ne contient ni l’en-tête de démarrage Android ni votre ramdisk. Vérifiez `dist/build.json` et `dist/SHA256SUMS`. Le ZIP de développement gère `check`, `extract`, `edited` et la compilation complète. Le ZIP Source code produit automatiquement par GitHub a une structure différente.

## Organisation du dépôt

| Emplacement | Contenu |
| --- | --- |
| [Noyau](../../source/kernel/) · [WLAN](../../source/wlan/) | Noyau adapté et pilote Wi-Fi compilé séparément |
| [Configuration](../../source/configs/cepheus.config) · [Six groupes de correctifs](../../source/patches/series) · [Reconstitution depuis les sources](../../docs/RECONSTRUCT.md) | Conteneurs, audio, écran, volume des modules et plateforme. Les correctifs sont déjà appliqués. |
| [Script de compilation](../../source/scripts/build.sh) · [Générateur de volume](../../source/scripts/volume.py) | Compilation, symboles, volume des pilotes de démarrage et arbres de périphériques |
| [Outils de déploiement](../../source/deploy/) · [Exemple SSH](../../source/deploy/ssh-config.example) | Service de bureau, VNC, redirection SSH et tests du GPU |
| [Installateur Magisk](../../tools/magisk/) · [Windows](../../tools/windows/) · [Python](../../tools/portable/) | Sources des paquets et procédures de reconstruction |
| [Notes techniques](../../notes/README.md) · [Liste de vérification](../../notes/docs/validation.md) | Compatibilité des pilotes au démarrage, MIUI, Debian et tests du bureau |

MIUI et Debian partagent le noyau. Un volume en lecture seule regroupe 34 modules et 4 index issus de la même compilation pour préserver l’ordre de chargement des pilotes de MIUI. Le WLAN reste modulaire. Les espaces de noms IPC et les files de messages POSIX sont activés. System V IPC est désactivé pour assurer la compatibilité avec Android. Testez séparément les applications qui en dépendent.

## Licences et contributions

[Portée des licences](../../LICENSE.md) · [Sources et provenance des correctifs](../../source/docs/SOURCES.md) · [COPYING du noyau](../../source/kernel/COPYING) · [Dépendances de l’installateur](../../tools/magisk/licenses/)

Les outils indépendants originaux de `zeyouwang` sont sous licence [MIT](../../LICENSES/MIT.txt). La documentation originale et les traductions sont sous licence [CC BY 4.0](../../LICENSES/CC-BY-4.0.txt). Le noyau, les correctifs dérivés et les composants tiers conservent leurs conditions propres. Les conditions de redistribution de certains micrologiciels et d’un en-tête de pilote sont [en cours de vérification](../../docs/RELEASE-REVIEW.md).

[Signaler un problème ou contribuer](../../CONTRIBUTING.md). Indiquez le nom de code de l’appareil, les versions du système, du noyau et des logiciels, l’étape concernée et un résumé anonymisé de l’erreur. Ne partagez pas les images de démarrage, les journaux bruts, les mots de passe, les clés privées ou les identifiants de l’appareil.
