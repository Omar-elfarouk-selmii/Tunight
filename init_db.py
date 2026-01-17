from app import app, db, User, Place, Event, Plan, Feedback
from datetime import datetime, timedelta
import json

def init_database():
    with app.app_context():
        # Drop all tables and recreate
        db.drop_all()
        db.create_all()
        
        print("Creating users...")
        # Create admin user
        admin = User(username='admin', email='admin@tunisbynight.tn', role='admin')
        admin.set_password('admin123')
        admin.budget_min = 0
        admin.budget_max = 10000
        admin.preferences = json.dumps(['Dinner', 'Coffee', 'Events'])
        db.session.add(admin)
        
        # Create regular users
        user1 = User(username='fatma', email='fatma@email.tn', role='user')
        user1.set_password('password123')
        user1.budget_min = 50
        user1.budget_max = 200
        user1.preferences = json.dumps(['Dinner', 'Cultural'])
        db.session.add(user1)
        
        user2 = User(username='mehdi', email='mehdi@email.tn', role='user')
        user2.set_password('password123')
        user2.budget_min = 30
        user2.budget_max = 100
        user2.preferences = json.dumps(['Coffee', 'Mixed'])
        db.session.add(user2)
        
        user3 = User(username='salma', email='salma@email.tn', role='user')
        user3.set_password('password123')
        user3.budget_min = 100
        user3.budget_max = 500
        user3.preferences = json.dumps(['Dinner', 'Events', 'Modern'])
        db.session.add(user3)
        
        db.session.commit()
        print("Users created!")
        
        print("Creating places...")
        places_data = [
            # Traditional Tunisian Places
            {
                'name': 'Dar El Jeld',
                'category': 'Restaurant',
                'description': 'Traditional Tunisian restaurant in a beautifully restored palace. Authentic cuisine in historic setting.',
                'address': 'Medina, Tunis',
                'latitude': 36.7980,
                'longitude': 10.1710,
                'google_rating': 4.5,
                'price_level': 3,
                'plan_type': 'traditional',
                'image_url': '/static/images/dar_el_jeld.jpg'
            },
            {
                'name': 'Café M\'rabet',
                'category': 'Café',
                'description': 'Historic café in the heart of the Medina, serving traditional mint tea and shisha.',
                'address': 'Souk El Trouk, Medina, Tunis',
                'latitude': 36.7985,
                'longitude': 10.1725,
                'google_rating': 4.3,
                'price_level': 1,
                'plan_type': 'traditional',
                'image_url': '/static/images/cafe_mrabet.jpg'
            },
            {
                'name': 'Restaurant Le Golfe',
                'category': 'Restaurant',
                'description': 'Seafood restaurant with Mediterranean view and traditional Tunisian dishes.',
                'address': 'La Marsa, Tunis',
                'latitude': 36.8780,
                'longitude': 10.3250,
                'google_rating': 4.4,
                'price_level': 2,
                'plan_type': 'traditional',
                'image_url': '/static/images/le_golfe.jpg'
            },
            {
                'name': 'Café Saf Saf',
                'category': 'Café',
                'description': 'Cozy traditional café serving authentic Tunisian coffee and pastries.',
                'address': 'Avenue Habib Bourguiba, Tunis',
                'latitude': 36.8010,
                'longitude': 10.1815,
                'google_rating': 4.2,
                'price_level': 1,
                'plan_type': 'traditional',
                'image_url': '/static/images/cafe_safsaf.jpg'
            },
            
            # Modern Places
            {
                'name': 'The View Rooftop',
                'category': 'Bar',
                'description': 'Trendy rooftop bar with panoramic views of Tunis. Modern cocktails and international cuisine.',
                'address': 'Les Berges du Lac, Tunis',
                'latitude': 36.8380,
                'longitude': 10.2390,
                'google_rating': 4.6,
                'price_level': 3,
                'plan_type': 'modern',
                'image_url': '/static/images/the_view.jpg'
            },
            {
                'name': 'Sky Lounge',
                'category': 'Bar',
                'description': 'Elegant lounge with live DJ, crafted cocktails, and city views.',
                'address': 'Avenue Mohamed V, Tunis',
                'latitude': 36.8020,
                'longitude': 10.1820,
                'google_rating': 4.5,
                'price_level': 3,
                'plan_type': 'modern',
                'image_url': '/static/images/sky_lounge.jpg'
            },
            {
                'name': 'Urban Kitchen',
                'category': 'Restaurant',
                'description': 'Modern fusion restaurant blending Tunisian flavors with international cuisine.',
                'address': 'Les Berges du Lac, Tunis',
                'latitude': 36.8365,
                'longitude': 10.2410,
                'google_rating': 4.4,
                'price_level': 2,
                'plan_type': 'modern',
                'image_url': '/static/images/urban_kitchen.jpg'
            },
            {
                'name': 'Café Étoile',
                'category': 'Café',
                'description': 'Contemporary café with specialty coffee, modern pastries, and free WiFi.',
                'address': 'Rue de Rome, Tunis',
                'latitude': 36.8000,
                'longitude': 10.1800,
                'google_rating': 4.3,
                'price_level': 2,
                'plan_type': 'modern',
                'image_url': '/static/images/cafe_etoile.jpg'
            },
            
            # Cultural Places
            {
                'name': 'Théâtre Municipal de Tunis',
                'category': 'Theatre',
                'description': 'Historic theatre hosting plays, concerts, and cultural performances.',
                'address': 'Avenue Habib Bourguiba, Tunis',
                'latitude': 36.8015,
                'longitude': 10.1812,
                'google_rating': 4.4,
                'price_level': 2,
                'plan_type': 'cultural',
                'image_url': '/static/images/theatre_municipal.jpg'
            },
            {
                'name': 'Cinéma Pathé Tunis',
                'category': 'Cinema',
                'description': 'Modern cinema complex showing latest international and Tunisian films.',
                'address': 'Tunis City Center, Tunis',
                'latitude': 36.8350,
                'longitude': 10.2380,
                'google_rating': 4.2,
                'price_level': 1,
                'plan_type': 'cultural',
                'image_url': '/static/images/pathe.jpg'
            },
            {
                'name': 'Bardo Museum Café',
                'category': 'Café',
                'description': 'Charming café near the Bardo Museum, perfect for cultural evenings.',
                'address': 'Le Bardo, Tunis',
                'latitude': 36.8090,
                'longitude': 10.1360,
                'google_rating': 4.1,
                'price_level': 1,
                'plan_type': 'cultural',
                'image_url': '/static/images/bardo_cafe.jpg'
            },
            {
                'name': 'Centre Culturel International de Hammamet',
                'category': 'Cultural Center',
                'description': 'Cultural center hosting art exhibitions, concerts, and festivals.',
                'address': 'Hammamet',
                'latitude': 36.4000,
                'longitude': 10.6167,
                'google_rating': 4.5,
                'price_level': 2,
                'plan_type': 'cultural',
                'image_url': '/static/images/hammamet_cultural.jpg'
            },
            
            # Additional Popular Spots
            {
                'name': 'Café des Délices',
                'category': 'Café',
                'description': 'Iconic café in Sidi Bou Said with stunning sea views.',
                'address': 'Sidi Bou Said',
                'latitude': 36.8686,
                'longitude': 10.3411,
                'google_rating': 4.6,
                'price_level': 2,
                'plan_type': 'traditional',
                'image_url': '/static/images/cafe_delices.jpg'
            },
            {
                'name': 'La Villa Bleue',
                'category': 'Restaurant',
                'description': 'Elegant restaurant in Sidi Bou Said offering Mediterranean and Tunisian cuisine.',
                'address': 'Sidi Bou Said',
                'latitude': 36.8700,
                'longitude': 10.3425,
                'google_rating': 4.5,
                'price_level': 3,
                'plan_type': 'modern',
                'image_url': '/static/images/villa_bleue.jpg'
            },
            {
                'name': 'Restaurant Le Baroque',
                'category': 'Restaurant',
                'description': 'Fine dining with live music and elegant ambiance.',
                'address': 'La Marsa, Tunis',
                'latitude': 36.8800,
                'longitude': 10.3270,
                'google_rating': 4.4,
                'price_level': 3,
                'plan_type': 'modern',
                'image_url': '/static/images/le_baroque.jpg'
            },
            {
                'name': 'Costa Coffee Tunis',
                'category': 'Café',
                'description': 'International coffee chain with comfortable seating and WiFi.',
                'address': 'Avenue Habib Bourguiba, Tunis',
                'latitude': 36.8005,
                'longitude': 10.1808,
                'google_rating': 4.0,
                'price_level': 2,
                'plan_type': 'modern',
                'image_url': '/static/images/costa.jpg'
            },
            {
                'name': 'La Closerie',
                'category': 'Restaurant',
                'description': 'Garden restaurant with Tunisian and French cuisine in a peaceful setting.',
                'address': 'Carthage, Tunis',
                'latitude': 36.8530,
                'longitude': 10.3230,
                'google_rating': 4.3,
                'price_level': 2,
                'plan_type': 'traditional',
                'image_url': '/static/images/la_closerie.jpg'
            },
            {
                'name': 'Le Dôme Café',
                'category': 'Café',
                'description': 'Stylish café with art deco interior and specialty coffees.',
                'address': 'Gammarth, Tunis',
                'latitude': 36.9030,
                'longitude': 10.3280,
                'google_rating': 4.2,
                'price_level': 2,
                'plan_type': 'modern',
                'image_url': '/static/images/le_dome.jpg'
            },
            {
                'name': 'Dar Zarrouk',
                'category': 'Restaurant',
                'description': 'Authentic Tunisian restaurant with sea view in Sidi Bou Said.',
                'address': 'Sidi Bou Said',
                'latitude': 36.8690,
                'longitude': 10.3415,
                'google_rating': 4.4,
                'price_level': 2,
                'plan_type': 'traditional',
                'image_url': '/static/images/dar_zarrouk.jpg'
            },
            {
                'name': 'Cinéma ABC',
                'category': 'Cinema',
                'description': 'Independent cinema showing art films and cultural documentaries.',
                'address': 'Rue de Marseille, Tunis',
                'latitude': 36.7990,
                'longitude': 10.1790,
                'google_rating': 4.1,
                'price_level': 1,
                'plan_type': 'cultural',
                'image_url': '/static/images/cinema_abc.jpg'
            },
        ]
        
        for place_data in places_data:
            place = Place(**place_data)
            place.local_rating = place.google_rating  # Initialize local rating
            db.session.add(place)
        
        db.session.commit()
        print(f"Created {len(places_data)} places!")
        
        print("Creating events...")
        today = datetime.now()
        events_data = [
            {
                'title': 'Jazz Night at Le Baroque',
                'description': 'Live jazz performance featuring local and international artists.',
                'category': 'Concert',
                'venue_id': 15,  # Le Baroque
                'start_time': today.replace(hour=20, minute=0),
                'end_time': today.replace(hour=23, minute=0),
                'price': 30,
                'booking_url': 'https://booking.example.com/jazz-night'
            },
            {
                'title': 'Tunisian Film Festival',
                'description': 'Screening of award-winning Tunisian films.',
                'category': 'Cinema',
                'venue_id': 10,  # Pathé
                'start_time': today.replace(hour=19, minute=30),
                'end_time': today.replace(hour=22, minute=0),
                'price': 15,
                'booking_url': 'https://booking.example.com/film-festival'
            },
            {
                'title': 'Traditional Music Concert',
                'description': 'Malouf and traditional Tunisian music performance.',
                'category': 'Concert',
                'venue_id': 9,  # Théâtre Municipal
                'start_time': today.replace(hour=21, minute=0),
                'end_time': today.replace(hour=23, minute=30),
                'price': 25,
                'booking_url': 'https://booking.example.com/traditional-music'
            },
            {
                'title': 'Art Exhibition: Colors of Tunisia',
                'description': 'Contemporary Tunisian art exhibition featuring emerging artists.',
                'category': 'Exhibition',
                'venue_id': 12,  # Cultural Center
                'start_time': today.replace(hour=18, minute=0),
                'end_time': today.replace(hour=22, minute=0),
                'price': 10,
                'booking_url': 'https://booking.example.com/art-exhibition'
            },
            {
                'title': 'Stand-up Comedy Night',
                'description': 'Hilarious evening with Tunisian comedians in Arabic and French.',
                'category': 'Theatre',
                'venue_id': 9,  # Théâtre Municipal
                'start_time': (today + timedelta(days=1)).replace(hour=20, minute=30),
                'end_time': (today + timedelta(days=1)).replace(hour=22, minute=30),
                'price': 20,
                'booking_url': 'https://booking.example.com/comedy-night'
            },
            {
                'title': 'International Film Night',
                'description': 'Screening of latest Hollywood blockbuster with Arabic subtitles.',
                'category': 'Cinema',
                'venue_id': 10,  # Pathé
                'start_time': today.replace(hour=21, minute=0),
                'end_time': today.replace(hour=23, minute=30),
                'price': 12,
                'booking_url': 'https://booking.example.com/international-film'
            },
            {
                'title': 'Rooftop DJ Night',
                'description': 'Electronic music and house DJ set with city views.',
                'category': 'Concert',
                'venue_id': 5,  # The View Rooftop
                'start_time': today.replace(hour=22, minute=0),
                'end_time': (today + timedelta(days=1)).replace(hour=2, minute=0),
                'price': 40,
                'booking_url': 'https://booking.example.com/dj-night'
            },
            {
                'title': 'Photography Exhibition',
                'description': 'Black and white photography of Tunisian landscapes.',
                'category': 'Exhibition',
                'venue_id': 12,  # Cultural Center
                'start_time': today.replace(hour=17, minute=0),
                'end_time': today.replace(hour=21, minute=0),
                'price': 8,
                'booking_url': 'https://booking.example.com/photo-exhibition'
            },
            {
                'title': 'Classical Music Evening',
                'description': 'Symphonic orchestra performing classical masterpieces.',
                'category': 'Concert',
                'venue_id': 9,  # Théâtre Municipal
                'start_time': (today + timedelta(days=2)).replace(hour=19, minute=30),
                'end_time': (today + timedelta(days=2)).replace(hour=22, minute=0),
                'price': 35,
                'booking_url': 'https://booking.example.com/classical-music'
            },
            {
                'title': 'Tunisian Theatre Play',
                'description': 'Modern adaptation of a classic Tunisian story.',
                'category': 'Theatre',
                'venue_id': 9,  # Théâtre Municipal
                'start_time': (today + timedelta(days=3)).replace(hour=20, minute=0),
                'end_time': (today + timedelta(days=3)).replace(hour=22, minute=30),
                'price': 18,
                'booking_url': 'https://booking.example.com/theatre-play'
            },
        ]
        
        for event_data in events_data:
            event = Event(**event_data)
            db.session.add(event)
        
        db.session.commit()
        print(f"Created {len(events_data)} events!")
        
        print("Creating plans...")
        # Traditional Night Plan
        trad_plan = Plan(
            title='Traditional Tunisian Night',
            description='Experience authentic Tunisian culture with traditional dining in the Medina, followed by mint tea at a historic café.',
            plan_type='traditional',
            estimated_cost=120,
            places_order=json.dumps([1, 2, 13]),  # Dar El Jeld, Café M'rabet, Café des Délices
            weather_suitable='both'
        )
        db.session.add(trad_plan)
        
        # Modern Night Plan
        modern_plan = Plan(
            title='Modern Tunis Experience',
            description='Enjoy contemporary dining and cocktails with stunning views at the city\'s trendiest spots.',
            plan_type='modern',
            estimated_cost=200,
            places_order=json.dumps([7, 5, 6]),  # Urban Kitchen, The View, Sky Lounge
            weather_suitable='outdoor'
        )
        db.session.add(modern_plan)
        
        # Cultural Evening Plan
        cultural_plan = Plan(
            title='Cultural Evening',
            description='Immerse yourself in Tunisian arts with a theatre performance or cinema, followed by a cultural café visit.',
            plan_type='cultural',
            estimated_cost=80,
            places_order=json.dumps([9, 10, 11]),  # Theatre, Cinema, Bardo Café
            weather_suitable='indoor'
        )
        db.session.add(cultural_plan)
        
        # Additional plans
        seaside_plan = Plan(
            title='Seaside Evening in Sidi Bou Said',
            description='Romantic evening in the blue and white village with dinner and stunning sea views.',
            plan_type='traditional',
            estimated_cost=150,
            places_order=json.dumps([14, 19, 13]),  # Villa Bleue, Dar Zarrouk, Café des Délices
            weather_suitable='outdoor'
        )
        db.session.add(seaside_plan)
        
        foodie_plan = Plan(
            title='Gourmet Food Tour',
            description='Culinary journey through Tunis\' best restaurants and cafés.',
            plan_type='modern',
            estimated_cost=180,
            places_order=json.dumps([7, 15, 8]),  # Urban Kitchen, Le Baroque, Café Étoile
            weather_suitable='both'
        )
        db.session.add(foodie_plan)
        
        arts_plan = Plan(
            title='Arts & Culture Night',
            description='Full cultural experience with exhibitions, performances, and artistic venues.',
            plan_type='cultural',
            estimated_cost=95,
            places_order=json.dumps([12, 9, 11]),  # Cultural Center, Theatre, Bardo Café
            weather_suitable='indoor'
        )
        db.session.add(arts_plan)
        
        db.session.commit()
        print("Created 6 plans!")
        
        print("Creating sample feedback...")
        feedbacks = [
            Feedback(user_id=2, place_id=1, rating=5, comment='Amazing traditional food! The atmosphere is fantastic.', sentiment_score=1.0),
            Feedback(user_id=3, place_id=5, rating=5, comment='Best rooftop bar in Tunis! Great cocktails and view.', sentiment_score=1.0),
            Feedback(user_id=2, place_id=13, rating=4, comment='Beautiful location and good coffee, but a bit crowded.', sentiment_score=0.5),
            Feedback(user_id=3, place_id=9, rating=4, comment='Excellent theatre with great acoustics.', sentiment_score=1.0),
        ]
        
        for feedback in feedbacks:
            db.session.add(feedback)
        
        db.session.commit()
        print("Sample feedback created!")
        
        print("\n✅ Database initialized successfully!")
        print("\nSample credentials:")
        print("Admin: username='admin', password='admin123'")
        print("User 1: username='fatma', password='password123'")
        print("User 2: username='mehdi', password='password123'")
        print("User 3: username='salma', password='password123'")

if __name__ == '__main__':
    init_database()