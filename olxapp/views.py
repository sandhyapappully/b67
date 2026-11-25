
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib import auth
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST
from django.contrib import messages

from rest_framework.decorators import (
    api_view,
    permission_classes,
    parser_classes
)
from rest_framework.permissions import (
    AllowAny,
    IsAuthenticated,
    IsAuthenticatedOrReadOnly,
    IsAdminUser
)
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.authtoken.models import Token
from rest_framework import status, viewsets
from rest_framework.response import Response

from .tasks import *
from .tasks import sample_background_task
from .forms import addproductForm
from django.core.cache import cache

from .models import (
    Category_car,
    Products_car,
    Products_user,
    FreshProducts_home,
    rent,
    Order,
    OLXProfile
)

from .serializers import (
    Products_carSerializer,
    ProductSerializer,
    OrderSerializer
)


# --------------------------------
# HOME PAGE
# --------------------------------

def homefn(request):
    if cache.get('data'):
        x = cache.get('data')
        print("data from cache")
    else:
        x = Products_car.objects.all()
        cache.set('data', x)  
        print("data from db")

    products = Products_car.objects.all().order_by('-date')

    recent = request.session.get('recently_viewed', [])

    products_dict = Products_car.objects.in_bulk(recent)

    recent_products = [
        products_dict[pid]
        for pid in recent
        if pid in products_dict
    ]

    return render(request, 'home.html', {
        'fresh': products,
        'rv': recent_products
    })


def aboutfn(request):

    mul.delay(8, 7)

    return render(request, 'about.html')


def searchfn(request):

    query = request.GET.get('qw', '').strip()

    if query:
        products = Products_car.objects.filter(
            name__icontains=query
        )
    else:
        products = Products_car.objects.all()

    recent = request.session.get('recently_viewed', [])
    products_dict = Products_car.objects.in_bulk(recent)

    recent_products = [
        products_dict[pid]
        for pid in recent
        if pid in products_dict
    ]

    return render(request, 'home.html', {
        'fresh': products,
        'rv': recent_products,
        'search_query': query
    })


# --------------------------------
# CAR DETAILS
# --------------------------------

def cardetailfn(request, pid):

    product = get_object_or_404(Products_car, id=pid)

    recent = request.session.get('recently_viewed', [])

    if pid in recent:
        recent.remove(pid)

    recent.insert(0, pid)

    request.session['recently_viewed'] = recent[:5]

    return render(request, 'cardetail.html', {
        'i': product
    })


# --------------------------------
# RECENTLY VIEWED PRODUCTS
# --------------------------------

def productdetailfn(request, pid):

    product = get_object_or_404(FreshProducts_home, id=pid)

    recent = request.session.get('rc', [])

    if pid in recent:
        recent.remove(pid)

    recent.insert(0, pid)

    request.session['rc'] = recent[:5]

    return render(request, 'productdetail.html', {
        'i': product
    })


def recently_viewed(request):

    recent = request.session.get('recently_viewed', [])

    products = Products_car.objects.filter(id__in=recent)

    products = sorted(
        products,
        key=lambda x: recent.index(x.id)
    )

    return render(request, 'recently_viewed.html', {
        'products': products
    })


# --------------------------------
# USED CAR PRODUCTS
# --------------------------------

def usedcarfn(request):

    products = Products_car.objects.all()

    return render(request, 'usedcar.html', {
        'pro': products
    })


def viewproductfn(request):

    products = Products_user.objects.all().order_by('-date')

    return render(request, 'viewproduct.html', {
        'pro': products
    })


@login_required(login_url='/login/')
def addproductfn(request):

    if request.method == 'POST':

        form = addproductForm(request.POST, request.FILES)

        if form.is_valid():

            product = form.save(commit=False)
            product.user = request.user
            product.save()

            return redirect('/viewproduct/')

    else:

        form = addproductForm()

    return render(request, 'addproduct.html', {
        'fm': form
    })


# --------------------------------
# RENTAL PRODUCTS
# --------------------------------

def rentfn(request):

    products = rent.objects.all()

    return render(request, 'rent.html', {
        'pro': products
    })


def rentdetailfn(request, pid):

    product = get_object_or_404(rent, id=pid)

    return render(request, 'rentdetail.html', {
        'i': product
    })


def newfn(request):

    return render(request, 'new.html')


def productsfn(request):

    return render(request, 'product.html')


# --------------------------------
# LOGIN AND REGISTRATION
# --------------------------------

