![Code Big Bang Song](portada-big-bang-song.webp)

# Code Big Bang Song

Script en Python que escribe la letra de una canción carácter a carácter, con efecto de máquina de escribir y colores, sincronizado con el canto. Está hecho para grabar un video de TikTok.

## Cómo usarlo

Solo necesitas Python 3, no requiere librerías extra.

```bash
python typewriter_cancion.py
```

Espera 10 segundos, empieza la animación y deja que corra hasta el final. Para detenerla, pulsa `Ctrl+C`.

## Cómo funciona

- La letra tiene 9 versos, cada uno con su duración de canto y su pausa.
- La velocidad de cada carácter se calcula para que cada verso termine justo cuando termina el cantante.
- Solo se muestran las últimas 10 líneas en pantalla: las viejas van desapareciendo con un scroll suave.
- Cada línea tiene su propio color ANSI y el render mueve el cursor para no parpadear.
- En Windows activa el modo ANSI automáticamente; en otros sistemas usa `clear`.
- Al final imprime `~ fin ~`.

## Qué incluye

- `typewriter_cancion.py` — El script completo con la letra.
- `portada-big-bang-song.webp` — Imagen de portada de este README.

## Licencia

Pendiente de definir. Si quieres que este proyecto sea de uso libre, agrega un archivo `LICENSE` (por ejemplo MIT).
