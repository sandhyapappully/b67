from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'api/products', views.ProductAPI, basename='product-api')
router.register(r'api/orders', views.OrderAPI, basename='order-api')

urlpatterns = [
    # Home and other pages
    path('', views.homefn, name='home'),
    path('home/', views.homefn, name='home_page'),
    path('about/', views.aboutfn, name='about'),
    path('search/', views.searchfn, name='search_results'),

    # Login and registration
    path('login/', views.loginfn, name='login'),
    path('logout/', views.logoutfn, name='logout'),
    path('register/', views.registerfn, name='register'),

    # Products
    path('usedcar/', views.usedcarfn, name='usedcar'),
    path('addproduct/', views.addproductfn, name='addproduct'),
    path('viewproduct/', views.viewproductfn, name='viewproduct'),
    path('productdetail/<int:pid>/', views.productdetailfn, name='productdetail'),
    path('cardetail/<int:pid>/', views.cardetailfn, name='cardetail'),
    path('rent/', views.rentfn, name='rent'),
    path('rentdetail/<int:pid>/', views.rentdetailfn, name='rentdetail'),
    path('new/', views.newfn, name='new'),
    path('products/', views.productsfn, name='products'),

    # Session-based shopping cart
    path('add-to-cart/<int:pid>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.view_cart, name='view_cart'),
    path('update-cart/<int:item_id>/', views.update_cart, name='update_cart'),
    path('remove-cart/<int:item_id>/', views.remove_from_cart, name='remove_cart'),

    # Recently viewed products
    path('recently-viewed/', views.recently_viewed, name='recently_viewed'),

    # Orders
    path('place-order/<int:pid>/', views.place_order, name='place_order'),
    path('my-orders/', views.my_orders, name='my_orders'),
    path('edit-order/<int:oid>/', views.edit_order, name='edit_order'),
    path('delete-order/<int:oid>/', views.delete_order, name='delete_order'),

    # Profile
    path('my-profile/', views.my_profile, name='my_profile'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('delete-profile/', views.delete_profile, name='delete_profile'),
    path('profile/<str:username>/', views.user_profile, name='user_profile'),

    # REST API (Function-based + ViewSets)
    path('apiproducts/', views.apiproductsfn, name='apiproducts'),
    path('apiproduct/<int:pid>/', views.apiviewproduct, name='apiviewproduct'),
    path('apiaddproduct/', views.apiaddproductfn, name='apiaddproduct'),
    path('apiregister/', views.apiregisterfn, name='apiregister'),
    path('apilogin/', views.apiloginfn, name='apilogin'),
    path('', include(router.urls)),

    # Celery test
    path('test-celery/', views.test_celery_view, name='test_celery'),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )