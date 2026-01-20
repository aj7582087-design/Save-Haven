from django.urls import path
from . import views 

urlpatterns = [
    # Authentification
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    
    
    path('apply-refugee/', views.refugee_form, name='refugee_form'),
    path('find-shelter/', views.find_shelter, name='find_shelter'),
    path('send-request/<int:shelter_id>/', views.send_request, name='send_request'),

   
    path('apply-host/', views.host_apply, name='host_apply'),
   
    path('manage-request/<int:request_id>/<str:new_status>/', views.manage_request, name='manage_request'),
]