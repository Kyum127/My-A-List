import tkinter as tk
from tkinter import ttk, messagebox
import io
from PIL import Image, ImageTk
import requests
from pymongo import MongoClient

# MongoDB Atlas
client = MongoClient("mongodb+srv://prueba:bananacat1@clusterprueba.dhaaqfr.mongodb.net/?retryWrites=true&w=majority&appName=ClusterPrueba")
db = client['DramaList']
col_usuarios = db['usuarios']

URL_IMAGEN = "https://i.pinimg.com/236x/20/73/91/207391c0880ccbaaee7a3f7f1c2ef121.jpg"

class LoginApp:
    def __init__(self, root, callback_login):
        self.root = root
        self.callback_login = callback_login
        self.root.title("My A-List")
        self.root.attributes('-fullscreen', True)
        self.root.configure(bg="#e0f7fa")

        self.current_frame = None
        self.usuario_var = tk.StringVar()
        self.password_var = tk.StringVar()
        self.reg_usuario_var = tk.StringVar()
        self.reg_password_var = tk.StringVar()
        self.rol_var = tk.StringVar(value="invitado")

        self.frame_bienvenida()

    def clear_frame(self):
        if self.current_frame:
            self.current_frame.destroy()
            self.current_frame = None

    def frame_bienvenida(self):
        self.clear_frame()
        frame = tk.Frame(self.root, bg="#e0f7fa")
        frame.pack(expand=True)
        self.current_frame = frame

        tk.Label(frame, text="My A-List 💙", font=("Helvetica", 36, "bold"), fg="#0288d1", bg="#e0f7fa").pack(pady=(0, 40))

        tk.Button(frame, text="Iniciar sesión", font=("Helvetica", 20, "bold"), bg="#4fc3f7", fg="white",
                  relief="flat", width=20, height=2, command=self.frame_login).pack(pady=15)

        tk.Button(frame, text="Registrarse", font=("Helvetica", 20, "bold"), bg="#4fc3f7", fg="white",
                  relief="flat", width=20, height=2, command=self.frame_registro).pack(pady=15)

    def mostrar_formulario(self, titulo, es_login=True):
        self.clear_frame()
        frame = tk.Frame(self.root, bg="#e0f7fa")
        frame.pack(fill="both", expand=True)
        self.current_frame = frame

        tk.Frame(frame, height=0, bg="#e0f7fa").pack(side="top", fill="x")

        # Parte izquierda con imagen
        izquierda = tk.Frame(frame, width=500, bg="#8adbff")
        izquierda.pack(side="left", fill="both", expand=True)  # Esto hace que crezca con toda la ventana
        izquierda.pack_propagate(False)

        # Fondo azul cubriendo todo
        fondo_completo = tk.Frame(izquierda, bg="#8adbff")
        fondo_completo.pack(fill="both", expand=True)

        try:
            img = Image.open(r"C:\Users\monse\Downloads\VORTEX.jpg").resize((500, 500))
            photo = ImageTk.PhotoImage(img)
            img_label = tk.Label(fondo_completo, image=photo, bg="#8adbff")
            img_label.image = photo
            img_label.pack(pady=30)
        except Exception as e:
            print("Error cargando imagen local:", e)


        # Parte derecha con formulario
        derecha = tk.Frame(frame, bg="#e0f7fa")
        derecha.pack(side="right", fill="both", expand=True, padx=40)

        contenedor_formulario = tk.Frame(derecha, bg="#e0f7fa")
        contenedor_formulario.pack(expand=True, pady=50)

        tk.Label(contenedor_formulario, text=titulo, font=("Helvetica", 30, "bold"), fg="#0288d1", bg="#e0f7fa").pack(pady=20)

        form = tk.Frame(contenedor_formulario, bg="#e0f7fa")  # <-- estaba en "derecha", ahora está bien dentro
        form.pack()

        tk.Label(form, text="Usuario:", font=("Helvetica", 16), bg="#e0f7fa").grid(row=0, column=0, sticky="w", padx=5, pady=10)
        entry_usuario = tk.Entry(form, textvariable=self.usuario_var if es_login else self.reg_usuario_var,
                         font=("Helvetica", 16), width=25)
        entry_usuario.grid(row=0, column=1, pady=10)

        tk.Label(form, text="Contraseña:", font=("Helvetica", 16), bg="#e0f7fa").grid(row=1, column=0, sticky="w", padx=5, pady=10)
        entry_password = tk.Entry(form, textvariable=self.password_var if es_login else self.reg_password_var,
                          font=("Helvetica", 16), show="*", width=25)
        entry_password.grid(row=1, column=1, pady=10)

        btn_mostrar = tk.Button(form, text="👁 Mostrar/Ocultar", font=("Helvetica", 11),
                        command=lambda: self.toggle_password(entry_password))
        btn_mostrar.grid(row=2, column=1, sticky="w", pady=(0, 10))

        if not es_login:
            tk.Label(form, text="Rol:", font=("Helvetica", 16), bg="#e0f7fa").grid(row=3, column=0, sticky="w", padx=5, pady=10)
            rol_combo = ttk.Combobox(form, textvariable=self.rol_var, state="readonly", font=("Helvetica", 14), width=23)
            rol_combo['values'] = ("admin", "invitado")
            rol_combo.current(1)
            rol_combo.grid(row=3, column=1, pady=10)

        action = self.login if es_login else self.registrar_usuario
        texto_boton = "Iniciar sesión" if es_login else "Registrar"

        tk.Button(contenedor_formulario, text=texto_boton, font=("Helvetica", 16, "bold"), bg="#4fc3f7", fg="white",
                width=20, height=2, command=action).pack(pady=20)

        alternativo = "¿No tienes cuenta? Regístrate aquí" if es_login else "¿Ya tienes cuenta? Inicia sesión aquí"
        comando = self.frame_registro if es_login else self.frame_login

        tk.Button(contenedor_formulario, text=alternativo, font=("Helvetica", 13, "underline"), fg="#0288d1",
                bg="#e0f7fa", relief="flat", command=comando).pack()

       
        tk.Frame(frame, height=50, bg="#e0f7fa").pack(side="bottom", fill="x")


    def toggle_password(self, entry):
        entry.config(show="" if entry.cget("show") == "*" else "*")

    def frame_login(self):
        self.mostrar_formulario("Inicio de sesión", es_login=True)

    def frame_registro(self):
        self.mostrar_formulario("Registro en My A-List 💙", es_login=False)

    def registrar_usuario(self):
        usuario = self.reg_usuario_var.get().strip()
        password = self.reg_password_var.get().strip()
        rol = self.rol_var.get()

        if not usuario or not password:
            messagebox.showerror("Error", "Todos los campos son obligatorios.")
            return

        if col_usuarios.find_one({"usuario": usuario}):
            messagebox.showerror("Error", "Ese nombre de usuario ya está registrado.")
            return

        col_usuarios.insert_one({"usuario": usuario, "password": password, "rol": rol})
        messagebox.showinfo("Registro exitoso", "¡Usuario registrado correctamente!")

        self.usuario_var.set(usuario)
        self.password_var.set("")
        self.reg_usuario_var.set("")
        self.reg_password_var.set("")
        self.frame_login()

    def login(self):
        usuario = self.usuario_var.get().strip()
        password = self.password_var.get().strip()

        user = col_usuarios.find_one({"usuario": usuario, "password": password})
        if user:
            messagebox.showinfo("Bienvenido", f"Hola, {usuario} 👋")
            self.callback_login(user)
        else:
            messagebox.showerror("Error", "Credenciales incorrectas. Intenta de nuevo.")

def main():
    root = tk.Tk()

    def on_login(user_data):
        root.destroy()
        print(f"Usuario logueado: {user_data['usuario']} con rol: {user_data['rol']}")

    LoginApp(root, on_login)
    root.mainloop()

if __name__ == "__main__":
    main()
