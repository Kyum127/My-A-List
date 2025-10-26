import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import requests
import io

from bson.objectid import ObjectId
from conexion import col_series
from utils import COLOR_FONDO, COLOR_PRIMARIO, COLOR_SECUNDARIO, FONT_NORMAL, FONT_SUBTITULO, FONT_TITULO

class VentanaAgregarEditarSerie(tk.Toplevel):
    def __init__(self, padre, refrescar_callback, serie=None):
        super().__init__(padre)
        self.refrescar_callback = refrescar_callback
        self.serie = serie
        self.title("Editar Serie" if serie else "Agregar Serie")
        self.configure(bg=COLOR_FONDO)
        self.geometry("500x550")
        self.resizable(False, False)

        # Campos
        self.campos = {}
        labels = {
            "nombre": "Nombre:",
            "imagen": "URL imagen:",
            "episodios": "Episodios:",
            "año": "Año:",
            "genero": "Género:",
            "pais": "País:",
            "sinopsis": "Sinopsis:",
        }

        for i, (campo, texto) in enumerate(labels.items()):
            ttk.Label(self, text=texto, font=FONT_SUBTITULO, background=COLOR_FONDO).grid(row=i, column=0, sticky="w", padx=10, pady=5)
            if campo == "sinopsis":
                txt = tk.Text(self, width=40, height=6, font=FONT_NORMAL)
                txt.grid(row=i, column=1, padx=10, pady=5)
                self.campos[campo] = txt
            else:
                ent = ttk.Entry(self, width=40)
                ent.grid(row=i, column=1, padx=10, pady=5)
                self.campos[campo] = ent

        # Carga datos si es edición
        if serie:
            self.campos["nombre"].insert(0, serie.get("nombre", ""))
            self.campos["imagen"].insert(0, serie.get("imagen", ""))
            self.campos["episodios"].insert(0, str(serie.get("episodios", "")))
            self.campos["año"].insert(0, str(serie.get("año", "")))
            self.campos["genero"].insert(0, serie.get("genero", ""))
            self.campos["pais"].insert(0, serie.get("pais", ""))
            self.campos["sinopsis"].insert("1.0", serie.get("sinopsis", ""))

        # Botones
        btn_guardar = ttk.Button(self, text="Guardar", command=self.guardar_serie)
        btn_guardar.grid(row=len(labels), column=0, pady=15, padx=10)

        btn_cancelar = ttk.Button(self, text="Cancelar", command=self.destroy)
        btn_cancelar.grid(row=len(labels), column=1, pady=15, padx=10)

    def guardar_serie(self):
        datos = {}
        try:
            for campo, widget in self.campos.items():
                if campo == "sinopsis":
                    datos[campo] = widget.get("1.0", "end").strip()
                elif campo in ("episodios", "año"):
                    valor = widget.get().strip()
                    datos[campo] = int(valor) if valor.isdigit() else 0
                else:
                    datos[campo] = widget.get().strip()

            if not datos["nombre"]:
                messagebox.showerror("Error", "El nombre es obligatorio")
                return

            if self.serie:
                # Actualizar
                col_series.update_one({"_id": self.serie["_id"]}, {"$set": datos})
                messagebox.showinfo("Éxito", "Serie actualizada correctamente")
            else:
                # Agregar
                col_series.insert_one(datos)
                messagebox.showinfo("Éxito", "Serie agregada correctamente")

            self.refrescar_callback("")
            self.destroy()

        except Exception as e:
            messagebox.showerror("Error", f"Ocurrió un error: {e}")
