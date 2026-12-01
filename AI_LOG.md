# Journal d'utilisation de l'IA (AI_LOG.md)

## Entrée 1 : Génération initiale d'une CreateView pour `Offre`
- **Tâche :** Création d'une vue Django permettant aux transporteurs de déposer une offre sur une expédition.
- **Proposition initiale de l'IA :** L'assistant a initialement suggéré une `CreateView` générique standard avec `fields = '__all__'`.
- **Problème identifié (Mass Assignment) :** 
  En exposant `__all__`, le formulaire exposait le champ `statut` (permettant à un transporteur de marquer lui-même son offre `acceptee` sans validation du chargeur) ainsi que les clés de relations directes (choix arbitraire de transporteur sans validation du contexte).
- **Correction apportée :**
  - Remplacement de `fields = '__all__'` par une liste explicite : `fields = ['expedition', 'vehicule', 'prix', 'delai_jours']`.
  - Fixation du `transporteur` côté serveur dans `form_valid()` via l'identifiant passé en URL (`entreprise_id`).
  - Filtrage des expéditions ouvertes (`statut='publiee'`) et des véhicules disponibles appartenant exclusivement au transporteur dans `get_form()`.
  - Gestion gracieuse de `ValidationError` levée par `full_clean()` / `save()` via `form.add_error()`.

## Entrée 2 : Génération du formulaire pour `Vehicule`
- **Tâche :** Création d'un `ModelForm` pour l'entité `Vehicule`.
- **Proposition initiale de l'IA :** Suggestion d'inclure toutes les entreprises disponibles dans le champ `entreprise`.
- **Correction apportée :**
  - Limitation explicite des choix dans le `__init__` du `ModelForm` : restriction du queryset aux entreprises de `type_entreprise='transporteur'`.


## Comparaison FBV vs CBV

| Critère | Function-Based Views (FBV) | Class-Based Views (CBV) |
| :--- | :--- | :--- |
| **Nombre de lignes de code** | Plus verbeux (environ 15 à 25 lignes par vue pour gérer manuellement les requêtes GET/POST, 404, redirections et formulaires). | Très concis (souvent 4 à 8 lignes pour un CRUD standard grâce à `ListView`, `DetailView`, `CreateView`, `UpdateView`, `DeleteView`). |
| **Lisibilité** | Flux impératif très clair : tout le comportement pas à pas (requête -> traitement -> template) est explicite dans la fonction. | Code déclaratif compact, mais le comportement sous-jacent est hérité et implicite. |
| **Personnalisation** | Facile et naturelle pour des cas spécifiques ou non conventionnels (pas besoin de surcharger des méthodes internes). | S'étend par surcharge de méthodes (`get_queryset`, `get_context_data`, `get_form`, `form_valid`), très puissante et réutilisable pour les modèles standards mais plus complexe sur des logiques hors-CRUD. |

## Entrée 3 : Workshop Authentification
- **Tâche :** Connexion / déconnexion, inscription, protection des vues, suppression du paramètre `entreprise_id` et contrôle d'appartenance des objets.
- **Points vérifiés :**
  - `fields` de `InscriptionForm` limités à `username`, `email`, `telephone` : `role`, `is_staff` et `is_superuser` ne sont jamais exposés.
  - `entreprise` retiré de `ExpeditionForm` et `VehiculeForm`, fixé côté serveur depuis `request.user.entreprise`.
  - `clean()` des modèles `Expedition` et `Vehicule` corrigés pour tester `entreprise_id` avant d'accéder à `entreprise` (sinon exception quand le champ n'est pas encore renseigné à la validation du formulaire).
  - `get_queryset()` filtré sur l'entreprise connectée pour la modification et la suppression des véhicules, des expéditions et des offres (404 pour une autre entreprise).
  - Déconnexion uniquement en POST avec `{% csrf_token %}`.

## Entrée 4 : Workshop Sécurisation de l'API
- **Tâche :** Exposition des quatre ressources avec Django REST framework, puis authentification (Basic, Session, Token, JWT) et permissions par rôle et par propriétaire.
- **Points vérifiés :**
  - `entreprise`, `transporteur` et `statut` de l'offre en lecture seule dans les serializers, fixés dans `perform_create()` depuis `request.user`.
  - Un `ModelSerializer` n'appelle pas `Model.clean()` : les règles métier de `Offre` sont rejouées dans `OffreSerializer.validate()`.
  - `USER_ID_FIELD = 'user_id'` pour SimpleJWT, car la clé primaire de `Utilisateur` n'est pas `id`.
  - `SECRET_KEY` déplacée dans `.env` (ignoré par Git), mot de passe des comptes de test lu depuis `.env` et généré aléatoirement dans les tests.
