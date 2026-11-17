from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.decorators.http import require_http_methods
from django.views.generic import ListView, DetailView
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from .models import Vehicule
from .forms import VehiculeForm

# FBV (Partie 1)
def liste_vehicules(request):
    vehicules = Vehicule.objects.select_related('entreprise').order_by('-created_at')
    return render(request, 'vehicules/liste.html', {'vehicules': vehicules})

def detail_vehicule(request, pk):
    vehicule = get_object_or_404(Vehicule.objects.select_related('entreprise'), pk=pk)
    return render(request, 'vehicules/detail.html', {'vehicule': vehicule})

@require_http_methods(['GET', 'POST'])
def supprimer_vehicule(request, pk):
    vehicule = get_object_or_404(Vehicule, pk=pk)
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
        return Vehicule.objects.select_related('entreprise').order_by('-created_at')

class VehiculeDetailView(DetailView):
    model = Vehicule
    template_name = 'vehicules/detail.html'
    context_object_name = 'vehicule'

class VehiculeCreateView(CreateView):
    model = Vehicule
    form_class = VehiculeForm
    template_name = 'vehicules/form.html'
    success_url = reverse_lazy('vehicules:liste')

class VehiculeUpdateView(UpdateView):
    model = Vehicule
    form_class = VehiculeForm
    template_name = 'vehicules/form.html'
    success_url = reverse_lazy('vehicules:liste')

class VehiculeDeleteView(DeleteView):
    model = Vehicule
    template_name = 'vehicules/confirm_delete.html'
    success_url = reverse_lazy('vehicules:liste')
