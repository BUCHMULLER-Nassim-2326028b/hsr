# Fonctionnement de la version archivée

## Du lancement au formulaire

1. Le lanceur Windows démarre un serveur HTTP sur une adresse locale et ouvre le SWF `happy_studio_login_framework_lite.swf` dans Ruffle. Les paramètres transmis au SWF indiquent où charger les SWF, les JSON et les anciens services web. Le profil de lecture utilise l’anglais de Malte, comme la session archivée.
2. Le SWF `lite` lit l’inventaire des ressources, puis ouvre son SWF d’interface de chargement et le `framework_core.swf`. Le serveur sert les fichiers locaux. Lors du chargement de l’inventaire, il réécrit l’ancien domaine CDN vers sa propre adresse.
3. Le cœur lit la configuration et charge ses premières dépendances. Il appelle aussi `FlashInit/GameData`. Le serveur renvoie la réponse publique archivée du 20 août 2015, à 18 h 38 min 42 s UTC. Elle contient les pays et langues, les paramètres, les définitions de l’inventaire et les effets visuels.
4. Le client charge ensuite la police, les textes et la scène `LoginArea.sea`. Il ouvre la zone de connexion et demande `view_emailinput.swf`, le formulaire d’e-mail d’origine.

La capture CDN du même démarrage a fourni quinze fichiers qui manquaient ou différaient dans la sauvegarde. Parmi eux, `happy_studio_config.json` et `core_dependencies.json` décrivent le chargement de la version effectivement servie en août 2015. Les réponses et ressources originales sont conservées dans `assets/captures/`. L’[index des captures](./captures-2015-08-20.json) indique les URL, dates et empreintes SHA-1 de ces quinze fichiers. Le SHA-256 de `GameData-2015-08-20.json` est `d48f0b8184a93d37f75b5aa23be1161ef69d58686055d8cb682f2a9f7000539f`.

## Ce qui se passait après la saisie de l’e-mail

Le bytecode du cœur archivé permet de suivre le parcours historique.

| Étape | Composant | État dans ce projet |
| --- | --- | --- |
| Saisie de l’e-mail | `EmailInputView` utilise `UserChildrenService`, qui appelle `user/children` | Le formulaire se charge. La recherche de comptes dépend du service HTTP d’origine. |
| Choix du profil et saisie du mot de passe | `AvatarLoginView` transmet la connexion à `LoginService` | Cette étape attend une réponse de recherche de comptes puis une réponse du serveur Photon. |
| Entrée dans le monde | `PostLoginFlowControl` appelle `FlashInit/PostLoginData` et `FlashInit/PostLoginUserData` | Les données de session et du joueur restent à retrouver auprès des détenteurs du projet d’origine. |

Le serveur du projet rejoue uniquement la réponse publique `GameData` et les ressources statiques. Il ne contient pas de base de comptes, de service de session ni de serveur Photon. Les connexions TCP de Ruffle Windows sont désactivées pour la lecture locale. Pour un essai du formulaire, utiliser exclusivement une adresse fictive comme `essai@example.invalid`.

Pour aller plus loin sur le client d’origine, les pièces à identifier sont un export autorisé des services HTTP et de l’application Photon, ou une capture de test sans données personnelles qui documente les étapes suivantes. L’objectif atteignable avec les fichiers présents est la présentation locale de l’archive jusqu’au formulaire.

## Ajustements de compatibilité

- **Lecteur Windows.** Le traitement de la réponse complète de `GameData` dépassait la limite de quinze secondes dans le lecteur web lors du diagnostic. Le lanceur Windows utilise Ruffle 0.8.0 avec une limite de quarante-cinq secondes et atteint le formulaire dans les essais locaux.
- **SWF `lite`.** Pendant la recherche des polices, `ReflectionUtils.getAllObjectsOfType` ignore l’accesseur `textSnapshot`, qui levait une exception dans Ruffle.
- **SWF `core`.** Dans `Away3DManager.onRender` et `destroy`, le gestionnaire de threads est utilisé si `Mutex.isSupported` est vrai. Cela évite l’exception répétée dans le rendu quand ces threads sont indisponibles. Le code de rendu ordinaire continue.
- **Captures.** Le cœur archivé d’origine reste disponible pour comparaison. La redirection du CDN est calculée lors du lancement, avec le port local choisi pour cette session.

## Vérification d’un lancement

La fenêtre de commande doit montrer `200` pour `/services/FlashInit/GameData`, `/3d/zones/LoginArea/LoginArea.sea` et `/swf/views/user/login/view_emailinput.swf`. Un `404` sur un autre fichier indique le chemin demandé par le SWF. Le journal enregistre les chemins et les codes HTTP, sans les paramètres de requête.
