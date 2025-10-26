import tkinter as tk
from tkinter import ttk
from login import LoginApp
from principal import abrir_principal
from utils import aplicar_estilos, maximizar_ventana 
def main():
    root = tk.Tk()
    maximizar_ventana(root) 

    style = ttk.Style()
    aplicar_estilos(style) 
    def on_login(user_data):
        root.destroy()
        abrir_principal(user_data) 

    app = LoginApp(root, on_login)
    root.mainloop()

if __name__ == "__main__":
    main()



