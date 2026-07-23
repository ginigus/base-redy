import os
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from .models import Document, Category

def index(request):
    category_id = request.GET.get('category')
    search_query = request.GET.get('q', '')
    
    documents = Document.objects.all()
    
    if category_id:
        documents = documents.filter(category_id=category_id)
        
    if search_query:
        documents = documents.filter(title__icontains=search_query)
        
    categories = Category.objects.all()
    
    context = {
        'documents': documents,
        'categories': categories,
        'current_category': int(category_id) if category_id else None,
        'search_query': search_query,
        'login_form': AuthenticationForm(),
        'register_form': UserCreationForm(),
    }
    return render(request, 'documents/index.html', context)

def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
    return redirect('index')

def user_register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
    return redirect('index')

def user_logout(request):
    logout(request)
    return redirect('index')

@login_required
def add_document(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        category_id = request.POST.get('category')
        uploaded_file = request.FILES.get('file')
        
        category = Category.objects.get(id=category_id) if category_id else None
        file_type = uploaded_file.name.split('.')[-1] if '.' in uploaded_file.name else 'unknown'
        
        Document.objects.create(
            title=title,
            category=category,
            file=uploaded_file,
            file_type=file_type
        )
    return redirect('index')

# Добавление категории (ТОЛЬКО ДЛЯ АДМИНИСТРАТОРОВ / IS_STAFF)
@login_required
def add_category(request):
    if not request.user.is_staff:
        return HttpResponseForbidden("У вас нет прав для создания категорий.")
        
    if request.method == 'POST':
        name = request.POST.get('name')
        if name:
            Category.objects.create(name=name)
    return redirect('index')

@login_required
def delete_document(request, doc_id):
    if not request.user.is_staff:
        return HttpResponseForbidden("У вас нет прав для удаления документов.")
    
    doc = get_object_or_404(Document, id=doc_id)
    
    if doc.file and os.path.isfile(doc.file.path):
        os.remove(doc.file.path)
        
    doc.delete()
    return redirect('index')