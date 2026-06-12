from django.urls import path
from . import views

urlpatterns = [
    path('', views.get_labs, name='labs_list'),                # GET all labs
    path('create/', views.create_lab, name='create_lab'),     # POST new lab
    path('<int:lab_id>/', views.get_lab_detail, name='get_lab_detail'),  # GET single lab
    path('<int:lab_id>/update/', views.update_lab, name='update_lab'),   # PUT/PATCH
    path('<int:lab_id>/delete/', views.delete_lab, name='delete_lab'),   # DELETE
    path('page/', views.labs_page, name='labs_page'),  # NEW: HTML page
    path('summary/', views.lab_summary, name='lab_summary'),
]
