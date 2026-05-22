from django.core.management.base import BaseCommand
from flights.models import Airport, Flight

class Command(BaseCommand):
    help = 'Populates the database with airports and flights'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting database population...'))
        
        # Create airports
        airports_data = [
            ('JFK', 'New York'),
            ('LHR', 'London'),
            ('CDG', 'Paris'),
            ('NRT', 'Tokyo'),
            ('DXB', 'Dubai'),
            ('LAX', 'Los Angeles'),
            ('HND', 'Tokyo Haneda'),
            ('SIN', 'Singapore'),
            ('SYD', 'Sydney'),
            ('MIA', 'Miami'),
        ]
        
        airport_objects = {}
        for code, city in airports_data:
            airport, created = Airport.objects.get_or_create(
                code=code,
                defaults={'city': city}
            )
            if created:
                self.stdout.write(f'Created airport: {airport}')
            else:
                self.stdout.write(f'Airport already exists: {airport}')
            airport_objects[code] = airport
        
        # Create flights (at least 20 flights)
        flights_data = [
            ('JFK', 'LHR', 415, 200),
            ('LHR', 'CDG', 85, 150),
            ('CDG', 'NRT', 720, 250),
            ('NRT', 'DXB', 640, 300),
            ('DXB', 'LAX', 900, 280),
            ('LAX', 'HND', 700, 220),
            ('HND', 'SIN', 400, 180),
            ('SIN', 'SYD', 480, 190),
            ('SYD', 'MIA', 1050, 260),
            ('MIA', 'JFK', 180, 210),
            ('JFK', 'CDG', 450, 200),
            ('CDG', 'DXB', 630, 240),
            ('LHR', 'JFK', 415, 200),
            ('CDG', 'JFK', 450, 200),
            ('NRT', 'LAX', 700, 220),
            ('DXB', 'CDG', 630, 240),
            ('LAX', 'JFK', 300, 200),
            ('HND', 'SYD', 500, 180),
            ('SIN', 'NRT', 400, 180),
            ('SYD', 'LAX', 750, 200),
            ('MIA', 'CDG', 480, 200),
            ('JFK', 'NRT', 720, 250),
        ]
        
        flight_count = 0
        for origin_code, dest_code, duration, capacity in flights_data:
            if origin_code in airport_objects and dest_code in airport_objects:
                origin = airport_objects[origin_code]
                destination = airport_objects[dest_code]
                
                flight, created = Flight.objects.get_or_create(
                    origin=origin,
                    destination=destination,
                    duration=duration,
                    defaults={'capacity': capacity}
                )
                
                if created:
                    flight_count += 1
                    self.stdout.write(f'Created flight: {flight}')
        
        self.stdout.write(self.style.SUCCESS(f'Successfully populated database with {len(airport_objects)} airports and {flight_count} flights'))