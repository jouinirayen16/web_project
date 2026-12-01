import secrets
from datetime import timedelta

from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import AccessToken
from EntrepriseApp.models import Entreprise, Utilisateur
from ExpeditionsApp.models import Expedition
from VehiculesApp.models import Vehicule

MOT_DE_PASSE = secrets.token_urlsafe(16)


class ApiTestBase(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.chargeur_a = cls.creer_compte('chargeur_a', 'chargeur', 'Entreprise chargeur A', '1000001AAM001')
        cls.chargeur_b = cls.creer_compte('chargeur_b', 'chargeur', 'Entreprise chargeur B', '1000002AAM002')
        cls.transporteur_a = cls.creer_compte('transporteur_a', 'transporteur', 'Entreprise transporteur A', '1000003AAM003')
        cls.transporteur_b = cls.creer_compte('transporteur_b', 'transporteur', 'Entreprise transporteur B', '1000004AAM004')
        cls.admin_a = cls.creer_compte('admin_a', 'administrateur')
        cls.expedition_a = cls.creer_expedition(cls.chargeur_a)
        cls.expedition_b = cls.creer_expedition(cls.chargeur_b)
        cls.vehicule_a = Vehicule.objects.create(
            immatriculation='100TU1001', type_vehicule='fourgon', capacite_kg=3000,
            entreprise=cls.transporteur_a.entreprise,
        )
        cls.vehicule_b = Vehicule.objects.create(
            immatriculation='200TU2002', type_vehicule='fourgon', capacite_kg=3000,
            entreprise=cls.transporteur_b.entreprise,
        )

    @staticmethod
    def creer_compte(username, role, raison_social=None, matricule=None):
        utilisateur = Utilisateur.objects.create_user(
            username=username, email=f'{username}@gmail.com', password=MOT_DE_PASSE,
            role=role, telephone='12345678',
        )
        if raison_social:
            Entreprise.objects.create(
                raison_social=raison_social, matricule_fiscal=matricule,
                type_entreprise='transporteur' if role == 'transporteur' else 'chargeur',
                adresse=f'{raison_social}, zone industrielle, Sousse', gerant=utilisateur,
            )
        return utilisateur

    @staticmethod
    def creer_expedition(chargeur):
        return Expedition.objects.create(
            ville_depart='Sousse', ville_arrive='Tunis', date_souhaitee='2026-12-20',
            poids_kg='100.00', description='Expédition de test', entreprise=chargeur.entreprise,
        )

    def connecter(self, utilisateur):
        token, _ = Token.objects.get_or_create(user=utilisateur)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')


class AuthentificationTests(ApiTestBase):
    def test_anonyme_401(self):
        self.assertEqual(self.client.get('/api/expeditions/').status_code, 401)

    def test_token_invalide_401(self):
        self.client.credentials(HTTP_AUTHORIZATION='Token abc')
        self.assertEqual(self.client.get('/api/expeditions/').status_code, 401)

    def test_obtenir_token_drf(self):
        reponse = self.client.post('/api/auth/token/', {'username': 'chargeur_a', 'password': MOT_DE_PASSE}, format='json')
        self.assertEqual(reponse.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {reponse.data['token']}")
        self.assertEqual(self.client.get('/api/expeditions/').status_code, 200)

    def test_session(self):
        self.assertTrue(self.client.login(username='chargeur_a', password=MOT_DE_PASSE))
        self.assertEqual(self.client.get('/api/expeditions/').status_code, 200)

    def test_jwt_paire_et_appel(self):
        reponse = self.client.post('/api/auth/jwt/', {'username': 'chargeur_a', 'password': MOT_DE_PASSE}, format='json')
        self.assertEqual(reponse.status_code, 200)
        self.assertIn('access', reponse.data)
        self.assertIn('refresh', reponse.data)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {reponse.data['access']}")
        self.assertEqual(self.client.get('/api/expeditions/').status_code, 200)

    def test_jwt_refresh(self):
        reponse = self.client.post('/api/auth/jwt/', {'username': 'chargeur_a', 'password': MOT_DE_PASSE}, format='json')
        refresh = self.client.post('/api/auth/jwt/refresh/', {'refresh': reponse.data['refresh']}, format='json')
        self.assertEqual(refresh.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.data['access']}")
        self.assertEqual(self.client.get('/api/expeditions/').status_code, 200)

    def test_jwt_expire_401(self):
        jeton = AccessToken.for_user(self.chargeur_a)
        jeton.set_exp(lifetime=-timedelta(seconds=1))
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {jeton}')
        self.assertEqual(self.client.get('/api/expeditions/').status_code, 401)

    def test_jwt_falsifie_401(self):
        jeton = str(AccessToken.for_user(self.chargeur_a))
        entete, contenu, signature = jeton.split('.')
        signature = ('A' if signature[0] != 'A' else 'B') + signature[1:]
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {entete}.{contenu}.{signature}')
        self.assertEqual(self.client.get('/api/expeditions/').status_code, 401)


class EntrepriseApiTests(ApiTestBase):
    def test_lecture_authentifiee(self):
        self.connecter(self.transporteur_a)
        self.assertEqual(self.client.get('/api/entreprises/').status_code, 200)

    def test_ecriture_non_exposee(self):
        self.connecter(self.admin_a)
        self.assertEqual(self.client.post('/api/entreprises/', {}, format='json').status_code, 405)
