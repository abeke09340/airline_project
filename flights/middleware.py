import random
import string
from django.utils.deprecation import MiddlewareMixin

class FirstTimeVisitorMiddleware(MiddlewareMixin):
    def process_request(self, request):
        # Если пользователь авторизован — не показываем промокод
        if request.user.is_authenticated:
            request.session['show_promo'] = False
            return
        
        # Проверяем cookie (не показывали ли уже)
        if request.COOKIES.get('visited_before'):
            request.session['show_promo'] = False
            return
        
        # Проверяем сессию (не показывали ли уже в этой сессии)
        if request.session.get('promo_shown'):
            request.session['show_promo'] = False
            return
        
        # Первый визит — генерируем промокод
        promo_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        request.session['show_promo'] = True
        request.session['promo_code'] = promo_code
        request.session['promo_shown'] = True  # ← помечаем, что уже показали