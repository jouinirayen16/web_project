# TransConnect

Plateforme Django de mise en relation entre entreprises chargeurs et transporteurs.

## Applications

- **EntrepriseApp** : utilisateurs, entreprises, inscription et mixins d'accès (transporteur / chargeur)
- **ExpeditionsApp** : publication et gestion des expéditions par les chargeurs
- **VehiculesApp** : flotte de véhicules des transporteurs
- **OffresApp** : offres déposées par les transporteurs sur les expéditions

## Lancer le projet

Copier `.env.example` en `.env` et renseigner `DJANGO_SECRET_KEY` (et `COMPTES_TEST_PASSWORD` pour les comptes de test). Le fichier `.env` est ignoré par Git.

```bash
uv sync
uv run python manage.py migrate
uv run python manage.py creer_comptes_test
uv run python manage.py runserver
```

## Comptes

- Inscription : `/comptes/inscription/`
- Connexion : `/comptes/login/`

Comptes de test (mot de passe lu dans `.env`, jamais versionné) :

| Compte | Rôle | Entreprise |
| --- | --- | --- |
| chargeur_a | chargeur | Entreprise chargeur A |
| chargeur_b | chargeur | Entreprise chargeur B |
| transporteur_a | transporteur | Entreprise transporteur A |
| transporteur_b | transporteur | Entreprise transporteur B |
| admin_a | administrateur | aucune |

## API REST

| Route | Rôle |
| --- | --- |
| `/api/` | racine de l'API (Browsable API) |
| `/api/entreprises/`, `/api/expeditions/`, `/api/vehicules/`, `/api/offres/` | ressources |
| `/api/expeditions/{id}/offres/` | offres reçues par une expédition |
| `/api-auth/login/` | connexion par session pour la Browsable API |
| `/api/auth/token/` | token DRF |
| `/api/auth/jwt/`, `/api/auth/jwt/refresh/` | paire de jetons JWT et renouvellement |

Filtres (`django-filter`), recherche (`?search=`), tri (`?ordering=`) et pagination (10 éléments) sont actifs sur les listes.

## Workshop Sécurité -- Partie A

### Trois failles observées (API ouverte)

1. **Création anonyme** : un `POST /api/expeditions/` sans aucun compte crée une expédition (201).
2. **Suppression anonyme** : un `DELETE /api/expeditions/<id>/` sans compte supprime l'expédition de n'importe quelle entreprise (204).
3. **Confiance dans le client** : le champ `entreprise` est choisi dans le corps de la requête, donc n'importe qui peut publier une expédition au nom d'une autre entreprise (même problème pour `entreprise` d'un véhicule et `transporteur` d'une offre).

### Matrice de tests 401 / 403

| # | Compte | Requête | Attendu | Observé |
| --- | --- | --- | --- | --- |
| 1 | Anonyme | GET /api/expeditions/ | 401 | 401 |
| 2 | Token invalide | GET avec `Authorization: Token abc` | 401 | 401 |
| 3 | chargeur_a | GET /api/expeditions/ | 200 | 200 |
| 4 | transporteur_a | POST /api/expeditions/ | 403 | 403 (« Réservé aux chargeurs. ») |
| 5 | chargeur_a | POST valide avec `"entreprise": <pk de B>` | 201, entreprise = A | 201, entreprise = A |
| 6 | chargeur_a | PATCH d'une expédition de chargeur_b | 403 | 403 |
| 7 | chargeur_a | PATCH de sa propre expédition | 200 | 200 |
| 8 | chargeur_a | DELETE de sa propre expédition | 204 | 204 |
| 9 | admin_a | DELETE de n'importe quelle expédition | 204 | 204 |
| 10 | transporteur_a | DELETE d'une expédition de test de chargeur_b | 403 | 403 |

Résultats obtenus avec curl (Token) sur le serveur de développement, et rejoués par la suite de tests automatisés.

### Questions

1. **Pourquoi le cas 1 renvoie 401 et le cas 4 renvoie 403 ?** Dans le cas 1, l'utilisateur n'est pas identifié : c'est un échec d'authentification, DRF répond 401 avec l'en-tête `WWW-Authenticate: Token` pour indiquer comment s'identifier. Dans le cas 4, transporteur_a est bien identifié, mais son rôle ne l'autorise pas à créer une expédition : c'est un échec d'autorisation, donc 403.
2. **SessionAuthentication en premier** : le cas 1 renvoie 403 au lieu de 401 (« Authentication credentials were not provided. »), sans en-tête `WWW-Authenticate`. `SessionAuthentication` ne définit pas `authenticate_header()`, et DRF ne peut pas répondre 401 sans cet en-tête, il se rabat donc sur 403. L'ordre d'origine (Token en premier) a été remis.
3. **Un chargeur peut passer sa propre expédition à « livrée » via PATCH** : ce n'est pas acceptable, le statut suit un cycle de vie (publiée, attribuée, en cours, livrée) dont certaines étapes dépendent du transporteur ou de l'acceptation d'une offre. Il faudrait mettre `statut` en lecture seule dans le serializer et passer par des actions dédiées (`annuler`, `confirmer_livraison`...) qui vérifient la transition autorisée et le rôle de l'appelant.

