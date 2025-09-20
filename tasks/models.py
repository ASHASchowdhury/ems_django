# tasks/models.py
from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import date

class Employee(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    department = models.CharField(max_length=100)
    joining_date = models.DateField()

    def __str__(self):
        return self.name


class Task(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('In Progress', 'In Progress'),
        ('Completed', 'Completed'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    due_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    assigned_employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='tasks')

    def clean(self):
        """Validation: Max 5 pending tasks per employee"""
        if self.status == 'Pending':
            pending_tasks = Task.objects.filter(assigned_employee=self.assigned_employee, status='Pending')
            # Exclude self if updating
            if self.pk:
                pending_tasks = pending_tasks.exclude(pk=self.pk)
            if pending_tasks.count() >= 5:
                raise ValidationError(f"{self.assigned_employee.name} already has 5 pending tasks.")

    def days_left(self):
        """Calculated field: Days left until due date"""
        return (self.due_date - date.today()).days

    days_left.short_description = "Days Left"

    def __str__(self):
        return self.title
