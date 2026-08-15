# shop/views.py
from django.shortcuts import render, redirect, get_object_or_404  # ✅ Correct
from django.contrib import messages
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Product, Order, OrderItem

# --- PRODUCT VIEWS ---
def product_list(request):
    products = Product.objects.all()
    return render(request, 'shop/product_list.html', {'products': products})

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)  # ✅ Matches the parameter 'pk'
    return render(request, 'shop/product_detail.html', {'product': product})


# --- CART VIEWS (Stored in Session) ---
def add_to_cart(request, pk):
    # Check if user is logged in first
    if not request.user.is_authenticated:
        messages.warning(
            request, 
            "Please log in first to add items to your cart or place an order. Don't have an account? Register below!"
        )
        return redirect('login')

    cart = request.session.get('cart', {})
    pk_str = str(pk)
    
    if pk_str in cart:
        cart[pk_str] += 1
    else:
        cart[pk_str] = 1
        
    request.session['cart'] = cart
    messages.success(request, "Item added to cart!")
    return redirect('cart_detail')

def cart_detail(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0

    for product_id, quantity in cart.items():
        # Use get_object_or_404 here
        product = get_object_or_404(Product, pk=int(product_id))
        item_total = product.price * quantity
        total += item_total
        cart_items.append({
            'product': product,
            'quantity': quantity,
            'item_total': item_total,
        })

    return render(request, 'shop/cart.html', {
        'cart_items': cart_items,
        'total': total,
    })

def clear_cart(request):
    if 'cart' in request.session:
        del request.session['cart']
    return redirect('product_list')


# --- CHECKOUT VIEW ---
def checkout(request):
    # Ensure user is logged in before allowing checkout
    if not request.user.is_authenticated:
        messages.warning(request, "Please log in to complete your checkout order.")
        return redirect('login')

    cart = request.session.get('cart', {})
    if not cart:
        return redirect('product_list')

    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')

        # Combine Name, Phone, and Address into shipping_address
        full_shipping_info = f"Name: {full_name} | Phone: {phone} | Address: {address}"

        # Calculate Total Amount
        total_amount = 0
        order_items_to_create = []
        for product_id, quantity in cart.items():
            product = get_object_404(Product, pk=int(product_id))
            total_amount += product.price * quantity
            order_items_to_create.append((product, quantity))

        # Create Order
        order = Order.objects.create(
            user=request.user,
            shipping_address=full_shipping_info,
            total_amount=total_amount
        )

        # Create Order Items
        for product, quantity in order_items_to_create:
            OrderItem.objects.create(
                order=order,
                product=product,
                price=product.price,
                quantity=quantity
            )

        # Clear Cart
        request.session['cart'] = {}
        messages.success(request, "Your order has been placed successfully!")
        return render(request, 'shop/order_success.html', {'order': order})

    return render(request, 'shop/checkout.html')


# --- AUTH VIEWS ---
def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome {user.username}! Account created successfully.")
            return redirect('product_list')
    else:
        form = UserCreationForm()
    return render(request, 'shop/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('product_list')
    else:
        form = AuthenticationForm()
    return render(request, 'shop/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('product_list')