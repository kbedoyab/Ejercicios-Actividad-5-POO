import tkinter as tk
from tkinter import ttk, messagebox
from dataclasses import dataclass
from datetime import datetime

@dataclass
class Habitacion:
    numero: int
    tarifa: int
    disponible: bool=True
    huesped: dict=None

class Hotel:
    def __init__(self):
        self.habitaciones=[Habitacion(i,120000 if i<=5 else 160000) for i in range(1,11)]

    def obtener(self,numero):
        if not 1<=numero<=10: raise ValueError("La habitación debe estar entre 1 y 10.")
        return self.habitaciones[numero-1]

    def registrar_ingreso(self,numero,nombre,apellidos,documento,fecha):
        h=self.obtener(numero)
        if not h.disponible: raise ValueError("La habitación seleccionada no está disponible.")
        if not nombre.strip() or not apellidos.strip() or not documento.strip(): raise ValueError("Todos los datos del huésped son obligatorios.")
        f=datetime.strptime(fecha,"%Y-%m-%d")
        h.disponible=False; h.huesped={"nombre":nombre,"apellidos":apellidos,"documento":documento,"ingreso":f}

    def calcular_salida(self,numero,fecha):
        h=self.obtener(numero)
        if h.disponible or not h.huesped: raise ValueError("La habitación no está ocupada.")
        salida=datetime.strptime(fecha,"%Y-%m-%d")
        ingreso=h.huesped["ingreso"]
        if salida<=ingreso: raise ValueError("La fecha de salida debe ser posterior al ingreso.")
        dias=(salida-ingreso).days
        return dias,dias*h.tarifa

    def registrar_salida(self,numero):
        h=self.obtener(numero)
        if h.disponible: raise ValueError("La habitación no está ocupada.")
        h.disponible=True; h.huesped=None

class HotelApp:
    def __init__(self,root):
        self.root=root; self.root.title("Gestión de Hotel"); self.root.geometry("900x560")
        self.hotel=Hotel(); self._build(); self.actualizar()

    def _build(self):
        menu=tk.Menu(self.root); opciones=tk.Menu(menu,tearoff=0)
        opciones.add_command(label="Consultar habitaciones",command=self.consultar)
        opciones.add_command(label="Ingreso de huéspedes",command=self.ingreso)
        opciones.add_command(label="Salida de huéspedes",command=self.salida)
        opciones.add_separator(); opciones.add_command(label="Salir",command=self.root.destroy)
        menu.add_cascade(label="Hotel",menu=opciones); self.root.config(menu=menu)
        frame=ttk.Frame(self.root,padding=15); frame.pack(fill="both",expand=True)
        ttk.Label(frame,text="GESTIÓN DE HABITACIONES",font=("Arial",18,"bold")).pack(pady=8)
        ttk.Label(frame,text="Habitaciones 1–5: $120.000/día   |   Habitaciones 6–10: $160.000/día").pack(pady=5)
        self.tabla=ttk.Treeview(frame,columns=("n","estado","tarifa","huesped"),show="headings",height=12)
        for c,t,w in [("n","Habitación",100),("estado","Estado",150),("tarifa","Tarifa por día",160),("huesped","Huésped",350)]:
            self.tabla.heading(c,text=t); self.tabla.column(c,width=w,anchor="center")
        self.tabla.pack(fill="both",expand=True)
        bar=ttk.Frame(frame); bar.pack(fill="x",pady=10)
        ttk.Button(bar,text="Consultar",command=self.consultar).pack(side="left",padx=5)
        ttk.Button(bar,text="Registrar ingreso",command=self.ingreso).pack(side="left",padx=5)
        ttk.Button(bar,text="Registrar salida",command=self.salida).pack(side="left",padx=5)

    def actualizar(self):
        self.tabla.delete(*self.tabla.get_children())
        for h in self.hotel.habitaciones:
            guest=f"{h.huesped['nombre']} {h.huesped['apellidos']}" if h.huesped else "—"
            self.tabla.insert("","end",values=(h.numero,"Disponible" if h.disponible else "No disponible",f"${h.tarifa:,}",guest))

    def consultar(self):
        self.actualizar()
        messagebox.showinfo("Habitaciones","Se actualizó el estado de las diez habitaciones.")

    def ingreso(self):
        win=tk.Toplevel(self.root); win.title("Ingreso de huésped"); win.resizable(False,False)
        fields={}
        entries=[("Habitación (1–10)","1"),("Nombre",""),("Apellidos",""),("Documento",""),("Fecha de ingreso (AAAA-MM-DD)",datetime.now().strftime("%Y-%m-%d"))]
        for i,(lab,default) in enumerate(entries):
            ttk.Label(win,text=lab).grid(row=i,column=0,padx=8,pady=5,sticky="w")
            ent=ttk.Entry(win,width=28); ent.insert(0,default); ent.grid(row=i,column=1,padx=8,pady=5); fields[lab]=ent
        def save():
            try:
                self.hotel.registrar_ingreso(int(fields[entries[0][0]].get()),fields["Nombre"].get(),fields["Apellidos"].get(),fields["Documento"].get(),fields[entries[4][0]].get())
                self.actualizar(); messagebox.showinfo("Registro","Ingreso registrado."); win.destroy()
            except (ValueError,TypeError) as exc: messagebox.showerror("Error",str(exc),parent=win)
        ttk.Button(win,text="Registrar ingreso",command=save).grid(row=len(entries),column=0,columnspan=2,pady=10)

    def salida(self):
        win=tk.Toplevel(self.root); win.title("Salida de huésped"); win.resizable(False,False)
        ttk.Label(win,text="Número de habitación").grid(row=0,column=0,padx=8,pady=5)
        num=ttk.Entry(win); num.grid(row=0,column=1,padx=8,pady=5)
        ttk.Label(win,text="Fecha de salida (AAAA-MM-DD)").grid(row=1,column=0,padx=8,pady=5)
        fecha=ttk.Entry(win); fecha.insert(0,datetime.now().strftime("%Y-%m-%d")); fecha.grid(row=1,column=1,padx=8,pady=5)
        result=tk.StringVar()
        ttk.Label(win,textvariable=result).grid(row=3,column=0,columnspan=2,padx=8,pady=5)
        def calcular():
            try:
                dias,total=self.hotel.calcular_salida(int(num.get()),fecha.get())
                result.set(f"Días: {dias} | Total: ${total:,}")
            except (ValueError,TypeError) as exc: messagebox.showerror("Error",str(exc),parent=win)
        def registrar():
            try:
                self.hotel.calcular_salida(int(num.get()),fecha.get())
                self.hotel.registrar_salida(int(num.get())); self.actualizar()
                messagebox.showinfo("Salida","Salida registrada; habitación disponible."); win.destroy()
            except (ValueError,TypeError) as exc: messagebox.showerror("Error",str(exc),parent=win)
        ttk.Button(win,text="Calcular",command=calcular).grid(row=2,column=0,pady=8)
        ttk.Button(win,text="Registrar salida",command=registrar).grid(row=2,column=1,pady=8)

if __name__=="__main__":
    root=tk.Tk(); app=HotelApp(root); root.mainloop()
