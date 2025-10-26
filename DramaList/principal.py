import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import io, requests
from bson.objectid import ObjectId

from conexion import col_series as col
from utils import aplicar_estilos, maximizar_ventana

class AppPrincipal:
    def __init__(self, root, usuario):
        self.root = root
        self.usuario = usuario
        self.rol = usuario.get("rol", "invitado")
        self.db_activa = True

        maximizar_ventana(self.root)
        self.root.title("My A-List 💙")

        self.style = ttk.Style()
        aplicar_estilos(self.style)

        self.series = []
        self.fotos = {}

        self.construir_interfaz()
        self.cargar_series()

    def construir_interfaz(self):  # ✅ Ahora sí está dentro de la clase
         # Estilo condicional para la navbar
        navbar_style = "NavbarAdmin.TFrame" if self.rol == "admin" else "Navbar.TFrame"
        label_style = "NavbarAdmin.TLabel" if self.rol == "admin" else "Navbar.TLabel"
        boton_style = "NavbarAdmin.TButton" if self.rol == "admin" else "Navbar.TButton"

        self.frame_navbar = ttk.Frame(self.root, style=navbar_style)
        self.frame_navbar.pack(fill=tk.X)

        self.label_titulo = ttk.Label(self.frame_navbar, text="My A-List 💙", style=label_style)
        self.label_titulo.pack(side=tk.LEFT, padx=10, pady=10)

        self.entry_busqueda = tk.Entry(self.frame_navbar, width=40, fg="gray", font=("Segoe UI", 11))
        self.entry_busqueda.insert(0, "🔍 Buscar...")  # Placeholder

        def limpiar_placeholder(event):
            if self.entry_busqueda.get() == "🔍 Buscar...":
                self.entry_busqueda.delete(0, tk.END)
                self.entry_busqueda.config(foreground="black")

        def restaurar_placeholder(event):
            if self.entry_busqueda.get() == "":
                self.entry_busqueda.insert(0, "🔍 Buscar...")
                self.entry_busqueda.config(foreground="gray")

        self.entry_busqueda.bind("<FocusIn>", limpiar_placeholder)
        self.entry_busqueda.bind("<FocusOut>", restaurar_placeholder)
        self.entry_busqueda.bind("<KeyRelease>", lambda e: self.buscar_series())
        self.entry_busqueda.pack(side=tk.LEFT, padx=10)

        self.boton_perfil = ttk.Button(self.frame_navbar, text="Perfil", style=boton_style, command=self.abrir_perfil)
        self.boton_perfil.pack(side=tk.RIGHT, padx=5)

        self.boton_logout = ttk.Button(self.frame_navbar, text="Cerrar Sesión", style=boton_style, command=self.cerrar_sesion)
        self.boton_logout.pack(side=tk.RIGHT, padx=5)

        if self.rol == "admin":
            self.boton_agregar = ttk.Button(self.frame_navbar, text="Agregar Serie", style=boton_style, command=self.abrir_formulario_agregar)
            self.boton_agregar.pack(side=tk.RIGHT, padx=5)

            self.boton_conexion = ttk.Button(self.frame_navbar, text="Desactivar conexión", style=boton_style, command=self.toggle_conexion)
            self.boton_conexion.pack(side=tk.RIGHT, padx=5)

            # Esto debe estar fuera del if para todos los roles
        self.canvas = tk.Canvas(self.root, background="#B0DDFF")
        self.scroll_y = ttk.Scrollbar(self.root, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scroll_y.set)

        self.scroll_y.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.canvas_container = ttk.Frame(self.canvas)
        self.canvas.create_window((0, 0), window=self.canvas_container, anchor="nw")

        self.canvas_container.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.frame_series = self.canvas_container

    def toggle_conexion(self):
        self.db_activa = not self.db_activa
        estado = "activada" if self.db_activa else "desactivada"
        self.boton_conexion.config(text="Desactivar conexión" if self.db_activa else "Activar conexión")
        messagebox.showinfo("Conexión", f"La conexión a la base de datos ha sido {estado}.")
        if self.db_activa:
            self.cargar_series()
        else:
            self.series = []
            self.mostrar_series([])

    def cargar_series(self):
        if not self.db_activa:
            return
        self.series = list(col.find())
        print(f"Series encontradas: {len(self.series)}")  # <-- NUEVO
        self.mostrar_series(self.series)

    def mostrar_series(self, lista):
        for widget in self.frame_series.winfo_children():
            widget.destroy()

        fondo = tk.Frame(self.frame_series, bg="#B0DDFF")
        fondo.pack(fill="both", expand=True)  

        contenedor = tk.Frame(fondo, bg="#B0DDFF", width=1000)
        contenedor.pack(pady=30, anchor="center")
        contenedor.pack_propagate(False)



        for i in range(4):  # 3 columnas
            contenedor.grid_columnconfigure(i, weight=1)

        columnas = 4

        for idx, serie in enumerate(lista):
            fila = idx // columnas
            col = idx % columnas

            frame = tk.Frame(contenedor, bg="white", bd=2, relief="groove")
            frame.grid(row=fila, column=col, padx=20, pady=20, sticky="nsew")
            frame.config(width=230, height=350)
            frame.grid_propagate(False)

            imagen_url = serie.get("imagen", "")
            imagen = self.obtener_imagen(imagen_url)
            if imagen:
               label_img = tk.Label(frame, image=imagen, bg="white")
               label_img.image = imagen
               label_img.pack(pady=(15, 10))

            label_nombre = tk.Label(frame, text=serie.get("nombre", ""), bg="white",
                                font=("Helvetica", 15, "bold"), wraplength=200, justify="center")
            label_nombre.pack(pady=(0, 15))

            btns_frame = tk.Frame(frame, bg="white")
            btns_frame.pack(pady=5)

            btn_ver = tk.Button(btns_frame, text="Ver info", bg="#4fc3f7", fg="white",
                                activebackground="#0288d1", width=10,
                                relief="flat", command=lambda s=serie: self.ver_info(s))
            btn_ver.pack(side=tk.LEFT, padx=5)

            if self.rol == "admin":
                btn_editar = tk.Button(btns_frame, text="Editar", bg="#1976d2", fg="white",
                                      activebackground="#0d47a1", width=10,
                                      relief="flat", command=lambda s=serie: self.abrir_formulario_editar(s))
                btn_editar.pack(side=tk.LEFT, padx=5)

                btn_eliminar = tk.Button(btns_frame, text="Eliminar", bg="#d32f2f", fg="white",
                                     activebackground="#b71c1c", width=10,
                                     relief="flat", command=lambda s=serie: self.eliminar_serie(s))
                btn_eliminar.pack(side=tk.LEFT, padx=5)
            else:
                btn_agregar = tk.Button(btns_frame, text="Agregar a mi lista", bg="#388e3c", fg="white",
                                    activebackground="#1b5e20", width=17,
                                    relief="flat", command=lambda s=serie: self.agregar_a_lista(s))
                btn_agregar.pack(side=tk.LEFT, padx=5)

    def obtener_imagen(self, url):
        try:
            if url in self.fotos:
                return self.fotos[url]
            response = requests.get(url)
            image = Image.open(io.BytesIO(response.content))
            image.thumbnail((150, 200))
            photo = ImageTk.PhotoImage(image)
            self.fotos[url] = photo
            return photo
        except:
            return None

    def buscar_series(self):
        texto = self.entry_busqueda.get().lower()
        filtradas = [s for s in self.series if texto in s.get("nombre", "").lower()]
        self.mostrar_series(filtradas)

    def ver_info(self, serie):
        top = tk.Toplevel(self.root)
        top.title(serie.get("nombre", "Serie"))
        maximizar_ventana(top)

         # Fondo celeste más fuerte
        top.config(bg="#8ddbff")  # celeste fuerte

         # Cuadro blanco centrado con padding
        frame = ttk.Frame(top, padding=30, style="CardInfo.TFrame")
        frame.place(relx=0.5, rely=0.5, anchor="center")  # centro de la ventana

        # Título con estilo
        ttk.Label(frame, text=serie.get("nombre", ""), style="Titulo.TLabel").pack(pady=(0, 15))

        imagen = self.obtener_imagen(serie.get("imagen", ""))
        if imagen:
           label_img = tk.Label(frame, image=imagen, bg="white")
           label_img.image = imagen
           label_img.pack(pady=(0, 15))

        # Información general
        info_textos = [
            f"Año: {serie.get('año', '')}",
            f"Género: {serie.get('genero', '')}",
            f"País: {serie.get('pais', '')}",
            f"Episodios: {serie.get('episodios', '')}",
        ]

        for texto in info_textos:
            ttk.Label(frame, text=texto, style="TLabel").pack(anchor="w", pady=2)

        # Sinopsis con margen arriba y texto justificado
        ttk.Label(frame, text="Sinopsis:", style="Subtitulo.TLabel").pack(anchor="w", pady=(10, 0))
        ttk.Label(frame, text=serie.get("sinopsis", ""), wraplength=600, justify="left", style="TLabel").pack(pady=(0, 10))

        # Botón cerrar
        ttk.Button(frame, text="Cerrar", command=top.destroy, style="BotonRojo.TButton").pack(pady=10)


    def abrir_formulario_agregar(self):
        if self.db_activa:
            self.abrir_formulario()
        else:
            messagebox.showwarning("Conexión desactivada", "Activa la conexión para agregar series.")

    def abrir_formulario_editar(self, serie):
        if self.db_activa:
            self.abrir_formulario(serie)
        else:
            messagebox.showwarning("Conexión desactivada", "Activa la conexión para editar series.")

    def abrir_formulario(self, serie=None):
        top = tk.Toplevel(self.root)
        top.title("Editar Serie" if serie else "Agregar Serie")
        frame = ttk.Frame(top, padding=20)
        frame.pack(fill="both", expand=True)

        campos = ["nombre", "imagen", "año", "genero", "pais", "episodios", "sinopsis"]
        entradas = {}

        for campo in campos:
            ttk.Label(frame, text=campo.capitalize() + ":").pack(anchor="w")
            if campo == "sinopsis":
                entrada = tk.Text(frame, height=5)
                entrada.pack(fill="x")
            else:
                entrada = ttk.Entry(frame)
                entrada.pack(fill="x")
            entradas[campo] = entrada

        if serie:
            for campo in campos:
                valor = serie.get(campo, "")
                if campo == "sinopsis":
                    entradas[campo].insert("1.0", valor)
                else:
                    entradas[campo].insert(0, valor)

        def guardar():
            datos = {campo: entradas[campo].get("1.0", "end").strip() if campo == "sinopsis" else entradas[campo].get().strip() for campo in campos}
            if any(not v for v in datos.values()):
                messagebox.showwarning("Campos vacíos", "Por favor completa todos los campos")
                return
            if self.db_activa:
                if serie:
                    col.update_one({"_id": serie["_id"]}, {"$set": datos})
                else:
                    col.insert_one(datos)
                top.destroy()
                self.cargar_series()
            else:
                messagebox.showwarning("Conexión desactivada", "Activa la conexión para guardar los cambios.")

        ttk.Button(frame, text="Guardar", command=guardar).pack(pady=10)

    def eliminar_serie(self, serie):
        if not self.db_activa:
            messagebox.showwarning("Conexión desactivada", "Activa la conexión para eliminar series.")
            return
        if messagebox.askyesno("Eliminar", f"¿Seguro que quieres eliminar '{serie.get('nombre', '')}'?"):
            col.delete_one({"_id": serie["_id"]})
            self.cargar_series()

    def agregar_a_lista(self, serie):
        id_serie = str(serie["_id"])
        ya_esta = any(s["id_serie"] == id_serie for s in self.usuario.get("lista", []))

        if ya_esta:
           messagebox.showinfo("Ya en tu lista", "Esta serie ya está en tu lista.")
           return

        nueva_entrada = {
            "id_serie": id_serie,
            "visto": False,
            "puntuacion": 0
        }

        if "lista" not in self.usuario:
            self.usuario["lista"] = []

        self.usuario["lista"].append(nueva_entrada)

        from conexion import col_usuarios
        col_usuarios.update_one({"_id": self.usuario["_id"]}, {"$set": {"lista": self.usuario["lista"]}})

        messagebox.showinfo("Lista", f"'{serie.get('nombre', '')}' fue agregada a tu lista.")

    def cerrar_sesion(self):
        self.root.destroy()
        import main
        main.main()

    def abrir_perfil(self):
        from perfil import PerfilUsuario
        PerfilUsuario(self.root, self.usuario, self)

def abrir_principal(usuario):
    root = tk.Tk()
    app = AppPrincipal(root, usuario)
    root.mainloop() 