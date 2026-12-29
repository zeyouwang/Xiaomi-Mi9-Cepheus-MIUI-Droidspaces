# Installateur Magisk pour Xiaomi Mi 9 · RC1 révision 2

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)

[ZIP Magisk](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip) · [Empreintes](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/SHA256SUMS) · [Sources de l’installateur](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Installer-Source.zip) · [Sources du noyau](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Developer.zip) · [Résultats des essais](STATUS.md) · [Examen avant publication](REVIEW.md)

> [!WARNING]
> **Le mainteneur a confirmé le bon démarrage de MIUI et le fonctionnement au quotidien du noyau RC1 sur un Mi 9.** L’installateur Magisk reste expérimental. L’écriture et le retour en arrière ont été testés uniquement en simulation. Ne poursuivez que si vous savez restaurer l’appareil avec Fastboot par USB. Si vous souhaitez simplement utiliser Debian et que votre noyau satisfait aux contrôles de Droidspaces, [passez directement au déploiement](DEPLOY.md). Arrêtez ici si vous utilisez déjà un noyau personnalisé.

## Avant de choisir le ZIP

Vérifiez chaque ligne sur le téléphone concerné. Toutes les conditions doivent être remplies. En cas d’échec, ne modifiez ni les propriétés ni les empreintes, ne supprimez aucun fichier d’état et ne réduisez pas les protections pour forcer le passage.

| Élément | Condition requise |
| --- | --- |
| Appareil | Xiaomi Mi 9 standard, nom de code `cepheus`, Snapdragon 855. Les 9 SE et 9 Pro 5G sont exclus. |
| Micrologiciel | MIUI pour la Chine continentale `V12.5.6.0.RFACNXM`, Android 11, ARM64, chargeur de démarrage déverrouillé |
| Démarrage actuel | Noyau d’origine `4.14.180-perf-gb24d113` et version officielle de Magisk 31.1 déjà fonctionnelle. L’installation de l’APK seule ne donne pas les droits root. |
| Partition | Schéma sans A/B, `boot` de 128 MiB. Le chemin du périphérique et la structure de l’image doivent passer tous les contrôles. |
| Restauration | Sauvegardez vos données. Vérifiez que l’ordinateur reconnaît ce téléphone par USB dans le mode Fastboot du chargeur de démarrage. Sachez restaurer sa propre sauvegarde vérifiée. |
| Ressources | Batterie à plus de 50 %. Prévoyez au moins 1 GiB libre sur la partition de données et 1,5 GiB sur l’ordinateur pour l’outil d’export facultatif. |