def loginfn(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('ps1')

        user = auth.authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            auth.login(request, user)

            return redirect('home')

        else:

            return render(request, 'login.html', {
                'msg': 'Invalid username or password'
            })

    return render(request, 'login.html')


def registerfn(request):

    if request.method == 'POST':

        username = request.POST.get('uname')
        first_name = request.POST.get('fname')
        last_name = request.POST.get('lname')
        email = request.POST.get('em')
        password1 = request.POST.get('ps1')
        password2 = request.POST.get('ps2')

        if password1 != password2:

            return render(request, 'register.html', {
                'er': 'Passwords not matching'
            })

        elif User.objects.filter(username=username).exists():

            return render(request, 'register.html', {
                'er': 'Username already exists'
            })

        elif User.objects.filter(email=email).exists():

            return render(request, 'register.html', {
                'er': 'Email already exists'
            })

        else:

            User.objects.create_user(
                username=username,
                first_name=first_name,
                last_name=last_name,
                email=email,
                password=password1
            )

            return redirect('login')

    return render(request, 'register.html')


def logoutfn(request):

    auth.logout(request)

    return redirect('home')


# --------------------------------
# USER PROFILE MANAGEMENT
# --------------------------------

@login_required(login_url='/login/')
def my_profile(request):

    profile, created = OLXProfile.objects.get_or_create(
        user=request.user,
        defaults={
            'phone': '',
            'address': ''
        }
    )

    return render(request, 'my_profile.html', {
        'profile': profile
    })


@login_required(login_url='/login/')
def edit_profile(request):

    profile, created = OLXProfile.objects.get_or_create(
        user=request.user,
        defaults={
            'phone': '',
            'address': ''
        }
    )

    if request.method == 'POST':

        profile.phone = request.POST.get('phone', '')
        profile.address = request.POST.get('address', '')

        request.user.first_name = request.POST.get('first_name', '')
        request.user.last_name = request.POST.get('last_name', '')
        request.user.email = request.POST.get('email', '')

        request.user.save()
        profile.save()

        return redirect('my_profile')

    return render(request, 'edit_profile.html', {
        'profile': profile,
        'user': request.user
    })


# This deletes the entire user account, not just the profile.
# Related records with CASCADE may also be deleted.

@login_required(login_url='/login/')
def delete_profile(request):

    if request.method == 'POST':

        user = request.user

        auth.logout(request)
        user.delete()

        return redirect('register')

    return render(request, 'delete_profile.html')


# --------------------------------
# SESSION-BASED SHOPPING CART
# --------------------------------

@login_required(login_url='/login/')
def add_to_cart(request, pid):
    get_object_or_404(Products_car, id=pid)
    cart = request.session.get('cart', {})
    if isinstance(cart, list):
        cart = {}

    pid = str(pid)
    cart[pid] = cart.get(pid, 0) + 1
    request.session['cart'] = cart
    return redirect('view_cart')


@login_required(login_url='/login/')
def view_cart(request):
    cart = request.session.get('cart', {})
    if isinstance(cart, list):
        cart = {}

    cart_items = []
    grand_total = 0

    for pid, qty in cart.items():
        product = get_object_or_404(Products_car, id=pid)
        total = product.price * qty
        grand_total += total
        cart_items.append({
            'id': product.id,
            'product': product,
            'quantity': qty,
            'total_price': total
        })

    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'grand_total': grand_total
    })


@login_required(login_url='/login/')
@require_POST
def update_cart(request, item_id):
    cart = request.session.get('cart', {})
    pid = str(item_id)
    qty = int(request.POST.get('quantity', 1))

    if pid in cart and qty > 0:
        cart[pid] = qty
        request.session['cart'] = cart
    return redirect('view_cart')


@login_required(login_url='/login/')
@require_POST
def remove_from_cart(request, item_id):
    cart = request.session.get('cart', {})
    pid = str(item_id)

    if pid in cart:
        del cart[pid]
        request.session['cart'] = cart
    return redirect('view_cart')
# --------------------------------
# PUBLIC USER PROFILE (INSTAGRAM STYLE)
# --------------------------------

def user_profile(request, username):

    # Get the selected user's account
    profile_user = get_object_or_404(
        User,
        username=username
    )

    # Get only the products uploaded by this user
    products = Products_user.objects.filter(
        user=profile_user
    ).order_by('-date')

    return render(request, 'user_profile.html', {
        'profile_user': profile_user,
        'products': products,
        'total_products': products.count()
    })


