from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from cart import views as cart_views
from orders import views as orders_views
from shop import views
from users import views as users_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('django.contrib.auth.urls')),
    path('signup/', users_views.signup, name='signup'),
    path('profile/', users_views.profile, name='profile'),
    path('profile/update/', users_views.update_profile, name='update_profile'),
    path('search/', views.search, name='search'),
    path('', views.home, name='home'),
    path('category/<slug:category_slug>/', views.category_products, name='category_products'),
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),
    path('favorite/<int:product_id>/', views.toggle_favorite, name='toggle_favorite'),
    path('cart/', cart_views.cart_detail, name='cart_detail'),
    path('cart/add/<int:product_id>/', cart_views.cart_add, name='cart_add'),
    path('cart/remove/<path:item_key>/', cart_views.cart_remove, name='cart_remove'),
    path('orders/create/', orders_views.order_create, name='order_create'),
    path('orders/created/<int:order_id>/', orders_views.order_created, name='order_created'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
