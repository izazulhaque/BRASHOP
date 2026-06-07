import os
from flask import Flask, render_template, jsonify, request, session
import json 

app = Flask(__name__)
products_path = os.path.join(app.root_path, 'data', 'products.json')
with open(products_path) as f:
    products = json.load(f)


app.secret_key = 'your-secret-key'  # Needed for session support
# Load products globally


@app.route('/')
def home():
    return render_template('home.html')

@app.route('/shop')
def shop():
    products_path = os.path.join(app.root_path, 'data', 'products.json')
    with open(products_path) as f:
        all_products = json.load(f)

    categories = sorted(set(p['category'] for p in all_products))
    selected = request.args.get('category')

    if selected:
        filtered = [p for p in all_products if p['category'] == selected]
    else:
        filtered = []

    return render_template('shop.html',
                           categories=categories,
                           products=filtered,
                           selected=selected,
                           bg_image='shop-bg.png')

@app.route('/product/<int:product_id>')
def product(product_id):
    product = next((p for p in products if p['id'] == product_id), None)
    return render_template('product.html', product=product)

@app.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    item = request.get_json()
    cart_key = item['cartKey']
    cart = session.get('cart', {})

    if cart_key in cart:
        cart[cart_key]['qty'] += 1
    else:
        cart[cart_key] = {
            'id': item['id'],
            'name': item['name'],
            'price': item['price'],
            'color': item.get('color', ''),
            'size': item.get('size', ''),
            'qty': 1
        }

    session['cart'] = cart
    session.modified = True
    return jsonify({'status': 'added', 'item': cart[cart_key]})
@app.route('/checkout')
def checkout():
    session['cart'] = {}  # ✅ clear the cart dictionary
    session.modified = True
    return render_template('checkout.html', bg_image='checkout-bg.png')
@app.route('/cart')
def cart():
    products_path = os.path.join(app.root_path, 'data', 'products.json')
    with open(products_path) as f:
        products = json.load(f)

    raw_cart = session.get('cart', {})  # ✅ ensure it's a dict
    enriched_cart = []

    for cart_key, item in raw_cart.items():  # ✅ loop over dict items
        product = next((p for p in products if p['id'] == item['id']), None)
        if product:
            image_src = (
                product["images"].get(item["color"], [])[0]
                if "images" in product
                and isinstance(product["images"], dict)
                and item.get("color") in product["images"]
                and product["images"][item["color"]]
                else "/static/images/default.png"
            )

            enriched_cart.append({
                "cartKey": cart_key,
                "id": item['id'],
                "qty": item['qty'],
                "color": item.get('color', ''),
                "size": item.get('size', ''),
                "price": product['price'],
                "name": product['name'],
                "image": image_src
            })

    total_price = sum(item['price'] * item['qty'] for item in enriched_cart)
    return render_template('cart.html',
                           cart=enriched_cart,
                           total=total_price,
                           bg_image='cart-bg.png')
@app.route('/remove_from_cart', methods=['POST'])
def remove_from_cart():
    data = request.get_json()
    cart_key = data.get('cartKey')
    cart = session.get('cart', {})
    cart.pop(cart_key, None)
    session['cart'] = cart
    session.modified = True
    return jsonify({'status': 'removed'})

@app.route('/update_qty', methods=['POST'])
def update_qty():
    data = request.get_json()
    cart_key = data.get('cartKey')
    new_qty = int(data.get('qty', 1))
    
    cart = session.get('cart', {})
    
    if cart_key in cart:
        cart[cart_key]['qty'] = max(1, new_qty)  # Prevent zero or negative numbers
        session['cart'] = cart
        session.modified = True
        return jsonify({'status': 'updated'})
        
    return jsonify({'status': 'error', 'message': 'Item not found'}), 404



if __name__ == '__main__':
    app.run(debug=True)
