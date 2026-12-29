# Préparer le déploiement sur votre appareil

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)

La préparation de l’image boot et la configuration de Debian sont indépendantes. Si Debian fonctionne déjà, commencez à la section 2. Remplacez `LINUX_USER`, `PHONE_LAN_IP` et tous les chemins d’exemple. Ces outils ne se connectent pas d’eux-mêmes à un téléphone, ne modifient pas les partitions et ne vous accordent pas les droits root.

## 1. Préparer les fichiers de démarrage sur l’ordinateur Linux

Vérifiez qu’il s’agit d’un Xiaomi Mi 9 `cepheus` sous MIUI pour la Chine continentale `V12.5.6.0.RFACNXM`. Le téléphone de développement avait un chargeur de démarrage déverrouillé et Magisk 31.1. Les autres systèmes, formats d’en-tête boot, versions et ramdisks modifiés demandent des vérifications distinctes. Sauvegardez vos données personnelles. Conservez l’image boot d’usine de la même version et l’image boot Magisk qui démarre actuellement. Préparez un moyen de restauration fonctionnel par USB. Gardez les sauvegardes hors de l’arbre des sources et des pièces jointes publiques.

Suivez d’abord la [procédure de compilation à partir des sources](SOURCE.md). Les commandes suivantes produisent uniquement des fichiers locaux. Le dernier argument doit désigner un nouveau répertoire privé hors du paquet.

```bash
python3 -I tests/boot.py "$OUT/dist"
python3 -I deploy/prepare-boot.py "$OUT/dist" "$HOME/private/own-magisk.img" "$HOME/private/cepheus-trial"
```

Le script vérifie l’empreinte du noyau, l’en-tête v1, les pages de 4096 octets, les champs de version du système, la forme des paramètres de démarrage et les conventions Magisk pour l’initramfs. Il préserve le ramdisk et la ligne de commande du modèle. Il renomme l’unique paramètre `skip_initramfs` du nouveau noyau en `want_initramfs` et recalcule l’identifiant de l’en-tête pour produire `trial.img`. Un modèle accepté ne prouve ni l’identité du téléphone ni la provenance du ramdisk. Si l’entrée est refusée, revérifiez le micrologiciel et le modèle.

Pour étudier le format de partition uniquement, ajoutez `--with-footer` avec un nouveau dossier de sortie. Vous obtiendrez aussi un fichier `boot-unsigned.img` de 128 MiB qui conserve l’ordre des propriétés du micrologiciel. L’outil AOSP fourni écrit et vérifie un pied de page SHA-256. L’algorithme est NONE et il n’y a pas de signature du constructeur. Les contrôles internes établissent seulement la cohérence. Conservez les deux fichiers dans un espace privé, hors de la distribution des sources.

**Quand s’arrêter** — Renoncez à toute opération sur les partitions si la restauration est incertaine, si le téléphone ou le micrologiciel diffère, si vous n’avez pas la sauvegarde d’origine ou si le noyau actif reste à identifier. Le kit ne contient aucune commande de flash automatique, de modification de vbmeta ou d’écriture de dtbo. Dans un terminal Android, vérifiez d’abord que `uname -r` affiche `4.14.190-perf-mi9ds`. Examinez ensuite `cat /proc/modules`, `cat /proc/mounts`, `getenforce`, les alertes au démarrage et les journaux des pilotes. L’écran d’accueil MIUI ne permet pas d’identifier le noyau actif. Consignez séparément le lecteur d’empreintes, la luminosité, les appels et données mobiles, le Wi-Fi, le Bluetooth, l’enregistrement et la lecture, la charge et la veille. Signalez les points non testés.

## 2. Configurer Debian dans Droidspaces

Sur Android, terminez l’autorisation et les contrôles du service d’arrière-plan de Droidspaces. La configuration de référence utilisait la version 7.6.0, un seul système Debian 13 ARM64, systemd, le NAT et une image dédiée. Vérifiez le démarrage d’Android et du conteneur, le DNS et l’accès aux paquets avant d’activer le démarrage automatique. Dans l’application, redirigez le port TCP 2222 vers le port 22 du conteneur pour les seules sources de confiance. Laissez le port 5901 sans redirection. Pour le GPU, activez `enable_gpu_mode` tout en laissant l’accès général au matériel désactivé. Le pilote Mesa réellement utilisé doit prendre en charge KGSL. Les paquets de la distribution n’incluent pas forcément ce support.

