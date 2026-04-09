from django.contrib import admin
from django.urls import path, include
from django.contrib.sitemaps.views import sitemap
from django.shortcuts import redirect
from blog.sitemaps import PostSitemap

sitemaps = {
    'posts': PostSitemap,
}

urlpatterns = [
    path('', lambda request: redirect('blog:post_list')),
    path('admin/', admin.site.urls),
    path('blog/', include('blog.urls')),
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='sitemap'),
]
