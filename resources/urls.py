from django.urls import path
from . import views

urlpatterns = [
    # GET all resources / POST new resource
    path('', views.resource_list, name='resources_list'),

    # GET / PUT / DELETE specific resource
    path('<int:resource_id>/', views.resource_detail, name='resource_detail'),
    path('page/', views.resources_page, name='resources_page'),  # NEW
]
