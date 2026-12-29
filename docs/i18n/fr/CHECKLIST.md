# Contrôles par étapes et dépannage

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)

Copiez les étapes utiles dans votre carnet d’essais. Notez comment vous avez reconnu une réussite et les conditions qui restent à tester. Modifiez un seul groupe de variables à la fois et conservez la dernière combinaison fonctionnelle.

## Avant de commencer

- [ ] Relevez le nom de code du matériel, la région, la version complète de la ROM, la version d’Android et le noyau actif. Distinguez `cepheus` de `crux`.
- [ ] Confirmez votre autorisation à intervenir sur l’appareil. Sauvegardez les données importantes et gardez vos propres moyens de restauration. Indiquez l’usage de l’image boot d’usine de la même version et de la copie actuellement fonctionnelle.
- [ ] Vérifiez la disposition du stockage, l’en-tête boot et le moyen de restauration. ADB sans fil peut disparaître si Android ne démarre plus. Limitez-vous aux essais sur ordinateur si vous n’avez pas de moyen de restauration opérationnel pour ce téléphone.
- [ ] Relevez le comportement initial du Wi-Fi, du son, de l’affichage, du lecteur d’empreintes, du stockage, de la SIM et de la veille. Laissez les fonctions non testées sans classement dans les résultats de régression ultérieurs.
- [ ] Notez les différences de signature, de chaîne de vérification et de protection à l’exécution. Consultez le [déroulement du démarrage vérifié dans l’AOSP](https://source.android.com/docs/security/features/verifiedboot/boot-flow). Ne présumez pas qu’une image personnalisée démarrera avec un chargeur de démarrage verrouillé.

## Commencer à l’étape qui échoue

| Étape | Résultat attendu | Premiers contrôles en cas d’échec |
| --- | --- | --- |
| A Noyau | La configuration active correspond aux espaces de noms, cgroups et systèmes de fichiers réels | Droits de lecture, origine de la configuration intégrée, architecture, dépendances Kconfig et adéquation du noyau d’origine |
| B Carte | Bonne surcouche, réservations, stockage et nœuds critiques corrects après fusion | Identifiants de carte et disposition d’origine en plus du code de sortie de la fusion |
| C Modules | Les versions des imports recompilés, les index, les droits et l’ordre de chargement concordent | Examiner séparément les versions d’interface, les étiquettes des fichiers et le moment de la première demande |
| D Démarrage temporaire | Plusieurs contrôles d’identité concordent, Android affiche l’écran d’accueil et les données se déverrouillent | Nom du noyau, configuration extraite et identifiant de compilation pour détecter un ancien noyau |
| E MIUI | Comparaison aux journaux d’usine et confirmation des services matériels essentiels | Manifeste de l’appareil et FCM. Distinguer erreurs de chargement, détections conditionnelles et avertissements génériques. |
| F Conteneur | Debian démarre et s’arrête, systemd est PID 1, adresse et DNS fonctionnent | Version de cgroup, moment de prise en compte de l’environnement, capacité de l’image et bail réseau |
| G Charge de travail | SSH, Java, entrées-sorties sur volume et requêtes via le pont fonctionnent | Identité du compte, téléchargements, démon et réseau interne séparément |
| H Bureau | Téléphone et ordinateur accèdent à la session prévue avec titres chinois lisibles et saisie fonctionnelle | Écoute VNC puis tunnel, processus du bureau et polices |
| I GPU | Moteur de rendu, accès au GPU et variation des pixels de la fenêtre concordent | Environnement hérité et témoin de repli logiciel |
| J Redémarrage | Arrêter le conteneur puis redémarrer normalement. Les services reviennent sans lancement manuel. | Identifiants de démarrage, premier déverrouillage, reconnexion Wi-Fi et limitations en arrière-plan |

## Symptômes

### Android et pilotes

| Symptôme | Prochain diagnostic |
| --- | --- |
| Magisk a les droits mais le conteneur manque toujours de fonctions | Examinez `/proc/1/ns` et la configuration active. Distinguez les options de compilation absentes des erreurs d’accès. |
| `disagrees about version of symbol module_layout` | Comparez `Module.symvers` aux versions des anciens modules et recherchez un mélange de compilations. |
| Le module existe mais manque au démarrage | Vérifiez les montages réellement visibles, les dépendances, les noms internes et les journaux SELinux avant la première demande. |
| Android démarre mais signale un problème interne | Recherchez `Vendor interface is incompatible`. Comparez les manifestes du framework et de vendor/ODM du même micrologiciel avant d’attribuer une cause. |
| Une recherche RMNET échoue alors qu’une autre réussit | Contrôlez la version active, le chemin réel et les modules finalement actifs. Notre recherche supplémentaire sous `5.4-gki` échouait alors que le chemin habituel fonctionnait. Vérifiez le réseau mobile avec une SIM. |
| L’émulateur s’arrête à Keymaster | Comparez avec le micrologiciel correspondant intact. Si les deux s’arrêtent là, notez la limite de la simulation et réservez les questions de sécurité matérielle au téléphone. |

### Debian et bureau

| Symptôme | Prochain diagnostic |
| --- | --- |
| `systemd` ne se stabilise pas | Comparez `systemd --version`, `findmnt -t cgroup,cgroup2` et `/proc/1/cgroup`. Cette ancienne configuration ne se transpose pas directement à systemd 258. |
| `docker info` fonctionne mais les tâches échouent | Partez d’une image locale ARM64 pour isoler le téléchargement de l’exécution, puis testez les tâches, volumes, ponts et ports. |
| La première tentative SSH expire après le démarrage | Attendez le Wi-Fi et une adresse du conteneur. Vérifiez l’adresse locale du téléphone, les origines autorisées et la redirection avant un nouvel essai. |
| AVNC fonctionne mais VNC échoue sur l’ordinateur | Vérifiez SSH depuis l’ordinateur, puis le port local, la cible de tunnel autorisée par le serveur et l’adresse réelle d’écoute VNC. |
| Le contenu est lisible mais les titres affichent des carrés | Vérifiez la police des titres et l’heure de lancement de `xfwm4`. Enregistrez le travail et rouvrez la session graphique complète. |
| Le bureau disparaît à l’activation du GPU | Rétablissez l’écoute Xvnc, puis transmettez les réglages GPU aux seules applications. Vérifiez les autorisations X, les groupes, les fichiers ICD et le moteur de rendu. |
| `hardinfo` est installé mais la commande manque | Sous Debian 13, [hardinfo](https://packages.debian.org/trixie/hardinfo) est un paquet de transition. Essayez `hardinfo2` ou `硬件信息` (« Informations sur le matériel »). Un rapport sans test de performance a pris environ 40 secondes. |

## Modèle de retour d’expérience

Donnez assez de précisions pour identifier le problème et seulement les lignes de journal utiles. Retirez noms d’utilisateur, adresses locales, numéros de série, MAC, IMEI, noms des réseaux, clés et jetons. N’incluez que les modifications de configuration pertinentes et évitez les archives de diagnostic complètes.

```md
### Environnement
- Nom de code de l’appareil / SoC / RAM
- Région et version de la ROM / version d’Android / FCM cible
- Version du noyau, commit source et résumé des modifications
- Méthode d’accès root / état de SELinux
- Version de Droidspaces / architecture et version du rootfs / version de systemd
- Versions du pilote graphique et de VNC / mode réseau

### Reproduction minimale
1. Dernier contrôle réussi
2. Unique changement de cette série
3. Première étape en échec et nombre de reproductions

### Éléments de vérification
- Comportements attendu et observé
- Configuration pertinente et extrait de journal expurgé
- Appareil physique, émulateur ou contrôle statique sur ordinateur
- Nouvel essai avec la configuration d’origine
- Points non testés
```

## Autres expériences utiles

Consignez le modèle, la version des logiciels, les conditions, le nombre de répétitions et les mesures. Les données restent limitées pour les points suivants.

- Testez la disponibilité des services avant et après le premier déverrouillage. Mesurez le délai du redémarrage à la connexion sur le même réseau.
- Comparez consommation et température avec le conteneur arrêté, les services seuls puis le bureau au repos. Gardez les mêmes conditions d’écran, de réseau et de charge et notez la durée.
- Coupez puis rétablissez le Wi-Fi. Distinguez changement d’adresse, arrêt d’un service, restrictions d’arrière-plan d’Android et expiration d’un tunnel.
- Testez séparément appels SIM, SMS, données mobiles, écouteur, haut-parleur, microphone et audio Bluetooth.
- Recherchez les dépendances des applications visées envers System V IPC, en particulier la mémoire partagée et les sémaphores interprocessus.
- Testez la restauration sur un téléphone dédié disposant d’un moyen de récupération indépendant. Répétez séparément pour les différentes ROM, mises à niveau du noyau et mises à jour OTA.

---

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)
