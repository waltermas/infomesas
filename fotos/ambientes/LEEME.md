# Fotos de ambientes (generadas con IA)

Estas carpetas guardan fotos de las mesas en ambientes/lugares lindos.
La web las muestra como **"Imagen ilustrativa"**.

## Estructura

- `general/`: fotos para el inicio (sin asociar a un modelo puntual).
- `recta/`, `nro100/`, `redonda/`, `cubo/`, `escandinava/`, `especiales/`, `ratonas-auxiliares/`: fotos por modelo.
- `hero.jpg` (opcional): si existe en esta carpeta, se usa como portada del inicio.

## Cómo agregar fotos

1. Copiá las imágenes en la carpeta correspondiente.
2. Formatos recomendados: `.jpg`, `.jpeg`, `.png` o `.webp`.
3. Nombres libres (ejemplo: `ambiente-01.jpg`).
4. Desde la raíz del repo, corré:

```bash
python3 web/generar_web.py
```

El generador crea las miniaturas en `fotos/thumbs/ambientes/...` automáticamente.
Si una carpeta está vacía, esa sección no se muestra en la web.
