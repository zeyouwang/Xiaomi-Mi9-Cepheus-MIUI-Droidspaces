# Compiler les sources fournies

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)

Utilisez un système de fichiers Linux natif, de préférence sous Ubuntu 22.04 x86_64. Dans WSL 2, travaillez dans votre répertoire personnel Linux pour préserver la casse, les liens symboliques et les permissions. Prévoyez environ 12 GiB pour la compilation et 2 GiB de plus pour la réapplication facultative des correctifs. Vérifiez aussi l’espace libre du volume Windows qui héberge le disque virtuel.

## Environnement

`configs/ubuntu-packages.txt` indique les principales versions de l’environnement de test. Faites installer ces dépendances au préalable par un administrateur local. La compilation elle-même fonctionne hors ligne.

```bash
sudo apt update
sudo apt install build-essential bc bison flex libssl-dev libelf-dev libncurses-dev python3 python-is-python3 gcc-aarch64-linux-gnu gcc-arm-linux-gnueabi clang-14 lld-14 clang lld llvm make device-tree-compiler libfdt-dev lz4 file patch cpio xz-utils unzip zip zlib1g-dev kmod e2fsprogs git openssl
clang --version
ld.lld --version
```

Exécutez les commandes en tant qu’utilisateur ordinaire à la racine du kit de sources. Choisissez un emplacement de sortie privé, de confiance et encore inutilisé. Utilisez uniquement des lettres ASCII, des chiffres et les caractères `_-.` pour les noms, avec des barres obliques entre les répertoires.

```bash
export OUT="$HOME/cepheus-out"
export JOBS=6
bash scripts/build.sh all
```

Pour procéder par étapes, lancez `bash scripts/build.sh kernel` avec une nouvelle destination puis `bash scripts/build.sh finish` avec le même `OUT`. Ne mélangez jamais les fichiers intermédiaires de compilations différentes.

1. Copier les sources, générer les entrées provisoires, exécuter `olddefconfig` et comparer les octets de la configuration. La première compilation produit le noyau, le DTBO, les modules et `Module.symvers`. Le volume des modules n’existe pas encore.
2. Compiler le pilote WLAN séparé avec cette table des symboles. L’arbre du noyau contient une autre copie. Le volume utilise la version de `wlan/`. Le fichier produit s’appelle `qca_cld3_wlan.ko` et le nom interne du module est `wlan`.
3. Suivre `configs/modules.json` pour retirer les sections de débogage des modules et vérifier les noms internes, le vermagic, les dépendances et les CRC des symboles importés. Regrouper 34 pilotes et 4 index dans un système de fichiers ext4 de 32 MiB. Relire les fichiers et les étiquettes SELinux avant de générer l’arbre dm-verity et les données compressées.
4. Relancer l’édition de liens et comparer les modules inclus avec ceux qui viennent d’être compilés. Vérifier la configuration, les identifiants de plateforme, les paramètres de montage de vendor et le nouveau nœud dans les 4 DTB. Le nœud est désactivé au départ. Le pilote chargé en début de démarrage le traite après les vérifications. Les chemins de montage et le schéma de mappage sont propres à ce micrologiciel.
5. Examiner `$OUT/dist/build.json` et `$OUT/dist/Image-dtb`. Ce dernier contient le noyau pour Xiaomi sans l’en-tête boot Android ni le ramdisk. Ne flashez jamais les fichiers intermédiaires de `obj/`.

L’UUID et les horodatages ext4 varient à chaque compilation, ce qui modifie l’arbre de hachage et les octets compressés. Ces contrôles établissent la cohérence des sources et des interfaces. Ils ne garantissent pas la reproduction à l’octet près. Ne réutilisez jamais un volume compressé ou un en-tête généré par une autre compilation.

## Réapplication facultative hors ligne

La compilation normale n’exige aucune des quatre archives d’origine. Pour auditer les correctifs, procurez-vous les originaux dont les noms et les SHA-256 correspondent à `configs/upstream.sha256`. Les archives du noyau et du WLAN ont un dossier de premier niveau. Les deux archives des sous-arbres AOSP commencent à la racine du projet concerné. Un nouvel archivage peut modifier l’empreinte. Laissez les contrôles actifs et consultez la [procédure pour les archives régénérées](RECONSTRUCT.md).

```bash
bash scripts/replay.sh "$HOME/cepheus-archives" "$HOME/cepheus-replayed"
```

Le script vérifie les entrées, applique `patches/series` dans l’ordre et compare les chemins, le contenu, les bits d’exécution et les liens symboliques. Les groupes `01` à `06` dépendent les uns des autres. Ne les réappliquez jamais à un arbre déjà intégré. S’il manque des fichiers, vérifiez d’abord l’extraction sous Windows, la copie et les règles d’exclusion Git.

---

Suite · [Sources d’origine, correctifs et périmètre de distribution](SOURCES.md)

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)