# --------------------------------
# ORDER MANAGEMENT
# --------------------------------
@login_required(login_url='/login/')
def place_order(request, pid):
    product = get_object_or_404(Products_car, id=pid)

    if request.method == 'POST':
        cart = request.session.get('cart', {})
        p_id = str(pid)
        qty = cart.get(p_id, 1) if isinstance(cart, dict) else 1

        # Save the order into a variable
        order = Order.objects.create(
            buyer=request.user,
            product=product,
            amount=product.price * qty
        )

        if isinstance(cart, dict) and p_id in cart:
            del cart[p_id]
            request.session['cart'] = cart

        # Show the confirmation page
        return render(request, 'order_success.html', {
            'order': order
        })

    return render(request, 'confirm_order.html', {
        'product': product
    })
@login_required(login_url='/login/')
def my_orders(request):
    orders = Order.objects.filter(buyer=request.user)
    return render(request, 'my_orders.html', {
        'orders': orders
    })



@staff_member_required
def edit_order(request, oid):
    order = get_object_or_404(Order, id=oid)
    if request.method == 'POST':
        order.status = request.POST.get('status')
        order.save()
        return redirect('my_orders')
    return render(request, 'edit_order.html', {
        'order': order
    })


@staff_member_required
def delete_order(request, oid):
    order = get_object_or_404(Order, id=oid)
    if request.method == 'POST':
        order.delete()
        return redirect('home')
    return render(request, 'delete_order.html', {
        'order': order
    })


# --------------------------------
# CELERY TEST
# --------------------------------

def test_celery_view(request):

    sample_background_task.delay('Used Car')

    return HttpResponse('Task sent to Celery!')


# --------------------------------
# REST API
# --------------------------------

@api_view(['GET'])
def apiproductsfn(request):

    products = Products_car.objects.all()

    serializer = Products_carSerializer(products, many=True)

    return Response(serializer.data)


@api_view(['GET'])
def apiviewproduct(request, pid):

    product = get_object_or_404(Products_car, id=pid)

    serializer = Products_carSerializer(product)

    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def apiaddproductfn(request):

    serializer = Products_carSerializer(data=request.data)

    if serializer.is_valid():

        serializer.save(user=request.user)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


@api_view(['POST'])
@permission_classes([AllowAny])
def apiregisterfn(request):

    username = request.data.get('uname')
    password = request.data.get('psw')

    if not username or not password:

        return Response({
            'error': 'Username and password are required'
        }, status=status.HTTP_400_BAD_REQUEST)

    if User.objects.filter(username=username).exists():

        return Response({
            'error': 'Username already taken'
        }, status=status.HTTP_400_BAD_REQUEST)

    user = User.objects.create_user(
        username=username,
        password=password
    )

    token, created = Token.objects.get_or_create(user=user)

    return Response({
        'token': token.key,
        'username': user.username
    })


@api_view(['POST'])
@permission_classes([AllowAny])
def apiloginfn(request):

    username = request.data.get('username')
    password = request.data.get('password')

    user = auth.authenticate(
        username=username,
        password=password
    )

    if user:

        token, created = Token.objects.get_or_create(user=user)

        return Response({
            'token': token.key,
            'username': user.username
        })

    return Response({
        'error': 'Invalid credentials'
    }, status=status.HTTP_400_BAD_REQUEST)
@login_required(login_url='/login/')
def my_orders(request):

    orders = Order.objects.filter(buyer=request.user)

    return render(request, 'my_orders.html', {
        'orders': orders
    })


# --------------------------------
# PRODUCT REST API VIEWSET
# --------------------------------

class ProductAPI(viewsets.ModelViewSet):

    queryset = Products_car.objects.all()

    serializer_class = ProductSerializer

    def get_permissions(self):

        if self.action in [
            'create',
            'update',
            'partial_update',
            'destroy'
        ]:
            return [IsAdminUser()]

        return [IsAuthenticatedOrReadOnly()]


# --------------------------------
# ORDER REST API VIEWSET
# --------------------------------

class OrderAPI(viewsets.ModelViewSet):

    serializer_class = OrderSerializer

    def get_queryset(self):

        if self.request.user.is_staff:

            return Order.objects.all()

        if self.request.user.is_authenticated:

            return Order.objects.filter(
                buyer=self.request.user
            )

        return Order.objects.none()

    def perform_create(self, serializer):

        serializer.save(buyer=self.request.user)

    def get_permissions(self):

        if self.action == 'create':

            return [IsAuthenticated()]

        if self.action in [
            'update',
            'partial_update',
            'destroy'
        ]:

            return [IsAdminUser()]

        return [IsAuthenticated()]