Si Magisk n’est pas encore configuré, lisez son [guide d’installation](https://topjohnwu.github.io/Magisk/install.html). Conservez à part l’image boot d’usine intacte. N’empruntez jamais l’image modifiée d’un autre téléphone.

Utilisez exclusivement [Mi9-Cepheus-RC1-Magisk.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip) en **révision 2** (`versionCode=2`). La révision 1 vérifiait une mauvaise version du noyau d’origine. Gardez le ZIP intact. Son empreinte SHA-256 doit correspondre à la valeur suivante.

```text
751cabb0969f8e219a7b84a434587acb0679d1b57f5449a1e4dc438dbd65bf99  Mi9-Cepheus-RC1-Magisk.zip
```

Sous Windows, lancez `Get-FileHash .\Mi9-Cepheus-RC1-Magisk.zip -Algorithm SHA256` depuis le dossier de téléchargement. Arrêtez en cas d’écart. Les ZIP Developer, Prebuilt et Installer-Source ont d’autres usages. Ne les installez pas dans Magisk.

## 1. Effectuer les contrôles préalables et exporter la sauvegarde

1. Dans l’application Magisk, ouvrez **Modules → Installer depuis le stockage** et sélectionnez le ZIP intact. Évitez l’outil de mise à jour MIUI, le mode recovery et l’écran de modification d’image.
2. Cherchez `预检通过` (contrôles préalables réussis). À ce stade, l’installateur a écrit les fichiers du module et une sauvegarde locale. La partition boot reste intacte. Arrêtez à la moindre erreur.
3. **Avant le premier redémarrage**, copiez la sauvegarde sur l’ordinateur et vérifiez-la comme indiqué ci-dessous. La description courte du module évoque un export après redémarrage. Suivez ici l’ordre plus prudent indiqué par les contrôles préalables et ce guide.
4. Une fois la copie indépendante vérifiée, redémarrez normalement pour activer le module. Le noyau d’origine devrait toujours être actif. En cas de démarrage anormal, arrêtez.

Le module stocke les fichiers dans `/data/adb/mi9-cepheus-rc1/`. Son fichier `boot-before.img` correspond à la partition initiale de ce téléphone **avec Magisk déjà installé**. Gardez-le privé. Aucune image boot personnelle n’est incluse dans l’archive distribuée.

- **Export manuel.** Avec un gestionnaire de fichiers de confiance disposant des droits root, copiez `boot-before.img` et `ready.sha256` dans un dossier privé non synchronisé de l’ordinateur. L’image doit faire **134217728 octets**. Son empreinte SHA-256 doit correspondre à la ligne `boot-before.img` de `ready.sha256`. La ligne `candidate.img` donne une empreinte prévue. Il n’y a pas de fichier candidat à copier.
- **Export facultatif sous Windows.** Vérifiez le fichier séparé [BackupOnly.ps1](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/BackupOnly.ps1) à l’aide de la [liste des empreintes de RC1](../../../releases/v1.0.0-rc1/SHA256SUMS). Utilisez une copie locale de confiance des [Android Platform-Tools](https://developer.android.com/tools/releases/platform-tools) et ne branchez que ce téléphone par USB. Le débogage USB et les droits root pour le shell de confiance sont requis. Ouvrez PowerShell dans le dossier du script. Adaptez les chemins vers l’exécutable ADB existant et un dossier de sauvegarde privé hors de tout répertoire synchronisé. Si votre politique d’exécution bloque ce script non signé, utilisez l’export manuel.

```powershell
.\BackupOnly.ps1 -AdbPath 'C:\platform-tools\adb.exe' -Directory 'D:\PrivateBackups'
```

Le script lit la sauvegarde du module et ses métadonnées sans accéder directement au périphérique bloc de boot. Un export réussi crée un dossier `mi9-private-…` contenant `boot-before.img` et un fichier `SHA256SUMS` pour cette seule image. Un fichier `UNVERIFIED.part` est inutilisable. Arrêtez si vous ne pouvez pas vérifier la sauvegarde. Gardez l’image vérifiée et son empreinte hors du téléphone.

## 2. Comprendre le bouton d’action

Lisez la section sur la restauration avant de poursuivre. L’écriture est facultative.

1. Après un démarrage normal, cherchez le module `小米 9 RC1 内核` (noyau Mi 9 RC1) dans Magisk. Un premier appui sur `操作` (Action) affiche un avertissement et enregistre une confirmation pour cette session.
2. **Un deuxième appui après un délai de 3 à 90 secondes écrit sur la partition boot si les contrôles réussissent.** Faites-le seulement si vous souhaitez effectivement écrire, avez vérifié une copie indépendante et savez la restaurer. Pour annuler, laissez passer plus de 90 secondes sans toucher au bouton. Évitez les appuis répétés. Gardez le téléphone alimenté, ne quittez pas l’application et ne redémarrez pas pendant l’écriture.
3. Redémarrez manuellement uniquement si le module se termine avec succès **et** affiche le message de réussite exact ci-dessous. Vérifiez que `uname -r` renvoie `4.14.190-perf-mi9ds` puis testez Magisk, le Wi-Fi, l’appareil photo, le réseau mobile et les conteneurs. L’affichage de l’écran d’accueil ne suffit pas à valider l’opération.

## Messages et restauration

| Message ou symptôme | Interprétation et conduite à tenir |
| --- | --- |
| `尚未刷写。再次操作将直接修改 boot 分区` | Aucune écriture pour le moment. Arrêtez ici pour annuler. Si vous êtes certain qu’aucune écriture n’a été tentée, vous pouvez retirer le module. Gardez la sauvegarde. |
| `boot 写入和读回一致，尚未重启。` | La relecture correspond à l’écriture. Vérifiez le code de sortie du module avant un redémarrage manuel. |
| `写入失败。已恢复原 boot 并读回确认。` | Échec d’écriture. L’installateur indique avoir restauré et vérifié la partition initiale. Arrêtez et examinez les options de restauration avant toute autre opération. |
| `危险：恢复未验证。`, `读回一致但关闭异常。`, interruption ou résultat ambigu | **Ne redémarrez pas normalement et ne recommencez pas.** Gardez l’alimentation branchée, conservez la sauvegarde externe et préparez la restauration avec Fastboot par USB. |
| Le téléphone ne démarre plus ou vous voulez retrouver l’ancien noyau | Passez en mode Fastboot du chargeur de démarrage. Vérifiez que le produit est `cepheus`, que la sauvegarde appartient à ce téléphone précis et que l’empreinte externe correspond. Restaurez uniquement son image `boot-before.img` complète sur sa propre partition `boot`. Arrêtez au moindre doute sur l’identité, l’empreinte ou l’état de l’appareil. |

**La suppression du module n’annule pas l’écriture de la partition.** N’effacez ni les journaux de transaction ni les données. Ne flashez pas le ZIP ou `Image-dtb` comme image de partition. Ne modifiez aucune autre partition et ne reverrouillez pas le chargeur de démarrage.

## Portée des essais

L’installateur utilise le même noyau que le [paquet Prebuilt](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip). Il lit la partition boot actuelle, conserve le ramdisk Magisk du téléphone et actualise le noyau, l’en-tête et les empreintes. Vous n’avez aucune image personnelle à extraire ou à transmettre. La confirmation passe par l’[action du module Magisk](https://topjohnwu.github.io/Magisk/guides.html). L’installateur ne redémarre pas automatiquement le téléphone et ne programme aucune écriture au démarrage. Il n’installe ni Debian ni les applications Android. Les essais ont utilisé QEMU ARM64, des partitions simulées et un ramdisk synthétique. Une panne ponctuelle simulée a permis le retour à l’état initial. Après des pannes répétées, la restauration est restée sans confirmation. Une coupure d’alimentation, l’arrêt du processus ou un défaut matériel peuvent empêcher la restauration. Une sauvegarde vérifiée est indispensable.

Les outils AOSP ont contrôlé le descripteur interne non signé, les empreintes, le noyau et le ramdisk. La relecture complète a confirmé que les zones hors de la partition simulée étaient intactes. Le transfert de l’outil Windows a été simulé. Ces essais ne couvrent ni l’interface réelle de Magisk ni les autorisations du téléphone, l’écriture sur mémoire UFS, le démarrage à froid ou la restauration d’une sauvegarde externe. Aucune signature du constructeur n’est fournie. Consultez les [résultats détaillés](STATUS.md).

---

Suite · [Créer une image boot personnelle sous Windows](WINDOWS.md)

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)
