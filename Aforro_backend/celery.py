import os 
from celery import Celery 

os .environ .setdefault ('DJANGO_SETTINGS_MODULE','Aforro_backend.settings')

app =Celery ('Aforro_backend')
app .config_from_object ('django.conf:settings',namespace ='CELERY')
app .autodiscover_tasks ()
