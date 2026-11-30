def cart(request):
    """Cantidad de juegos en el carrito (para el contador del navbar)."""
    return {"cart_count": len(request.session.get("cart", []))}
