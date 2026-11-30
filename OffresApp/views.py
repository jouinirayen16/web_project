from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_http_methods
from django.views.generic import ListView, DetailView
from django.views.generic.edit import CreateView, DeleteView
from EntrepriseApp.mixins import TransporteurRequisMixin
from ExpeditionsApp.models import Expedition
from VehiculesApp.models import Vehicule
from .models import Offre

# FBV (Partie 1)
def liste_offres(request):
    offres = Offre.objects.select_related('transporteur', 'expedition', 'vehicule').order_by('-date_proposition')
    return render(request, 'offres/liste.html', {'offres': offres})

def detail_offre(request, pk):
    offre = get_object_or_404(Offre.objects.select_related('transporteur', 'expedition', 'vehicule'), pk=pk)
    return render(request, 'offres/detail.html', {'offre': offre})

@login_required
@require_http_methods(['GET', 'POST'])
def supprimer_offre(request, pk):
    offre = get_object_or_404(
        Offre, pk=pk, transporteur=getattr(request.user, 'entreprise', None)
    )
    if request.method == 'POST':
        offre.delete()
        return redirect('offres:liste')
    return render(request, 'offres/confirm_delete.html', {'offre': offre})

# CBV (Partie 2)
class OffreListView(ListView):
    model = Offre
    template_name = 'offres/liste.html'
    context_object_name = 'offres'

    def get_queryset(self):
        return Offre.objects.select_related('transporteur', 'expedition', 'vehicule').order_by('-date_proposition')

class OffreDetailView(DetailView):
    model = Offre
    template_name = 'offres/detail.html'
    context_object_name = 'offre'

class OffresDeMonEntrepriseMixin:
    def get_queryset(self):
        return Offre.objects.filter(transporteur=self.request.user.entreprise)

class OffreDeleteView(TransporteurRequisMixin, OffresDeMonEntrepriseMixin, DeleteView):
    model = Offre
    template_name = 'offres/confirm_delete.html'
    success_url = reverse_lazy('offres:liste')

class OffreCreateView(TransporteurRequisMixin, CreateView):
    model = Offre
    fields = ['expedition', 'vehicule', 'prix', 'delai_jours']
    template_name = 'offres/form.html'

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['expedition'].queryset = Expedition.objects.filter(statut='publiee')
        form.fields['vehicule'].queryset = Vehicule.objects.filter(
            entreprise=self.get_entreprise_courante(), disponible=True
        )
        return form

    def get_initial(self):
        initial = super().get_initial()
        expedition_id = self.request.GET.get('expedition')
        if expedition_id:
            initial['expedition'] = expedition_id
        return initial

    def form_valid(self, form):
        form.instance.transporteur = self.get_entreprise_courante()
        try:
            return super().form_valid(form)
        except ValidationError as e:
            form.add_error(None, e.messages if hasattr(e, 'messages') else str(e))
            return self.form_invalid(form)

    def get_success_url(self):
        return reverse('expeditions:detail', kwargs={'reference': self.object.expedition.reference})

    def get_entreprise_courante(self):
        return self.request.user.entreprise
