import sys
import time
import os
import ctypes

# =============================================================================
#  VARIABLES DE CONTROL
# =============================================================================

# Segundos de espera al arrancar el script antes de comenzar a escribir.
# Ajusta este valor para que coincida con el momento exacto en que empieza
# a cantarse la primera línea dentro de la canción.
initial_delay = 10.0

# Número máximo de líneas visibles en pantalla al mismo tiempo.
# Cuando se supere este límite, la línea más antigua desaparece (efecto scroll).
max_visible_lines = 10

# =============================================================================
#  LETRA DE LA CANCIÓN — Formato: ("texto", duración_canto, pausa_después)
# =============================================================================
# Cada tupla tiene TRES elementos:
#   [0] texto          → El verso a escribir.
#   [1] duración_canto → Segundos que tarda el cantante en decir esa línea.
#                        El script divide este valor entre len(texto) para
#                        calcular el delay por carácter automáticamente,
#                        de modo que la escritura termine justo cuando el
#                        cantante termina de decir esa frase.
#   [2] pausa_después  → Segundos de espera DESPUÉS de terminar de escribir,
#                        antes de que arranque la siguiente línea.
#                        Úsala para absorber silencios, respiraciones o
#                        compases instrumentales entre versos.
lyrics = [
    # texto                                                          canto  pausa
    ("Nunca pedí que hicieras eso por mí",                          4.0,   2.0),
    ("Fue lo que dijo ella antes de partir",                        3.0,   3.0),
    ("Mi corazón dice que voy a morir",                             4.0,   1.0),
    ("Sé bien que puedo, mas no quiero estar así",                  4.0,   1.0),
    ("¿Qué tan bueno será dejarnos ir?",                            3.0,   2.0),
    ("¿Para qué lastimarnos, si al final entenderás",               5.0,   1.0),
    ("Que en las estrellas nuestros nombres siempre, se van a encontrar", 4.5, 0.2),
    ("Que no puedo dejarte de adorar, flaca, y te vas",             4.5,   0.2),
    ("Pero con suerte nos veremos en el próximo big bang...",       5.0,   2.0),
]

# =============================================================================
#  COLORES ANSI — Se asignan rotativamente a cada línea nueva
# =============================================================================

ANSI_COLORS = [
    "\033[38;5;213m",   # Rosa lavanda
    "\033[38;5;159m",   # Cyan suave
    "\033[38;5;229m",   # Amarillo pálido
    "\033[38;5;120m",   # Verde menta
    "\033[38;5;216m",   # Naranja durazno
    "\033[38;5;183m",   # Lila claro
    "\033[38;5;195m",   # Azul hielo
    "\033[38;5;222m",   # Dorado suave
    "\033[38;5;210m",   # Salmón
]

ANSI_RESET      = "\033[0m"
ANSI_BOLD       = "\033[1m"
ANSI_CLEAR_LINE = "\033[2K"   # Borra la línea completa sin mover el cursor
ANSI_CURSOR_UP  = "\033[{}A"  # Sube el cursor N líneas (se formatea al usarse)
ANSI_HIDE_CUR   = "\033[?25l" # Oculta el cursor durante la animación
ANSI_SHOW_CUR   = "\033[?25h" # Restaura el cursor al terminar

# Rastrea cuántas líneas imprimió el render anterior para poder subir el cursor
_prev_line_count = 0


def enable_ansi_windows():
    """Activa el soporte de códigos ANSI en la terminal de Windows."""
    if os.name == 'nt':
        try:
            kernel32 = ctypes.windll.kernel32
            # ENABLE_PROCESSED_OUTPUT | ENABLE_VIRTUAL_TERMINAL_PROCESSING
            kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
        except Exception:
            pass  # Si falla, los códigos ANSI simplemente no se aplican


def clear_screen():
    """Limpia la terminal (solo se usa al iniciar y al salir)."""
    os.system('cls' if os.name == 'nt' else 'clear')


