from django .contrib import admin 
from django .urls import path ,include 

urlpatterns =[
path ('admin/',admin .site .urls ),
path ('stores/',include ('apps.stores.urls')),
path ('orders/',include ('apps.orders.urls')),
path ('api/search/',include ('apps.search.urls')),
]