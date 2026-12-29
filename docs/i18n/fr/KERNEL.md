# Notes sur la configuration et la compilation du noyau

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)

Ces comparaisons montrent quels changements ont compté sur ce `cepheus`. Utilisez-les pour concevoir vos propres essais. **Ne collez pas les tableaux dans un defconfig.** Une option peut influer sur d’autres options, la disposition des structures, les versions des modules et les contrôles de compatibilité d’Android.

## 59 options à quatre étapes

| Colonne | Origine |
| --- | --- |
| Usine | `/proc/config.gz` sous MIUI `V12.5.6.0.RFACNXM`, conforme à la configuration intégrée dans l’image boot d’usine |
| Première compilation | Première résolution de `cepheus_defconfig` par Kconfig, compilation sur ordinateur uniquement |
| Essai 1 | Configuration active après le premier démarrage temporaire sur appareil physique, identique à l’octet près au premier `.config` candidat |
| Essai 2 | Configuration active après le second démarrage temporaire, identique à l’octet près au `.config` final. Nouvelle vérification de l’identité du noyau après déploiement persistant. |

`y` signifie intégré, `m` compilé en module, `n` explicitement désactivé et `—` absent du texte. La configuration d’usine omettait `QCA_CLD_WLAN` alors que le téléphone chargeait bien `wlan`. Vérifiez les compilations externes avant de conclure à un manque de prise en charge. `SYSVIPC_COMPAT` et `SYSVIPC_SYSCTL` ont disparu avec leur dépendance au second essai.

### Espaces de noms et appels système

| Option sans `CONFIG_` | Usine | Première compilation | Essai 1 | Essai 2 |
| --- | :---: | :---: | :---: | :---: |
| `NAMESPACES` | y | y | y | y |
| `PID_NS` | n | n | y | y |
| `IPC_NS` | — | — | y | y |
| `USER_NS` | n | n | y | y |
| `UTS_NS` | y | y | y | y |
| `NET_NS` | y | y | y | y |
| `POSIX_MQUEUE` | n | n | y | y |
| `SYSVIPC` | n | n | y | n |
| `SYSVIPC_COMPAT` | — | — | y | — |
| `SYSVIPC_SYSCTL` | — | — | y | — |
| `SECCOMP` | y | y | y | y |
| `SECCOMP_FILTER` | y | y | y | y |

### Groupes de contrôle et ressources

| Option sans `CONFIG_` | Usine | Première compilation | Essai 1 | Essai 2 |
| --- | :---: | :---: | :---: | :---: |
| `CGROUPS` | y | y | y | y |
| `CGROUP_PIDS` | n | n | y | y |
| `CGROUP_DEVICE` | n | n | y | y |
| `CGROUP_FREEZER` | y | y | y | y |
| `CGROUP_CPUACCT` | y | y | y | y |
| `CGROUP_NET_PRIO` | n | n | y | y |
| `CGROUP_BPF` | y | y | y | y |
| `CPUSETS` | y | y | y | y |
| `MEMCG` | y | y | y | y |
| `MEMCG_SWAP` | y | y | y | y |
| `CGROUP_SCHED` | y | y | y | y |
| `FAIR_GROUP_SCHED` | y | y | y | y |
| `CFS_BANDWIDTH` | — | — | — | — |
| `SCHED_WALT` | y | y | y | y |

### Stockage et périphériques

| Option sans `CONFIG_` | Usine | Première compilation | Essai 1 | Essai 2 |
| --- | :---: | :---: | :---: | :---: |
| `BLK_DEV_LOOP` | y | y | y | y |
| `BLK_DEV_DM` | y | y | y | y |
| `DM_VERITY` | y | y | y | y |
| `EXT4_FS` | y | y | y | y |
| `OVERLAY_FS` | y | y | y | y |
| `TMPFS_XATTR` | y | y | y | y |
| `DEVTMPFS` | n | n | n | n |
| `EXFAT_FS` | — | — | m | m |
| `TRUSTY` | y | — | y | y |
| `SECURITY_SELINUX` | y | y | y | y |

### Réseau et Docker

