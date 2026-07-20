from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('add-document/', views.add_document, name='add_document'),
    path('add-category/', views.add_category, name='add_category'),
    path('delete-document/<int:doc_id>/', views.delete_document, name='delete_document'),
]