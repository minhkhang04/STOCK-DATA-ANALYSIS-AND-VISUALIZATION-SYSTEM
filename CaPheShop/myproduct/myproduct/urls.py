"""
URL configuration for myproduct project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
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
from django.contrib import admin
from django.urls import path,include
from apps import views
from store import views
from django.conf import settings
from django.conf.urls.static import static
# from apps.views import home
urlpatterns = [
    path('',views.home,name="home"),
    path('admin/', admin.site.urls),
    path('accounts/', include('apps.urls')),  # Kết nối app accounts vào dự án
    # path('data-analysis/', views.data_analysis_view, name='data_analysis'),
    path('analysis/', views.analysis_view, name='analysis'),
    path('analysis_detail/<str:analysis_key>/', views.analysis_detail_view, name='analysis_detail'),
]

#để hiển thị hình ảnh và video
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT) # type: ignore