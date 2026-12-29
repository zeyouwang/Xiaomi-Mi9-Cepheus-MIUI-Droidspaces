# Debian et Docker aux côtés de MIUI sur un Xiaomi Mi 9

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)

Un Mi 9 doté de 6 Go de RAM démarre toujours sous MIUI pour l’usage quotidien. Ouvrez AVNC sur le téléphone pour retrouver le bureau XFCE en chinois. Depuis un ordinateur connecté au Wi-Fi de la maison, utilisez SSH pour programmer et exécuter des services. Debian continue de fonctionner quand le client se déconnecte. Les applications OpenGL compatibles peuvent utiliser l’Adreno 640.

Le plus gros du travail a précédé le premier démarrage de Debian. Le noyau d’usine n’avait pas d’espaces de noms PID et IPC. Le changement de noyau a rompu la compatibilité avec les pilotes d’origine. Une fois les pilotes chargés, Android signalait encore un problème interne de l’appareil au démarrage. **Conserver les files de messages POSIX et les espaces de noms IPC tout en désactivant System V IPC** a satisfait à la fois la matrice de compatibilité MIUI de ce téléphone et les applications Linux testées.

> **Périmètre** — Ces notes techniques concernent le téléphone de développement. RC1 dispose de ses propres [sources et correctifs](SOURCE.md), [instructions d’installation](MAGISK.md) et [résultats d’essai](STATUS.md). Si votre conteneur démarre déjà, passez aux [notes sur Debian](DEBIAN.md).

| Élément | Environnement |
| --- | --- |
| Téléphone | Mi 9 standard, `cepheus`, Snapdragon 855 / SM8150, Adreno 640, 6 Go de RAM |
| Android | MIUI pour la Chine continentale `V12.5.6.0.RFACNXM`, Android 11, chargeur de démarrage déverrouillé, Magisk 31.1, SELinux Enforcing |
| Noyau | Version d’usine `4.14.180-perf-gb24d113` puis compilation personnalisée de `4.14.190-perf` avec suffixe personnel, ARM64, sans GKI |
| Linux | Droidspaces 7.6.0, un conteneur Debian 13.8 ARM64, systemd 257.13, image ext4 à allocation dynamique de 8 GiB |
| Programmes testés | XFCE 4.20, TigerVNC 1.15, OpenSSH, OpenJDK 21, Docker 26.1.5, HardInfo 2, Fastfetch |
| Dates | Du 27 au 29 décembre 2026, heure de Pékin. Un téléphone, plusieurs séries d’essais sur ordinateur, deux démarrages temporaires et une écriture persistante sur `boot`. |

## Par où commencer

