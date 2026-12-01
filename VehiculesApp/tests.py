from EntrepriseApp.tests import ApiTestBase

DONNEES = {'immatriculation': '300TU3003', 'type_vehicule': 'camionnette', 'capacite_kg': 1200}


class VehiculeApiTests(ApiTestBase):
    def url(self, vehicule):
        return f'/api/vehicules/{vehicule.pk}/'

    def test_lecture_authentifiee_200(self):
        self.connecter(self.chargeur_a)
        self.assertEqual(self.client.get('/api/vehicules/').status_code, 200)

    def test_anonyme_401(self):
        self.assertEqual(self.client.get('/api/vehicules/').status_code, 401)

    def test_chargeur_post_403(self):
        self.connecter(self.chargeur_a)
        self.assertEqual(self.client.post('/api/vehicules/', DONNEES, format='json').status_code, 403)

    def test_transporteur_post_201_entreprise_deduite(self):
        self.connecter(self.transporteur_a)
        donnees = {**DONNEES, 'entreprise': self.transporteur_b.entreprise.pk}
        reponse = self.client.post('/api/vehicules/', donnees, format='json')
        self.assertEqual(reponse.status_code, 201)
        self.assertEqual(reponse.data['entreprise'], self.transporteur_a.entreprise.pk)

    def test_patch_vehicule_autre_transporteur_403(self):
        self.connecter(self.transporteur_a)
        reponse = self.client.patch(self.url(self.vehicule_b), {'disponible': False}, format='json')
        self.assertEqual(reponse.status_code, 403)

    def test_patch_son_vehicule_200(self):
        self.connecter(self.transporteur_a)
        reponse = self.client.patch(self.url(self.vehicule_a), {'disponible': False}, format='json')
        self.assertEqual(reponse.status_code, 200)

    def test_admin_delete_204(self):
        self.connecter(self.admin_a)
        self.assertEqual(self.client.delete(self.url(self.vehicule_b)).status_code, 204)
