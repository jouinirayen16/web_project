from EntrepriseApp.tests import ApiTestBase
from OffresApp.models import Offre


class OffreApiTests(ApiTestBase):
    def setUp(self):
        self.offre_a = Offre.objects.create(
            prix='500.00', delai_jours=2, transporteur=self.transporteur_a.entreprise,
            expedition=self.expedition_a, vehicule=self.vehicule_a,
        )
        self.offre_b = Offre.objects.create(
            prix='450.00', delai_jours=3, transporteur=self.transporteur_b.entreprise,
            expedition=self.expedition_b, vehicule=self.vehicule_b,
        )

    def url(self, offre):
        return f'/api/offres/{offre.pk}/'

    def ids(self, reponse):
        return {offre['id'] for offre in reponse.data['results']}

    def test_transporteur_voit_ses_offres(self):
        self.connecter(self.transporteur_a)
        self.assertEqual(self.ids(self.client.get('/api/offres/')), {self.offre_a.pk})

    def test_chargeur_voit_offres_recues(self):
        self.connecter(self.chargeur_b)
        self.assertEqual(self.ids(self.client.get('/api/offres/')), {self.offre_b.pk})

    def test_admin_voit_tout(self):
        self.connecter(self.admin_a)
        self.assertEqual(self.ids(self.client.get('/api/offres/')), {self.offre_a.pk, self.offre_b.pk})

    def test_offre_concurrent_introuvable_404(self):
        self.connecter(self.transporteur_a)
        self.assertEqual(self.client.get(self.url(self.offre_b)).status_code, 404)

    def test_chargeur_post_403(self):
        self.connecter(self.chargeur_a)
        donnees = {'prix': '300.00', 'delai_jours': 1, 'expedition': self.expedition_b.pk, 'vehicule': self.vehicule_a.pk}
        self.assertEqual(self.client.post('/api/offres/', donnees, format='json').status_code, 403)

    def test_transporteur_post_201_transporteur_deduit(self):
        self.connecter(self.transporteur_a)
        donnees = {
            'prix': '300.00', 'delai_jours': 1, 'expedition': self.expedition_b.pk,
            'vehicule': self.vehicule_a.pk, 'transporteur': self.transporteur_b.entreprise.pk,
            'statut': 'acceptee',
        }
        reponse = self.client.post('/api/offres/', donnees, format='json')
        self.assertEqual(reponse.status_code, 201)
        self.assertEqual(reponse.data['transporteur'], self.transporteur_a.entreprise.pk)
        self.assertEqual(reponse.data['statut'], 'proposee')

    def test_vehicule_autre_transporteur_400(self):
        self.connecter(self.transporteur_a)
        donnees = {'prix': '300.00', 'delai_jours': 1, 'expedition': self.expedition_b.pk, 'vehicule': self.vehicule_b.pk}
        reponse = self.client.post('/api/offres/', donnees, format='json')
        self.assertEqual(reponse.status_code, 400)
        self.assertIn('vehicule', reponse.data)

    def test_regles_metier_du_modele_appliquees(self):
        self.connecter(self.transporteur_a)
        donnees = {'prix': '300.00', 'delai_jours': 1, 'expedition': self.expedition_a.pk, 'vehicule': self.vehicule_a.pk}
        self.assertEqual(self.client.post('/api/offres/', donnees, format='json').status_code, 400)

    def test_chargeur_ne_peut_pas_modifier_offre_recue_403(self):
        self.connecter(self.chargeur_a)
        self.assertEqual(self.client.patch(self.url(self.offre_a), {'prix': '1.00'}, format='json').status_code, 403)

    def test_transporteur_modifie_son_offre_200(self):
        self.connecter(self.transporteur_a)
        self.assertEqual(self.client.patch(self.url(self.offre_a), {'prix': '480.00'}, format='json').status_code, 200)

    def test_admin_supprime_204(self):
        self.connecter(self.admin_a)
        self.assertEqual(self.client.delete(self.url(self.offre_b)).status_code, 204)
