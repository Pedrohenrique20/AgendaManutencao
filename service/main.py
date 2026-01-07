import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import datetime
import webbrowser
import os
import sys

from db import (
    inserir_servico,
    listar_por_data,
    editar_servico,
    excluir_servico,
    concluir_servico
)

# ======================
# PATH PARA EXE (ÍCONE)
# ======================
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS  # PyInstaller
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# ======================
# UTIL DATA
# ======================
def ui_to_iso(data_ui):
    return datetime.strptime(data_ui, "%d/%m/%Y").strftime("%Y-%m-%d")

def iso_to_ui(data_iso):
    return datetime.strptime(data_iso, "%Y-%m-%d").strftime("%d/%m/%Y")

# ======================
# ESTADO
# ======================
editando_id = None

# ======================
# FUNÇÕES
# ======================
def salvar_servico():
    global editando_id

    try:
        data_iso = ui_to_iso(data_var.get())
    except:
        messagebox.showerror("Erro", "Data inválida")
        return

    if not local_var.get() or not inquilino_var.get() or not desc_var.get():
        messagebox.showerror("Erro", "Preencha Local, Inquilino e Serviço")
        return

    hora = "Dia todo" if dia_todo_var.get() else hora_var.get().strip()

    dados = {
        "data_inicio": data_iso,
        "hora": hora,
        "local": local_var.get(),
        "inquilino": inquilino_var.get(),
        "descricao": desc_var.get(),
        "obs": obs_var.get(),
        "prioridade": prioridade_var.get(),
        "continuo": continuo_var.get()
    }

    if editando_id is None:
        inserir_servico(dados)
    else:
        editar_servico(editando_id, dados)
        editando_id = None
        btn_add.config(text="Adicionar Serviço")

    limpar_form()
    atualizar_lista()

def atualizar_lista():
    lista.delete(*lista.get_children())
    resumo_txt.delete("1.0", "end")

    data_iso = ui_to_iso(filtro_data.get())
    servicos = listar_por_data(data_iso)

    resumo = f"Resumo do dia {filtro_data.get()}\n\n"

    for s in servicos:
        lista.insert("", "end", iid=s["id"], values=(
            s["prioridade"],
            s["hora"],
            s["local"],
            s["inquilino"],
            s["descricao"]
        ))

        resumo += f"• [{s['prioridade']}] ({s['hora']}) {s['local']} — {s['inquilino']}: {s['descricao']}"
        if s["obs"]:
            resumo += f" | Obs: {s['obs']}"
        resumo += "\n"

    resumo_txt.insert("1.0", resumo)

def editar_servico_ui():
    global editando_id
    sel = lista.selection()
    if not sel:
        return

    id_servico = int(sel[0])
    data_iso = ui_to_iso(filtro_data.get())

    for s in listar_por_data(data_iso):
        if s["id"] == id_servico:
            editando_id = id_servico
            data_var.set(iso_to_ui(s["data_inicio"]))
            hora_var.set("" if s["hora"] == "Dia todo" else s["hora"])
            dia_todo_var.set(s["hora"] == "Dia todo")
            continuo_var.set(bool(s["continuo"]))
            local_var.set(s["local"])
            inquilino_var.set(s["inquilino"])
            desc_var.set(s["descricao"])
            obs_var.set(s["obs"] or "")
            prioridade_var.set(s["prioridade"])
            btn_add.config(text="Salvar Edição")
            break

def excluir_servico_ui():
    sel = lista.selection()
    if not sel:
        return

    if not messagebox.askyesno("Confirmar", "Excluir este serviço?"):
        return

    excluir_servico(int(sel[0]))
    atualizar_lista()

def concluir_servico_ui():
    sel = lista.selection()
    if not sel:
        return

    concluir_servico(int(sel[0]))
    atualizar_lista()

def limpar_form():
    data_var.set("")
    hora_var.set("")
    local_var.set("")
    inquilino_var.set("")
    desc_var.set("")
    obs_var.set("")
    prioridade_var.set("Média")
    dia_todo_var.set(False)
    continuo_var.set(False)
    btn_add.config(text="Adicionar Serviço")

def copiar_resumo():
    root.clipboard_clear()
    root.clipboard_append(resumo_txt.get("1.0", "end"))

def enviar_whats():
    texto = resumo_txt.get("1.0", "end").strip()
    if texto:
        webbrowser.open(f"https://wa.me/5511959967699?text={texto}")

# ======================
# INTERFACE
# ======================
root = tk.Tk()
root.title("Serviços & Manutenções")
root.geometry("1350x720")
root.minsize(1200, 650)

# ÍCONE (FUNCIONA NO EXE)
root.iconbitmap(resource_path("favicon.ico"))

style = ttk.Style()
style.configure("TLabelframe.Label", font=("Segoe UI", 11, "bold"))
style.configure("Treeview", rowheight=28)

