# Reconstruire l’installateur Magisk du Mi 9 RC1

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)

Ces sources servent à produire le ZIP destiné au téléphone. **N’installez jamais cette archive de sources dans Magisk.** La compilation et l’audit se font sur ordinateur. Le noyau RC1 a été testé sur le téléphone. L’écriture et la restauration par l’installateur ont uniquement fait l’objet de simulations.

## Compiler à partir des paquets RC1

Travaillez avec un compte ordinaire sous Linux ou WSL 2. La configuration de référence utilise Ubuntu 22.04, Python 3.10.12, zlib 1.2.11, AArch64 GCC 11.4.0 et binutils 2.38. Il faut Bash, Python 3.10+, coreutils, dpkg, gcc-aarch64-linux-gnu, binutils-aarch64-linux-gnu et linux-libc-dev-arm64-cross. Extrayez les sources de l’installateur sur un système de fichiers Linux en conservant les fins de ligne LF. Placez `Mi9-Cepheus-RC1-Prebuilt.zip` intact dans le répertoire parent.

```bash
sha256sum -c SHA256SUMS
python3 -I -B pack.py ../Mi9-Cepheus-RC1-Prebuilt.zip ../rebuilt.zip
sha256sum ../rebuilt.zip
```

Le script exige un nouveau chemin de sortie. Utilisez un chemin ASCII sans espaces pour le dossier temporaire de la chaîne de compilation. Les empreintes des bibliothèques statiques fournies sont vérifiées avant leur extraction dans un espace temporaire. L’opération ne demande ni connexion réseau ni installation de paquets ARM64. Le tableau indique les empreintes de référence. Une autre version de la chaîne de compilation ou de la bibliothèque de compression peut modifier les octets du ZIP.

| Fichier | SHA-256 |
| --- | --- |
| Mi9-Cepheus-RC1-Prebuilt.zip | `0c829093a3c0ee82c0933a3f0c955365ae03a207468286870384481da3c79545` |
| dist/Image-dtb | `ce451a70034a4717581569419c9430b31f25157143658293a4f456e616906bf8` |
| Mi9-Cepheus-RC1-Magisk.zip | `751cabb0969f8e219a7b84a434587acb0679d1b57f5449a1e4dc438dbd65bf99` |
| Mi9-Cepheus-RC1-Developer.zip | `500355c4a8d188b1393f4543279306ce792219d938df6ebe870c14c4e1cee576` |

L’archive `Mi9-Cepheus-RC1-Developer.zip` correspondante contient les instructions complètes pour compiler le noyau et les pilotes ainsi que `cepheus-miui-droidspaces-src-rc1.tar.gz`. La chaîne de compilation et les métadonnées du système de fichiers peuvent influer sur une recompilation intégrale. L’installateur utilise uniquement le noyau précompilé vérifié. Les autres noyaux sortent du cadre de cette version.

## Audit hors ligne

`boot.c` traite les images Android v1 en mémoire. L’exécutable d’audit Linux utilise les en-têtes de développement OpenSSL et `libcrypto`, lit deux fichiers locaux ordinaires et exclut les entrées-sorties sur le périphérique. Fournissez d’abord votre image complète de 128 MiB datant d’avant l’installation, puis `dist/Image-dtb` extrait du ZIP Prebuilt. Travaillez dans un répertoire local privé. Comparez l’empreinte SHA-256 prévue pour toute la partition obtenue avec la deuxième ligne de `ready.sha256` sur le téléphone. L’audit ne génère pas d’image personnelle.

```bash
cc -DHOST_AUDIT -O2 -Wall -Wextra -Wno-deprecated-declarations boot.c audit.c -lcrypto -o ../mi9-audit
../mi9-audit /private/boot-before.img /private/dist/Image-dtb
```

## Fonctionnement de l’installateur

- `module/customize.sh` inspecte l’environnement et appelle `runner prepare` sans ouvrir de partition en écriture. `guard.sh` limite la cible et contrôle l’empreinte du programme. Seule une action explicite de l’utilisateur appelle `module/action.sh`. Aucun script ne se lance au démarrage.
- `boot.c` vérifie le noyau d’origine, les paramètres MIUI, l’init de Magisk 31.1 et la structure CPIO, puis conserve le ramdisk. Il n’accepte que les métadonnées internes non signées prévues et actualise l’en-tête Android v1, le noyau, les longueurs et les empreintes. Il ne produit aucune signature Xiaomi et conserve le vbmeta externe.
- `device.c` fixe l’identité, la taille et le chemin de la partition. Il crée la sauvegarde une seule fois. Chaque opération revérifie les empreintes de la partition actuelle, de la sauvegarde privée et de la cible. Deux confirmations explicites pendant la même session de démarrage permettent d’enregistrer le début de la transaction. Les blocs modifiés sont écrits en premier, la page d’en-tête en dernier. L’installateur synchronise puis relit toute la partition. En cas d’erreur, il tente une restauration. En cas d’échec, il garde l’état et s’arrête. Une panne d’alimentation peut interrompre l’écriture.
- L’utilitaire Windows facultatif `BackupOnly.ps1` passe par le client ADB USB de confiance indiqué pour lire la sauvegarde existante et son relevé de vérification. Il est distribué séparément du ZIP Magisk. Gardez les exports et les journaux privés.
- `deps` contient les dépendances de compilation Debian ARM64 `libmd-dev 1.1.0-2+b1` et `musl-dev 1.2.5-3.1~deb13u1`. Leurs empreintes sont fixées dans `compile.sh`. Consultez `licenses` pour les conditions des tiers et du noyau, puis la [portée actuelle des licences](LICENSE.md) pour les contributions originales dont le statut restait à définir dans les anciennes copies.
- Consultez [la compatibilité, l’installation et la restauration](MAGISK.md), le [guide de développement des modules Magisk](https://topjohnwu.github.io/Magisk/guides.html) et le [script d’installation de la v31.1](https://github.com/topjohnwu/Magisk/blob/v31.1/scripts/util_functions.sh).

---

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)
