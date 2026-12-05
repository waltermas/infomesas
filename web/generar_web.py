#!/usr/bin/env python3

import os
from pathlib import Path

from jinja2 import Environment, FileSystemLoader
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
FOTOS = ROOT / "fotos"
THUMBS = FOTOS / "thumbs"
THUMB_MAX = 900
THUMB_QUALITY = 82

MODELOS = [
    {
        "slug": "recta",
        "nombre": "Recta",
        "carpeta": "recta",
        "archivo": "fotos_recta.html",
        "descripcion": "Mesas rectas de madera maciza, pensadas para el uso diario.",
        "portada": "ref024.jpg",
    },
    {
        "slug": "nro100",
        "nombre": "Nro 100",
        "carpeta": "nro100",
        "archivo": "fotos_nro100.html",
        "descripcion": "Línea Nro 100, con presencia y carácter.",
        "portada": "ref010.jpg",
    },
    {
        "slug": "redonda",
        "nombre": "Redonda",
        "carpeta": "redonda",
        "archivo": "fotos_redonda.html",
        "descripcion": "Mesas redondas que invitan a compartir.",
        "portada": "ref027.jpg",
    },
    {
        "slug": "cubo",
        "nombre": "Cubo",
        "carpeta": "cubo",
        "archivo": "fotos_cubo.html",
        "descripcion": "Base tipo cubo, firme y con estética limpia.",
        "portada": "ref006.jpg",
    },
    {
        "slug": "escandinava",
        "nombre": "Escandinava",
        "carpeta": "escandinava",
        "archivo": "fotos_escandinava.html",
        "descripcion": "Líneas simples y livianas, de inspiración escandinava.",
        "portada": "ref015.jpg",
    },
    {
        "slug": "especiales",
        "nombre": "Especiales",
        "carpeta": "especiales",
        "archivo": "fotos_especiales.html",
        "descripcion": "Diseños especiales y trabajos a medida.",
        "portada": "ref037.jpg",
    },
    {
        "slug": "ratonas-auxiliares",
        "nombre": "Ratonas y auxiliares",
        "carpeta": "ratonas-auxiliares",
        "archivo": "fotos_ratonas-auxiliares.html",
        "descripcion": "Mesas ratonas y auxiliares para complementar tus espacios.",
        "portada": "ref048.jpg",
    },
]

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}


def es_imagen(path: Path) -> bool:
    return path.is_file() and path.suffix.lower() in IMAGE_EXTS and not path.name.startswith(".")


def listar_imagenes(carpeta: Path) -> list[Path]:
    if not carpeta.exists():
        return []
    return sorted([p for p in carpeta.iterdir() if es_imagen(p)], key=lambda p: p.name.lower())


def etiqueta_desde_nombre(nombre: str) -> str:
    stem = Path(nombre).stem
    # ref024 -> Ref. 024, otros -> nombre legible
    lower = stem.lower()
    if lower.startswith("ref") and lower[3:].isdigit():
        return f"Ref. {lower[3:]}"
    return stem.replace("-", " ").replace("_", " ").strip().capitalize()


def thumb_path_for(source: Path) -> Path:
    rel = source.relative_to(FOTOS)
    return THUMBS / rel.with_suffix(".webp")


def asegurar_miniatura(source: Path) -> Path:
    thumb = thumb_path_for(source)
    thumb.parent.mkdir(parents=True, exist_ok=True)
    if thumb.exists() and thumb.stat().st_mtime >= source.stat().st_mtime:
        return thumb
    with Image.open(source) as img:
        img = ImageOps.exif_transpose(img)
        if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
            img = img.convert("RGBA")
            fondo = Image.new("RGBA", img.size, (247, 243, 236, 255))
            fondo.alpha_composite(img)
            img = fondo.convert("RGB")
        else:
            img = img.convert("RGB")
        img.thumbnail((THUMB_MAX, THUMB_MAX), Image.LANCZOS)
        img.save(thumb, "WEBP", quality=THUMB_QUALITY, method=6)
    return thumb


def foto_info(source: Path, ilustrativa: bool = False) -> dict:
    thumb = asegurar_miniatura(source)
    original_rel = "/" + source.relative_to(ROOT).as_posix()
    thumb_rel = "/" + thumb.relative_to(ROOT).as_posix()
    etiqueta = etiqueta_desde_nombre(source.name)
    alt = f"Imagen ilustrativa de mesa en ambiente ({etiqueta})" if ilustrativa else f"Mesa de madera {etiqueta}"
    return {
        "nombre": source.name,
        "etiqueta": etiqueta,
        "original": original_rel,
        "thumb": thumb_rel,
        "alt": alt,
        "ilustrativa": ilustrativa,
    }


