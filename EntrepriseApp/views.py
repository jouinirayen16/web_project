from django.shortcuts import render, get_object_or_404
from django.views.generic import ListView, DetailView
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
