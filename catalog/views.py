import chromadb
from django.conf import settings
from django.shortcuts import get_object_or_404
from django.shortcuts import render
from django.core.paginator import Paginator
from catalog.model_utils import extract_embedding
from .models import Product

# Selezione sesso
def home_view(request):
    return render(request, 'catalog/first_selection.html')

# Macro categorie
def category_view(request, sesso):
    macro_categories = ['Abbigliamento', 'Scarpe', 'Accessori']
    return render(request, 'catalog/macro_category.html', {
        'sesso': sesso,
        'macro_categories': macro_categories
    })

# Sub categorie
def subcategory_view(request, sesso, macro_category):
    if sesso == "Uomo":
        categories_by_macro = {
            'Abbigliamento': [
                'Camicie', 'T-Shirt e Top', 'Maglie e Felpe', 'Jeans e Denim',
                'Pantaloni', 'Giubbotti', 'Costumi e Beachwear', 'Altro'
            ],
            'Scarpe': [
                'Sneakers', 'Mocassini', 'Stringate', 'Altro'
            ],
            'Accessori': [
                'Zaini', 'Occhiali','Cappelli', 'Orologi',
                'Gioielli', 'Altro'
            ],
        }
    elif sesso == "Donna":
        categories_by_macro = {
            'Abbigliamento': [
                'Camicie', 'T-Shirt e Top', 'Maglie e Felpe', 'Jeans e Denim',
                'Gonne', 'Giubbotti', 'Costumi e Beachwear', 'Altro'
            ],
            'Scarpe': [
                'Sneakers', 'Sandali', 'Tacchi', 'Altro'
            ],
            'Accessori': [
                'Zaini', 'Occhiali','Cappelli', 'Orologi',
                'Gioielli', 'Altro'
            ],
        }
    elif  sesso == "Bambino":
        categories_by_macro = {
            'Abbigliamento': [
                'Camicie', 'T-Shirt e Top', 'Maglie e Felpe', 'Jeans e Denim',
                'Pantaloni', 'Giubbotti', 'Costumi e Beachwear', 'Altro'
            ],
            'Scarpe': [
                'Sneakers', 'Altro'
            ],
            'Accessori': [
                'Zaini', 'Occhiali','Cappelli', 'Altro'
            ],
        }

    category_list = categories_by_macro.get(macro_category, [])

    return render(request, 'catalog/sub_category.html', {
        'sesso': sesso,
        'macro_category': macro_category,
        'categories': category_list
    })

# Catalogo prodotti con filtri e paginazione
def catalog_view(request, sesso, macro_category, category):
    products = Product.objects.filter(sesso=sesso, category=macro_category).order_by("pk")

    if category != "Altro":
        products = products.filter(sub_category=category)

    max_price = request.GET.get('max_price')
    if max_price:
        products = products.filter(price__lte=max_price)

    paginator = Paginator(products, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'catalog/catalog.html', {
        'products': page_obj,   
        'max_price': max_price,
        'categoria': category,
        'sesso': sesso,
        'macro_category': macro_category,
        'paginator': paginator,
        'request': request,
    })

# Dettaglio prodotto
def product_detail(request, sesso, macro_category, category, pk):
    if category == "Altro":
        product = Product.objects.get(sesso=sesso, category=macro_category, pk=pk)
    else:
        product = Product.objects.get(sesso=sesso, category=macro_category, sub_category=category, pk=pk)

    sizes = []
    if not product.one_size:
        if macro_category == "Abbigliamento":
            sizes = ["S", "M", "L", "XL"]
        elif macro_category == "Scarpe":
            if sesso == "Uomo":
                sizes = ["40", "41", "42", "43", "44", "45"]
            elif sesso == "Donna":
                sizes = ["37", "38", "39", "40"]
            elif sesso == "Bambino":
                sizes = ["30", "31", "32", "33", "34", "35", "36"]
    
    return render(request, 'catalog/product_detail.html', {
        'product': product,
        'sesso': sesso,
        'macro_category': macro_category,
        'category': category,
        'sizes': sizes,
    })

