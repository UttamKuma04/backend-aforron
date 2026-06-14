from unittest .mock import patch 
from rest_framework .test import APITestCase 
from apps .products .models import Category ,Product 
from apps .stores .models import Store ,Inventory 
from apps .orders .models import Order ,OrderItem 

class OrderCreationTest (APITestCase ):
    def setUp (self ):
        self .category =Category .objects .create (name ="Electronics")
        self .product =Product .objects .create (
        title ="Laptop",
        description ="High performance computer",
        price =999.99 ,
        category =self .category 
        )
        self .store =Store .objects .create (name ="Main Store",location ="New York")
        self .inventory =Inventory .objects .create (
        store =self .store ,
        product =self .product ,
        quantity =10 
        )

    @patch ('apps.orders.views.send_order_confirmation.delay')
    def test_order_confirmed_when_stock_sufficient (self ,mock_celery ):
        payload ={
        "store_id":self .store .id ,
        "items":[
        {
        "product_id":self .product .id ,
        "quantity_requested":4 
        }
        ]
        }
        response =self .client .post ('/orders/',payload ,format ='json')
        self .assertEqual (response .status_code ,201 )
        self .assertEqual (response .data ['status'],'CONFIRMED')


        order =Order .objects .get (id =response .data ['id'])
        self .assertEqual (order .status ,'CONFIRMED')


        self .inventory .refresh_from_db ()
        self .assertEqual (self .inventory .quantity ,6 )


        mock_celery .assert_called_once_with (order .id )

    @patch ('apps.orders.views.send_order_confirmation.delay')
    def test_order_rejected_when_stock_insufficient (self ,mock_celery ):
        payload ={
        "store_id":self .store .id ,
        "items":[
        {
        "product_id":self .product .id ,
        "quantity_requested":12 
        }
        ]
        }
        response =self .client .post ('/orders/',payload ,format ='json')
        self .assertEqual (response .status_code ,201 )
        self .assertEqual (response .data ['status'],'REJECTED')


        order =Order .objects .get (id =response .data ['id'])
        self .assertEqual (order .status ,'REJECTED')


        self .inventory .refresh_from_db ()
        self .assertEqual (self .inventory .quantity ,10 )


        mock_celery .assert_called_once_with (order .id )

    def test_inventory_listing_alphabetical (self ):

        p2 =Product .objects .create (title ="Apple iPhone",price =799.99 ,category =self .category )
        p3 =Product .objects .create (title ="Zebra Cable",price =19.99 ,category =self .category )

        Inventory .objects .create (store =self .store ,product =p2 ,quantity =5 )
        Inventory .objects .create (store =self .store ,product =p3 ,quantity =1 )

        response =self .client .get (f'/stores/{self .store .id }/inventory/')
        self .assertEqual (response .status_code ,200 )


        titles =[item ['product_title']for item in response .data ]
        self .assertEqual (titles ,["Apple iPhone","Laptop","Zebra Cable"])


        self .assertEqual (response .data [0 ]['product_title'],'Apple iPhone')
        self .assertEqual (float (response .data [0 ]['price']),799.99 )
        self .assertEqual (response .data [0 ]['category_name'],'Electronics')
        self .assertEqual (response .data [0 ]['quantity'],5 )

    def test_store_orders_listing (self ):

        order1 =Order .objects .create (store =self .store ,status ='CONFIRMED')
        OrderItem .objects .create (order =order1 ,product =self .product ,quantity_requested =2 )

        order2 =Order .objects .create (store =self .store ,status ='REJECTED')
        OrderItem .objects .create (order =order2 ,product =self .product ,quantity_requested =5 )
        OrderItem .objects .create (order =order2 ,product =self .product ,quantity_requested =1 )

        response =self .client .get (f'/stores/{self .store .id }/orders/')
        self .assertEqual (response .status_code ,200 )
        self .assertEqual (len (response .data ),2 )




        order_map ={item ['id']:item for item in response .data }
        self .assertEqual (order_map [order1 .id ]['item_count'],1 )
        self .assertEqual (order_map [order2 .id ]['item_count'],2 )