| Option sans `CONFIG_` | Usine | Première compilation | Essai 1 | Essai 2 |
| --- | :---: | :---: | :---: | :---: |
| `VETH` | y | y | y | y |
| `BRIDGE` | y | y | y | y |
| `BRIDGE_NETFILTER` | m | y | y | y |
| `NETFILTER_XT_MATCH_ADDRTYPE` | n | n | y | y |
| `NETFILTER_XT_MATCH_CONNTRACK` | y | y | y | y |
| `IP_NF_NAT` | y | y | y | y |
| `IP_NF_TARGET_MASQUERADE` | y | y | y | y |
| `NF_TABLES` | n | n | y | y |
| `IP6_NF_NAT` | n | n | y | y |
| `MACVLAN` | n | n | y | y |
| `VXLAN` | n | n | y | y |
| `TUN` | y | y | y | y |

### Modules, affichage et relecture sur l’appareil

| Option sans `CONFIG_` | Usine | Première compilation | Essai 1 | Essai 2 |
| --- | :---: | :---: | :---: | :---: |
| `MODULES` | y | n | y | y |
| `MODVERSIONS` | y | — | y | y |
| `MODULE_UNLOAD` | y | — | y | y |
| `MODULE_FORCE_LOAD` | n | — | n | n |
| `MODULE_FORCE_UNLOAD` | n | — | n | n |
| `MODULE_SIG` | n | — | n | n |
| `QCA_CLD_WLAN` | — | y | m | m |
| `QCOM_KGSL` | y | y | y | y |
| `DRM_MSM` | y | y | y | y |
| `IKCONFIG` | y | y | y | y |
| `IKCONFIG_PROC` | y | y | y | y |

## Fixer ensemble les entrées liées