Dans un terminal administrateur de Debian, confirmez l’existence d’un compte ordinaire et vérifiez le service SSH. Examinez les paquets Mesa installés, les versions bloquées et le détail des changements proposés. Installez uniquement les dépendances manquantes. Voici les noms de paquets courants sur un système neuf.

```bash
dpkg --print-architecture
systemctl is-system-running
apt-mark showhold
apt update
apt install openssh-server xfce4 dbus-x11 tigervnc-standalone-server tigervnc-tools xauth x11-utils x11-xserver-utils fonts-noto-cjk fontconfig mesa-utils python3 iproute2
fc-cache -f
```

Sous Debian, créez un mot de passe VNC distinct avec le compte ordinaire du bureau. Ne réutilisez pas les mots de passe SSH ou du système.

```bash
umask 077
mkdir -p "$HOME/.config/mi9-vnc"
tigervncpasswd "$HOME/.config/mi9-vnc/passwd"
```

Placez `deploy/debian` dans un répertoire du conteneur contrôlé par l’administrateur. Examinez son contenu, puis exécutez les commandes suivantes en tant que root du conteneur. L’installateur requiert le NAT de Droidspaces, ARM64, systemd et un compte ordinaire. Il s’arrête en présence de fichiers de même nom. Comparez d’abord les fichiers de bureau existants. Évitez de réinstaller par-dessus une configuration fonctionnelle.

```bash
cd deploy/debian
bash install.sh LINUX_USER
systemctl cat mi9-desktop.service
systemctl start mi9-desktop.service
sh check.sh
```

Une fois le bureau opérationnel, l’administrateur du conteneur peut activer son démarrage avec `systemctl enable mi9-desktop.service`. Droidspaces gère séparément le lancement du conteneur après le démarrage d’Android. Pour arrêter et désactiver le bureau, utilisez `systemctl disable --now mi9-desktop.service`. En cas d’erreur, commencez par `journalctl -u mi9-desktop.service -b`. Si des carrés remplacent encore les caractères dans les titres après un changement de police, enregistrez votre travail et rouvrez la session XFCE complète.

## 3. Connexion SSH depuis l’ordinateur

Sur l’ordinateur, vérifiez que le nom de fichier cible est disponible et créez une clé dédiée.

```bash
ssh-keygen -t ed25519 -f ~/.ssh/mi9_lab_ed25519
```

Ajoutez uniquement la ligne du fichier `.pub` à `~/.ssh/authorized_keys` du compte ordinaire du conteneur. Le répertoire et le fichier doivent lui appartenir, avec les permissions 700 et 600 respectivement. Avant de démarrer SSH, vérifiez `sshd -t`, l’empreinte de la clé d’hôte, les comptes autorisés et les méthodes d’authentification. Comparez l’empreinte à la connexion. Le serveur SSH doit autoriser la redirection locale vers `127.0.0.1:5901`. Le kit conserve la politique d’authentification en place.

Copiez `deploy/ssh-config.example` dans votre répertoire personnel sur l’ordinateur. Remplacez les valeurs d’hôte et d’utilisateur et intégrez le contenu à `~/.ssh/config`. Laissez la connexion `ssh mi9-lab` ouverte. Dans le client VNC de l’ordinateur, indiquez `127.0.0.1` sur le port `15901`. Dans Xshell, utilisez l’adresse locale du téléphone, le port 2222, le nom du compte ordinaire et votre clé privée, puis ajoutez la même redirection locale. Le modèle publié limite l’écoute VNC à l’interface de bouclage du conteneur. AVNC sur le téléphone a donc aussi besoin d’un tunnel local. La connexion directe à l’adresse du conteneur utilisée sur le téléphone de développement est extérieure à ce modèle.

Avec le compte ordinaire, lancez `mi9-gpu` pour identifier le moteur de rendu et `mi9-gpu-check` pour un bref essai de shader et de relecture de pixels. Ne concluez à l’accélération matérielle que si KGSL est accessible, le pilote Mesa compatible et le moteur de rendu identifié comme Adreno 640. Utilisez `mi9-software glxinfo -B` comme témoin logiciel. L’affichage du serveur VNC reste logiciel et les applications reviennent automatiquement au rendu logiciel en cas d’échec de la détection. Ne donnez jamais à tous les utilisateurs les droits d’écriture sur le périphérique GPU.

---

Suite · [Paquets de la version et fichiers sources](TOOLS.md)

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)
