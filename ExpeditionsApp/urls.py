from django.urls import path
from . import views

app_name = 'expeditions'

urlpatterns = [
    path('', views.ExpeditionListView.as_view(), name='liste'),
    path('<str:reference>/', views.ExpeditionDetailView.as_view(), name='detail'),
]
