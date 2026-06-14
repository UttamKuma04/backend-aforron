from django .test import override_settings 
from django .core .cache import cache 
from rest_framework .test import APITestCase 
from apps .products .models import Category ,Product 
from apps .stores .models import Store ,Inventory 

@override_settings (CACHES ={'default':{'BACKEND':'django.core.cache.backends.locmem.LocMemCache'}})
class ProductSearchTest (APITestCase ):
    def setUp (self ):

        cache .clear ()

        self .cat1 =Category .objects .create (name ="Beverages")
        self .cat2 =Category .objects .create (name ="Snacks")

        self .p1 =Product .objects .create (
        title ="Coca Cola",
        description ="Refreshing soft drink",
        price =1.50 ,
        category =self .cat1 
        )
        self .p2 =Product .objects .create (
        title ="Potato Chips",
        description ="Crispy salted chips",
        price =2.00 ,
        category =self .cat2 
        )
        self .p3 =Product .objects .create (
        title ="Coconut Water",
        description ="Fresh coconut water",
        price =3.50 ,
        category =self .cat1 
        )

        self .store =Store .objects .create (name ="Supermarket",location ="Boston")
        Inventory .objects .create (store =self .store ,product =self .p1 ,quantity =10 )
        Inventory .objects .create (store =self .store ,product =self .p2 ,quantity =0 )

    def test_search_by_keyword (self ):

        response =self .client .get ('/api/search/products/?q=Cola')
        self .assertEqual (response .status_code ,200 )
        self .assertEqual (response .data ['count'],1 )
        self .assertEqual (response .data ['results'][0 ]['title'],"Coca Cola")


        response =self .client .get ('/api/search/products/?q=drink')
        self .assertEqual (response .status_code ,200 )
        self .assertEqual (response .data ['count'],1 )


        response =self .client .get ('/api/search/products/?q=Snacks')
        self .assertEqual (response .status_code ,200 )
        self .assertEqual (response .data ['count'],1 )
        self .assertEqual (response .data ['results'][0 ]['title'],"Potato Chips")

    def test_search_filtering (self ):

        response =self .client .get (f'/api/search/products/?category={self .cat1 .id }')
        self .assertEqual (response .status_code ,200 )
        self .assertEqual (response .data ['count'],2 )


        response =self .client .get ('/api/search/products/?price_min=1.80&price_max=3.80')
        self .assertEqual (response .status_code ,200 )
        self .assertEqual (response .data ['count'],2 )


        response =self .client .get (f'/api/search/products/?store_id={self .store .id }')
        self .assertEqual (response .status_code ,200 )
        self .assertEqual (response .data ['count'],2 )


        results =response .data ['results']
        p1_result =next (r for r in results if r ['title']=="Coca Cola")
        p2_result =next (r for r in results if r ['title']=="Potato Chips")
        self .assertEqual (p1_result ['inventory_quantity'],10 )
        self .assertEqual (p2_result ['inventory_quantity'],0 )


        response_no_store =self .client .get ('/api/search/products/')
        self .assertEqual (response_no_store .status_code ,200 )
        for r in response_no_store .data ['results']:
            self .assertNotIn ('inventory_quantity',r )


        response =self .client .get (f'/api/search/products/?store_id={self .store .id }&in_stock=true')
        self .assertEqual (response .status_code ,200 )
        self .assertEqual (response .data ['count'],1 )
        self .assertEqual (response .data ['results'][0 ]['title'],"Coca Cola")
        self .assertEqual (response .data ['results'][0 ]['inventory_quantity'],10 )

    def test_search_sorting (self ):

        response =self .client .get ('/api/search/products/?sort=price')
        self .assertEqual (response .status_code ,200 )
        titles =[r ['title']for r in response .data ['results']]
        self .assertEqual (titles ,["Coca Cola","Potato Chips","Coconut Water"])

    def test_autocomplete_suggest_validation (self ):

        response =self .client .get ('/api/search/suggest/?q=Co')
        self .assertEqual (response .status_code ,400 )
        self .assertIn ('error',response .data )

    def test_autocomplete_suggest_ordering (self ):




        response =self .client .get ('/api/search/suggest/?q=Co')

        response =self .client .get ('/api/search/suggest/?q=Coc')
        self .assertEqual (response .status_code ,200 )

        suggestions =response .data ['suggestions']
        self .assertIn ("Coca Cola",suggestions )
        self .assertIn ("Coconut Water",suggestions )



        response =self .client .get ('/api/search/suggest/?q=Cola')
        self .assertEqual (response .status_code ,200 )
        self .assertEqual (response .data ['suggestions'],["Coca Cola"])

    def test_suggest_rate_limiting(self):

        for i in range(20):
            response = self.client.get('/api/search/suggest/?q=testquery')
            self.assertEqual(response.status_code, 200, f"Request {i} failed")


        response = self.client.get('/api/search/suggest/?q=testquery')
        self.assertEqual(response.status_code, 429)
        self.assertEqual(response.data['error'], 'Rate limit exceeded')

    def test_products_rate_limiting(self):
        # We can make 30 requests successfully
        for i in range(30):
            response = self.client.get('/api/search/products/')
            self.assertEqual(response.status_code, 200, f"Request {i} failed")

        # The 31st request should be rate limited
        response = self.client.get('/api/search/products/')
        self.assertEqual(response.status_code, 429)
        self.assertEqual(response.data['error'], 'Rate limit exceeded')

    def test_products_caching(self):
        # Initial call to cache the results
        response1 = self.client.get('/api/search/products/?q=Cola')
        self.assertEqual(response1.status_code, 200)

        # Modify the database (e.g., change the title)
        Product.objects.filter(title="Coca Cola").update(title="New Coca Cola")

        # Fetching again should hit cache and return the old title "Coca Cola"
        response2 = self.client.get('/api/search/products/?q=Cola')
        self.assertEqual(response2.status_code, 200)
        self.assertEqual(response2.data['results'][0]['title'], "Coca Cola")

        # Fetching with a different parameter (uncached) should query the db and return the new title
        response3 = self.client.get('/api/search/products/?q=New')
        self.assertEqual(response3.status_code, 200)
        self.assertEqual(response3.data['results'][0]['title'], "New Coca Cola")
