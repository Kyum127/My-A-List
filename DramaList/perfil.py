import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import io
import base64
import requests
from bson.objectid import ObjectId

from conexion import col_series, col_usuarios
from utils import (
    COLOR_FONDO, COLOR_PRIMARIO, COLOR_SECUNDARIO,
    FONT_NORMAL, FONT_SUBTITULO, FONT_TITULO
)

from utils import maximizar_ventana  

class PerfilUsuario(tk.Toplevel):
    def __init__(self, master, usuario, app_principal):
        super().__init__(master)
        self.title("Mi Perfil")
        maximizar_ventana(self) 

        self.configure(bg=COLOR_FONDO)
        self.geometry("1000x600")

        self.usuario = usuario
        self.app_principal = app_principal

        self.frame = tk.Frame(self, bg="#004080")  # o el color que más te guste
        self.frame.pack(fill=tk.BOTH, expand=True)

        self.crear_encabezado()
        self.crear_lista_series()

        # ✅ Usar self.frame aquí
        boton_cerrar = ttk.Button(self.frame, text="Cerrar", command=self.destroy)
        boton_cerrar.pack(pady=10)


    def crear_encabezado(self):
        encabezado = tk.Frame(self.frame, bg=COLOR_FONDO)
        encabezado.pack(fill=tk.X, pady=(5, 10), padx=20)

        self.img_label = tk.Label(encabezado, bg=COLOR_FONDO)
        self.img_label.pack(side=tk.LEFT, padx=10, pady=(0, 5))
        self.cargar_imagen_perfil()

        info_usuario = tk.Frame(encabezado, bg=COLOR_FONDO)
        info_usuario.pack(side=tk.LEFT, padx=20, pady=(0, 5))  # Esto sube un poquito


        # Nombre (más grande)
        nombre = self.usuario.get("nombre", "")
        nombre_label = ttk.Label(info_usuario, text=nombre, font=("Segoe UI", 22, "bold"), style="Subtitulo.TLabel")
        nombre_label.pack(anchor="w")

        # Usuario (@nombre)
        username = self.usuario.get("usuario", "")
        username_label = ttk.Label(info_usuario, text=f"@{username}", font=("Segoe UI", 22, "italic"), foreground="#5A5A5A", background=COLOR_FONDO)
        username_label.pack(anchor="w", pady=(0, 10))

            # Botones en fila horizontal
        botones_frame = tk.Frame(info_usuario, bg=COLOR_FONDO)
        botones_frame.pack(anchor="w")

        # Botones con estilo bonito
        ttk.Button(botones_frame, text="🖼️ Cambiar imagen", style="BotonCeleste.TButton", command=self.cambiar_imagen).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(botones_frame, text="👤 Ver perfil", style="BotonCeleste.TButton", command=self.ver_perfil).pack(side=tk.LEFT)

    def cargar_imagen_perfil(self):
        try:
            img_data = self.usuario.get("imagen_perfil")
            if img_data:
                image = Image.open(io.BytesIO(base64.b64decode(img_data))).resize((100, 100))
            else:
                image = Image.new("RGB", (100, 100), color=COLOR_SECUNDARIO)
            photo = ImageTk.PhotoImage(image)
            self.img_label.configure(image=photo)
            self.img_label.image = photo
        except Exception as e:
            print("Error cargando imagen:", e)

    def cambiar_imagen(self):
        file_path = filedialog.askopenfilename(filetypes=[("Imágenes", "*.png;*.jpg;*.jpeg")])
        if file_path:
            with open(file_path, "rb") as f:
                b64_img = base64.b64encode(f.read()).decode("utf-8")
                col_usuarios.update_one({"_id": self.usuario["_id"]}, {"$set": {"imagen_perfil": b64_img}})
                self.usuario["imagen_perfil"] = b64_img
                self.cargar_imagen_perfil()

    def crear_lista_series(self):
        lista_frame = tk.LabelFrame(self.frame, text="Mi lista de series", bg=COLOR_FONDO, fg=COLOR_PRIMARIO, font=FONT_SUBTITULO, padx=10, pady=10)
        lista_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Contenedor con canvas para scroll
        canvas = tk.Canvas(lista_frame, bg=COLOR_FONDO, highlightthickness=0)
        scrollbar = ttk.Scrollbar(lista_frame, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Frame interior donde van las series
        self.series_frame = tk.Frame(canvas, bg=COLOR_FONDO)
        canvas.create_window((0, 0), window=self.series_frame, anchor="nw")

        # Actualizar el scroll cuando cambie el tamaño
        self.series_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        self.mostrar_series()


    def mostrar_series(self):
        for widget in self.series_frame.winfo_children():
            widget.destroy()

        vistas = [s for s in self.usuario.get("lista", []) if s.get("visto")]
        no_vistas = [s for s in self.usuario.get("lista", []) if not s.get("visto")]

        if not vistas and not no_vistas:
            tk.Label(self.series_frame, text="No has agregado series aún.", font=FONT_NORMAL, bg=COLOR_FONDO).pack()
            return

        if vistas:
            tk.Label(self.series_frame, text="Series Vistas", font=FONT_SUBTITULO, bg=COLOR_FONDO, fg=COLOR_PRIMARIO).pack(anchor="w", padx=10)
            for entrada in vistas:
                self.mostrar_serie(entrada)

        if no_vistas:
            tk.Label(self.series_frame, text="Series No Vistas", font=FONT_SUBTITULO, bg=COLOR_FONDO, fg=COLOR_PRIMARIO).pack(anchor="w", padx=10, pady=(10, 0))
            for entrada in no_vistas:
                self.mostrar_serie(entrada)

    def mostrar_serie(self, entrada):
        try:
            serie = col_series.find_one({"_id": ObjectId(entrada["id_serie"])})
            if not serie:
                return

            # Tarjeta horizontal con ancho fijo y margen derecho para scrollbar
            card = tk.Frame(self.series_frame, bg="#B3D1FF", bd=1, relief=tk.RIDGE)  # Azul más claro
            card.pack(fill=tk.X, padx=(10, 40), pady=5)  # margen derecho para scrollbar

            img_label = tk.Label(card, bg="#B3D1FF")
            img_label.pack(side=tk.LEFT, padx=10)
            self.mostrar_imagen_serie(serie, img_label)

            info_frame = tk.Frame(card, bg="#B3D1FF")
            info_frame.pack(side=tk.LEFT, padx=10, fill=tk.BOTH, expand=True)

            # Títulos con texto más oscuro para contraste
            tk.Label(info_frame, text=serie.get("nombre", ""), font=FONT_SUBTITULO, bg="#B3D1FF", fg="#0A3D62").pack(anchor="w")
            estado = "Visto" if entrada.get("visto") else "No visto"
            tk.Label(info_frame, text=f"Estado: {estado}", font=FONT_NORMAL, bg="#B3D1FF", fg="#0A3D62").pack(anchor="w")
            puntuacion = entrada.get("puntuacion", 0)
            tk.Label(info_frame, text=f"Puntuación: {'★'*puntuacion + '☆'*(5-puntuacion)}", font=FONT_NORMAL, bg="#B3D1FF", fg="#0A3D62").pack(anchor="w")
 
            acciones = tk.Frame(card, bg="#B3D1FF")
            acciones.pack(side=tk.RIGHT, padx=10)

            style = ttk.Style()
            style.configure("BotonLista.TButton",
                           background="#4A90E2",
                           foreground="white",
                           padding=6,
                           relief="flat",
                           borderwidth=0,
                           font=("Segoe UI", 10, "bold"))
            style.map("BotonLista.TButton",
                     background=[("active", "#357ABD")])

            btn_toggle = ttk.Button(acciones,
                                   text="Marcar como visto" if not entrada.get("visto") else "Marcar como no visto",
                                   style="BotonLista.TButton",
                                   command=lambda: self.cambiar_estado(entrada, not entrada.get("visto")))
            btn_toggle.pack(pady=2, fill=tk.X)

            btn_puntuar = ttk.Button(acciones,
                                    text="Puntuar",
                                    style="BotonLista.TButton",
                                    command=lambda: self.puntuar_serie(entrada))
            btn_puntuar.pack(pady=2, fill=tk.X)

            btn_eliminar = ttk.Button(acciones,
                                     text="Eliminar",
                                     style="BotonLista.TButton",
                                     command=lambda: self.eliminar_serie(entrada))
            btn_eliminar.pack(pady=2, fill=tk.X)

        except Exception as e:
           print("Error mostrando serie en perfil:", e)


    def mostrar_imagen_serie(self, serie, label):
        try:
            if "imagen" in serie and serie["imagen"]:
                url = serie["imagen"]
                response = requests.get(url)
                image = Image.open(io.BytesIO(response.content)).resize((60, 80))
                photo = ImageTk.PhotoImage(image)
                label.configure(image=photo)
                label.image = photo
        except Exception as e:
            print("Error cargando imagen de serie:", e)

    def cambiar_estado(self, entrada, nuevo_estado):
        entrada["visto"] = nuevo_estado
        col_usuarios.update_one({"_id": self.usuario["_id"]}, {"$set": {"lista": self.usuario["lista"]}})
        self.mostrar_series()

    def puntuar_serie(self, entrada):
        def guardar_puntuacion():
            try:
                puntos = int(spin.get())
                if 0 <= puntos <= 5:
                    entrada["puntuacion"] = puntos
                    col_usuarios.update_one({"_id": self.usuario["_id"]}, {"$set": {"lista": self.usuario["lista"]}})
                    top.destroy()
                    self.mostrar_series()
                else:
                    messagebox.showwarning("Valor inválido", "La puntuación debe ser entre 0 y 5")
            except:
                messagebox.showerror("Error", "Puntuación inválida")

        top = tk.Toplevel(self)
        top.title("Puntuar Serie")
        top.geometry("250x120")

        ttk.Label(top, text="Puntuación (0-5):").pack(pady=5)
        spin = ttk.Spinbox(top, from_=0, to=5, width=5)
        spin.pack(pady=5)

        ttk.Button(top, text="Guardar", command=guardar_puntuacion).pack(pady=5)

    def eliminar_serie(self, entrada):
        self.usuario["lista"] = [e for e in self.usuario["lista"] if e != entrada]
        col_usuarios.update_one({"_id": self.usuario["_id"]}, {"$set": {"lista": self.usuario["lista"]}})
        self.mostrar_series()
   
    def ver_perfil(self):
        top = tk.Toplevel(self)
        self.top_perfil = top  # Guardas referencia para cerrar luego
        top.title("Información de Perfil")
        top.geometry("400x400")
        top.configure(bg=COLOR_FONDO)

        # Imagen de perfil
        label_imagen = tk.Label(top, bg=COLOR_FONDO)
        label_imagen.pack(pady=10)
        try:
            img_data = self.usuario.get("imagen_perfil")
            if img_data:
                image = Image.open(io.BytesIO(base64.b64decode(img_data))).resize((120, 120))
            else:
                image = Image.new("RGB", (120, 120), color=COLOR_SECUNDARIO)
            photo = ImageTk.PhotoImage(image)
            label_imagen.configure(image=photo)
            label_imagen.image = photo
        except Exception as e:
            print("Error cargando imagen en perfil:", e)

        # Nombre
        ttk.Label(top, text=f"Usuario: {self.usuario.get('usuario', '')}", font=FONT_NORMAL).pack(pady=5)


        # Contraseña (editable)
        ttk.Label(top, text="Contraseña:", font=FONT_NORMAL).pack(pady=(20, 0))
        entry_pass = ttk.Entry(top, show="*")
        entry_pass.insert(0, self.usuario.get("password", ""))
        entry_pass.pack(pady=5)

        label_olvido = tk.Label(
            top,
            text="¿Olvidaste tu contraseña?",
            fg="blue",
            bg=COLOR_FONDO,
            cursor="hand2",
            font=("Segoe UI", 10, "underline")
        )
        label_olvido.pack(pady=(0, 10))
        label_olvido.bind("<Button-1>", lambda e: self.cambiar_contraseña_popup())

        # Guardar cambios
        def guardar():
            nueva = entry_pass.get()
            if nueva:
                col_usuarios.update_one({"_id": self.usuario["_id"]}, {"$set": {"password": nueva}})
                self.usuario["password"] = nueva
                messagebox.showinfo("Éxito", "Contraseña actualizada correctamente.")
                top.destroy()
            else:
                messagebox.showwarning("Campo vacío", "La contraseña no puede estar vacía.")

        ttk.Button(top, text="Guardar cambios", command=guardar).pack(pady=10)
  
    def cambiar_contraseña_popup(self):
        ventana = tk.Toplevel(self)
        ventana.title("Cambiar Contraseña")
        ventana.geometry("350x250")
        ventana.configure(bg=COLOR_FONDO)

        frame = tk.Frame(ventana, bg=COLOR_FONDO)
        frame.pack(expand=True, fill=tk.BOTH, padx=20, pady=20)

        # Etiqueta título
        tk.Label(frame, text="🔒 Cambiar contraseña", font=FONT_SUBTITULO, fg=COLOR_PRIMARIO, bg=COLOR_FONDO).pack(pady=(0, 20))

        # Campo nueva contraseña
        tk.Label(frame, text="Nueva contraseña:", font=FONT_NORMAL, bg=COLOR_FONDO).pack(anchor="w")
        entry_nueva = ttk.Entry(frame, show="*")
        entry_nueva.pack(fill=tk.X, pady=(0, 10))

        # Campo confirmar contraseña
        tk.Label(frame, text="Confirmar contraseña:", font=FONT_NORMAL, bg=COLOR_FONDO).pack(anchor="w")
        entry_confirmar = ttk.Entry(frame, show="*")
        entry_confirmar.pack(fill=tk.X, pady=(0, 15))

        # Botón guardar
        def guardar_cambio():
            nueva = entry_nueva.get()
            confirmar = entry_confirmar.get()
            if not nueva or not confirmar:
               messagebox.showwarning("Campos vacíos", "Por favor completa ambos campos.")
               return
            if nueva != confirmar:
                messagebox.showerror("Error", "Las contraseñas no coinciden.")
                return
            col_usuarios.update_one({"_id": self.usuario["_id"]}, {"$set": {"password": nueva}})
            self.usuario["password"] = nueva
            messagebox.showinfo("Éxito", "Contraseña actualizada.")
            ventana.destroy()

        ttk.Button(frame, text="Guardar cambios", command=guardar_cambio).pack(pady=10)


def abrir_perfil(self):
    from perfil import PerfilUsuario  # Asegúrate que perfil.py esté en la misma carpeta
    PerfilUsuario(self.root, self.usuario, self)