# Reconstituer les sources de RC1 à partir des archives d’origine

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)

[Six groupes de correctifs](../../../source/patches/series) · [Révisions fixées](SOURCES.md) · [Manifeste des archives](../../../source/configs/upstream.sha256) · [Outil de reconstitution](../../../tools/reconstruct.py) · [Dépendances de compilation](BUILD.md)

**Sautez cette procédure si vous disposez de l’arbre Git complet.** Elle sert à auditer le portage ou à reconstituer toutes les sources à partir d’un jeu de correctifs. L’outil ne télécharge rien, n’installe aucun logiciel et ne contacte aucun téléphone. Lisez les licences des projets d’origine puis procurez-vous ces quatre archives sur l’ordinateur.

## Sources officielles et noms de fichiers exacts

Placez les quatre fichiers dans le même dossier sous les noms ci-dessous. Les instantanés GitHub conservent leur répertoire de premier niveau. Ceux de l’AOSP commencent à la racine du projet. Évitez les branches susceptibles d’évoluer et les fichiers de substitution renommés. Conservez tous les contrôles.

| Composant | Archive d’origine | Vérification |
| --- | --- | --- |
| SM8150 | [`kernel-073dc077f092daafa947b85fd87b0a5516339098.tar.gz`](https://codeload.github.com/kmou424/android_kernel_xiaomi_sm8150/tar.gz/073dc077f092daafa947b85fd87b0a5516339098) | SHA-256 d’origine |
| AOSP dtc | [`dtc-b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz`](https://android.googlesource.com/platform/external/dtc/+archive/b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz) | 280 entrées |
| AOSP libufdt | [`libufdt-f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz`](https://android.googlesource.com/platform/system/libufdt/+archive/f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz) | 106 entrées |
| MiCode WLAN | [`wlan-31ccc834535a82eaa9ef7134a8ee1d9eeafe8129.tar.gz`](https://codeload.github.com/MiCode/vendor_qcom_opensource_wlan/tar.gz/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) | SHA-256 d’origine |

Pour télécharger manuellement en ligne de commande, exécutez cet exemple Bash sous Linux ou WSL 2. Partez d’un nouveau répertoire et arrêtez au premier échec de téléchargement. Vous pouvez aussi enregistrer chaque fichier avec le navigateur sous le nom indiqué. Gardez les téléchargements des projets d’origine hors du dépôt où vous comptez créer un commit.

```bash
(
  set -eu
  mkdir "$HOME/mi9-inputs"
  cd "$HOME/mi9-inputs"
  curl --fail --location --proto '=https' --proto-redir '=https' --output 'kernel-073dc077f092daafa947b85fd87b0a5516339098.tar.gz' 'https://codeload.github.com/kmou424/android_kernel_xiaomi_sm8150/tar.gz/073dc077f092daafa947b85fd87b0a5516339098'
  curl --fail --location --proto '=https' --proto-redir '=https' --output 'dtc-b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz' 'https://android.googlesource.com/platform/external/dtc/+archive/b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz'
  curl --fail --location --proto '=https' --proto-redir '=https' --output 'libufdt-f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz' 'https://android.googlesource.com/platform/system/libufdt/+archive/f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz'
  curl --fail --location --proto '=https' --proto-redir '=https' --output 'wlan-31ccc834535a82eaa9ef7134a8ee1d9eeafe8129.tar.gz' 'https://codeload.github.com/MiCode/vendor_qcom_opensource_wlan/tar.gz/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129'
)
```

## Reconstitution hors ligne

Utilisez un compte Linux ordinaire, Python 3.10+, GNU tar et Git. Prévoyez au moins 2 GiB pour la reconstitution et 12 GiB supplémentaires pour une compilation intégrale. Placez-vous à la racine contenant `tools/reconstruct.py` et `source/`. Choisissez un nouveau chemin Linux en dehors du paquet, du dépôt et du dossier des entrées. Sous WSL 2, évitez les volumes Windows montés.

```bash
python3 -I -B tools/reconstruct.py "$HOME/mi9-inputs" "$HOME/mi9-rc1-restored"
```

Attendez le message `OK: 73648 files, 45 symlinks, 404 executables` avant de préparer les [dépendances de compilation](BUILD.md). Le contrôle suivant ne compile aucun noyau et ne contacte aucun téléphone.

```bash
cd "$HOME/mi9-rc1-restored" && bash build.sh check
```

Pour une compilation complète, restez dans le répertoire reconstitué et choisissez une nouvelle destination. Adaptez le parallélisme à la mémoire disponible.

```bash
JOBS=6 OUT="$HOME/mi9-rc1-out" bash build.sh
```

Si une étape échoue, écartez le résultat partiel, vérifiez les entrées et recommencez avec une nouvelle destination. La reconstitution locale ne confère pas le droit de redistribuer chaque fichier d’origine. Ne flashez jamais directement `dist/Image-dtb`.

## Pourquoi les empreintes des archives AOSP peuvent varier

Le 29 décembre 2026, deux téléchargements de la même révision Gitiles et l’archive initiale présentaient des différences de `mtime` dans les entrées tar. Noms, types, permissions, tailles et contenus concordaient. Le script `source/scripts/replay.sh` d’origine de RC1 vérifie les empreintes intégrales des quatre archives et fonctionne avec des copies exactes. Le point d’entrée distinct présenté ici laisse ce script et ses manifestes intacts.

- Les archives du noyau et du WLAN doivent toujours correspondre à l’octet près à leurs empreintes SHA-256 de référence.
- Pour les deux petites archives AOSP, seuls les fichiers ordinaires et répertoires prévus sont acceptés. Les chemins en double, les liens et les permissions inattendues sont rejetés. Le script trie et vérifie l’ensemble des enregistrements en mémoire avant d’écrire les seules entrées vérifiées. Les horodatages sont exclus de la comparaison de contenu.
- Chaque enregistrement suit le format `[path, kind, mode, size, sha256]`. Pour les répertoires, le dernier champ est une chaîne vide. Le mode utilise les 12 bits de poids faible. Les enregistrements sont triés par chemin et encodés en JSON ASCII compact, un par ligne terminée par LF. Le SHA-256 porte sur leur concaténation. Les valeurs de référence proviennent des archives d’origine fixées.
- L’arbre final doit être strictement conforme à `MANIFEST.sha256` et `configs/tree.json` de RC1. Tout chemin en trop, fichier manquant, changement de permission ou cible différente d’un lien symbolique entraîne un échec. La reproductibilité binaire demande un essai distinct.

| Archive | SHA-256 de la liste des entrées |
| --- | --- |
| dtc | `0c90cff570ad99b5a282590f936dcb343142146ef667c0049a9024a4537021ac` |
| libufdt | `0c62149fec8fb0fa6588a07b3586ddaa357df0f17d31968026acf4f3951456e0` |

---

Suite · [Reconstruire l’installateur Magisk du Mi 9 RC1](INSTALLER.md)

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)
