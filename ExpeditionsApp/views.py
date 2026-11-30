from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.decorators.http import require_http_methods
from django.views.generic import ListView, DetailView
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from EntrepriseApp.mixins import ChargeurRequisMixin
from .forms import ExpeditionForm
from .models import Expedition

# FBV (Partie 1)
def liste_expeditions(request):
    expeditions = (
        Expedition.objects
        .filter(statut='publiee')
        .select_related('entreprise')
        .order_by('-created_at')
    )
    return render(request, 'expeditions/liste.html', {'expeditions': expeditions})

def detail_expedition(request, reference):
    expedition = get_object_or_404(Expedition, reference=reference)
    offres = (
        expedition.offres
        .select_related('transporteur', 'vehicule')
        .order_by('-date_proposition')
    )
    return render(
        request,
        'expeditions/detail.html',
        {'expedition': expedition, 'offres': offres},
    )

@login_required
@require_http_methods(['GET', 'POST'])
def supprimer_expedition(request, reference):
    expedition = get_object_or_404(
        Expedition,
        reference=reference,
        entreprise=getattr(request.user, 'entreprise', None),
    )
    if request.method == 'POST':
        expedition.delete()
        return redirect('expeditions:liste')
    return render(request, 'expeditions/confirm_delete.html',
                  {'expedition': expedition})

# CBV (Partie 2)
class ExpeditionListView(ListView):
    model = Expedition
    template_name = 'expeditions/liste.html'
    context_object_name = 'expeditions'

    def get_queryset(self):
        return (
            Expedition.objects
            .filter(statut='publiee')
            .select_related('entreprise')
            .order_by('-created_at')
        )

class ExpeditionDetailView(DetailView):
    model = Expedition
    template_name = 'expeditions/detail.html'
    context_object_name = 'expedition'
    slug_field = 'reference'
    slug_url_kwarg = 'reference'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['offres'] = (
            self.object.offres
            .select_related('transporteur', 'vehicule')
            .order_by('-date_proposition')
        )
        return context


class ExpeditionsDeMonEntrepriseMixin:
    def get_queryset(self):
        return Expedition.objects.filter(entreprise=self.request.user.entreprise)


class ExpeditionCreateView(ChargeurRequisMixin, CreateView):
    model = Expedition
    form_class = ExpeditionForm
    template_name = 'expeditions/form.html'
    success_url = reverse_lazy('expeditions:liste')

    def form_valid(self, form):
        form.instance.entreprise = self.request.user.entreprise
        return super().form_valid(form)


class ExpeditionUpdateView(ChargeurRequisMixin,
                           ExpeditionsDeMonEntrepriseMixin,
                           UpdateView):
    model = Expedition
    form_class = ExpeditionForm
    template_name = 'expeditions/form.html'
    slug_field = 'reference'
    slug_url_kwarg = 'reference'
    success_url = reverse_lazy('expeditions:liste')


class ExpeditionDeleteView(ChargeurRequisMixin,
                           ExpeditionsDeMonEntrepriseMixin,
                           DeleteView):
    model = Expedition
    template_name = 'expeditions/confirm_delete.html'
    slug_field = 'reference'
    slug_url_kwarg = 'reference'
    success_url = reverse_lazy('expeditions:liste')