# Prodotti simili
def similar_products_view(request, sesso, macro_category, category, pk):
    if category == "Altro":
        product = Product.objects.get(sesso=sesso, category=macro_category, pk=pk)
    else:
        product = Product.objects.get(sesso=sesso, category=macro_category, sub_category=category, pk=pk)
    query_vec = extract_embedding(product.image.path)

    # valore di default 0.34 (34%)
    max_distance = 0.34

    # leggi da GET e prova a convertire in 0-1
    max_distance_param = request.GET.get("max_distance")
    if max_distance_param:
        try:
            max_distance = float(max_distance_param) / 100
        except ValueError:
            max_distance = 0.34

    # percentuale da passare al template
    max_distance_percent = max_distance * 100


    client = chromadb.PersistentClient(path=str(settings.CHROMA_PATH))
    collection = client.get_or_create_collection("products")

    total_products = Product.objects.count()  

    results = collection.query(
        query_embeddings=[query_vec],
        n_results=total_products,
    )
    
    retrieved_ids = []
    for i, pid in enumerate(results["ids"][0]):
        if int(pid) == product.pk:
            continue  
        distance = results["distances"][0][i]
        if distance <= max_distance:   
            retrieved_ids.append(int(pid))
    
    similar_products = Product.objects.filter(pk__in=retrieved_ids)
    max_distance_percent = max_distance * 100

    max_price = request.GET.get("max_price")
    filter_sesso = request.GET.get("sesso")
    filter_categoria = request.GET.get("categoria")

    if max_price:
        similar_products = similar_products.filter(price__lte=max_price)
    if filter_sesso:
        similar_products = similar_products.filter(sesso=filter_sesso)
    if filter_categoria:
        similar_products = similar_products.filter(sub_category=filter_categoria)

    categorie = similar_products.values_list("category", flat=True).distinct()

    id_position = {pid: pos for pos, pid in enumerate(retrieved_ids)}
    similar_products = sorted(similar_products, key=lambda p: id_position[p.pk])

    paginator = Paginator(similar_products, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    sesso_dis = ["Uomo", "Donna", "Bambino"]
    categorie = [x[0] for x in Product.SUBCATEGORY_CHOICES]

    return render(request, 'catalog/similar_products.html', {
        'product': product,
        'similar_products': page_obj,
        'sesso': sesso,
        'macro_category': macro_category,
        'category': category,
        'paginator': paginator,
        "max_price": max_price,
        "categorie": categorie,
        "max_distance": max_distance,
        "max_distance_percent": max_distance_percent,
        "filter_sesso": filter_sesso,
        "filter_categoria": filter_categoria,
        "sesso_dis": sesso_dis,
        'request': request,
    })

# Carrello
def cart_view(request):
    cart = request.session.get("cart", {})
    products = []
    total = 0
    sesso  = category = sub_category = ""

    for key, qty in cart.items():
        if "_" in key:
            pk, size = key.split("_", 1)
        else:
            pk, size = key, "one_size"

        product = get_object_or_404(Product, pk=pk)
        product.qty = qty
        product.size = size
        product.subtotal = product.price * qty
        total += product.subtotal
        products.append(product)

        sesso = product.sesso
        category = product.category
        sub_category = product.sub_category

    return render(request, "catalog/cart.html", {
        "products": products,
        "total": total,
        "sesso": sesso,
        "macro_category": category,      
        "category": sub_category,        
    })

# Aggiungi al carrello
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cart = request.session.get("cart", {})

    size = request.GET.get("size", "one_size")
    key = f"{pk}_{size}"

    cart[key] = cart.get(key, 0) + 1
    request.session["cart"] = cart

    return render(request, "catalog/product_detail.html", {
        "product": product,
        "added": True,
        "sesso": product.sesso,
        "macro_category": product.category,      
        "category": product.sub_category,        
    })

# Rimuovi dal carrello
def remove_from_cart(request, pk):
    size = request.GET.get("size", None)
    cart = request.session.get("cart", {})

    key = f"{pk}_{size}" if size else str(pk)

    if key in cart:
        del cart[key]
        request.session["cart"] = cart

    return cart_view(request)

# Aumenta quantità nel carrello
def update_cart(request, pk):
    cart = request.session.get("cart", {})
    size = request.GET.get("size", "one_size")
    key = f"{pk}_{size}"

    cart[key] = cart.get(key, 0) + 1
    request.session["cart"] = cart

    return cart_view(request)