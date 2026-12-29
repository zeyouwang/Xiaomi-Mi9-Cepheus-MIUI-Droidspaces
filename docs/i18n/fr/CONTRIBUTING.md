# Contribuer au projet

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)

[Accueil en français](../README.fr.md) · [Documentation](INDEX.md) · [Portée des licences](LICENSE.md) · [Examen avant publication](REVIEW.md)

## Signaler un problème

Commencez par le [relevé des essais](STATUS.md) et la [liste de vérification](CHECKLIST.md). Le même symptôme peut apparaître à des étapes différentes. Indiquez la dernière étape dont la réussite est certaine. Ne répétez jamais un flash ou une écriture en échec dans le seul but de signaler un problème.

| Information | Éléments à fournir |
| --- | --- |
| Versions | Nom de code de l’appareil, région et version complète de MIUI, version d’Android et noyau actif |
| Origine | Commit ou nom du paquet, étiquette de version, révision de l’installateur et versions des outils concernés |
| Étape | Contrôle, compilation, sauvegarde, première confirmation, relecture après écriture, démarrage à froid, conteneur ou bureau |
| Comportement | Étapes minimales, résultats attendu et réel, quelques lignes d’erreur expurgées et dernier état fonctionnel |
| Preuves | Ordinateur, simulation, téléphone de développement ou essai physique de cette version précise. Signalez les points non testés. |

**Gardez privés** les images boot, ramdisks, copies de partitions, journaux bruts, numéros de série, IMEI, adresses MAC et réseau, codes QR, mots de passe, clés et captures d’écran contenant des chemins personnels. Si vous ignorez si un fichier contient des informations sensibles, résumez-le. Évitez de publier des détails de sécurité exploitables ou des données privées réelles dans les signalements publics.

## Code et documentation

1. Expliquez la raison du changement et la méthode de test. Citez le projet d’origine, le commit exact, le périmètre et les mentions applicables. Conservez les crédits et les licences. Identifiez les modifications du noyau et leurs dates. Ne proposez que des contributions sur lesquelles vous avez les droits nécessaires.
2. Examinez les fichiers non suivis et les modifications déjà indexées. Gardez les résultats de compilation, archives d’origine et fichiers de l’appareil hors du dépôt. Pour les changements qui écrivent sur le téléphone, documentez les échecs et les vérifications de restauration. Distinguez les simulations des résultats sur appareil physique.
3. Maintenez ensemble les présentations et guides en chinois simplifié, anglais, turc, japonais, indonésien, portugais et français. Préservez les commandes, modèles, empreintes, avertissements et limites de validité. Vérifiez que les liens comme [installation et restauration](MAGISK.md) restent dans la langue du lecteur.
4. Exécutez le contrôle hors ligne ci-dessous dans une copie de travail complète. Il vérifie les liens du projet et les valeurs importantes entre les langues. Contrôlez séparément la disponibilité des destinations externes.

```bash
python3 -I -B tools/check-docs.py
git diff --check
```

Si les sources de RC1 sont intactes, lancez `bash build.sh check` sous Linux. Pour les modifications, utilisez un nouveau répertoire et `bash build.sh edited`, puis examinez les changements séparément. Préservez les manifestes et étiquettes de RC1. Pour une nouvelle version, actualisez ensemble les sources, les correctifs, les empreintes et la portée des essais.

---

[Accueil en français](../README.fr.md) · [Sommaire des guides](INDEX.md)
