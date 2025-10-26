import tkinter as tk
from tkinter import ttk

# --- Paleta de colores ---
COLOR_FONDO = "#EFF7FF"            # Fondo suave celeste claro
COLOR_PRIMARIO = "#007BFF"         # Azul vibrante principal
COLOR_SECUNDARIO = "#5A9BF6"       # Azul claro para efectos hover
COLOR_ADMIN_NAVBAR = "#004080"     # Azul oscuro para navbar de admin

# --- Tipografía moderna ---
FONT_TITULO = ("Segoe UI", 20, "bold")
FONT_SUBTITULO = ("Segoe UI", 14, "bold")
FONT_NORMAL = ("Segoe UI", 12)

def aplicar_estilos(ttk_style: ttk.Style):
    """Configura los estilos generales para la aplicación Tkinter con ttk."""
    ttk_style.theme_use("default")

    # Fondo general
    ttk_style.configure("TFrame", background=COLOR_FONDO)
    ttk_style.configure("TLabel", background=COLOR_FONDO, font=FONT_NORMAL)

    # Estilos de título y subtítulo
    ttk_style.configure("Titulo.TLabel", font=FONT_TITULO, foreground=COLOR_PRIMARIO, background=COLOR_FONDO)
    ttk_style.configure("Subtitulo.TLabel", font=FONT_SUBTITULO, foreground=COLOR_PRIMARIO, background=COLOR_FONDO)

    # Fondo celeste para áreas de contenido
    ttk_style.configure("FondoCeleste.TFrame", background=COLOR_FONDO)

    # Tarjeta visual
    ttk_style.configure("Card.TFrame",
                        background="white",
                        relief="raised",
                        borderwidth=2,
                        padding=15)

    # Título dentro de una tarjeta
    ttk_style.configure("TituloSerie.TLabel", font=("Arial", 11, "bold"), foreground="#1E88E5", background="white")

    # Botonera sobre tarjeta
    ttk_style.configure("Botonera.TFrame", background="white")

    # Botón general base
    ttk_style.configure("TButton", font=FONT_NORMAL, padding=6, borderwidth=0)

    # Botón celeste bonito
    ttk_style.configure("BotonCeleste.TButton",
                        font=FONT_NORMAL,
                        padding=6,
                        background="#03A9F4",
                        foreground="white",
                        borderwidth=1,
                        relief="raised")
    ttk_style.map("BotonCeleste.TButton",
        background=[("active", "#0288D1"), ("!disabled", "#03A9F4")],
        foreground=[("!disabled", "white")],
        relief=[("pressed", "sunken"), ("!pressed", "raised")]
    )

    # Botón azul (Editar, por ejemplo)
    ttk_style.configure("BotonAzul.TButton",
                        font=FONT_NORMAL,
                        padding=6,
                        background="#1E88E5",
                        foreground="white",
                        borderwidth=1,
                        relief="raised")
    ttk_style.map("BotonAzul.TButton",
        background=[("active", "#1565C0"), ("!disabled", "#1E88E5")],
        foreground=[("!disabled", "white")],
        relief=[("pressed", "sunken"), ("!pressed", "raised")]
    )

    # Botón rojo (Eliminar)
    ttk_style.configure("BotonRojo.TButton",
                        font=FONT_NORMAL,
                        padding=6,
                        background="#EF5350",
                        foreground="white",
                        borderwidth=1,
                        relief="raised")
    ttk_style.map("BotonRojo.TButton",
        background=[("active", "#C62828"), ("!disabled", "#EF5350")],
        foreground=[("!disabled", "white")],
        relief=[("pressed", "sunken"), ("!pressed", "raised")]
    )

    # Botón verde (Agregar a lista)
    ttk_style.configure("BotonVerde.TButton",
                        font=FONT_NORMAL,
                        padding=6,
                        background="#66BB6A",
                        foreground="white",
                        borderwidth=1,
                        relief="raised")
    ttk_style.map("BotonVerde.TButton",
        background=[("active", "#388E3C"), ("!disabled", "#66BB6A")],
        foreground=[("!disabled", "white")],
        relief=[("pressed", "sunken"), ("!pressed", "raised")]
    )
    # Nuevo estilo para la ventana de información (cuadro blanco con borde y padding)
    ttk_style.configure("CardInfo.TFrame",
                        background="white",
                        relief="groove",
                        borderwidth=2,
                        padding=20)
    
     # Estilos para la navbar normal (usuarios)
    ttk_style.configure("Navbar.TFrame", background=COLOR_FONDO)
    ttk_style.configure("Navbar.TLabel", background=COLOR_FONDO, foreground=COLOR_PRIMARIO, font=FONT_TITULO)
    ttk_style.configure("Navbar.TButton", background=COLOR_FONDO, foreground=COLOR_PRIMARIO, font=FONT_NORMAL)

    # Estilos para la navbar admin (fondo oscuro)
    ttk_style.configure("NavbarAdmin.TFrame", background=COLOR_ADMIN_NAVBAR)
    ttk_style.configure("NavbarAdmin.TLabel", background=COLOR_ADMIN_NAVBAR, foreground="white", font=FONT_TITULO)
    ttk_style.configure("NavbarAdmin.TButton", background=COLOR_ADMIN_NAVBAR, foreground="white", font=FONT_NORMAL)


    # ✅ Estilo para formulario de cambio de contraseña
    ttk_style.configure("CambioPass.TLabel", font=FONT_NORMAL, foreground=COLOR_PRIMARIO, background=COLOR_FONDO)
    ttk_style.configure("CambioPass.TEntry", font=FONT_NORMAL)
    ttk_style.configure("CambioPass.TButton",
                        font=FONT_NORMAL,
                        padding=6,
                        background="#0288D1",
                        foreground="white",
                        relief="raised")
    ttk_style.map("CambioPass.TButton",
        background=[("active", "#0277BD")],
        foreground=[("!disabled", "white")])

def maximizar_ventana(ventana: tk.Tk):
    """Maximiza la ventana Tkinter, compatible con Windows, Linux y macOS."""
    try:
        ventana.state('zoomed')  # Funciona en Windows
    except Exception:
        ventana.attributes('-fullscreen', True)  # Opción alternativa para otros sistemas


