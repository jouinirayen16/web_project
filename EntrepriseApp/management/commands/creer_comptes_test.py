import os

from django.core.management.base import BaseCommand, CommandError
from EntrepriseApp.models import Entreprise, Utilisateur

COMPTES = [
    ('chargeur_a', 'chargeur', 'Entreprise chargeur A', 'chargeur', '1000001AAM001'),
    ('chargeur_b', 'chargeur', 'Entreprise chargeur B', 'chargeur', '1000002AAM002'),
    ('transporteur_a', 'transporteur', 'Entreprise transporteur A', 'transporteur', '1000003AAM003'),
    ('transporteur_b', 'transporteur', 'Entreprise transporteur B', 'transporteur', '1000004AAM004'),
    ('admin_a', 'administrateur', None, None, None),
]


class Command(BaseCommand):
    help = "Crée les comptes de test du workshop sécurité (mot de passe lu dans COMPTES_TEST_PASSWORD)."

    def handle(self, *args, **options):
        mot_de_passe = os.environ.get('COMPTES_TEST_PASSWORD')
        if not mot_de_passe:
            raise CommandError("Définissez COMPTES_TEST_PASSWORD dans le fichier .env.")
        for index, (username, role, raison_social, type_entreprise, matricule) in enumerate(COMPTES, start=1):
            utilisateur = Utilisateur.objects.filter(username=username).first()
            if utilisateur is None:
                utilisateur = Utilisateur(
                    username=username,
                    email=f'{username}@gmail.com',
                    telephone=f'{index:08d}',
                )
            utilisateur.role = role
            utilisateur.set_password(mot_de_passe)
            utilisateur.save()
            if raison_social:
                Entreprise.objects.update_or_create(
                    gerant=utilisateur,
                    defaults={
                        'raison_social': raison_social,
                        'matricule_fiscal': matricule,
                        'type_entreprise': type_entreprise,
                        'adresse': f'{raison_social}, zone industrielle, Sousse',
                    },
                )
            self.stdout.write(f'{username} ({role}) prêt')
