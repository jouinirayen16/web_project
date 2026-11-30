from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView
from django.views.generic.edit import CreateView
from .forms import InscriptionForm
from .models import Entreprise

# FBV
def liste_entreprises(request):
    entreprises = Entreprise.objects.all().order_by('raison_social')
    return render(request, 'entreprises/liste.html', {'entreprises': entreprises})

def detail_entreprise(request, pk):
    entreprise = get_object_or_404(Entreprise, pk=pk)
    return render(request, 'entreprises/detail.html', {'entreprise': entreprise})

# CBV
class EntrepriseListView(ListView):
    model = Entreprise
    template_name = 'entreprises/liste.html'
    context_object_name = 'entreprises'

    def get_queryset(self):
        return Entreprise.objects.all().order_by('raison_social')

class EntrepriseDetailView(DetailView):
    model = Entreprise
    template_name = 'entreprises/detail.html'
    context_object_name = 'entreprise'


class InscriptionView(CreateView):
    form_class = InscriptionForm
    template_name = 'registration/inscription.html'
    success_url = reverse_lazy('entreprises:ajouter')

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        return response


class EntrepriseCreateView(LoginRequiredMixin, CreateView):
    model = Entreprise
    fields = ['raison_social', 'matricule_fiscal', 'type_entreprise', 'adresse']
    template_name = 'entreprises/form.html'
    success_url = reverse_lazy('expeditions:liste')

    def dispatch(self, request, *args, **kwargs):
        entreprise = getattr(request.user, 'entreprise', None)
        if entreprise is not None:
            return redirect('entreprises:detail', pk=entreprise.pk)
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.gerant = self.request.user
        return super().form_valid(form)
