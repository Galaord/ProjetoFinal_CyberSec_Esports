"""
URL configuration for nexus_arena project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.contrib import admin
from django.contrib.staticfiles.views import serve as servir_estatico
from django.urls import path, include, re_path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
]

# Com DEBUG=False (finding 4.4) o Django deixa de servir os ficheiros estáticos
# automaticamente. Esta rota mantém o CSS a funcionar com o runserver.
# Só serve ficheiros das pastas static/ das apps (ex.: core/static/core/style.css).
# Num servidor de produção real, isto seria feito pelo servidor web (nginx/Apache).
urlpatterns += [
    re_path(rf'^{settings.STATIC_URL.lstrip("/")}(?P<path>.*)$', servir_estatico, {'insecure': True}),
]
