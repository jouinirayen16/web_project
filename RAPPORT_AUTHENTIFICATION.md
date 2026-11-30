# Rapport : authentification et autorisation

L'**authentification** répond à la question « qui es-tu ? ». Elle vérifie l'identité de l'utilisateur (nom d'utilisateur et mot de passe via `LoginView`) puis l'enregistre dans la session pour que Django remplisse `request.user` à chaque requête. `LoginRequiredMixin` et `@login_required` se contentent de vérifier que cette étape a eu lieu.

L'**autorisation** répond à la question « as-tu le droit de faire cette action sur cet objet ? ». Elle dépend du rôle (`TransporteurRequisMixin`, `ChargeurRequisMixin` via `UserPassesTestMixin`, réponse 403) et de l'appartenance de l'objet (`get_queryset()` filtré sur `request.user.entreprise`, réponse 404).

La manipulation de la section VII le montre : le transporteur A, pourtant bien connecté, pouvait ouvrir `/vehicules/<pk>/modifier/` et `/vehicules/<pk>/supprimer/` sur un véhicule du transporteur B, car `UpdateView` et `DeleteView` chargeaient l'objet depuis `Vehicule.objects.all()`. Être authentifié ne suffisait donc pas. Après l'ajout de `VehiculesDeMonEntrepriseMixin`, le véhicule de B est introuvable pour A (404), sans même lui confirmer qu'il existe, alors que B garde l'accès. Le même principe est appliqué aux expéditions (un chargeur ne modifie ou ne supprime que les siennes) et aux offres (un transporteur ne supprime que les siennes).

Enfin, masquer un bouton dans un template n'est qu'un confort d'affichage : la vraie protection se trouve toujours dans la vue, et tout ce qui concerne l'appartenance (entreprise, transporteur) est décidé côté serveur à partir de `request.user`, jamais à partir d'une valeur envoyée par le client.
