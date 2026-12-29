# Paquets de la version et fichiers sources

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)

Tous les points d’entrée concernent [RC1](RELEASE.md). Le dépôt Git contient les sources décompressées. Chaque téléchargement respecte l’arborescence nécessaire à ses outils. Gardez vos images boot personnelles hors du dépôt et de son historique.

## Vérifier les téléchargements

Depuis la racine du dépôt, indiquez un ou plusieurs chemins de fichiers. Conservez les noms d’origine. Cet outil en lecture seule utilise la bibliothèque standard de Python 3.10 ou ultérieur pour contrôler les [empreintes du dépôt](../../../releases/v1.0.0-rc1/SHA256SUMS), puis le manifeste interne de chaque ZIP.

```bash
python3 -I tools/check-downloads.py "$HOME/Downloads/Mi9-Cepheus-RC1-Magisk.zip"
```

Sous Windows, exécutez `py -3 -I tools\check-downloads.py` suivi des chemins ou comparez le résultat de `Get-FileHash` à la liste. Vérifiez aussi la provenance des fichiers et testez-les sur l’appareil cible. La concordance des empreintes ne suffit à établir ni l’un ni l’autre.

## Comparer avec les projets d’origine

Vous pouvez compiler directement à partir d’une copie de travail complète. Pour réappliquer les correctifs, notamment lorsque l’AOSP a régénéré une archive avec des horodatages différents, consultez la [reconstitution hors ligne](RECONSTRUCT.md). L’[outil de reconstitution](../../../tools/reconstruct.py) contrôle le contenu d’origine, le manifeste des sources et les bits d’exécution. Il requiert une nouvelle destination et laisse intact le dossier `source/` de la copie de travail.

## Choisir un point d’entrée

| Objectif | Code source | Éléments requis |
| --- | --- | --- |
| Compiler depuis Git | [Script de la racine](../../../build.sh), [compilation du noyau et du WLAN](../../../source/scripts/build.sh) | Dépôt complet et environnement de compilation Linux |
| Utiliser le ZIP Developer hors ligne | [Script du paquet Developer](../../../tools/developer/build.sh) | Laisser `cepheus-miui-droidspaces-src-rc1.tar.gz` à côté du script fourni |
| Préparer une image sous Windows | [Code C#](../../../tools/windows/Mi9Boot.cs), [commande de compilation](../../../tools/windows/build-windows.cmd) | Compilateur .NET Framework, `dist` du Prebuilt et votre modèle |
| Préparer une image avec Python | [Script Python](../../../tools/portable/make-image.py) | `dist` du Prebuilt et éventuellement `third_party/avb` |
| Reconstruire le ZIP pour le téléphone | [Guide des sources de l’installateur](INSTALLER.md) | ZIP Prebuilt vérifié, compilateur croisé ARM64 et bibliothèques statiques fournies |
| Exporter une sauvegarde existante | [Script Windows facultatif](../../../tools/magisk/BackupOnly.ps1) | Téléphone ayant passé les contrôles préalables, ADB par USB et dossier privé de sauvegarde |
| Déployer les services Debian | [Scripts de déploiement](../../../source/deploy/) | Debian ARM64 déjà lancé dans Droidspaces |

### ZIP Developer et copie de travail Git

Dans le ZIP, exécutez le script fourni avec `build.sh extract` pour vérifier et extraire l’archive de sources prévue et son manifeste. Dans Git, les [sources](SOURCE.md) sont déjà décompressées. Sautez l’étape `extract`. Les deux voies utilisent `source/scripts/build.sh` et le même [autotest de création de l’image boot](../../../source/tests/boot.py).

Les sources des utilitaires de bureau figurent dans le ZIP externe Developer. Les sources de l’installateur Magisk ont leur propre ZIP. L’installateur impose l’empreinte exacte du noyau précompilé. Les métadonnées du volume contenant les modules peuvent changer à la recompilation. Utilisez les [outils de déploiement](DEPLOY.md) pour votre propre noyau et laissez intact celui du ZIP d’installation.

---

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)