def preparar_modelo(modelo: dict) -> dict:
    carpeta = FOTOS / modelo["carpeta"]
    fotos = [foto_info(p) for p in listar_imagenes(carpeta)]
    ambientes = [foto_info(p, ilustrativa=True) for p in listar_imagenes(FOTOS / "ambientes" / modelo["slug"])]

    portada = None
    preferida = modelo.get("portada")
    if preferida:
        for f in fotos:
            if f["nombre"] == preferida:
                portada = f
                break
    if portada is None and fotos:
        portada = fotos[0]
    if portada is None and ambientes:
        portada = ambientes[0]

    return {
        **modelo,
        "fotos": fotos,
        "ambientes": ambientes,
        "portada": portada,
        "cantidad": len(fotos),
        "url": f"/web/{modelo['archivo']}",
    }


def preparar_ofertas() -> list[dict]:
    return [foto_info(p) for p in listar_imagenes(FOTOS / "ofertas")]


def preparar_ambientes_generales() -> list[dict]:
    return [foto_info(p, ilustrativa=True) for p in listar_imagenes(FOTOS / "ambientes" / "general")]


def escribir(path: Path, contenido: str) -> None:
    path.write_text(contenido, encoding="utf-8")
    print(f"escrito: {path.relative_to(ROOT)}")


def main() -> None:
    env = Environment(loader=FileSystemLoader(str(WEB)), autoescape=True)
    modelos = [preparar_modelo(m) for m in MODELOS]
    ofertas = preparar_ofertas()
    ambientes_generales = preparar_ambientes_generales()

    hero = "/fotos/ambientes/hero.jpg" if (FOTOS / "ambientes" / "hero.jpg").exists() else "/fotos/portada+logo.png"
    base_ctx = {
        "site_name": "Mastrangelo Mesas",
        "site_title": "Mastrangelo Mesas",
        "site_description": "Mesas de madera maciza a medida en Villa Gobernador Gálvez, Santa Fe.",
        "phone_display": "0341 156-627943",
        "phone_tel": "+5493416627943",
        "whatsapp_url": "https://wa.me/5493416627943?text=Hola!%20Quisiera%20consultar%20por%20una%20mesa.",
        "email": "walterjmas@gmail.com",
        "address": "General López 610, 2124 Villa Gobernador Gálvez, Santa Fe, Argentina",
        "maps_url": "https://www.google.com/maps/search/?api=1&query=General+Lopez+610+Villa+Gobernador+Galvez+Santa+Fe+Argentina",
        "facebook_url": "https://www.facebook.com/mesasmastrangelo",
        "telegram_url": "https://telegram.me/waltermas",
        "instagram_url": "",
        "hero_image": hero,
    }

    index_tmpl = env.get_template("index_template.html")
    modelo_tmpl = env.get_template("modelo_template.html")
    ofertas_tmpl = env.get_template("ofertas_template.html")

    escribir(
        ROOT / "index.html",
        index_tmpl.render(
            **base_ctx,
            page_title="Mastrangelo Mesas | Mesas de madera maciza",
            page_description="Mesas de madera maciza a medida. Modelos rectos, redondos, cubo, escandinavos y especiales. Villa Gobernador Gálvez, Santa Fe.",
            canonical="/",
            modelos=modelos,
            ambientes_generales=ambientes_generales,
            current="inicio",
        ),
    )

    for modelo in modelos:
        escribir(
            WEB / modelo["archivo"],
            modelo_tmpl.render(
                **base_ctx,
                page_title=f"{modelo['nombre']} | Mastrangelo Mesas",
                page_description=f"Fotos de mesas modelo {modelo['nombre'].lower()} de madera maciza. Consultá por medidas y disponibilidad.",
                canonical=f"/web/{modelo['archivo']}",
                modelos=modelos,
                modelo=modelo,
                current="modelos",
            ),
        )

    escribir(
        WEB / "ofertas.html",
        ofertas_tmpl.render(
            **base_ctx,
            page_title="Ofertas | Mastrangelo Mesas",
            page_description="Mesas en oferta disponibles. Consultá por WhatsApp.",
            canonical="/web/ofertas.html",
            modelos=modelos,
            ofertas=ofertas,
            current="ofertas",
        ),
    )

    print(f"Modelos: {len(modelos)}")
    print(f"Fotos de producto: {sum(m['cantidad'] for m in modelos)}")
    print(f"Fotos de ambiente: {sum(len(m['ambientes']) for m in modelos) + len(ambientes_generales)}")
    print(f"Ofertas: {len(ofertas)}")


if __name__ == "__main__":
    main()
