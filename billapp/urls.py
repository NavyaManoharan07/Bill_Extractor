from django.urls import path
from . import views

urlpatterns = [ 
    path('', views.upload_bill, name='upload_bill'),
    path('bill_history/', views.bill_history, name='bill_history'), 
    path('delete/<int:bill_id>/', views.delete_bill, name='delete_bill'), 
]

