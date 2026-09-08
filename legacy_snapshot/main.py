import importlib
from dataclasses import dataclass
import tkinter as tk
from tkinter import ttk

from views.navbar import Navbar


BG = "#1F2D3A"
PANEL = "#253545"
PANEL_ALT = "#2E4154"
ACCENT = "#25C2A0"
ACCENT_HOVER = "#34D7B5"
TEXT = "#F7FAFC"
MUTED = "#C7D2DA"
TREE_BG = "#233241"


@dataclass
class TabInfo:
    name: str
    icon_path: str
    tab_class: object
    requires_data_path: bool = False


class ErrorTab(tk.Frame):

    def __init__(self, master, title, error):
        super().__init__(master, bg=BG)
        box = tk.Frame(self, bg=BG, padx=24, pady=24)
        box.pack(fill="both", expand=True)

        tk.Label(
            box,
            text=f"{title} indisponivel",
            bg=BG,
            fg=TEXT,
            font=("Segoe UI", 18, "bold"),
        ).pack(anchor="w", pady=(0, 10))

        tk.Label(
            box,
            text="O modulo nao carregou nesta instalacao. O restante do app continua abrindo.",
            bg=BG,
            fg=MUTED,
            justify="left",
            wraplength=900,
            font=("Segoe UI", 11),
        ).pack(anchor="w", pady=(0, 10))

        text = tk.Text(
            box,
            height=10,
            bg="#13202C",
            fg=TEXT,
            insertbackground=TEXT,
            wrap="word",
            relief="flat",
            borderwidth=0,
            font=("Consolas", 10),
        )
        text.pack(fill="both", expand=True)
        text.insert("1.0", str(error))
        text.configure(state="disabled")


def load_tab_factory(module_path, class_name):
    try:
        module = importlib.import_module(module_path)
        tab_class = getattr(module, class_name)
        return tab_class
    except Exception as exc:

        def factory(master, _exc=exc, _name=class_name):
            return ErrorTab(master, _name, _exc)

        return factory


class MainApplication(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("Gerenciador de Salao")
        self.geometry("1200x800")
        self.minsize(1100, 720)
        self.resizable(True, True)
        self.configure(bg=BG)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        main_frame = tk.Frame(self, bg=BG)
        main_frame.pack(fill="both", expand=True, padx=8, pady=8)
        main_frame.columnconfigure(0, minsize=220)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)

        notebook = ttk.Notebook(main_frame, style="App.TNotebook")
        notebook.grid(row=0, column=1, sticky="nsew", padx=(12, 0))

        tabs_info = [
            TabInfo("Assistente IA", "icons/AI.png",
                    load_tab_factory("views.IA", "InteligenciaArtificial")),
            TabInfo("Agendamentos", "icons/Calendar.png",
                    load_tab_factory("views.agendamentos.agendamentos",
                                     "Agendamentos")),
            TabInfo("Clientes", "icons/Customers.png",
                    load_tab_factory("views.clientes", "Clientes")),
            TabInfo("Caixa", "icons/CAIXA.png",
                    load_tab_factory("views.financeiro.caixa", "Caixa")),
            TabInfo("Servicos", "icons/Services.png",
                    load_tab_factory("views.servicos", "CadastroServicos")),
            TabInfo("Produtos", "icons/Products.png",
                    load_tab_factory("views.produtos", "CadastroProdutos")),
            TabInfo("Financeiro", "icons/Finance.png",
                    load_tab_factory("views.financeiro.financeiro",
                                     "Financeiro")),
            TabInfo("Marketing", "icons/Marketing.png",
                    load_tab_factory("views.marketing", "Marketing")),
            TabInfo("Profissionais", "icons/Profissionais.png",
                    load_tab_factory("views.profissionais", "Profissionais")),
            TabInfo("Dashboard", "icons/Dashboard.png",
                    load_tab_factory("views.financeiro.dashboard",
                                     "Dashboard")),
        ]

        try:
            navbar = Navbar(main_frame, notebook, tabs_info)
        except Exception as exc:
            navbar = ErrorTab(main_frame, "Navbar", exc)
        navbar.grid(row=0, column=0, sticky="nsew")

        tab_frames = []
        for tab_info in tabs_info:
            try:
                tab_frame = tab_info.tab_class(notebook)
            except Exception as exc:
                tab_frame = ErrorTab(notebook, tab_info.name, exc)
            notebook.add(tab_frame, text=tab_info.name)
            notebook.hide(tab_frame)
            tab_frames.append(tab_frame)

        if tab_frames:
            notebook.select(tab_frames[0])

        self.apply_app_theme()

    def apply_app_theme(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("App.TNotebook", background=BG, borderwidth=0)
        style.layout("App.TNotebook.Tab", [])
        style.configure("TFrame", background=BG)
        style.configure("TLabel", background=BG, foreground=TEXT, font=("Segoe UI", 11))
        style.configure(
            "TButton",
            background=PANEL_ALT,
            foreground=TEXT,
            font=("Segoe UI", 11),
            padding=(10, 6),
            relief="flat",
        )
        style.map(
            "TButton",
            background=[("active", ACCENT)],
            foreground=[("active", "white")],
        )
        style.configure(
            "TEntry",
            fieldbackground=PANEL,
            foreground=TEXT,
            background=PANEL,
            insertcolor=TEXT,
            font=("Segoe UI", 11),
            padding=6,
        )
        style.configure(
            "TCombobox",
            fieldbackground=PANEL,
            foreground=TEXT,
            background=PANEL,
            arrowcolor=TEXT,
            selectbackground=PANEL_ALT,
            selectforeground=TEXT,
            font=("Segoe UI", 11),
            padding=6,
        )
        style.configure(
            "DateEntry",
            fieldbackground=PANEL,
            foreground=TEXT,
            background=PANEL,
            arrowcolor=TEXT,
            font=("Segoe UI", 11),
        )
        style.configure(
            "Treeview",
            background=TREE_BG,
            foreground=TEXT,
            fieldbackground=TREE_BG,
            rowheight=28,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Treeview.Heading",
            background=PANEL_ALT,
            foreground=TEXT,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
        )
        style.map("Treeview",
                  background=[("selected", ACCENT)],
                  foreground=[("selected", "white")])


if __name__ == "__main__":
    app = MainApplication()
    app.mainloop()