## Sécurité

### Matrice des droits appliquée

| Ressource | Lecture | Création | Modification / suppression |
| --- | --- | --- | --- |
| Expedition | Tout utilisateur authentifié | Chargeur (`IsChargeur`), entreprise déduite de l'utilisateur | Chargeur propriétaire ou admin (`IsOwnerEntrepriseOrAdmin`) |
| Offre | Transporteur : ses offres ; chargeur : les offres reçues sur ses expéditions ; admin : tout (`get_queryset`) | Transporteur (`IsTransporteur`), transporteur déduit de l'utilisateur, véhicule de sa propre entreprise | Transporteur propriétaire ou admin (`owner_field = 'transporteur'`) |
| Vehicule | Tout utilisateur authentifié | Transporteur (`IsTransporteur`), entreprise déduite de l'utilisateur | Transporteur propriétaire ou admin |
| Entreprise | Tout utilisateur authentifié | Non exposé (405) | Non exposé (405) |
| `/api/expeditions/{id}/offres/` | Chargeur propriétaire de l'expédition ou admin | | |

Points complémentaires :

- `entreprise` (Expedition, Vehicule), `transporteur` et `statut` (Offre) sont en lecture seule dans les serializers : la valeur vient toujours de `request.user`.
- `IsOwnerEntrepriseOrAdmin` lit l'attribut `owner_field` de la vue (`entreprise` par défaut, `transporteur` pour les offres) : une seule permission pour les trois ressources.
- Le serializer d'Offre compare `vehicule.entreprise` à l'entreprise de l'utilisateur connecté, puis rejoue les règles métier de `Offre.clean()` (expédition publiée, véhicule disponible, capacité, offre en double), qu'un `ModelSerializer` n'appelle pas tout seul.
- Un admin est reconnu par `role == 'administrateur'` (et non `is_staff`).
- La `SECRET_KEY` est lue depuis `.env` ; aucun mot de passe ni token n'est versionné.

### JWT

Le payload d'un jeton d'accès contient `token_type`, `exp`, `iat`, `jti` et `user_id`. `USER_ID_FIELD = 'user_id'` est nécessaire car la clé primaire de `Utilisateur` est `user_id`.

**Pourquoi ne jamais mettre d'information secrète dans un JWT ?** Le payload est seulement encodé en base64, pas chiffré : n'importe qui qui intercepte ou reçoit le jeton peut le décoder et le lire. La signature garantit seulement que le contenu n'a pas été modifié.

Vérifications : jeton valide 200, jeton expiré 401, jeton renouvelé via `/api/auth/jwt/refresh/` 200, jeton dont un caractère de la signature est modifié 401.

### Comparaison Token DRF / JWT

| Critère | Token DRF | JWT (SimpleJWT) |
| --- | --- | --- |
| Où est-il vérifié ? | En base de données (table `authtoken_token`) à chaque requête | Localement, par vérification de la signature avec la `SECRET_KEY`, sans requête en base |
| Durée de vie | Illimitée, un seul token par utilisateur | Courte pour l'access token (15 min), plus longue pour le refresh token (1 jour) |
| Comment le révoquer ? | Supprimer la ligne du token en base | Attendre l'expiration de l'access token ; révoquer le refresh token demande une liste noire |
| Idéal pour... | Scripts, outils internes, intégrations simples côté serveur | Applications mobiles, SPA, ERP et architectures distribuées |

### Pourquoi un transporteur ne doit pas voir les offres de ses concurrents ?

Les offres contiennent les prix et délais proposés. Un transporteur qui les verrait pourrait systématiquement proposer juste en dessous, ce qui fausse la mise en concurrence, et ce sont des données commerciales confidentielles des autres entreprises. Seul le chargeur propriétaire de l'expédition (qui choisit l'offre) et l'admin y ont accès.

### Résultat des tests

```bash
uv run python manage.py test
```

41 tests, tous OK : authentification (anonyme, token invalide, Token, session, JWT, refresh, jeton expiré, jeton falsifié), matrice 401/403 des expéditions, action `offres`, permissions des véhicules, queryset filtré et permissions des offres, entreprises en lecture seule.
