from django.urls import path

from tloq.core.views import HomeView

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
]
