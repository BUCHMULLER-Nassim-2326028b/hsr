# Happy Studio

Archive locale du client Flash de 2015. Le lanceur Windows charge le décor d’accueil, la zone de connexion et le formulaire d’e-mail d’origine. Ce parcours fonctionne avec les ressources conservées et une réponse de démarrage archivée.

## Démarrer

1. Double-cliquer sur [Lancer Happy Studio.cmd](./Lancer%20Happy%20Studio.cmd). Le script utilise Python 3 et le lecteur Ruffle Windows fourni dans ce dossier.
2. Attendre l’écran « e-mail ». La fenêtre de commande affiche les fichiers chargés et leurs codes HTTP. Le serveur local s’arrête à la fermeture de Ruffle.

Le [diagnostic navigateur](./Diagnostic%20navigateur.cmd) ouvre un lecteur web et son journal sur `127.0.0.1:8765`. Le lecteur Windows est celui avec lequel le parcours jusqu’au formulaire a été vérifié.

## Dossiers

| Chemin | Contenu |
| --- | --- |
| `src/` | Serveur HTTP local et lancement de Ruffle Windows |
| `web/` | Lecteur et journal de diagnostic dans le navigateur |
| `assets/base/` | SWF et JSON de la copie de travail issue de la sauvegarde |
| `assets/captures/` | Réponses et fichiers archivés, conservés octet pour octet |
| `assets/compat/` | Deux SWF adaptés aux limites de Ruffle |
| `runtimes/` | Ruffle Windows et Ruffle Web, avec leurs licences |
| `state/` | Profil Ruffle créé lors du premier lancement |

Git suit le code, les lanceurs et la documentation. Les ressources d’archive, les lecteurs et le profil restent sur disque. Pour déplacer l’installation fonctionnelle vers un autre ordinateur, copier également `assets/` et `runtimes/`.

- [Fonctionnement du client et limites actuelles](./docs/fonctionnement.md)
- [Index des captures et empreintes des fichiers](./docs/captures-2015-08-20.json)
