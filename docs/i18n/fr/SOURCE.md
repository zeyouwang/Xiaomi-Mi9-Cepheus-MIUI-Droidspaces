# Utiliser Droidspaces et Debian sur le Mi 9 en conservant MIUI

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)

Le kit de sources comprend le noyau complet de `cepheus`, les sources WLAN séparées, les correctifs de portage, les outils de compilation hors ligne et des exemples de déploiement. Il cible MIUI pour la Chine continentale `V12.5.6.0.RFACNXM`, Android 11, Magisk 31.1 et Droidspaces 7.6.0. Il ne contient aucune image à flasher.

**État des essais** — Le noyau de la version `4.14.190-perf-mi9ds` a passé la compilation sur ordinateur, la vérification de la compatibilité des modules, les contrôles des arbres de périphériques et la création d’une image boot synthétique. Un téléphone de développement a fait tourner MIUI, Debian et un bureau avec une compilation antérieure. Le démarrage de cette version précise reste à tester sur le matériel. La compatibilité avec d’autres téléphones, y compris ceux équipés du même SoC, et d’autres micrologiciels est inconnue.

## Prise en main

Extrayez l’archive sur un système de fichiers Linux sous Linux ou WSL 2. Un dossier `kit` isolé sous Windows sert à la lecture. L’archive `.tar.gz` qui l’accompagne contient toutes les sources, l’inventaire et les permissions. Depuis le répertoire contenant l’archive distribuée, exécutez les commandes suivantes.

```bash
sha256sum -c SHA256SUMS
tar -xzf cepheus-miui-droidspaces-src-rc1.tar.gz -C "$HOME"
cd "$HOME/cepheus-miui-droidspaces-rc1"
python3 -I scripts/verify.py
```

Préparez les dépendances selon le [guide de compilation](BUILD.md). Avec un compte ordinaire, choisissez un répertoire de sortie qui n’existe pas encore.

```bash
export OUT="$HOME/cepheus-out"
export JOBS=6
bash scripts/build.sh all
python3 -I tests/boot.py "$OUT/dist"
```

La compilation utilise les sources du kit. Les essais se font avec un ramdisk synthétique sans connexion à un téléphone. Le fichier `Image-dtb` obtenu est la partie de l’image boot qui contient le noyau. Ne l’écrivez directement sur aucune partition.

## Où trouver les éléments utiles

| Objectif | Point de départ |
| --- | --- |
| Lire le code | [kernel/](../../../source/kernel/), [wlan/](../../../source/wlan/) |
| Comprendre le portage | [Origine et modifications](SOURCES.md), [ordre des correctifs](../../../source/patches/series), [configuration du noyau](../../../source/configs/cepheus.config) |
| Recompiler et réappliquer les correctifs | [Guide de compilation](BUILD.md), [script de compilation](../../../source/scripts/build.sh), [générateur du volume des modules](../../../source/scripts/volume.py) |
| Préparer le modèle, SSH, le bureau en chinois et le GPU | [Déploiement](DEPLOY.md), [outil local de création d’image](../../../source/deploy/prepare-boot.py) |
| Comprendre les limites des essais | [Validation du kit de sources](VALIDATION.md) |

## Pourquoi deux éditions de liens du noyau

MIUI demande certains pilotes, notamment celui de l’audio, très tôt au démarrage d’Android. Les modules d’origine peuvent devenir incompatibles après un changement de configuration du noyau. La première compilation produit le noyau, les modules et la table des symboles réelle. Le pilote WLAN retenu est compilé à part contre cette table. Les scripts préparent un volume en lecture seule avec les noms de fichiers et les dépendances de MIUI, produisent les données de vérification puis relancent l’édition de liens du noyau. L’arbre de périphériques et le noyau utilisent la même empreinte du volume. Les contrôles sur ordinateur repèrent les incohérences courantes. Vérifier le moment réel du chargement et le comportement du matériel exige un téléphone.

Les licences et les crédits d’origine sont conservés. Consultez les [informations sur la provenance et la distribution](SOURCES.md) ainsi que les [conditions actuelles des contributions originales](LICENSE.md), fixées après la création de l’archive RC1.

---

Suite · [Compiler les sources fournies](BUILD.md)

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)
