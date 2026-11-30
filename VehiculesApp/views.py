from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.decorators.http import require_http_methods
from django.views.generic import ListView, DetailView
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from EntrepriseApp.mixins import TransporteurRequisMixin
from .models import Vehicule
from .forms import VehiculeForm

# FBV (Partie 1)
def liste_vehicules(request):
    vehicules = Vehicule.objects.select_related('entreprise').order_by('-created_at')
    return render(request, 'vehicules/liste.html', {'vehicules': vehicules})

def detail_vehicule(request, pk):
    vehicule = get_object_or_404(Vehicule.objects.select_related('entreprise'), pk=pk)
    return render(request, 'vehicules/detail.html', {'vehicule': vehicule})

@login_required
@require_http_methods(['GET', 'POST'])
def supprimer_vehicule(request, pk):
    vehicule = get_object_or_404(
        Vehicule, pk=pk, entreprise=getattr(request.user, 'entreprise', None)
    )
    if request.method == 'POST':
        vehicule.delete()
        return redirect('vehicules:liste')
    return render(request, 'vehicules/confirm_delete.html', {'vehicule': vehicule})

# CBV (Partie 2)
class VehiculeListView(ListView):
    model = Vehicule
    template_name = 'vehicules/liste.html'
    context_object_name = 'vehicules'

    def get_queryset(self):
        queryset = Vehicule.objects.select_related('entreprise').order_by('-created_at')
        if self.request.GET.get('mes') and self.request.user.is_authenticated:
            queryset = queryset.filter(entreprise=getattr(self.request.user, 'entreprise', None))
        return queryset

class VehiculeDetailView(DetailView):
    model = Vehicule
    template_name = 'vehicules/detail.html'
    context_object_name = 'vehicule'

class VehiculesDeMonEntrepriseMixin:
    def get_queryset(self):
        return Vehicule.objects.filter(entreprise=self.request.user.entreprise)

class VehiculeCreateView(TransporteurRequisMixin, CreateView):
    model = Vehicule
    form_class = VehiculeForm
    template_name = 'vehicules/form.html'
    success_url = reverse_lazy('vehicules:liste')

    def form_valid(self, form):
        form.instance.entreprise = self.request.user.entreprise
        return super().form_valid(form)

class VehiculeUpdateView(TransporteurRequisMixin,
                         VehiculesDeMonEntrepriseMixin,
                         UpdateView):
    model = Vehicule
    form_class = VehiculeForm
    template_name = 'vehicules/form.html'
    success_url = reverse_lazy('vehicules:liste')

class VehiculeDeleteView(TransporteurRequisMixin,
                         VehiculesDeMonEntrepriseMixin,
                         DeleteView):
    model = Vehicule
    template_name = 'vehicules/confirm_delete.html'
    success_url = reverse_lazy('vehicules:liste')