def render_screen(completed_lines: list, current_line: str, current_color: str):
    """
    Renderiza sin parpadeo usando movimiento de cursor ANSI.

    En lugar de borrar la pantalla entera (lo que causa el flash),
    sube el cursor exactamente las líneas que imprimió el frame anterior
    y sobreescribe cada una con '\033[2K' (borrar línea) + nuevo contenido.
    Así el ojo nunca ve una pantalla en blanco: siempre hay texto.

    - completed_lines : lista de tuplas (color, texto) ya terminadas.
    - current_line    : texto parcial que se está tecleando ahora.
    - current_color   : color ANSI de la línea en curso.
    """
    global _prev_line_count

    # Construye la ventana deslizante: líneas completadas + la línea actual
    all_lines = completed_lines + [(current_color, current_line)]
    visible   = all_lines[-max_visible_lines:]   # <-- aquí ocurre el scroll

    # total de líneas que vamos a imprimir (visibles + 2 márgenes en blanco)
    total_lines = len(visible) + 2

    out = []

    # Sube el cursor hasta el inicio del bloque anterior (sin borrar pantalla)
    # Ajusta max_visible_lines si necesitas ver más o menos versos en pantalla
    if _prev_line_count > 0:
        out.append(ANSI_CURSOR_UP.format(_prev_line_count))

    # Margen superior: borra la línea y escribe en blanco
    out.append(f"\r{ANSI_CLEAR_LINE}\n")

    # Cada verso visible: borra la línea y sobreescribe con el nuevo contenido
    for color, text in visible:
        out.append(f"\r{ANSI_CLEAR_LINE}  {ANSI_BOLD}{color}{text}{ANSI_RESET}\n")

    # Margen inferior
    out.append(f"\r{ANSI_CLEAR_LINE}\n")

    sys.stdout.write("".join(out))
    sys.stdout.flush()

    _prev_line_count = total_lines


def typewrite_line(line: str, color: str, completed_lines: list, delay: float):
    """
    Imprime un verso carácter a carácter con efecto máquina de escribir.

    - line            : texto completo del verso a animar.
    - color           : secuencia ANSI para este verso.
    - completed_lines : líneas previas ya terminadas (se pasan para el render).
    - delay           : segundos entre cada carácter, calculado dinámicamente
                        como (duración_canto / len(texto)) para que la
                        escritura termine exactamente cuando termina el cantante.
    """
    current_text = ""

    for char in line:
        current_text += char
        render_screen(completed_lines, current_text, color)
        sys.stdout.flush()
        time.sleep(delay)   # <-- velocidad calculada dinámicamente por verso


def run_typewriter():
    """Orquesta la animación completa de la letra."""

    # ── Espera inicial ────────────────────────────────────────────────────────
    # Pausa antes de la primera línea para sincronizar con el inicio del canto.
    # Ajusta `initial_delay` al principio del archivo para afinar este momento.
    time.sleep(initial_delay)

    completed_lines = []  # Acumula los versos ya terminados

    for index, (verse, sing_duration, pause_after) in enumerate(lyrics):
        # Selecciona el color de forma cíclica para esta línea
        color = ANSI_COLORS[index % len(ANSI_COLORS)]

        # ── Cálculo dinámico de velocidad por carácter ────────────────────────
        # delay = duración_canto / cantidad_de_caracteres
        # → la última letra se escribe exactamente cuando el cantante termina.
        # Ajusta el valor [1] de la tupla en `lyrics` para afinar cada verso.
        char_count = max(len(verse), 1)          # evita división por cero
        delay = sing_duration / char_count

        # Escribe el verso carácter a carácter a la velocidad calculada
        typewrite_line(verse, color, completed_lines, delay)

        # El verso terminó: lo agrega al historial permanente
        completed_lines.append((color, verse))

        # ── Pausa posterior ───────────────────────────────────────────────────
        # Absorbe silencios, respiraciones o compases instrumentales.
        # Ajusta el valor [2] de la tupla en `lyrics` para cada verso.
        time.sleep(pause_after)

    # Pantalla final con toda la letra visible (respetando el límite de scroll)
    render_screen(completed_lines, "", "")
    print(f"  {ANSI_COLORS[0]}{ANSI_BOLD}~ fin ~{ANSI_RESET}\n")


# =============================================================================
#  ENTRADA PRINCIPAL
# =============================================================================

if __name__ == "__main__":
    enable_ansi_windows()          # Activa ANSI en Windows antes de cualquier print
    sys.stdout.write(ANSI_HIDE_CUR)# Oculta el cursor para una animación más limpia
    sys.stdout.flush()
    clear_screen()                 # Limpieza inicial única al arrancar
    try:
        run_typewriter()
    except KeyboardInterrupt:
        pass
    finally:
        # Siempre restaura el cursor, aunque el usuario presione Ctrl+C
        sys.stdout.write(ANSI_SHOW_CUR)
        sys.stdout.flush()
        print(f"\n  {ANSI_COLORS[3]}Reproducción interrumpida.{ANSI_RESET}\n")
        sys.exit(0)
