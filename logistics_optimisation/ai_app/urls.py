from django.shortcuts import render
from django.urls import path,include
from .views import optimise_logistics
from django.http import HttpResponse
from django.contrib import admin
from django.urls import path
from .views import home, login_view, logout_view, optimise_logistics

#def home(request):
 #   return HttpResponse("<h1>Welcome to Logistics Optimisation AI</h1><p>Go to <a href='/ai/optimise/'>Optimise page</a></p>")
def home(request):
    return render(request, 'ai_app/home.html')

# ai_app/urls.py
urlpatterns = [
    path('', login_view, name='login'),           # root = login
    path('home/', home, name='home'),             # after login
    path('optimise/', optimise_logistics, name='optimise'),
    path('logout/', logout_view, name='logout'),
]