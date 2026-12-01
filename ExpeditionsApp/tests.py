from EntrepriseApp.tests import ApiTestBase
from OffresApp.models import Offre

DONNEES = {
    'ville_depart': 'Sousse', 'ville_arrive': 'Tunis', 'poids_kg': '100.00',
    'date_souhaitee': '2026-12-25', 'description': 'Expédition de test',
}


class ExpeditionMatriceTests(ApiTestBase):
    def url(self, expedition):
        return f'/api/expeditions/{expedition.pk}/'

    def test_03_chargeur_lecture_200(self):
        self.connecter(self.chargeur_a)
        self.assertEqual(self.client.get('/api/expeditions/').status_code, 200)

    def test_04_transporteur_post_403(self):
        self.connecter(self.transporteur_a)
        self.assertEqual(self.client.post('/api/expeditions/', DONNEES, format='json').status_code, 403)

    def test_05_chargeur_post_201_entreprise_deduite(self):
        self.connecter(self.chargeur_a)
        donnees = {**DONNEES, 'entreprise': self.chargeur_b.entreprise.pk}
        reponse = self.client.post('/api/expeditions/', donnees, format='json')
        self.assertEqual(reponse.status_code, 201)
        self.assertEqual(reponse.data['entreprise'], self.chargeur_a.entreprise.pk)

    def test_06_patch_expedition_autre_chargeur_403(self):
        self.connecter(self.chargeur_a)
        reponse = self.client.patch(self.url(self.expedition_b), {'description': 'x'}, format='json')
        self.assertEqual(reponse.status_code, 403)

    def test_07_patch_sa_propre_expedition_200(self):
        self.connecter(self.chargeur_a)
        reponse = self.client.patch(self.url(self.expedition_a), {'description': 'modifiée'}, format='json')
        self.assertEqual(reponse.status_code, 200)

    def test_08_delete_sa_propre_expedition_204(self):
        self.connecter(self.chargeur_a)
        self.assertEqual(self.client.delete(self.url(self.expedition_a)).status_code, 204)

    def test_09_admin_delete_204(self):
        self.connecter(self.admin_a)
        self.assertEqual(self.client.delete(self.url(self.expedition_b)).status_code, 204)

    def test_10_transporteur_delete_403(self):
        self.connecter(self.transporteur_a)
        self.assertEqual(self.client.delete(self.url(self.expedition_b)).status_code, 403)

    def test_patch_ne_change_pas_entreprise(self):
        self.connecter(self.chargeur_a)
        self.client.patch(self.url(self.expedition_a), {'entreprise': self.chargeur_b.entreprise.pk}, format='json')
        self.expedition_a.refresh_from_db()
        self.assertEqual(self.expedition_a.entreprise, self.chargeur_a.entreprise)


class ExpeditionOffresActionTests(ApiTestBase):
    def setUp(self):
        Offre.objects.create(
            prix='500.00', delai_jours=2, transporteur=self.transporteur_a.entreprise,
            expedition=self.expedition_a, vehicule=self.vehicule_a,
        )

    def url(self):
        return f'/api/expeditions/{self.expedition_a.pk}/offres/'

    def test_chargeur_proprietaire_200(self):
        self.connecter(self.chargeur_a)
        reponse = self.client.get(self.url())
        self.assertEqual(reponse.status_code, 200)
        self.assertEqual(len(reponse.data), 1)

    def test_autre_chargeur_403(self):
        self.connecter(self.chargeur_b)
        self.assertEqual(self.client.get(self.url()).status_code, 403)

    def test_transporteur_403(self):
        self.connecter(self.transporteur_b)
        self.assertEqual(self.client.get(self.url()).status_code, 403)

    def test_admin_200(self):
        self.connecter(self.admin_a)
        self.assertEqual(self.client.get(self.url()).status_code, 200)
