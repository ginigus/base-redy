import os
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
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
    
    # Получаем пользователей, ожидающих подтверждения (только для админа)
    pending_users = []
    if request.user.is_authenticated and request.user.is_staff:
        pending_users = User.objects.filter(is_active=False)
    
    context = {
        'documents': documents,
        'categories': categories,
        'pending_users': pending_users, # Передаем список в шаблон
        'current_category': int(category_id) if category_id else None,
        'search_query': search_query,
        'login_form': AuthenticationForm(),
        'register_form': UserCreationForm(),
    }
    return render(request, 'documents/index.html', context)

# Функция одобрения пользователя
@login_required
def approve_user(request, user_id):
    if not request.user.is_staff:
        return HttpResponseForbidden("У вас нет прав.")
    
    target_user = get_object_or_404(User, id=user_id)
    target_user.is_active = True
    target_user.save()
    messages.success(request, f"Пользователь {target_user.username} успешно подтвержден!")
    return redirect('index')

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        try:
            user_obj = User.objects.get(username=username)
            if not user_obj.is_active:
                messages.warning(request, "Ваш аккаунт еще не одобрен администратором.")
                return redirect('index')
        except User.DoesNotExist:
            pass

        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Добро пожаловать, {user.username}!")
        else:
            messages.error(request, "Неверный логин или пароль.")
    return redirect('index')

def user_register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False  # Отключаем аккаунт до одобрения админом
            user.save()
            messages.success(request, "Регистрация прошла успешно! Ваш аккаунт ожидает одобрения администратором.")
        else:
            messages.error(request, "Ошибка при регистрации.")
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
        messages.success(request, "Документ успешно добавлен!")
    return redirect('index')

# --- НОВАЯ ФУНКЦИЯ РЕДАКТИРОВАНИЯ ДОКУМЕНТА ---
@login_required
def edit_document(request, doc_id):
    if not request.user.is_staff:
        return HttpResponseForbidden("У вас нет прав для редактирования документов.")
    
    document = get_object_or_404(Document, id=doc_id)
    
    if request.method == 'POST':
        title = request.POST.get('title')
        category_id = request.POST.get('category')
        
        if title:
            document.title = title
            
        if category_id:
            document.category = get_object_or_404(Category, id=category_id)
        else:
            document.category = None
            
        document.save()
        messages.success(request, "Документ успешно обновлен!")
        
    return redirect('index')
# ---------------------------------------------

@login_required
def add_category(request):
    if not request.user.is_staff:
        return HttpResponseForbidden("У вас нет прав для создания категорий.")
        
    if request.method == 'POST':
        name = request.POST.get('name')
        if name:
            Category.objects.create(name=name)
            messages.success(request, "Категория успешно создана!")
    return redirect('index')

@login_required
def delete_document(request, doc_id):
    if not request.user.is_staff:
        return HttpResponseForbidden("У вас нет прав для удаления документов.")
    
    doc = get_object_or_404(Document, id=doc_id)
    if doc.file and os.path.isfile(doc.file.path):
        os.remove(doc.file.path)
    doc.delete()
    messages.success(request, "Документ удален.")
    return redirect('index')