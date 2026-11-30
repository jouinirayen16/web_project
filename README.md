# TransConnect

Plateforme Django de mise en relation entre entreprises chargeurs et transporteurs.

## Applications

- **EntrepriseApp** : utilisateurs, entreprises, inscription et mixins d'accès (transporteur / chargeur)
- **ExpeditionsApp** : publication et gestion des expéditions par les chargeurs
- **VehiculesApp** : flotte de véhicules des transporteurs
- **OffresApp** : offres déposées par les transporteurs sur les expéditions

## Lancer le projet

```bash
uv sync
uv run python manage.py migrate
uv run python manage.py runserver
```

## Comptes

- Inscription : `/comptes/inscription/`
- Connexion : `/comptes/login/`