main = ttk.Frame(root, padding=15)
main.grid(sticky="nsew")
root.grid_rowconfigure(0, weight=1)
root.grid_columnconfigure(0, weight=1)

for c in range(3):
    main.grid_columnconfigure(c, weight=1)
main.grid_rowconfigure(0, weight=1)

# ======================
# CARD 1 — FORM
# ======================
frame_add = ttk.LabelFrame(main, text="Adicionar / Editar Serviço", padding=15)
frame_add.grid(row=0, column=0, sticky="nsew", padx=10)
frame_add.grid_columnconfigure(1, weight=1)

data_var = tk.StringVar()
hora_var = tk.StringVar()
dia_todo_var = tk.BooleanVar()
continuo_var = tk.BooleanVar()
local_var = tk.StringVar()
inquilino_var = tk.StringVar()
desc_var = tk.StringVar()
obs_var = tk.StringVar()
prioridade_var = tk.StringVar(value="Média")

r = 0
ttk.Label(frame_add, text="Data").grid(row=r, column=0, sticky="w")
DateEntry(frame_add, textvariable=data_var, date_pattern="dd/mm/yyyy")\
    .grid(row=r, column=1, sticky="ew", pady=6)
r += 1

ttk.Label(frame_add, text="Horário").grid(row=r, column=0, sticky="w")
ttk.Entry(frame_add, textvariable=hora_var)\
    .grid(row=r, column=1, sticky="ew", pady=6)
r += 1

checks = ttk.Frame(frame_add)
checks.grid(row=r, column=0, columnspan=2, sticky="w", pady=(4, 8))
ttk.Checkbutton(checks, text="Dia todo", variable=dia_todo_var).pack(side="left", padx=(0, 15))
ttk.Checkbutton(checks, text="Serviço contínuo", variable=continuo_var).pack(side="left")
r += 1

for label, var in [
    ("Local", local_var),
    ("Inquilino", inquilino_var),
    ("Serviço", desc_var),
    ("Detalhes", obs_var)
]:
    ttk.Label(frame_add, text=label).grid(row=r, column=0, sticky="w")
    ttk.Entry(frame_add, textvariable=var)\
        .grid(row=r, column=1, sticky="ew", pady=6)
    r += 1

ttk.Label(frame_add, text="Prioridade").grid(row=r, column=0, sticky="w")
ttk.Combobox(
    frame_add,
    textvariable=prioridade_var,
    values=["Alta", "Média", "Baixa"],
    state="readonly"
).grid(row=r, column=1, sticky="ew", pady=6)
r += 1

btn_add = ttk.Button(frame_add, text="Adicionar Serviço", command=salvar_servico)
btn_add.grid(row=r, column=0, columnspan=2, sticky="ew", pady=10)

# ======================
# CARD 2 — LISTA
# ======================
frame_lista = ttk.LabelFrame(main, text="Agenda do Dia", padding=15)
frame_lista.grid(row=0, column=1, sticky="nsew", padx=10)
frame_lista.grid_rowconfigure(2, weight=1)

filtro_data = DateEntry(frame_lista, date_pattern="dd/mm/yyyy")
filtro_data.grid(row=0, column=0, sticky="ew", pady=6)

ttk.Button(frame_lista, text="Buscar", command=atualizar_lista)\
    .grid(row=1, column=0, sticky="ew", pady=6)

cols = ("Prioridade", "Hora", "Local", "Inquilino", "Serviço")
lista = ttk.Treeview(frame_lista, columns=cols, show="headings")
for c in cols:
    lista.heading(c, text=c)
    lista.column(c, width=130)

lista.grid(row=2, column=0, sticky="nsew", pady=6)

ttk.Button(frame_lista, text="Editar", command=editar_servico_ui).grid(row=3, column=0, sticky="ew", pady=4)
ttk.Button(frame_lista, text="Excluir", command=excluir_servico_ui).grid(row=4, column=0, sticky="ew", pady=4)
ttk.Button(frame_lista, text="Concluir serviço", command=concluir_servico_ui).grid(row=5, column=0, sticky="ew", pady=6)

# ======================
# CARD 3 — RESUMO
# ======================
frame_resumo = ttk.LabelFrame(main, text="Resumo Diário", padding=15)
frame_resumo.grid(row=0, column=2, sticky="nsew", padx=10)
frame_resumo.grid_rowconfigure(0, weight=1)

resumo_txt = tk.Text(frame_resumo, wrap="word", font=("Segoe UI", 10))
resumo_txt.grid(row=0, column=0, sticky="nsew", pady=6)

ttk.Button(frame_resumo, text="Copiar Resumo", command=copiar_resumo)\
    .grid(row=1, column=0, sticky="ew", pady=4)
ttk.Button(frame_resumo, text="Enviar via WhatsApp", command=enviar_whats)\
    .grid(row=2, column=0, sticky="ew", pady=4)

# ======================
atualizar_lista()
root.mainloop()
