from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from .models import Flight, Airport, Passenger, Booking
from django.db import IntegrityError
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.views import LoginView

# Вспомогательные функции для проверки прав
def is_admin(user):
    return user.is_superuser

def is_regular_user(user):
    return user.is_authenticated and not user.is_superuser

def index(request):
    flights = Flight.objects.all().order_by('origin__city')
    
    # Получаем данные о промокоде из сессии
    show_promo = request.session.pop('show_promo', False)  # pop безопаснее
    promo_code = request.session.pop('promo_code', '')
    
    # Создаем ответ
    response = render(request, 'flights/index.html', {
        'flights': flights,
        'show_promo': show_promo,
        'promo_code': promo_code
    })
    
    # Если показали промокод — ставим cookie на 1 год
    if show_promo:
        response.set_cookie('visited_before', 'true', max_age=31536000)  # 1 год
    
    return response

def flight_detail(request, flight_id):
    flight = get_object_or_404(Flight, id=flight_id)
    booked_passengers = [booking.passenger.name for booking in flight.bookings.all()]
    return render(request, 'flights/flight_detail.html', {
        'flight': flight,
        'booked_passengers': booked_passengers
    })

@login_required
def booking_page(request, flight_id):
    flight = get_object_or_404(Flight, id=flight_id)
    
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        
        if not name or not email:
            return render(request, 'flights/booking.html', {
                'flight': flight,
                'error': 'Please fill in all fields'
            })
        
        if flight.available_seats() <= 0:
            return render(request, 'flights/booking.html', {
                'flight': flight,
                'error': 'No available seats on this flight'
            })
        
        # Создаем или получаем пассажира
        passenger, created = Passenger.objects.get_or_create(
            name=name,
            email=email,
            defaults={'user': request.user}
        )
        
        # Связываем пассажира с пользователем, если еще не связано
        if not passenger.user:
            passenger.user = request.user
            passenger.save()
        
        try:
            booking = Booking.objects.create(passenger=passenger, flight=flight)
            return redirect(reverse('booking_confirm') + f'?code={booking.booking_code}')
        except IntegrityError:
            return render(request, 'flights/booking.html', {
                'flight': flight,
                'error': 'Booking failed. Please try again.'
            })
    
    return render(request, 'flights/booking.html', {'flight': flight})

def booking_confirm(request):
    code = request.GET.get('code')
    if not code:
        return redirect('index')
    
    try:
        booking = Booking.objects.get(booking_code=code)
    except Booking.DoesNotExist:
        return render(request, 'flights/error.html', {'message': 'Booking not found'})
    
    return render(request, 'flights/booking_confirmation.html', {'booking': booking})

@login_required
def manage_booking(request):
    if request.method == 'POST':
        code = request.POST.get('booking_code')
        try:
            booking = Booking.objects.get(booking_code=code)
            # Проверяем, принадлежит ли бронирование текущему пользователю (для обычных юзеров)
            if not request.user.is_superuser and booking.passenger.user != request.user:
                return render(request, 'flights/error.html', {'message': 'You can only view your own bookings'})
            return render(request, 'flights/manage_booking.html', {'booking': booking})
        except Booking.DoesNotExist:
            return render(request, 'flights/error.html', {'message': 'Invalid booking code'})
    
    return render(request, 'flights/manage_booking.html')

def airport_detail(request, airport_id):
    airport = get_object_or_404(Airport, id=airport_id)
    departures = Flight.objects.filter(origin=airport)
    arrivals = Flight.objects.filter(destination=airport)
    return render(request, 'flights/airport_detail.html', {
        'airport': airport,
        'departures': departures,
        'arrivals': arrivals,
    })

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=password)
            login(request, user)
            messages.success(request, f'Account created for {username}!')
            return redirect('index')
    else:
        form = UserCreationForm()
    return render(request, 'flights/register.html', {'form': form})

# ПРОФИЛЬ ПОЛЬЗОВАТЕЛЯ (видит только свои бронирования)
@login_required
def user_profile(request):
    try:
        passenger = Passenger.objects.get(user=request.user)
        bookings = Booking.objects.filter(passenger=passenger)
    except Passenger.DoesNotExist:
        passenger = None
        bookings = []
    
    return render(request, 'flights/profile.html', {
        'user': request.user,
        'passenger': passenger,
        'bookings': bookings
    })

# АДМИН-ПАНЕЛЬ ДЛЯ УПРАВЛЕНИЯ ПОЛЬЗОВАТЕЛЯМИ
@login_required
@user_passes_test(is_admin)
def admin_users(request):
    users = User.objects.all()
    return render(request, 'flights/admin_users.html', {'users': users})

@login_required
@user_passes_test(is_admin)
def admin_user_edit(request, user_id):
    user_obj = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        user_obj.username = request.POST.get('username')
        user_obj.email = request.POST.get('email')
        user_obj.is_superuser = 'is_superuser' in request.POST
        user_obj.save()
        messages.success(request, f'User {user_obj.username} updated!')
        return redirect('admin_users')
    
    return render(request, 'flights/admin_user_edit.html', {'user_obj': user_obj})

@login_required
@user_passes_test(is_admin)
def admin_user_delete(request, user_id):
    user_obj = get_object_or_404(User, id=user_id)
    if user_obj != request.user:  # Не даем удалить самого себя
        user_obj.delete()
        messages.success(request, f'User deleted!')
    else:
        messages.error(request, 'You cannot delete your own account!')
    return redirect('admin_users')

@login_required
@user_passes_test(is_admin)
def admin_user_create(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        is_admin = 'is_admin' in request.POST
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists!')
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            if is_admin:
                user.is_superuser = True
                user.save()
            messages.success(request, f'User {username} created!')
            return redirect('admin_users')
    
    return render(request, 'flights/admin_user_create.html')

# API endpoints (для Exercise 8)
from django.http import JsonResponse

def api_flights_list(request):
    flights = Flight.objects.all()
    data = []
    for flight in flights:
        data.append({
            'id': flight.id,
            'origin': {
                'code': flight.origin.code,
                'city': flight.origin.city
            },
            'destination': {
                'code': flight.destination.code,
                'city': flight.destination.city
            },
            'duration': flight.duration,
            'capacity': flight.capacity,
        })
    return JsonResponse(data, safe=False)

def api_flight_detail(request, flight_id):
    try:
        flight = Flight.objects.get(id=flight_id)
    except Flight.DoesNotExist:
        return JsonResponse({'error': 'Flight not found'}, status=404)
    
    data = {
        'id': flight.id,
        'origin': {
            'code': flight.origin.code,
            'city': flight.origin.city
        },
        'destination': {
            'code': flight.destination.code,
            'city': flight.destination.city
        },
        'duration': flight.duration,
        'capacity': flight.capacity,
    }
    return JsonResponse(data)