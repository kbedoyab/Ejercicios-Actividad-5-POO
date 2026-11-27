import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from dataclasses import dataclass

@dataclass
class Empleado:
    nombre: str
    apellidos: str
    cargo: str
    genero: str
    salario_dia: float
    dias: int
    otros: float
    salud: float
    pension: float

    @property
    def salario(self):
        return self.dias * self.salario_dia + self.otros - self.salud - self.pension

class NominaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestión de Nómina")
        self.root.geometry("900x600")
        self.empleados = []
        self._build()

    def _build(self):
        menu = tk.Menu(self.root)
        archivo = tk.Menu(menu, tearoff=0)
        archivo.add_command(label="Agregar empleado", command=self.form_empleado)
        archivo.add_command(label="Calcular nómina", command=self.calcular)
        archivo.add_command(label="Guardar archivo", command=self.guardar)
        archivo.add_separator()
        archivo.add_command(label="Salir", command=self.root.destroy)
        menu.add_cascade(label="Nómina", menu=archivo)
        self.root.config(menu=menu)

        frame = ttk.Frame(self.root, padding=15)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="NÓMINA DE EMPLEADOS", font=("Arial", 18, "bold")).pack(pady=10)
        cols=("nombre","apellidos","cargo","salario")
        self.tabla=ttk.Treeview(frame, columns=cols, show="headings", height=15)
        for c,t,w in [("nombre","Nombre",150),("apellidos","Apellidos",180),("cargo","Cargo",140),("salario","Salario mensual",160)]:
            self.tabla.heading(c,text=t); self.tabla.column(c,width=w,anchor="center")
        self.tabla.pack(fill="both",expand=True)
        self.total_var=tk.StringVar(value="Total nómina: $0.00")
        ttk.Label(frame,textvariable=self.total_var,font=("Arial",12,"bold")).pack(pady=8)
        actions=ttk.Frame(frame); actions.pack(fill="x")
        ttk.Button(actions,text="Agregar empleado",command=self.form_empleado).pack(side="left",padx=4)
        ttk.Button(actions,text="Calcular nómina",command=self.calcular).pack(side="left",padx=4)
        ttk.Button(actions,text="Guardar Nomina.txt",command=self.guardar).pack(side="left",padx=4)

    def form_empleado(self):
        win=tk.Toplevel(self.root); win.title("Agregar empleado"); win.resizable(False,False)
        fields={}
        labels=["Nombre","Apellidos","Cargo","Género","Salario por día","Días trabajados (1-31)","Otros ingresos","Pagos por salud","Aporte pensiones"]
        for i,label in enumerate(labels):
            ttk.Label(win,text=label).grid(row=i,column=0,padx=8,pady=5,sticky="w")
            if label=="Cargo":
                w=ttk.Combobox(win,values=["Directivo","Estratégico","Operativo"],state="readonly")
                w.set("Operativo")
            elif label=="Género":
                w=ttk.Combobox(win,values=["Masculino","Femenino"],state="readonly"); w.set("Masculino")
            elif label.startswith("Días"):
                w=ttk.Spinbox(win,from_=1,to=31,width=18); w.set(30)
            else:
                w=ttk.Entry(win,width=24)
                if label in ["Salario por día","Otros ingresos","Pagos por salud","Aporte pensiones"]: w.insert(0,"0")
            w.grid(row=i,column=1,padx=8,pady=5); fields[label]=w
        def save():
            try:
                vals={k:w.get().strip() for k,w in fields.items()}
                if not vals["Nombre"] or not vals["Apellidos"]: raise ValueError("Nombre y apellidos son obligatorios.")
                salario=float(vals["Salario por día"]); dias=int(vals["Días trabajados (1-31)"])
                otros=float(vals["Otros ingresos"]); salud=float(vals["Pagos por salud"]); pension=float(vals["Aporte pensiones"])
                if salario<0 or otros<0 or salud<0 or pension<0: raise ValueError("Los valores monetarios no pueden ser negativos.")
                if not 1<=dias<=31: raise ValueError("Los días trabajados deben estar entre 1 y 31.")
                e=Empleado(vals["Nombre"],vals["Apellidos"],vals["Cargo"],vals["Género"],salario,dias,otros,salud,pension)
                self.empleados.append(e); self.actualizar_tabla()
                win.destroy()
            except (ValueError,TypeError) as exc: messagebox.showerror("Datos inválidos",str(exc),parent=win)
        ttk.Button(win,text="Registrar",command=save).grid(row=len(labels),column=0,columnspan=2,pady=10)

    def actualizar_tabla(self):
        self.tabla.delete(*self.tabla.get_children())
        for e in self.empleados: self.tabla.insert("", "end",values=(e.nombre,e.apellidos,e.cargo,f"${e.salario:,.2f}"))
        self.total_var.set(f"Total nómina: ${sum(e.salario for e in self.empleados):,.2f}")

    def calcular(self):
        self.actualizar_tabla()
        if not self.empleados: messagebox.showinfo("Nómina","No hay empleados registrados.")
        else: messagebox.showinfo("Nómina",f"Empleados: {len(self.empleados)}\nTotal: ${sum(e.salario for e in self.empleados):,.2f}")

    def guardar(self):
        if not self.empleados: messagebox.showwarning("Guardar","Registre al menos un empleado."); return
        folder=filedialog.askdirectory(title="Seleccione la carpeta para guardar Nomina.txt")
        if not folder: return
        path=os.path.join(folder,"Nomina.txt")
        try:
            with open(path,"w",encoding="utf-8") as f:
                f.write("NÓMINA DE EMPLEADOS\n\n")
                for e in self.empleados:
                    f.write(f"{e.nombre} {e.apellidos} | Cargo: {e.cargo} | Género: {e.genero} | Salario mensual: ${e.salario:,.2f}\n")
                f.write(f"\nTotal nómina: ${sum(e.salario for e in self.empleados):,.2f}\n")
            messagebox.showinfo("Guardado",f"Archivo guardado en:\n{path}")
        except OSError as exc: messagebox.showerror("Error de archivo",str(exc))

if __name__=="__main__":
    root=tk.Tk(); app=NominaApp(root); root.mainloop()
