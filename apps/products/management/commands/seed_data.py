from django.core.management.base import BaseCommand
from apps.products.models import Category, Product
from apps.stores.models import Store, Inventory
import random


class Command(BaseCommand):
    help = 'Seed database with sample Category, Product, Store, and Inventory data'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='Wipe existing data and re-seed even if data already exists.',
        )

    def handle(self, *args, **kwargs):
        force = kwargs.get('force', False)

        # Skip seeding if data already exists (idempotent by default)
        if Category.objects.exists() and not force:
            self.stdout.write(self.style.WARNING(
                'Database already contains data. Skipping seed. '
                'Run with --force to wipe and re-seed.'
            ))
            return

        self.stdout.write('Clearing existing data...')
        Inventory.objects.all().delete()
        Store.objects.all().delete()
        Product.objects.all().delete()
        Category.objects.all().delete()

        grocery_structure = {
            "Fruits & Vegetables": [
                "Apple", "Banana", "Orange", "Strawberry", "Blueberry", "Raspberry", "Blackberry", 
                "Grape", "Watermelon", "Cantaloupe", "Pineapple", "Peach", "Plum", "Cherry", 
                "Mango", "Avocado", "Lemon", "Lime", "Grapefruit", "Pomegranate", "Kiwi",
                "Tomato", "Potato", "Sweet Potato", "Onion", "Red Onion", "Garlic", "Ginger", 
                "Spinach", "Kale", "Romaine Lettuce", "Iceberg Lettuce", "Broccoli", "Cauliflower", 
                "Carrot", "Celery", "Cucumber", "Zucchini", "Bell Pepper", "Jalapeno Pepper", 
                "Mushroom", "Asparagus", "Green Beans", "Brussels Sprouts", "Cabbage"
            ],
            "Dairy & Eggs": [
                "Whole Milk", "Low-Fat Milk", "Skim Milk", "Lactose-Free Milk", "Heavy Cream", 
                "Half and Half", "Salted Butter", "Unsalted Butter", "Cheddar Cheese", "Swiss Cheese", 
                "Provolone Cheese", "Pepper Jack Cheese", "Mozzarella Cheese", "Parmesan Cheese", 
                "Greek Yogurt", "Strawberry Yogurt", "Blueberry Yogurt", "Plain Yogurt", "Sour Cream", 
                "Cream Cheese", "Cottage Cheese", "Whipped Cream", "Large White Eggs", 
                "Brown Free-Range Eggs", "Organic Omega-3 Eggs"
            ],
            "Bakery & Bread": [
                "White Bread", "Whole Wheat Bread", "Honey Wheat Bread", "Sourdough Bread", 
                "Rye Bread", "Brioche Bread", "Pita Bread", "English Muffins", "Plain Bagels", 
                "Everything Bagels", "Sesame Bagels", "Croissants", "Chocolate Croissants", 
                "Blueberry Muffins", "Chocolate Chip Muffins", "Corn Muffins", "Tortillas", 
                "Hamburger Buns", "Hot Dog Buns", "Dinner Rolls", "Apple Pie", "Chocolate Chip Cookies"
            ],
            "Meat & Seafood": [
                "Boneless Chicken Breast", "Chicken Thighs", "Ground Beef 80/20", "Ground Beef 93/7", 
                "Ribeye Steak", "New York Strip Steak", "Pork Chops", "Pork Tenderloin", "Bacon", 
                "Breakfast Sausage Links", "Turkey Breast", "Salmon Fillet", "Tuna Steak", 
                "Cod Fillet", "Raw Shrimp", "Cooked Shrimp", "Lobster Tail", "Sea Scallops"
            ],
            "Pantry & Grains": [
                "White Rice", "Brown Rice", "Jasmine Rice", "Basmati Rice", "Quinoa", "Rolled Oats", 
                "Spaghetti", "Penne Pasta", "Macaroni", "Flour", "White Sugar", "Brown Sugar", 
                "Olive Oil", "Canola Oil", "Vegetable Oil", "Coconut Oil", "Apple Cider Vinegar", 
                "White Vinegar", "Soy Sauce", "Teriyaki Sauce", "Honey", "Maple Syrup", 
                "Peanut Butter", "Almond Butter", "Strawberry Jam", "Grape Jelly"
            ],
            "Snacks & Sweets": [
                "Potato Chips", "Barbecue Chips", "Sour Cream & Onion Chips", "Tortilla Chips", 
                "Pretzels", "Cheese Crackers", "Saltine Crackers", "Microwave Popcorn", 
                "Roasted Almonds", "Roasted Cashews", "Pistachios", "Gummy Bears", "Milk Chocolate Bar", 
                "Dark Chocolate Bar", "Granola Bars", "Fruit Snacks", "Cheese Puffs"
            ],
            "Beverages": [
                "Spring Water", "Sparkling Water", "Club Soda", "Tonic Water", "Coca Cola", 
                "Diet Coke", "Sprite", "Dr Pepper", "Ginger Ale", "Orange Juice", "Apple Juice", 
                "Cranberry Juice", "Lemonade", "Iced Tea", "Ground Coffee", "Whole Bean Coffee", 
                "Green Tea Bags", "Black Tea Bags", "Chamomile Tea", "Energy Drink", "Sports Drink"
            ],
            "Frozen Foods": [
                "Frozen Strawberries", "Frozen Blueberries", "Frozen Mixed Berries", "Frozen Broccoli", 
                "Frozen Peas", "Frozen Corn", "Frozen Mixed Vegetables", "French Fries", 
                "Tater Tots", "Pepperoni Pizza", "Cheese Pizza", "Chicken Nuggets", "Fish Sticks", 
                "Vanilla Ice Cream", "Chocolate Ice Cream", "Strawberry Ice Cream", "Frozen Waffles"
            ],
            "Breakfast & Cereal": [
                "Corn Flakes", "Frosted Flakes", "Honey Nut Cheerios", "Oat Bran Cereal", 
                "Granola Cereal", "Instant Oatmeal Packets", "Pancake Mix", "Waffle Mix", 
                "Toaster Pastries", "Breakfast Bars"
            ],
            "Canned Goods & Soups": [
                "Canned Black Beans", "Canned Kidney Beans", "Canned Garbanzo Beans", 
                "Canned Diced Tomatoes", "Canned Tomato Paste", "Canned Sweet Corn", 
                "Canned Green Beans", "Canned Tuna", "Canned Chicken", "Chicken Noodle Soup", 
                "Tomato Soup", "Vegetable Soup", "Clam Chowder"
            ],
            "Condiments & Sauces": [
                "Ketchup", "Yellow Mustard", "Dijon Mustard", "Mayonnaise", "Sweet Relish", 
                "Barbecue Sauce", "Hot Sauce", "Sriracha", "Salad Dressing", "Marinara Sauce", 
                "Alfredo Sauce", "Pesto Sauce", "Salsa"
            ],
            "Baking & Spices": [
                "Baking Powder", "Baking Soda", "Cornstarch", "Cocoa Powder", "Chocolate Chips", 
                "Vanilla Extract", "Sea Salt", "Black Pepper", "Garlic Powder", "Onion Powder", 
                "Cinnamon", "Oregano", "Basil", "Thyme", "Paprika", "Chili Powder", "Cumin"
            ],
            "Dairy Alternatives": [
                "Almond Milk", "Oat Milk", "Soy Milk", "Coconut Milk", "Vegan Butter", 
                "Vegan Cheddar Shreds", "Vegan Mozzarella Shreds", "Tofu Extra Firm", 
                "Coconut Yogurt"
            ],
            "Household & Cleaning": [
                "Paper Towels", "Toilet Paper", "Facial Tissues", "Trash Bags", "Dish Soap", 
                "Dishwasher Detergent", "Laundry Detergent", "Fabric Softener", 
                "All-Purpose Cleaner", "Disinfecting Wipes", "Sponge Pack"
            ],
            "Personal Care": [
                "Bar Soap", "Body Wash", "Shampoo", "Conditioner", "Hand Soap", "Toothpaste", 
                "Mouthwash", "Deodorant", "Hand Sanitizer", "Cotton Swabs", "Shaving Cream"
            ]
        }

        self.stdout.write('Creating categories...')
        categories = []
        category_map = {}
        cat_id = 1  # Add Category ID counter
        
        for cat_name in grocery_structure.keys():
            cat = Category.objects.create(id=cat_id, name=cat_name)
            categories.append(cat)
            category_map[cat_name] = cat
            cat_id += 1

        self.stdout.write('Creating products...')
        brands = ["365 Whole Foods", "Kirkland Signature", "Organic Valley", "Great Value", "Heinz", "Kraft", "Dole", "McCormick", "Kellogg's", "Nature Valley", "Chobani", "Tyson", "Simply Organic", "Barilla", "Nestle"]
        modifiers = ["Organic", "Gluten-Free", "Low Sodium", "Sugar-Free", "Premium", "Fresh", "Classic", "All-Natural"]
        sizes = ["16 oz", "1lb", "500g", "Pack of 2", "Pack of 4", "Value Pack", "Family Size", "2L", "12 oz", "250g"]

        product_titles = set()
        products = []
        product_id = 1  # Add Product ID counter

        while len(products) < 1100:
            cat_name = random.choice(list(grocery_structure.keys()))
            item_base = random.choice(grocery_structure[cat_name])
            brand = random.choice(brands)
            mod = random.choice(modifiers)
            size = random.choice(sizes)
            
            if random.choice([True, False]):
                title = f"{brand} {mod} {item_base} {size}"
            else:
                title = f"{brand} {item_base} ({size})"

            if title not in product_titles:
                product_titles.add(title)
                price = round(random.uniform(1.29, 18.99), 2)
                desc = f"Genuine, high-quality {item_base.lower()} from {brand}. Certified {mod.lower()} and packaged in {size} format. Perfect for your family's daily grocery and household needs."
                
                products.append(
                    Product(
                        id=product_id, # Inject explicit ID
                        title=title,
                        description=desc,
                        price=price,
                        category=category_map[cat_name]
                    )
                )
                product_id += 1

        Product.objects.bulk_create(products)
        all_products = list(Product.objects.all())

        self.stdout.write('Creating stores...')
        store_names = [
            "Whole Foods Market", "Trader Joe's", "Kroger Supermarket", "Safeway Food & Drug", 
            "Walmart Supercenter", "Target Grocery", "Costco Wholesale", "Aldi Foods", "Lidl Market", 
            "Sprouts Farmers Market", "Wegmans Food Markets", "Publix Super Markets", "HEB Grocery Store", 
            "Albertsons", "Vons Supermarket", "Harris Teeter", "Stop & Shop", "Meijer", "Giant Food Store", 
            "Ralphs Grocery", "WinCo Foods", "ShopRite", "Hy-Vee", "Food Lion", "Hannaford Supermarket"
        ]
        locations = [
            "Downtown", "Uptown", "Midtown", "Suburbs", "East Side", "West Side", "South End", "North Gate",
            "Broadway", "Metro Area", "Central Sq", "Valley Plaza", "Bay View", "Oakridge", "Pinecrest"
        ]
        
        stores = []
        store_id = 1 # Add Store ID counter
        for name in store_names:
            loc = f"{random.choice(locations)}, {random.choice(['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix', 'Philadelphia', 'San Antonio', 'San Diego', 'Dallas', 'Austin'])}"
            stores.append(Store.objects.create(id=store_id, name=name, location=loc))
            store_id += 1

        self.stdout.write('Creating inventories...')
        inventory_rows = []
        inv_id = 1 # Add Inventory ID counter
        
        for store in stores:
            sampled = random.sample(all_products, 350)
            for product in sampled:
                inventory_rows.append(
                    Inventory(
                        id=inv_id, # Inject explicit ID
                        store=store, 
                        product=product, 
                        quantity=random.randint(5, 120)
                    )
                )
                inv_id += 1
                
        Inventory.objects.bulk_create(inventory_rows, ignore_conflicts=True)

        self.stdout.write(self.style.SUCCESS('Genuine grocery seed data created successfully with ascending IDs.'))