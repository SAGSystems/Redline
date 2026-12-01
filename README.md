# Redline Games – Tienda de videojuegos digital

Proyecto académico. Django + PostgreSQL + TailwindCSS (CDN).

## Video de sustentación
[Ver video de la sustentación](https://www.youtube.com/watch?v=54qWIv0YHUc)

## Funciones
- Catálogo con filtros (género, plataforma, precio máx.) y búsqueda por nombre
- Detalle de juego, carrito y pago **simulado**
- Registro, inicio de sesión, perfil, biblioteca y logros
- Administrador: solo gestiona el catálogo (agregar y eliminar juegos, con varios géneros y plataformas por juego); no puede comprar
- Panel de Django (`/admin/`) con la estética de Redline

## Cómo correrlo
1. Crear la base de datos en PostgreSQL:
   ```sql
   CREATE DATABASE redline;
   ```
2. Entorno virtual e instalación:
   ```bash
   python -m venv venv
   source venv/bin/activate        # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Variables de entorno: copiar `.env.example` a `.env` y poner tus datos de PostgreSQL.
4. Migraciones, datos de ejemplo y administrador:
   ```bash
   python manage.py migrate
   python manage.py seed
   python manage.py createsuperuser
   python manage.py runserver
   ```
5. Abrir http://127.0.0.1:8000

El superusuario puede entrar a "+ Agregar juego" desde el menú de su usuario.

## Subir a GitHub
```bash
git init
git add .
git commit -m "Tienda Redline v1"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/redline.git
git push -u origin main
```
(`.env` y `media/` están en `.gitignore`.)