- **Réutiliser un ancien téléphone** — [Déterminez si un changement de noyau est nécessaire](#preflight). Les outils déjà disponibles peuvent suffire en ligne de commande.
- **Porter un noyau** — Consultez les sections sur les [pilotes chargés très tôt](#drivers) et l’[alerte au démarrage](#vintf). Pour un autre portage, comprendre l’enchaînement des opérations est plus utile que de reprendre la seule configuration finale.
- **Conteneur déjà opérationnel** — Voyez les [services, le bureau et l’affichage](#userspace), puis les [résultats des essais de réception](#verification).

### Où s’exécute chaque composant

```mermaid
flowchart TD
    K["Un seul noyau Linux 4.14 ARM64 partagé"] --> A["MIUI 12.5 / Android 11"]
    K --> M["Volume en lecture seule de modules compatibles"]
    M --> I["L’init de MIUI charge les pilotes aux moments prévus"]
    A --> D["Magisk lance le service de fond de Droidspaces"]
    D --> C["Conteneur Debian 13 ARM64 · systemd en PID 1"]
    C --> T["XFCE + TigerVNC"]
    C --> S["OpenSSH"]
    C --> J["Java 21 / Docker"]
    V["AVNC sur le téléphone"] -->|"Réseau du conteneur"| T
    P["Ordinateur"] -->|"Wi-Fi domestique / SSH"| S
    S -->|"Redirection de port locale"| T
    T --> G["Les applications OpenGL utilisent l’Adreno 640 via Zink et Turnip"]
```

Android et Debian partagent le noyau. MIUI garde la main sur l’affichage, les appels et les applications quotidiennes au démarrage. Droidspaces prépare les processus, les montages et le réseau de Debian. Sur l’ordinateur, WSL 2 sert à compiler le noyau et QEMU à effectuer des comparaisons contrôlées. Les deux peuvent rester éteints au quotidien.

<a id="preflight"></a>

## 1. Déterminer si le changement de noyau est nécessaire

Nous voulions garder MIUI et disposer d’un gestionnaire de paquets, de SSH, de Java et parfois de Docker. Chaque objectif dépend de fonctions différentes du noyau.

| Objectif | Premier essai | Critère de décision |
| --- | --- | --- |
| Outils en ligne de commande, scripts, petits services | Termux ou un chroot là où vous avez déjà les droits nécessaires | L’application demande-t-elle son propre PID 1, ses montages ou son réseau ? |
| Distribution complète, systemd, services autonomes | Contrôler le noyau actuel avec Droidspaces et essayer un espace utilisateur ARM64 compatible | Distinguer les options de compilation manquantes, les droits à l’exécution et les réglages du conteneur. |
| Docker dans le conteneur | Tester cgroups, overlay2, le réseau en pont et la publication de ports | La présence de la commande `docker` ou d’un démon actif ne suffit pas à démontrer que la charge réelle fonctionne. |
| Accès direct de Linux à la radio ou à l’appareil photo | Étudier les pilotes, le micrologiciel, la HAL Android et les droits sur les périphériques | Changer de rootfs laisse en place les pilotes du noyau hôte. |

### Premiers contrôles en lecture seule

Utilisez un terminal Android autorisé ou ouvrez `adb shell` depuis l’ordinateur. Certains fichiers demandent les droits root. Distinguez un refus d’accès de l’absence d’une fonction. Ces commandes ne modifient aucune partition.

```sh
getprop ro.product.device
getprop ro.build.version.incremental
uname -r
su -c 'ls -1 /proc/1/ns'
su -c 'cat /proc/cgroups'
su -c 'grep -E "cgroup| /data " /proc/mounts'
su -c 'cat /proc/modules | cut -d " " -f1'
su -c 'zcat /proc/config.gz' | grep -E '^(# )?CONFIG_(NAMESPACES|PID_NS|IPC_NS|SYSVIPC|POSIX_MQUEUE|USER_NS|VETH|OVERLAY_FS|MODULES|MODVERSIONS)(=| )'
```

Si `/proc/config.gz` est indisponible, cherchez la configuration qui correspond à la compilation en cours ou consultez celle intégrée à votre propre image boot. Relevez séparément les options absentes et les lignes explicites `# CONFIG_… is not set`.

Magisk donnait déjà les droits root, mais `/proc/1/ns` n’énumérait que `cgroup`, `mnt`, `net` et `uts`. Le noyau d’usine désactivait explicitement `PID_NS`, `SYSVIPC` et `POSIX_MQUEUE` et omettait `IPC_NS`. Changer de gestionnaire de droits root aurait laissé ces options intactes. Le noyau d’origine avait déjà `VETH`, `BRIDGE`, `OVERLAY_FS` et `UTS_NS`.

**Nous avons compilé un noyau** parce que nous tenions à un systemd autonome et à Docker imbriqué et que ce micrologiciel manquait de fonctions essentielles. Si votre téléphone passe les [contrôles du noyau de Droidspaces](https://www.droidspaces.org/docs/kernel-configuration.html) et fait tourner vos applications, vous pouvez sauter les étapes suivantes consacrées au noyau.

## 2. Vérifier la compilation avant d’ajouter les fonctions de conteneur

Nous n’avons pas trouvé de sources publiques et de table de versions des symboles correspondant exactement à cette édition chinoise d’Android 11. Notre point de départ a été un [commit précis du SM8150 de kmou424](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098), avec Ubuntu 22.04 dans WSL 2, Clang 14, LLD 14 et une chaîne de compilation croisée ARM64. Nous avons d’abord compilé `cepheus_defconfig` pour isoler les différences par rapport au système d’usine avant les changements liés aux conteneurs.

Trois observations ont modifié notre approche.

1. **Une référence proche peut donner une compilation très différente.** Seules 7 options différaient entre la configuration d’usine de référence et ce téléphone. Après résolution de la configuration, nous comptions 230 différences sur l’union des clés, omissions comprises. Les premières corrections de compatibilité ont ramené ce nombre à 92. Il s’agit d’une étape intermédiaire antérieure à l’ajout des fonctions de conteneur.
2. **Le noyau peut indiquer la mauvaise configuration.** L’arbre des sources choisissait pour `cepheus` la référence d’un autre téléphone. Nous avons intégré le `KCONFIG_CONFIG` de cette compilation, extrait la configuration du résultat et comparé chaque octet au `.config` produit. Nous avions alors une référence fiable pour identifier le noyau actif sur le téléphone.
3. **Une surcouche appliquée avec succès peut masquer des descriptions matérielles manquantes.** La première compilation acceptait la surcouche d’usine mais il manquait un nœud Trusty et une réservation XBL de 1 MiB. Après leur rétablissement, les quatre arbres de base intermédiaires correspondaient à ceux d’usine à l’octet près. La version finale ajoute un descripteur de montage du volume des modules. La concordance exacte ne concerne donc que les arbres intermédiaires.

Les autres corrections ont porté sur une double définition de `yylloc` dans l’ancien DTC, la création d’images sous Python 3 et un objet d’état SELinux qui, après le changement d’éditeur de liens, se retrouvait à la limite de la plage de mise à zéro de la BSS. Des assertions à l’édition de liens et un examen des plages des symboles ont permis de vérifier ce dernier correctif. Nous cherchions à savoir ce que le système lisait réellement à l’exécution.

<a id="drivers"></a>

## 3. Pourquoi conserver des pilotes chargeables après avoir écarté les modules d’usine

Le système d’origine comptait 29 modules actifs après le démarrage et 34 fichiers sur disque. Avec `CONFIG_MODVERSIONS` activé, les 34 anciens modules avaient une version de `module_layout` différente de celle du noyau candidat. Rétablir l’ancien nom de version n’aurait pas aligné ces interfaces. La [documentation de Kbuild](https://docs.kernel.org/kbuild/modules.html) explique les tables de versions des symboles.

Le moment du chargement comptait tout autant. Nous avons suivi les demandes dans le micrologiciel réel.

| Déclencheur MIUI | Événement | Contrainte |
| --- | --- | --- |
| `early-init` | 23 demandes audio, 22 noms distincts, 26 modules avec les dépendances | L’ensemble doit être accessible dès la première demande. |
| `post-fs` | Chargement d’exFAT | Un remplacement qui attend le stockage utilisateur ordinaire arrive trop tard. |
| Propriété signalant que le contrôleur USB est prêt | Demande de `qca_cld3_wlan.ko`, nommé `wlan` à l’exécution | Conserver un module et laisser MIUI choisir le moment. |
| Changement d’une propriété réseau | Les modules RMNET peuvent être déchargés puis rechargés | Se limiter au premier chargement laisse ce parcours sans test. |

L’intégration des pilotes au noyau modifiait leur moment d’initialisation. Les surcouches Magisk fichier par fichier se heurtaient à des refus d’accès avec la politique d’origine. Les montages ordinaires de modules intervenaient après les premières demandes audio. Les [notes sur le Mi 9 Pro 5G crux, en chinois](https://github.com/Zihao-Wu/android_kernel_xiaomi_crux/blob/v3.1.1/crux-droidspaces/README.md) nous ont aidés à garder le WLAN modulaire et à vérifier quel noyau tournait vraiment après un démarrage d’essai. La solution Wi-Fi de ce téléphone ne concernait qu’un seul module.

### Fournir les fichiers compatibles au moment prévu par MIUI

Nous avons compilé le noyau et les modules avec la même configuration finale, puis regroupé **34 modules et 4 index** dans un volume ext4 en lecture seule. Le noyau embarque le volume compressé et établit un mappage distinct en lecture seule avec contrôle d’intégrité. Le mécanisme de montage précoce d’Android ne rend le volume visible sous `/vendor/lib/modules` qu’après vérification de l’arbre de périphériques, des données et du mappage. MIUI garde son init et son chargeur existants.

Il faut modifier le noyau, l’arbre de périphériques et la préparation de l’image. Une simple copie de fichiers sur le téléphone ne reproduit pas ce mécanisme. La partition vendor d’origine reste intacte et le répertoire monté présente les nouveaux modules à l’exécution. Un échec de montage peut rendre visibles les anciens pilotes incompatibles. **La restauration automatique n’est pas garantie.**

Nous avons retenu les [sources WLAN de MiCode](https://github.com/MiCode/vendor_qcom_opensource_wlan/tree/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) et gardé `CONFIG_QCA_CLD_WLAN=m`. La branche venait d’un autre téléphone mais sa version `5.2.022.3Y` correspondait à la référence. Nous avons vérifié 429 imports et les chemins de recherche de configuration, puis essayé le Wi-Fi, SSH et les téléchargements de paquets. Les données d’étalonnage et les adresses matérielles provenaient du téléphone lui-même.

Vérifiez séparément si un module peut se charger et à quel moment il devient disponible. Pour la première question, examinez les versions des symboles, les dépendances, les alias et les permissions. Pour la seconde, remontez à partir de la première demande.

## 4. Isoler les problèmes sur ordinateur et réserver les questions matérielles au téléphone

Nous avons mené deux expériences sous QEMU ARM64 et ajouté des témoins en situation d’échec.

| Expérience | Méthode | Points évalués |
| --- | --- | --- |
| Début du démarrage MIUI | Init, vendor et politique de la même version, quatre arbres de périphériques et données utilisateur vierges. Témoins d’usine et Magisk conservés. | Visibilité du volume, demandes audio et exFAT. Tous les groupes se sont arrêtés dans l’attente de Keymaster. |
| Charge Linux | Interface en ligne de commande ARM64 officielle de Droidspaces exécutant Debian, bureau, Java, SSH et Docker imbriqué | PID 1, services, volumes persistants et dépendance envers des appels système désactivés |
| Témoins en échec | Réutiliser des modules incompatibles ou laisser des conditions de montage non remplies | Capacité des contrôles à détecter les échecs. Avec les anciens pilotes, les 23 demandes audio signalaient des erreurs de version. |

Lors des quatre derniers essais de début de démarrage, le montage était prêt environ **15,3 à 15,9 secondes simulées** avant le chargement audio. Les quatre essais ont chargé les 26 modules audio et exFAT. QEMU ne dispose pas du matériel de sécurité de ce téléphone. Nous n’avons donc pas pu y valider le déverrouillage des données, l’écran d’accueil MIUI, la radio ou la consommation. L’ordre a été respecté, mais l’intervalle exact sur le matériel reste inconnu.

### Ce que nous avons appris sur RTIC

L’image d’usine et l’image Magisk fonctionnelle avaient chacune leurs enregistrements Qualcomm RTIC. Nous ne disposions pas des mêmes outils et données d’entrée du constructeur pour notre compilation. Nous n’avons ni généré de nouvelles mesures ni réutilisé les anciennes. Deux démarrages temporaires puis un démarrage normal ont réussi sur ce téléphone déverrouillé. On peut seulement en déduire que rien n’a bloqué le démarrage lors de ces essais. L’équivalence de la protection d’intégrité à l’exécution et le comportement d’autres appareils ou chargeurs de démarrage restent à établir.

<a id="vintf"></a>

## 5. Remonter d’une alerte au démarrage à une option de configuration

Le premier démarrage temporaire a atteint MIUI avec le Wi-Fi et les services audio opérationnels. Android signalait encore un problème interne de l’appareil. Cette ligne du journal nous a été plus utile que l’avertissement générique.

```text
Vendor interface is incompatible, error=1
```

Le manifeste de l’appareil sélectionnait le niveau 3 de la matrice de compatibilité du framework. Selon les règles correspondantes de Linux 4.14, le noyau respectait 192 des 193 exigences applicables. Le seul conflit portait sur `CONFIG_SYSVIPC`. Le micrologiciel exigeait sa désactivation et nous l’avions activé pour les conteneurs. Consultez les [règles de correspondance VINTF d’Android](https://source.android.com/docs/core/architecture/vintf/match-rules).

Nous voulions aussi personnaliser le suffixe du noyau. Pour isoler les deux changements, nous avons résolu quatre configurations et les avons comparées aux mêmes manifestes MIUI.

| Configuration | Suffixe d’origine | Suffixe personnalisé |
| --- | --- | --- |
| `CONFIG_SYSVIPC=y` | 192/193, conflit hors ligne et alerte au premier essai physique | 192/193, conflit hors ligne |
| `CONFIG_SYSVIPC=n` | 193/193, réussite hors ligne | 193/193, réussite hors ligne et aucune alerte au second essai physique |

Kconfig a résolu les quatre combinaisons. Seules deux ont fait l’objet d’une compilation complète et d’un démarrage temporaire, le suffixe d’origine avec SysV activé et le suffixe personnalisé avec SysV désactivé. Au départ, les 39 fichiers XML ne couvraient pas tout le framework et le contrôle global renvoyait `-19`. Nous avons récupéré les entrées manquantes dans le micrologiciel complet correspondant et exécuté libvintf d’Android 11 avec 14 fichiers système et 36 fichiers vendor/ODM. La configuration d’usine a passé les mêmes contrôles. Ces 193 points portent uniquement sur les exigences du noyau. Ils ne constituent pas une note CTS ou VTS.

### Des espaces de noms IPC sans System V IPC

Les [dépendances de Kconfig](https://github.com/torvalds/linux/blob/v4.14/init/Kconfig#L835-L844) sous Linux 4.14 permettent d’utiliser SYSVIPC ou POSIX_MQUEUE pour satisfaire le besoin de mécanisme IPC d’IPC_NS. Nous avons retenu la combinaison suivante.

```text
CONFIG_NAMESPACES=y
CONFIG_PID_NS=y
CONFIG_IPC_NS=y
CONFIG_POSIX_MQUEUE=y
# CONFIG_SYSVIPC is not set
```

Un appel de mémoire partagée System V a renvoyé `ENOSYS` sous QEMU. Dans un autre essai témoin, des processus père et fils situés dans des espaces de noms IPC distincts ont échangé des messages indépendamment sur des files POSIX portant le même nom. Nous avons ensuite lancé Debian et les services visés. **Les applications qui dépendent de la mémoire partagée, des sémaphores ou des files de messages SysV peuvent toujours échouer.** Réexaminez ce compromis si votre micrologiciel accepte SYSVIPC ou si vos applications l’exigent.

Après résolution des dépendances, la modification du suffixe et de l’IPC a produit quatre changements de configuration. Sur 3 243 symboles importés par les modules, 1 664 sommes de contrôle de version ont changé entre les essais. Nous avons donc aussi régénéré le volume des pilotes.

## 6. Identifier le noyau actif sur le téléphone

Nous avons conservé des copies séparées du `boot` d’usine de la même version et du `boot` Magisk fonctionnel. Sur l’ordinateur, nous avons contrôlé les fichiers, la version du micrologiciel, la taille de la partition et la reconnaissance en Fastboot par USB. Les sauvegardes répondent à des besoins de restauration distincts. Nous n’avons pas effectué d’écriture de restauration d’essai sur l’appareil. ADB sans fil peut devenir indisponible en cas d’échec au démarrage.

1. **Deux démarrages temporaires.** Pour chaque essai, nous avons confirmé l’identité de l’appareil et l’autorisation, démarré une fois l’image d’essai puis comparé `uname -r`, `/proc/config.gz` et `/sys/kernel/notes` à la compilation correspondante. La réponse `OKAY` de Fastboot renseigne peu à elle seule sur le noyau actif.
2. **Contrôles du matériel au quotidien.** Nous avons examiné le déverrouillage des données, Magisk, SELinux, le Wi-Fi, les cartes son, les modules actifs et les journaux de compatibilité. La première alerte s’est affichée après l’apparition de l’écran d’accueil.
3. **Déploiement persistant distinct.** Après le second essai, nous avons contrôlé le corps de l’image testée, l’en-tête, le ramdisk précédent et les métadonnées de fin de partition. Une seule écriture sur le `boot` de ce téléphone a été suivie de deux relectures intégrales concordantes. Les empreintes de `dtbo` et `vbmeta` sont restées identiques. L’image temporaire, le noyau `Image-dtb` et l’image de partition complète ont trois usages différents.

Cet appareil utilisait une partition boot de 128 MiB et un en-tête v1. Ne supposez pas que ces paramètres conviennent ailleurs. L’image personnalisée n’a pas de signature Xiaomi. Android peut écrire dans les données utilisateur lors d’un démarrage temporaire. Si vous ne savez pas restaurer votre appareil de façon autonome, limitez-vous aux contrôles en lecture seule et aux essais sur ordinateur.

<a id="userspace"></a>

## 7. Démarrer Debian seul avant d’ajouter le bureau

Le téléphone utilisait [Droidspaces 7.6.0](https://github.com/ravindu644/Droidspaces-OSS/releases/tag/v7.6.0) et son [système de fichiers racine ARM64](https://github.com/Droidspaces/Droidspaces-rootfs-builder). Nous avons conservé Magisk, suivi la [procédure officielle d’installation](https://www.droidspaces.org/docs/installation-android.html) du service d’arrière-plan et importé un seul système Debian. Les autres clients du téléphone n’ont pas créé de second système.

Nous avons commencé avec le NAT et une image ext4 à allocation dynamique de 8 GiB. Le démarrage automatique, le partage du stockage Android et l’accès au matériel étaient désactivés. Après avoir confirmé que systemd occupait le PID 1, nous avons testé les dépôts de paquets, Java et Docker. Une fois le bureau stable, nous avons ajouté la redirection SSH, l’accès au seul GPU et le démarrage automatique. Une image à allocation dynamique grossit au fil des écritures. Surveillez l’espace libre dans Debian et Android à mesure que les images Docker s’accumulent.

### Un ancien noyau face à un espace utilisateur plus récent

MIUI fournissait plusieurs contrôleurs cgroup v1 et un montage v2 sous `/dev/cg2_bpf` sans jeu complet de contrôleurs utilisables. Android avait besoin des noms cpuset d’origine. Le noyau a gardé les fichiers sans préfixe et fourni des alias préfixés. Avec `force_cgroupv1=1`, Droidspaces a transmis `SYSTEMD_CGROUP_ENABLE_LEGACY_FORCE=1` avant de lancer systemd.

[La version 258 de systemd a supprimé la prise en charge de cgroup v1](https://github.com/systemd/systemd/releases/tag/v258). Vérifiez la version de systemd de l’image et la hiérarchie de l’hôte avant de changer d’image. Un `export` dans un shell ouvert ensuite ne modifie pas un PID 1 déjà en cours d’exécution.

### Essais des services

- **Java** — Un service Java 21 limité à l’interface de bouclage a renvoyé trois réponses correctes avec un compteur allant de 1 à 3. Nous l’avons arrêté après l’essai.
- **Docker** — Les tâches ARM64 ont utilisé `overlay2` et `cgroupfs` v1. Nous avons partagé un volume entre les tâches et envoyé des requêtes HTTP à travers un pont vers un port publié uniquement sur l’interface de bouclage. Après nettoyage, il ne restait aucune tâche, image ou volume temporaire. Les autres modes réseau et l’orchestration demandent leurs propres essais.
- **Démarrage automatique** — Après un redémarrage normal, Droidspaces a consigné 1 conteneur démarré et 0 échec. SSH, Docker et le bureau ont démarré avec 0 unité systemd en échec. Une première tentative SSH a une fois dépassé le délai, puis la connexion a réussi quelques secondes plus tard. En plus de `network-online.target`, le service du bureau attend une adresse et une route par défaut.

## 8. Trois problèmes distincts sur le bureau

### Les titres des fenêtres affichent encore des carrés

L’installation de `fonts-wqy-microhei` a corrigé le contenu des fenêtres, mais les titres affichaient toujours des carrés contenant des chiffres hexadécimaux. Le processus qui dessine les titres, `xfwm4`, avait démarré avant l’installation. L’actualisation des icônes et des panneaux l’a laissé en place. Nous avons choisi WenQuanYi Micro Hei pour l’interface et les titres, enregistré le travail et rouvert une session XFCE complète. Une fenêtre affichant `传感器查看器` (« Visualiseur de capteurs ») à la fois dans son titre et son contenu a confirmé le rendu du chinois. Nous n’avons pas testé séparément de méthode de saisie du chinois.

### Retrouver le même bureau depuis le téléphone et l’ordinateur

Sur le téléphone de développement, AVNC accédait au port `5901` à l’adresse interne de Debian. L’ordinateur n’avait besoin que du port SSH du téléphone sur le réseau local. Nous avons utilisé `2222 → 22`, une clé publique dédiée à un compte ordinaire et des restrictions sur les adresses sources. Nous avons désactivé les mots de passe et la connexion root à distance. Le client VNC de l’ordinateur utilisait un tunnel SSH en écoute locale sur `127.0.0.1`. Le port `5901` restait inaccessible au réseau domestique. Le [modèle publié](DEPLOY.md) limite l’écoute du serveur à l’interface de bouclage.

Dans `ssh mi9`, `mi9` est un alias OpenSSH local qui regroupe l’adresse, le port, le nom d’utilisateur et le chemin de la clé. FinalShell peut enregistrer sa propre session sous le même nom. L’utilisation courante en Wi-Fi ne demande ni USB ni ADB sans fil. Mettez à jour l’adresse si l’IP du téléphone change. Vérifiez l’empreinte de l’hôte par une voie indépendante lors de la première connexion ou après un changement.

### Établir que le GPU dessine réellement

L’accès du conteneur au GPU a d’abord conduit Xtigervnc à choisir automatiquement un nœud de rendu, retardant la mise en écoute. Nous avons séparé l’affichage virtuel et le rendu des applications.

| Étape | Méthode | Preuve |
| --- | --- | --- |
| Affichage virtuel | Lancer Xtigervnc avec `-rendernode ""` et un affichage logiciel | Le port `5901` est à l’écoute. AVNC et l’ordinateur affichent le bureau. |
| Graphismes des applications | Mesa compatible KGSL utilise Zink pour traduire OpenGL en Vulkan et Turnip pour accéder à l’Adreno 640 | `Accelerated: yes`, nom du moteur de rendu contenant `Turnip Adreno (TM) 640` et ouverture de `/dev/kgsl-3d0` par le processus. |
| Pixels | Dessiner des triangles de deux couleurs différentes sur le même bureau | `glReadPixels` et `XGetImage` de X11 concordent au même emplacement sur les deux images. |

La présence d’un périphérique ne prouve pas qu’une application a utilisé le GPU. Un triangle visible pourrait avoir été produit par un rendu logiciel. Nous avons vérifié le moteur et le résultat affiché, puis répété les deux images après redémarrage dans le véritable environnement XFCE. **Les preuves concernent les applications OpenGL.** L’encodage matériel de VNC, le décodage vidéo du navigateur et la compatibilité avec toutes les applications restent à tester.

## 9. Problèmes rencontrés au quotidien

Le téléchargement de 27,5 Mo pour `hardinfo` et `fastfetch` n’était toujours pas terminé après plusieurs minutes. Nous avons comparé les miroirs avec le même téléphone et le même paquet ARM64. Tsinghua et Alibaba ont fourni le bon fichier. À ce moment-là, l’index des mises à jour ordinaires de Tsinghua était plus proche de l’index officiel. Nous avons fait passer le dépôt principal et les mises à jour ordinaires en HTTPS chez Tsinghua et conservé le dépôt HTTPS officiel de Debian pour les correctifs de sécurité. Le miroir de sécurité avait environ quatre heures de retard, conformément à l’[avis de synchronisation de Tsinghua, en chinois](https://mirrors.tuna.tsinghua.edu.cn/help/debian/).

Le rootfs comportait un mécanisme de nettoyage automatique du cache. Nous avons confirmé que l’installation en était encore au téléchargement, attendu la libération du verrou après interruption et supprimé uniquement le paquet incomplet. Nous avons temporairement écarté le nettoyage du cache pour actualiser l’index, vérifié que 20 paquets complets étaient restés inchangés et téléchargé seulement les 20,7 Mo restants. APT a indiqué environ deux secondes pour le transfert. La décompression et la configuration ont pris encore quelques dizaines de secondes. Le débit reflète les conditions de ce réseau à cet instant.

Dans Debian 13, `hardinfo` est un paquet de transition. Lancez `hardinfo2` ou choisissez `硬件信息` (« Informations sur le matériel ») dans le menu en chinois. `fastfetch` a indiqué le SM8150 à huit cœurs et le noyau personnalisé. Le noyau partagé et les autorisations du conteneur déterminent ce que les outils peuvent observer.

<a id="verification"></a>

## 10. Ce que l’expérience a établi

| Contrôle | État | Portée |
| --- | --- | --- |
| Coexistence | Testée | Écran d’accueil et déverrouillage MIUI, Magisk et SELinux Enforcing |
| Pilotes compatibles | Testés | 34 modules et 4 index contrôlés. 29 modules actifs sur le téléphone. Carte son et service audio présents. Certains chemins audio restent à essayer. |
| Téléphone et ordinateur | Testés | AVNC, tunnel VNC sur ordinateur, SSH en Wi-Fi, SSH de secours par USB et SFTP en Wi-Fi |
| Bureau et graphismes | Testés | Titres en chinois, bureau 1280 × 720, rendu OpenGL et relecture de pixels sur deux images |
| Services et redémarrage | Testés | Requêtes Java, tâches et pont Docker, démarrage automatique du conteneur et des services après un redémarrage complet normal |
| Réseau mobile | Retour ultérieur du propriétaire | Pas de SIM au premier essai. Le propriétaire a ensuite signalé le fonctionnement de la SIM, des appels et des données mobiles. Aucune mesure indépendante. |
| Utilisation prolongée | Retour du propriétaire | Température, consommation et stabilité quotidienne jugées normales. Pas de série temporelle, de durée uniforme ni de répétition de restauration après OTA. |
| Sécurité équivalente et restauration | Non établies | Ni signature du constructeur, ni données RTIC correspondantes, ni exécution complète de CTS/VTS, ni écriture de restauration sur appareil physique |

Droidspaces 7.6.0 peut aussi changer au démarrage la limite de processus en arrière-plan et les modes de veille légère et profonde d’Android. Nous avons rétabli les réglages antérieurs après les essais. Ils peuvent à nouveau changer au prochain démarrage. Android et le conteneur privilégié par défaut partagent le noyau. Même avec SELinux Enforcing, évitez de vous appuyer sur ce dispositif pour isoler des tâches non fiables.

**Pour un autre portage**, notez les fonctions qui manquent au système d’origine, le moment où Android réclame chaque pilote et les critères permettant de confirmer que la charge réelle fonctionne. Ces trois relevés aident à décider de modifier le noyau, d’adapter l’espace utilisateur ou de s’arrêter là.

## Pour aller plus loin

| Objectif | Guide |
| --- | --- |
| Comparer les options du noyau et inspecter le volume des pilotes | [Notes sur la configuration et la compilation du noyau](KERNEL.md) |
| Configurer Debian, SSH, VNC et les essais GPU | [Notes d’utilisation de Debian](DEBIAN.md) |
| Adapter un autre téléphone ou signaler un résultat comparable | [Contrôles par étapes et dépannage](CHECKLIST.md) |

Les réussites comme les échecs sont utiles. Indiquez le nom de code, le micrologiciel, la branche du noyau, les versions de Droidspaces et de systemd et le dernier contrôle réussi. Excluez les images boot complètes, fichiers d’étalonnage, comptes, clés, adresses réseau et journaux bruts.

---

Suite · [Notes sur la configuration et la compilation du noyau](KERNEL.md)

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)
