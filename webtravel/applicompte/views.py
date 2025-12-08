# webtravel/applicompte/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required


def connexion(request):
    if request.method == 'POST':
        usr = request.POST.get('username')
        pwd = request.POST.get('password')
        user = authenticate(request, username=usr, password=pwd)

        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            return render(request, 'applicompte/login.html', {
                'erreur': True
            })
    else:
        return render(request, 'applicompte/login.html')

@login_required
def deconnexion(request):
    logout(request)
    return render(request, 'applicompte/logout.html')