| Entrée | Notre choix | À revérifier sur un autre téléphone |
| --- | --- | --- |
| Noyau | [kmou424, miui-r-base](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098) `073dc077f092` | defconfig, dalle, interfaces de la carte, combinaisons DTB/DTBO et paramètres de démarrage |
| Sans-fil | [MiCode WLAN, vayu-r-oss](https://github.com/MiCode/vendor_qcom_opensource_wlan/tree/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) `31ccc834535a` | Conditions de compilation de la plateforme, version, demandes de micrologiciel, configuration et données d’étalonnage propres au téléphone |
| Référence du conteneur | [Droidspaces v7.6.0](https://github.com/ravindu644/Droidspaces-OSS/releases/tag/v7.6.0) `863eed3ccdef` | Exécuter l’interface en ligne de commande correspondante et relever les fonctions requises et facultatives. |
| Chaîne de compilation | Ubuntu 22.04, Clang/LLD 14, outils croisés GNU AArch64 et ARM, DTC, libufdt, kmod, e2fsprogs | Dépendances de l’hôte, identifiant de compilation, scripts de fusion, ordre des correctifs et recompilation indépendante |
| Contrôles Android | Paquet MIUI de la bonne version et manifestes du téléphone, libvintf d’Android 11 `android-11.0.0_r48` | Niveau d’API au lancement, FCM cible, manifestes complets système et vendor/ODM |

### Résoudre la configuration à partir des sources

Cet **exemple de configuration** suppose un environnement de compilation Linux opérationnel. Travaillez à la racine des sources du noyau et utilisez un nouveau répertoire de sortie pour écarter les anciens objets. Cette étape résout uniquement la configuration de base. La compilation du portage complet demande le reste du projet.

```bash
set -eu
out=$(mktemp -d)
export ARCH=arm64 SUBARCH=arm64
export CROSS_COMPILE=aarch64-linux-gnu-
export CROSS_COMPILE_ARM32=arm-linux-gnueabi-
export CROSS_COMPILE_COMPAT=arm-linux-gnueabi-
export CLANG_TRIPLE=aarch64-linux-gnu-
make O="$out" CC=clang LD=ld.lld HOSTCC=gcc HOSTCXX=g++ PYTHON=python3 cepheus_defconfig
make O="$out" CC=clang LD=ld.lld HOSTCC=gcc HOSTCXX=g++ PYTHON=python3 olddefconfig
printf 'Resolved configuration at %s/.config\n' "$out"
```

Relancez `olddefconfig` après chaque groupe de modifications et comparez les résultats. Si une option disparaît, examinez `depends on` et `select` et vérifiez que l’implémentation existe dans cet arbre. La première compilation a également demandé des adaptations de l’ancien DTC, des scripts de création d’images et du choix de modèle pour la configuration intégrée. Gardez l’arbre initial et les différences de chaque étape à part pour retrouver les effets de chaque changement.

### Évaluer deux correctifs pour noyaux sans GKI

Le [guide de configuration de Droidspaces](https://www.droidspaces.org/docs/kernel-configuration.html) fournit un point de départ. Nous avons examiné deux correctifs associés à la version 7.6.0.

- Le correctif `xt_qtaguid` vise `net/netfilter/xt_qtaguid.c`, absent de l’arbre choisi. Nous l’avons déclaré sans objet et n’avons pas ajouté cette implémentation.
- Les anciens cpusets Android utilisent `noprefix`. Certains clients attendent `cpus` et d’autres `cpuset.cpus`. Nous avons conservé les noms d’origine sur la hiérarchie historique et ajouté des alias préfixés par contrôleur. Ces alias sont nettoyés en cas d’échec de création ou lors de la suppression. Les essais ont couvert le montage, la lecture, le démontage et la recréation. Les alias règlent seulement la question des noms. Ils ne fournissent pas les contrôleurs absents.

La compilation finale a conservé `DEVTMPFS=n`. Avec cette version et cette configuration des nœuds de périphériques, l’expérience sur ordinateur a passé les contrôles obligatoires de Droidspaces. Parmi les fonctions facultatives absentes figuraient devtmpfs, les nouvelles API de montage, les montages bind avec mappage des identifiants et les quotas CPU. Ne recopiez pas ce réglage sans l’évaluer. Nous n’avons pas testé toutes les limites de ressources.

## Pourquoi le volume des pilotes nécessite deux éditions de liens

L’intégration des modules après la première compilation déclenche une nouvelle édition de liens du noyau. Le noyau final, les modules associés et la table des symboles doivent rester cohérents.

1. **Inventorier le micrologiciel.** Distinguez le nom sur disque, le nom interne, le nom demandé et le déclencheur. Par exemple, `qca_cld3_wlan.ko` devient `wlan` après chargement. Déroulez les dépendances à partir des scripts et index d’usine, y compris les modules facultatifs actuellement inactifs.
2. **Tout compiler et vérifier les symboles.** Générez les exports du noyau et des modules avec la configuration réelle. Comparez les noms, les fournisseurs et les versions des imports de chaque module. Les deux séries exportaient 12 744 symboles, pourtant 8 656 sommes de contrôle de version avaient changé. Les noms, le nombre de symboles ou la chaîne de version du noyau ne l’auraient pas révélé. `modules_prepare` seul ne produit pas la table complète des versions exigée par MODVERSIONS. Consultez le [guide des modules de Kbuild](https://docs.kernel.org/kbuild/modules.html).
3. **Assembler le système de fichiers.** Placez les 26 modules audio et les 8 autres dans le volume en lecture seule. Vérifiez `modules.dep`, `modules.alias`, `modules.softdep` et `modules.load`, ainsi que les permissions, propriétaires et étiquettes SELinux. Un problème de répertoire ou d’étiquette peut bloquer le chargement avant le contrôle des symboles.
4. **Intégrer le volume et relancer l’édition de liens.** Incorporez le volume compressé puis comparez les exports et les fichiers des modules après l’édition de liens. Si les interfaces ou le contenu des modules ont changé, recompilez les composants concernés. Répétez enfin le contrôle avec une compilation indépendante.
5. **Repartir de l’image produite.** Extrayez le noyau, les quatre DTB et le ramdisk, puis le volume interne du noyau. Vérifiez 8 192 blocs de données, 65 blocs d’arbre de hachage, 38 fichiers et 3 243 enregistrements d’import. Cela établit la cohérence interne du volume personnalisé. Aucune signature du constructeur n’en résulte.

Pour un fichier `.ko` local sous Linux, donnez à `KO` le chemin du module et à `OUT` celui du répertoire de sortie du noyau correspondant. Les commandes suivantes lisent uniquement les fichiers.

```bash
modinfo -F name "$KO"
modinfo -F vermagic "$KO"
modinfo -F depends "$KO"
modprobe --dump-modversions "$KO" | grep -w module_layout
awk '$2 == "module_layout" {print $1, $2, $3}' "$OUT/Module.symvers"
```

Les deux dernières lignes servent à un premier tri. Si la sortie est vide, vérifiez `CONFIG_MODVERSIONS`, la version de l’outil et la provenance du fichier. Même si un symbole concorde, il reste à examiner les autres imports et les dépendances entre modules. Consultez le [manuel Debian de modprobe du paquet kmod](https://manpages.debian.org/trixie/kmod/modprobe.8.en.html) pour ce mode en lecture seule.

## Rendre le volume disponible avant la première demande

Nous avons ajouté un nœud `/firmware/android/fstab/cepheusmods` initialement désactivé à chacun des quatre arbres de base, sans modifier les nœuds ou propriétés existants. Nous avons conservé le DTBO d’usine. Le DTBO local n’avait qu’une entrée, celui d’usine en avait 20. Ils ne sont pas interchangeables.

- Au démarrage, comparez la plateforme aux métadonnées du volume. Un périphérique bloc en lecture seule fournit les données sans charger de module.
- Créez un mappage dm-verity distinct en lecture seule et vérifiez l’absence de conflit avant d’exposer l’entrée de montage. Les numéros de mappage dépendent de l’appareil.
- Le montage précoce d’Android rend le volume disponible sous `/vendor/lib/modules` avec `ro,nosuid,nodev,noexec`. Pour l’ordre des opérations, consultez le [traitement de fstab sous Android 11](https://android.googlesource.com/platform/system/core/+/refs/heads/android11-release/fs_mgr/fs_mgr_fstab.cpp) et les [étapes de démarrage de Magisk](https://topjohnwu.github.io/Magisk/guides.html).
- Enregistrez les passages des modules à l’état actif et leur sortie de cet état. L’enregistreur n’insère aucun module. En l’absence du mappage attendu, le nouveau montage n’est pas exposé. Dans le témoin, les anciens modules incompatibles sont alors redevenus visibles. Prévoyez un moyen de restauration indépendant.

Le volume final occupait environ 5,17 MiB compressé et 32,25 MiB décompressé, auxquels s’ajoutent les coûts du noyau et du mappage. Distinguez la taille sur disque, la mémoire de chargement déclarée par le noyau ARM64 et la mémoire réelle après démarrage. La taille de `boot.img` n’indique que la première mesure.

## Lire les quatre traces simulées

Ces nouveaux essais stricts ont utilisé une extraction neuve de la compilation finale et la même surcouche d’usine. Les horodatages de la console série de QEMU ne servent qu’à ordonner les événements d’une même exécution.

| Arbre de base | Montage prêt | Script audio d’usine | Avance | Audio / avec exFAT |
| --- | ---: | ---: | ---: | ---: |
| SM8150P v1 | 14.04 s | 29.64 s | 15.60 s | 26 / 27 |
| SM8150 v1 | 14.65 s | 29.94 s | 15.29 s | 26 / 27 |
| SM8150P v2 | 14.21 s | 29.50 s | 15.29 s | 26 / 27 |
| SM8150 v2 | 14.49 s | 30.41 s | 15.92 s | 26 / 27 |

Un chargeur d’essai distinct a émis 67 demandes par carte et laissé 34 modules différents actifs dans chaque cas. Il ne reproduisait pas toutes les conditions de déclenchement de MIUI. Un relevé sur le téléphone montrait 29 modules actifs. Ces nombres ne mesurent pas la même chose.

Une ancienne trace dupliquait un événement de première lecture. Le contrôle strict l’a classée en échec. Nous avons préservé le relevé et repris les quatre cas dans les mêmes conditions. Comptez les montages, les événements d’enregistrement de chaque module et les codes de sortie des processus avant d’interpréter une ligne en double comme un second chargement.

## Conditions d’une recompilation indépendante

Il manquait à ces seules notes de développement une série de correctifs revue, les versions figées de la chaîne de compilation, le code d’adaptation de la carte, les outils de création et de contrôle du volume, des entrées de micrologiciel remplaçables, les règles de construction de boot et un guide de compilation indépendant. Cloner le projet d’origine et copier le tableau ne reproduit pas le montage précoce. Consultez le [kit de sources RC1](SOURCE.md) et les [instructions de compilation](BUILD.md) pour les éléments désormais disponibles.

Il reste à traiter les avertissements du compilateur, les différences d’interfaces privées d’ordonnancement MIUI, les essais prolongés de régression des amplificateurs et de l’affichage, l’absence de mesures RTIC et la restauration sur appareil physique encore non testée.

---

Suite · [Notes d’utilisation de Debian](DEBIAN.md)

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)
