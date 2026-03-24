from django.shortcuts import render,redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from .models import *
from django.db.models import Sum


# Create your views here.

def signup(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        User.objects.create_user(username=username, password=password)
        return redirect('login')
    return render(request, 'signup.html')


def user_login(request):
    if request.method == "POST":
        user = authenticate(
            username=request.POST['username'],
            password=request.POST['password']
        )
        if user:
            login(request, user)
            return redirect('products')
    return render(request, 'login.html')


def user_logout(request):
    logout(request)
    return redirect('login')


@login_required
# def products_page(request):
#     products = Product.objects.all()
#     return render(request, 'products.html', {'products': products})

def products_page(request):
    query = request.GET.get('q')
    
    if query:
        products = Product.objects.filter(name__icontains=query)
    else:
        products = Product.objects.all()

    return render(request, 'products.html', {'products': products})


@login_required
def add_to_cart(request, id):
    product = Product.objects.get(id=id)
    cart, _ = Cart.objects.get_or_create(user=request.user)

    item, created = CartItem.objects.get_or_create(
        cart=cart, product=product
    )

    if not created:
        item.quantity += 1
        item.save()

    return redirect('cart')


@login_required
def cart_view(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    items = CartItem.objects.filter(cart=cart)

    total = sum(item.product.price * item.quantity for item in items)

    return render(request, 'cart.html', {
        'items': items,
        'total': total
    })


@login_required
def checkout(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    items = CartItem.objects.filter(cart=cart)

    total = sum(item.product.price * item.quantity for item in items)

    if request.method == "POST":
        address = request.POST['address']
        payment = request.POST['payment']

        addr = Address.objects.create(user=request.user, address=address)

        order = Order.objects.create(
            user=request.user,
            address=addr,
            payment_method=payment,
            total_price=total
        )

        for item in items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity
            )
            item.product.stock -= item.quantity
            item.product.save()

        items.delete()

        return render(request, 'success.html')

    return render(request, 'checkout.html', {
        'items': items,
        'total': total
    })


# from django.db.models import Sum

def admin_dashboard(request):
    total_products = Product.objects.count()
    total_orders = Order.objects.count()

    best_selling = OrderItem.objects.values('product__name')\
        .annotate(total=Sum('quantity'))\
        .order_by('-total')[:5]

    return render(request, 'admin_dashboard.html', {
        'total_products': total_products,
        'total_orders': total_orders,
        'best_selling': best_selling
    })