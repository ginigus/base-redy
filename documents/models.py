from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название категории")

    def __str__(self):
        return self.name

class Document(models.Model):
    title = models.CharField(max_length=255, verbose_name="Название документа")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, null=True, blank=True, verbose_name="Категория")
    file = models.FileField(upload_to='uploads/', verbose_name="Файл") # <-- Файлы будут сохраняться в media/uploads/
    file_type = models.CharField(max_length=10, blank=True, verbose_name="Формат")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    def __str__(self):
        return self.title