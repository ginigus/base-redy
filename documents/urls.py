from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('login/', views.user_login, name='login'),
    path('register/', views.user_register, name='register'),
    path('logout/', views.user_logout, name='logout'),
    path('add-document/', views.add_document, name='add_document'),
    path('add-category/', views.add_category, name='add_category'),
    path('delete-document/<int:doc_id>/', views.delete_document, name='delete_document'),
]