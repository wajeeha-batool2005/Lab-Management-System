from django.urls import path
from . import views

urlpatterns = [
    path('', views.get_all_staff, name='staff_list'),                 # GET all staff
    path('create/', views.create_staff, name='create_staff'),            # POST new staff
    path('<int:staff_id>/', views.get_staff_detail, name='get_staff_detail'),  # GET single staff
    path('<int:staff_id>/update/', views.update_staff, name='update_staff'),   # PUT/PATCH
    path('<int:staff_id>/delete/', views.delete_staff, name='delete_staff'),   # DELETE
    path('page/', views.staff_page, name='staff_page'),  # NEW: loads staff.html
]
