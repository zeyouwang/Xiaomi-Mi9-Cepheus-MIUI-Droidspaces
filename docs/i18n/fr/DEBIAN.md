# Notes d’utilisation de Debian

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)

Ce guide suppose qu’Android démarre de manière fiable et que Droidspaces satisfait aux contrôles obligatoires. Les sections se lisent indépendamment. **Vérifiez d’abord dans quel environnement lancer chaque commande.** `mi9` est un nom d’exemple. Remplacez `PHONE_LAN_IP`, `DEBIAN_NAT_IP`, `LINUX_USER` et les autres paramètres d’exemple par vos valeurs locales.

## 1. Limiter les variables au premier démarrage

**Dans l’application Android Droidspaces**, suivez les [instructions officielles](https://www.droidspaces.org/docs/installation-android.html) pour accorder les droits root, vérifier le service d’arrière-plan et redémarrer si nécessaire. Créez un rootfs adapté à l’architecture de l’appareil. Nous avons utilisé un seul Debian 13 ARM64 avec XFCE et TigerVNC dans Debian et AVNC sur le téléphone.

| Option | Choix | Motif |
| --- | --- | --- |
| Conteneur et nom d’hôte | `mi9` pour les deux | Reconnaître les services et les profils de connexion |
| Réseau | NAT puis adresse fixe du conteneur | Vérifier le DNS et les accès sortants avant d’ajouter les connexions entrantes |
| Stockage | Image ext4 à allocation dynamique de 8 GiB sur le stockage interne | Distinguer la capacité de l’occupation réelle et garder de la place pour Docker |
| Exécution | Conteneur privilégié par défaut, SELinux Enforcing | N’utilisez que des logiciels de confiance. L’ensemble n’a pas été testé sans privilèges. |
| Stockage Android et accès général au matériel | Tous deux désactivés | N’accorder que l’accès au GPU à l’étape graphique |
| Hiérarchie de ressources | cgroup v1 ici | Choisir selon l’hôte et la version de systemd |
| Démarrage automatique | Désactivé jusqu’à stabilisation | Vérifier qu’on peut démarrer, arrêter et rouvrir le conteneur à plusieurs reprises |

Voici des **extraits de la configuration de la version 7.6.0**. Gardez le reste de `container.config`, notamment les chemins et adresses générés. Privilégiez l’application ou l’interface en ligne de commande de la même version. Les logiciels fournis varient d’un rootfs à l’autre.

```ini
net_mode=nat
use_sparse_image=1
sparse_image_size_gb=8
force_cgroupv1=1
enable_android_storage=0
enable_hw_access=0
selinux_permissive=0
```

Après vérification des contrôleurs v1 cpu, cpuset, memory et freezer réellement présents, nous avons fait pointer `env_file` vers un fichier d’environnement contenant `SYSTEMD_CGROUP_ENABLE_LEGACY_FORCE=1` sur une ligne distincte. Enregistrez votre travail puis redémarrez le conteneur après avoir sauvegardé la configuration. Cet environnement utilise systemd 257. Les [notes de version de systemd 258](https://github.com/systemd/systemd/releases/tag/v258) indiquent la suppression de la prise en charge de l’ancienne hiérarchie.

**Dans Debian**, lancez ces contrôles en lecture seule. Le shell d’Android afficherait l’init d’Android comme PID 1.

```sh
cat /etc/os-release
dpkg --print-architecture
ps -p 1 -o comm=
systemd --version | head -n 1
systemctl is-system-running
systemctl --failed --no-pager
cat /proc/1/cgroup
findmnt -t cgroup,cgroup2
df -h /
ip -4 -br addr show dev eth0
ip -4 route show default
getent hosts deb.debian.org
```

Nous avons obtenu `arm64`, `systemd`, `running` et 0 unité en échec. Distinguez l’adresse de `eth0` du conteneur de l’adresse de `docker0` créée ensuite par Docker. En cas de panne de SSH ou de VNC, vérifiez d’abord ici l’adresse attribuée au conteneur.

## 2. Choisir les dépôts adaptés à votre réseau

**En tant que root dans Debian**, examinez les fichiers actifs sous `/etc/apt/sources.list` et `/etc/apt/sources.list.d/`. Notre rootfs utilisait `debian.sources` au format deb822. Consultez le [manuel Debian de sources.list](https://manpages.debian.org/trixie/apt/sources.list.5.en.html).

1. Vérifiez la version, l’architecture et le fichier de clé de signature. Sauvegardez les originaux hors du répertoire de sources APT. Conservez les composants, `Signed-By` et les entrées de sécurité.
2. Comparez **la même version, la même architecture et le même fichier**. Mesurez la durée du transfert du paquet et vérifiez la date de `InRelease`. Laissez APT contrôler les signatures et les empreintes des paquets. Un simple ping renseigne peu.
3. Nous avons utilisé le [miroir Debian de Tsinghua, instructions en chinois](https://mirrors.tuna.tsinghua.edu.cn/help/debian/) pour le dépôt principal et `trixie-updates` et le dépôt officiel de Debian pour les mises à jour de sécurité. Choisissez en fonction de votre connexion.
4. Attendez la fin des autres installations, actualisez les index et examinez l’origine des versions candidates. Cet exemple ne met à niveau aucun paquet installé.

```sh
apt-get -o APT::Update::Error-Mode=any update
apt-cache policy hardinfo2 fastfetch
apt-get --simulate install hardinfo fastfetch
```

Les URI ci-dessous s’appliquent uniquement à Debian 13. Évitez de mélanger les versions.

| Suites | URI |
| --- | --- |
| `trixie trixie-updates` | `https://mirrors.tuna.tsinghua.edu.cn/debian` |
| `trixie-security` | `https://deb.debian.org/debian-security` |

L’installation initiale en était encore au téléchargement. Après avoir confirmé que dpkg n’avait pas commencé la décompression et obtenu l’autorisation, nous avons arrêté ce transfert, attendu la libération du verrou et supprimé uniquement le fichier incomplet. Les 20 paquets complets sont restés intacts. Le mécanisme `docker-clean` de ce rootfs aurait vidé le cache à l’actualisation de l’index. Nous l’avons écarté pour cette seule actualisation, puis conservé le nettoyage normal. **Ne supprimez jamais les verrous APT à la main et ne coupez pas l’alimentation pendant la configuration par dpkg.**

## 3. Tester d’abord les services d’arrière-plan

**Dans un terminal Debian**, vérifiez les logiciels et versions installés avant de choisir les paquets. Sur un rootfs doté de pilotes graphiques personnalisés, soyez particulièrement attentif à Mesa et aux dépendances du bureau.

| Usage | Paquet ou commande | Contrôle minimal |
| --- | --- | --- |
| SSH | `openssh-server` | Connexion d’un utilisateur ordinaire avec sa clé et obtention d’un terminal UTF-8 |
| Interface graphique | `xfce4-session`, `tigervnc-standalone-server`, `fonts-wqy-microhei` | Bureau visible, saisie fonctionnelle et titres en chinois lisibles |
| Java | `openjdk-21-jre-headless` | Une application répond à plusieurs requêtes consécutives |
| Docker | `docker.io` | Tâches ARM64, persistance d’un volume et port publié sur l’interface de bouclage |
| Informations système | `hardinfo`, `fastfetch` | `硬件信息` (« Informations sur le matériel ») dans le menu, noyau et CPU visibles dans le terminal |

```sh
java -version
systemctl is-active ssh
systemctl is-active docker
systemctl --failed --no-pager
```

**Utilisez dans Debian un terminal déjà habilité à administrer Docker** pour la requête suivante. Elle ne télécharge aucune image. Si un compte ordinaire ne peut pas accéder au socket, consultez d’abord l’administrateur et conservez les permissions restreintes.

```sh
docker version
docker info --format '{{.Architecture}} {{.Driver}} {{.CgroupDriver}} {{.CgroupVersion}}'
```

Nous avons obtenu `aarch64 overlay2 cgroupfs 1`. Pour séparer la connectivité au registre de la capacité d’exécution, nous avons créé une image locale jetable à partir d’un BusyBox ARM64 statique vérifié. Une première tâche a écrit un marqueur dans un volume nommé. Une deuxième l’a relu. Enfin, un service HTTP temporaire a utilisé un pont avec un port publié uniquement sur l’interface de bouclage de Debian. Nous avons supprimé uniquement nos propres ressources de test. Consultez les [options de docker run](https://docs.docker.com/engine/containers/run/).

Le service Java n’écoutait lui aussi que sur l’interface de bouclage. Le client a vérifié l’architecture, la version majeure de Java et la séquence des requêtes pour détecter les arrêts ou redémarrages après une première réponse réussie.

## 4. Utiliser la bonne adresse pour accéder au même bureau

Cette section décrit le téléphone de développement. Pour le modèle actuel, consultez les [instructions de déploiement](DEPLOY.md) avec un serveur limité à l’interface de bouclage et le port `15901` côté client.

| Adresse | Accessible depuis | Usage pendant l’essai |
| --- | --- | --- |
| `PHONE_LAN_IP` | Appareils du réseau domestique disposant d’une route vers le téléphone | L’ordinateur se connecte au port SSH redirigé du téléphone |
| `DEBIAN_NAT_IP` | Android et processus disposant d’une route vers le conteneur | Cible d’AVNC et destination de la redirection VNC effectuée par le serveur SSH |
| `127.0.0.1` | Hôte ou espace de noms réseau courant | Le client VNC de l’ordinateur se connecte au port local ouvert par SSH |

**Dans Droidspaces et un terminal d’administration Debian**, nous avons fixé l’adresse NAT et défini `port_forwards=2222:22/tcp`. Limitez les accès au réseau local de confiance et aux connexions nécessaires du téléphone. Créez un compte ordinaire et ajoutez votre clé publique à son fichier `authorized_keys`. Vérifiez une nouvelle connexion avant de restreindre la politique et gardez un terminal d’administration ouvert sur le téléphone. La connexion root à distance était désactivée.

**Sur l’ordinateur**, créez une clé dédiée selon les [instructions OpenSSH pour Windows](https://learn.microsoft.com/en-us/windows-server/administration/openssh/openssh_keymanagement). Vérifiez l’absence d’alias en double avant d’ajouter une section d’hôte à `.ssh/config` dans votre répertoire personnel. `mi9_ed25519` est un exemple de nom de fichier pour la clé privée. Gardez la clé privée sur le client et enregistrez uniquement la clé publique sur le serveur.

```sshconfig
Host mi9
    HostName PHONE_LAN_IP
    Port 2222
    User LINUX_USER
    IdentityFile ~/.ssh/mi9_ed25519
    IdentitiesOnly yes
    ServerAliveInterval 30
```

À la première connexion, comparez l’empreinte de la clé d’hôte à celle obtenue indépendamment sur le téléphone pour le même algorithme. Pour Ed25519, utilisez `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` dans le terminal administrateur Debian. Si l’empreinte change, vérifiez l’adresse, l’historique des réinstallations et l’identité de l’hôte.

```sh
ssh mi9
```

Dans FinalShell, créez une session SSH avec l’adresse du téléphone, le port redirigé et le compte ordinaire Debian. Sélectionnez l’authentification par clé publique et importez la clé du client dans le champ de clé privée. Les noms de FinalShell et les alias d’OpenSSH sont indépendants. Voir l’[exemple FinalShell en chinois](https://docs.dmit.io/zh/guide/instance/connect/finalshell).

### Vérifier d’abord l’adresse d’écoute de VNC

**Dans un terminal Debian**, nous avons utilisé la session XFCE d’un compte ordinaire et l’affichage TigerVNC `:1` avec le port explicite `5901`. Le service n’écoutait que sur l’adresse interne. Les origines étaient limitées à la passerelle du téléphone et à la boucle locale, avec une authentification VNC distincte. N’exposez jamais ce port sur un routeur.

```sh
ss -ltn | grep -E ':(22|5901)[[:space:]]'
pgrep -x Xtigervnc
pgrep -x xfce4-session
pgrep -x xfwm4
```

- **Téléphone** — AVNC se connecte directement à `DEBIAN_NAT_IP` sur le port `5901`. Utilisez des mots de passe différents pour le bureau distant et le compte Debian.
- **Ordinateur** — Confirmez que le serveur SSH autorise la redirection locale vers le port `5901` à cette adresse du conteneur. Remplacez `DEBIAN_NAT_IP`, gardez le tunnel ci-dessous ouvert dans un autre terminal de l’ordinateur et connectez le client VNC à `127.0.0.1` sur le port standard 5900. C’est le serveur SSH qui se connecte à la destination. Si VNC n’écoute que sur l’adresse interne, l’adresse de bouclage du conteneur ne peut pas la remplacer.

```sh
ssh -N -T -o ExitOnForwardFailure=yes -L 127.0.0.1:5900:DEBIAN_NAT_IP:5901 mi9
```

Fermer le client, arrêter le tunnel SSH, quitter XFCE et arrêter Debian sont des actions distinctes. Pour laisser le travail ouvert, déconnectez seulement le client. Fermer la session XFCE met fin aux applications graphiques. Les services gérés séparément par systemd peuvent continuer à fonctionner.

## 5. Diagnostiquer les caractères chinois manquants

**Dans un terminal de l’utilisateur ordinaire sous XFCE**, vérifiez d’abord les paramètres régionaux et les polices choisies. Identifiez le processus qui dessine chaque partie de la fenêtre et déterminez s’il était déjà lancé avant l’installation des polices.

```sh
locale
fc-list :lang=zh family | head
fc-match 'sans-serif:lang=zh-cn'
fc-match 'monospace:lang=zh-cn'
xfconf-query -c xsettings -p /Gtk/FontName
xfconf-query -c xfwm4 -p /general/title_font
```

Nous avons utilisé `zh_CN.UTF-8`, WenQuanYi Micro Hei en taille 10, sa variante à chasse fixe en 10 et des titres en gras en 9. Une fois la police reconnue, rouvrez l’application concernée puis actualisez le composant du bureau correspondant. Enregistrez votre travail avant de rouvrir la session XFCE complète si nécessaire. Testez le même mot dans un titre, le corps d’une fenêtre et le terminal. La saisie du chinois demande une configuration distincte.

## 6. Séparer l’affichage virtuel et l’accélération des applications

**Utilisez les réglages de Droidspaces, les services Debian et un terminal du bureau.** Nous avons activé `enable_gpu_mode=1` et conservé `enable_hw_access=0`. Vérifiez que le compte du bureau appartient à un groupe autorisé à accéder au périphérique GPU. Ouvrez une nouvelle session après un changement de groupe. Évitez les périphériques accessibles à tous en écriture. Consultez le [guide de l’affichage et du GPU de Droidspaces](https://www.droidspaces.org/docs/graphics-and-audio.html).

**Commencez par obtenir un affichage fonctionnel.** Seul le processus Xtigervnc a reçu `LIBGL_ALWAYS_SOFTWARE=1` et `GALLIUM_DRIVER=llvmpipe` avec `-rendernode ""`. Dans [cette version de TigerVNC](https://manpages.debian.org/trixie/tigervnc-standalone-server/Xtigervnc.1.en.html), un chemin vide désactive la sélection automatique du nœud de rendu DRI3. Conservez les autres paramètres d’authentification, d’écoute et de session.

**Examinez ensuite la pile graphique dans le terminal du bureau de l’utilisateur ordinaire.** Ce rootfs inclut Mesa compatible KGSL. Les versions de la base de paquets peuvent différer du pilote réellement chargé. Vérifiez `apt-mark showhold`, les fichiers ICD, les permissions du périphérique et le moteur de rendu avant d’envisager un changement de paquets.

```sh
id
ls -l /dev/kgsl-3d0
ls /usr/share/vulkan/icd.d/
apt-mark showhold
glxinfo -B
```

**En troisième lieu, limitez les essais aux processus fils de ce terminal.** Le nom de fichier ICD Vulkan ci-dessous est propre à cette compilation. S’il manque, vérifiez d’abord les options de compilation et les chemins d’installation du pilote. Les variables d’environnement ne peuvent pas ajouter la prise en charge de KGSL si elle est absente de l’installation Debian standard.

```sh
(
    unset LIBGL_ALWAYS_SOFTWARE
    export MESA_LOADER_DRIVER_OVERRIDE=zink
    export GALLIUM_DRIVER=zink
    export LIBGL_KOPPER_DRI2=true
    export VK_DRIVER_FILES=/usr/share/vulkan/icd.d/freedreno_icd.aarch64.json
    export MESA_VK_WSI_DEBUG=sw
    glxinfo -B
)
```

[Mesa Zink](https://docs.mesa3d.org/drivers/zink.html) traduit OpenGL en Vulkan et [Turnip](https://docs.mesa3d.org/drivers/freedreno.html) gère Vulkan sur Adreno. La présentation en mémoire partagée peut coexister avec le dessin par GPU. Ces réglages ont été testés avec un pilote indiquant `Mesa 27.0.0-devel`. D’autres versions peuvent interpréter les options différemment.

**Enfin, écartez le rendu logiciel et les images vides.** Nous avons interrogé le moteur de rendu avec un délai maximal avant de lancer XFCE. En cas d’échec, le rendu logiciel gardait le bureau utilisable. En cas de succès, XFCE et les nouvelles applications héritaient des variables. Ces échantillons RVB proviennent de la session de l’utilisateur ordinaire après redémarrage du téléphone.

| Image | Relecture OpenGL | Relecture de la fenêtre X11 | Fond |
| --- | --- | --- | --- |
| 1 | (55, 209, 166) | (55, 209, 166) | (20, 37, 57) |
| 2 | (243, 157, 59) | (243, 157, 59) | (20, 37, 57) |

Pour reproduire l’essai, dessinez successivement deux triangles de couleurs différentes dans une petite fenêtre. Après chaque dessin, prélevez une couleur à l’intérieur de la forme et une sur le fond. Comparez `glReadPixels` aux lectures du système de fenêtres. Relevez le moteur de rendu, `Accelerated` et le descripteur KGSL ouvert par ce processus. Une requête Vulkan native a également identifié Turnip Adreno 640. L’encodage vidéo, la qualité d’image sur le réseau et la fréquence d’affichage VNC demandent une évaluation séparée.

## 7. Activer le démarrage automatique en dernier

`run_at_boot=1` lance le conteneur après le démarrage d’Android. SSH, Docker et le bureau demandent encore des réglages de démarrage distincts dans Debian. Notre bureau tournait sous un compte ordinaire avec un service doté de son propre répertoire d’exécution et de son fichier d’autorisation X. Il attendait jusqu’à environ 45 secondes que `eth0` reçoive l’adresse IPv4 attendue et la route par défaut, avec un nombre limité de tentatives. `mi9-desktop` est le nom que nous avons donné au service. Une installation neuve du projet d’origine ne le crée pas.

Pour l’essai final, nous avons arrêté normalement le conteneur puis redémarré le téléphone de façon normale. Nous avons contrôlé le changement d’identifiant de démarrage, le lancement automatique consigné par Droidspaces et l’accès SSH depuis l’ordinateur sans ouverture manuelle du conteneur. Nous avons ensuite vérifié les services, l’affichage VNC et le GPU. La disponibilité a été vérifiée après le premier déverrouillage. Le fonctionnement sans intervention avant ce déverrouillage reste à tester.

---

Suite · [Contrôles par étapes et dépannage](CHECKLIST.md)

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)
