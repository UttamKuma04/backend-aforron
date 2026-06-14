

import django .db .models .deletion 
from django .db import migrations ,models 


class Migration (migrations .Migration ):

    initial =True 

    dependencies =[
    ('products','0001_initial'),
    ]

    operations =[
    migrations .CreateModel (
    name ='Store',
    fields =[
    ('id',models .BigAutoField (auto_created =True ,primary_key =True ,serialize =False ,verbose_name ='ID')),
    ('name',models .CharField (max_length =100 )),
    ('location',models .CharField (max_length =200 )),
    ],
    ),
    migrations .CreateModel (
    name ='Inventory',
    fields =[
    ('id',models .BigAutoField (auto_created =True ,primary_key =True ,serialize =False ,verbose_name ='ID')),
    ('quantity',models .PositiveIntegerField (default =0 )),
    ('product',models .ForeignKey (on_delete =django .db .models .deletion .CASCADE ,related_name ='inventories',to ='products.product')),
    ('store',models .ForeignKey (on_delete =django .db .models .deletion .CASCADE ,related_name ='inventories',to ='stores.store')),
    ],
    options ={
    'unique_together':{('store','product')},
    },
    ),
    ]
