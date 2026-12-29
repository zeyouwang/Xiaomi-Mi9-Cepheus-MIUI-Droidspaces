# Créer une image boot personnelle sous Windows

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)

[ZIP Prebuilt](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip) · [Liste SHA-256](../../../releases/v1.0.0-rc1/SHA256SUMS) · [Installation sur le téléphone](MAGISK.md)

Si vous utilisez déjà Magisk 31.1 avec le noyau d’origine, examinez d’abord la possibilité d’installer sur le téléphone. L’application de bureau permet de travailler sur des fichiers locaux à partir de votre propre modèle boot et d’inspecter le résultat.

## Prérequis

- Xiaomi Mi 9 standard avec chargeur de démarrage déverrouillé, MIUI pour la Chine continentale `V12.5.6.0.RFACNXM` et Android 11.
- Votre image boot issue de cette version d’origine et modifiée avec Magisk 31.1. Conservez à part l’image d’usine intacte et une sauvegarde qui permet de démarrer. Seul le format spécifié est accepté. N’utilisez jamais une image modifiée appartenant à quelqu’un d’autre.
- Windows 64 bits et .NET Framework 4.x. L’application de bureau ne nécessite ni droits d’administration, ni WSL, ni Python. L’exécutable n’est pas signé. Arrêtez si sa provenance est douteuse ou si une empreinte diffère.

## Application de bureau

1. Vérifiez le SHA-256 du téléchargement. Extrayez toute l’archive en préservant l’emplacement de `dist` et `third_party`.
2. Ouvrez `Mi9Boot.exe`. Sélectionnez votre propre image boot avec Magisk et un emplacement de sortie privé en dehors du paquet.
3. Cherchez `trial.img` et `SHA256SUMS` dans un nouveau dossier `Mi9-Private-…`. Si l’outil refuse le modèle, vérifiez le micrologiciel, le noyau d’origine et la provenance de l’image. Ne modifiez jamais les empreintes attendues pour forcer l’acceptation.

Pour ne vérifier que l’application et les fichiers fournis, lancez cette commande à la racine du paquet Prebuilt.

```powershell
.\Mi9Boot.exe --verify
```

## Ligne de commande Python

Utilisez Python 3.10 ou une version ultérieure dans le dossier du paquet entièrement extrait. Adaptez les chemins donnés en exemple. Le dossier parent doit exister et le sous-dossier de sortie doit être nouveau.

```bash
python3 -I make-image.py /private/own-magisk.img /private/new-result
```

Sous Windows, vous pouvez aussi utiliser `py -3`. L’option `--with-footer` crée également `boot-unsigned.img` et vérifie les métadonnées internes de boot à l’aide de l’outil AOSP fourni.

| Fichier | Rôle |
| --- | --- |
| `dist/Image-dtb` | Noyau précompilé. Ne l’écrivez jamais directement sur boot. |
| `dist/build.json` | Identifiant de compilation, modules, arbres de périphériques et empreintes. |
| `trial.img` | Image personnelle pour un démarrage temporaire. Elle ne remplace pas une sauvegarde de la partition complète. |
| `boot-unsigned.img` | Image facultative au format de la partition de 128 MiB, sans signature du constructeur. |

Ces fichiers peuvent contenir des données de démarrage personnelles ou en dépendre. Gardez le dossier de sortie, les images personnelles et les sauvegardes hors de Git. Une vérification réussie atteste la cohérence des fichiers. Le démarrage sur le téléphone doit encore faire l’objet d’un essai distinct.

## Recompiler et comparer

Utilisez le [code C#](../../../tools/windows/Mi9Boot.cs) et le [script de compilation](../../../tools/windows/build-windows.cmd) sur un ordinateur Windows équipé du compilateur .NET Framework. Compilez `Mi9Boot.exe` dans une copie de travail séparée puis placez-le à la racine d’une copie de test du paquet Prebuilt. Le script refuse d’écraser un fichier existant.

Le [script Python](../../../tools/portable/make-image.py) requiert `dist/` à ses côtés et `third_party/avb/` pour ajouter les métadonnées de vérification. Les deux outils imposent les empreintes du Prebuilt RC1. Pour un noyau recompilé par vos soins, utilisez l’[outil du kit de sources](../../../source/deploy/prepare-boot.py) et son [guide de déploiement](DEPLOY.md).

---

Suite · [Préparer le déploiement sur votre appareil](DEPLOY.md)

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)
