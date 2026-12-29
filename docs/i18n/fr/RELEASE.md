# Quel fichier de RC1 télécharger

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)

Cette version vise le Xiaomi Mi 9 standard (`cepheus`) sous MIUI pour la Chine continentale `V12.5.6.0.RFACNXM` et Android 11. Le noyau fourni est `4.14.190-perf-mi9ds`.

Le mainteneur a testé ce noyau RC1 sur un Mi 9. MIUI a démarré normalement. Le déverrouillage par empreinte digitale, la réception du réseau mobile, le Wi-Fi et les appels vocaux ont fonctionné sans problème au quotidien.

> [!WARNING]
> L’installateur Magisk reste expérimental. L’écriture et le retour en arrière ont été testés uniquement en simulation. La restauration depuis une sauvegarde externe reste à vérifier sur le téléphone. Vérifiez le modèle, le micrologiciel et la sauvegarde conservée hors du téléphone. N’utilisez pas l’installateur direct si vous avez déjà un noyau personnalisé. La suppression du module ne restaure pas la partition `boot` d’origine.

## Téléchargements

| Fichier | Utilisation |
| --- | --- |
| [Mi9-Cepheus-RC1-Magisk.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip) | Installation sur le téléphone, révision 2. Nécessite le noyau d’origine `4.14.180-perf-gb24d113` et la version officielle de Magisk 31.1 en état de marche. Lit directement la partition boot. |
| [Mi9-Cepheus-RC1-Developer.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Developer.zip) | Kit de développement pour Linux ou WSL 2. Contient le noyau complet, les sources WLAN séparées, six groupes de correctifs, les outils de déploiement, les sources des utilitaires Windows et un script de compilation hors ligne. |
| [Mi9-Cepheus-RC1-Prebuilt.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip) | Application Windows et interface en ligne de commande Python pour produire sur ordinateur une image personnelle à partir de votre propre modèle Magisk. |
| [Mi9-Cepheus-RC1-Installer-Source.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Installer-Source.zip) | Sources de l’installateur et dépendances de compilation statique. À combiner avec le ZIP Prebuilt pour reconstruire l’installateur. Ne jamais flasher cette archive. |
| [BackupOnly.ps1](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/BackupOnly.ps1) | Utilitaire Windows facultatif pour exporter par USB la sauvegarde déjà créée par le module avec votre installation d’ADB. |
| [SHA256SUMS](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/SHA256SUMS) | Empreintes SHA-256 des cinq fichiers ci-dessus. Une [copie est conservée dans Git](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/blob/v1.0.0-rc1/releases/v1.0.0-rc1/SHA256SUMS). |

## Avant de commencer

- **Sur le téléphone**, lisez le guide [d’installation, de sauvegarde et de restauration](MAGISK.md). Sous Modules, choisissez uniquement le ZIP Magisk. La première étape effectue les contrôles préalables et crée une sauvegarde. Exportez-la, vérifiez la copie distincte puis redémarrez pour activer le module. Un premier appui sur Action affiche un avertissement. Un deuxième appui après un délai de 3 à 90 secondes écrit sur boot si les contrôles réussissent.
- **Pour le développement**, décompressez le ZIP externe Developer, laissez intacte l’archive des sources et exécutez `bash build.sh check`. Le ZIP Source code généré par GitHub a une autre structure.
- **Pour utiliser Linux**, installez séparément Droidspaces, Debian et le bureau. Consultez le [guide de déploiement](DEPLOY.md) et les [notes sur le téléphone de développement](FIELD.md).

[Résultats des essais](STATUS.md) · [Sources et correctifs](SOURCE.md) · [Projets d’origine et licences](SOURCES.md) · [Texte d’origine de la version sur GitHub, en chinois](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/tag/v1.0.0-rc1)

---

Suite · [Installateur Magisk pour Xiaomi Mi 9 · RC1 révision 2](MAGISK.md)

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)
