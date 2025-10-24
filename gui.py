import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import sys
from models import Cliente, ProjetoItem
from pdf_service import GeradorPdfService
from datetime import datetime
from zoneinfo import ZoneInfo
from PIL import Image, ImageTk

class AppGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Gerador de Orçamentos - Recife Glass v1.0")
        self.geometry("1050x850")
        self.configure(bg='#f0f0f0')
        self.count_gerador = 0

        try:
            self.pdf_service = GeradorPdfService()
        except FileNotFoundError as e:
            messagebox.showerror("Erro Crítico", f"{e}\nA aplicação não pode iniciar sem a pasta 'templates'.")
            self.destroy()
            return

        self.projetos_adicionados = []
        self.total_geral_var = tk.DoubleVar(value=0.0)

        # Criar canvas com scrollbar
        self.canvas = tk.Canvas(self, bg='#f0f0f0', highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = ttk.Frame(self.canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        self.scrollbar.pack(side="right", fill="y")

        # Bind do scroll do mouse
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        self._criar_widgets()

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def _pegar_data_brasil(self):
        data_brasil = datetime.now(ZoneInfo('America/Sao_Paulo'))
        day = data_brasil.day
        month = data_brasil.month
        year = data_brasil.year
        return f'{day}/{month}/{year}'
    
    def _gera_numero_orcamento(self):        
        return f'{self.count_gerador}{self._pegar_data_brasil().replace("/", "")}'

    def _criar_widgets(self):
        main_frame = ttk.Frame(self.scrollable_frame)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # ===== CABEÇALHO COM LOGO =====
        header_frame = tk.Frame(main_frame, bg='#4169E1', relief=tk.RAISED, bd=2)
        header_frame.pack(fill=tk.X, pady=(0, 15))

        # Carregar e exibir logo
        try:
            logo_path = os.path.join(os.path.dirname(__file__), "logo.jpg")
            if not os.path.exists(logo_path):
                # Tentar na pasta templates
                logo_path = os.path.join(os.path.dirname(__file__), "templates", "logo.jpg")

            if os.path.exists(logo_path):
                logo_img = Image.open(logo_path)
                # Redimensionar logo mantendo proporção
                logo_img.thumbnail((200, 80), Image.Resampling.LANCZOS)
                self.logo_photo = ImageTk.PhotoImage(logo_img)
                logo_label = tk.Label(header_frame, image=self.logo_photo, bg='#4169E1')
                logo_label.pack(side=tk.LEFT, padx=20, pady=10)
        except Exception as e:
            print(f"Aviso: Não foi possível carregar a logo: {e}")

        # Título ao lado da logo
        title_label = tk.Label(
            header_frame, 
            text="GERADOR DE ORÇAMENTOS\nRECIFE GLASS", 
            font=("Arial", 18, "bold"),
            bg='#4169E1',
            fg='white',
            justify=tk.CENTER
        )
        title_label.pack(side=tk.LEFT, padx=20, pady=10, expand=True)

        # Subtítulo
        subtitle_label = tk.Label(
            header_frame,
            text="Elegância e Estilo na Sua Obra",
            font=("Arial", 10, "italic"),
            bg='#4169E1',
            fg='white'
        )
        subtitle_label.pack(side=tk.RIGHT, padx=20, pady=10)

        # ===== ESTILO CUSTOMIZADO =====
        style = ttk.Style()
        style.theme_use('clam')

        # Configurar cores dos LabelFrames
        style.configure('Custom.TLabelframe', background='white', borderwidth=2, relief=tk.RAISED)
        style.configure('Custom.TLabelframe.Label', font=('Arial', 11, 'bold'), foreground='#4169E1')

        # ===== FRAME DADOS DO ORÇAMENTO =====
        frame_orcamento = ttk.LabelFrame(main_frame, text="📋 Dados Gerais do Orçamento", style='Custom.TLabelframe')
        frame_orcamento.pack(fill=tk.X, pady=8)

        # Adicionar padding interno
        inner_orc = ttk.Frame(frame_orcamento)
        inner_orc.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(inner_orc, text="Nº Orçamento:", font=('Arial', 9, 'bold')).grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_orc_num = ttk.Entry(inner_orc, width=20, font=('Arial', 9))
        self.entry_orc_num.grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)
        self.entry_orc_num.insert(0, f"{self._gera_numero_orcamento()}")

        ttk.Label(inner_orc, text="Data Orçamento:", font=('Arial', 9, 'bold')).grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        self.entry_orc_data = ttk.Entry(inner_orc, width=20, font=('Arial', 9))
        self.entry_orc_data.grid(row=0, column=3, padx=5, pady=5, sticky=tk.W)
        self.entry_orc_data.insert(0, f"{self._pegar_data_brasil()}")

        ttk.Label(inner_orc, text="Validade:", font=('Arial', 9, 'bold')).grid(row=0, column=4, padx=5, pady=5, sticky=tk.W)
        self.entry_orc_validade = ttk.Entry(inner_orc, width=20, font=('Arial', 9))
        self.entry_orc_validade.grid(row=0, column=5, padx=5, pady=5, sticky=tk.W)
        self.entry_orc_validade.insert(0, "10 DIAS")

        # ===== FRAME DADOS DO CLIENTE =====
        frame_cliente = ttk.LabelFrame(main_frame, text="👤 Dados do Cliente", style='Custom.TLabelframe')
        frame_cliente.pack(fill=tk.X, pady=8)

        inner_cliente = ttk.Frame(frame_cliente)
        inner_cliente.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(inner_cliente, text="Nome:", font=('Arial', 9, 'bold')).grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_cliente_nome = ttk.Entry(inner_cliente, width=40, font=('Arial', 9))
        self.entry_cliente_nome.grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)
        self.entry_cliente_nome.insert(0, "Nome")

        ttk.Label(inner_cliente, text="Endereço:", font=('Arial', 9, 'bold')).grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_cliente_endereco = ttk.Entry(inner_cliente, width=40, font=('Arial', 9))
        self.entry_cliente_endereco.grid(row=1, column=1, padx=5, pady=5, sticky=tk.W)
        self.entry_cliente_endereco.insert(0, "(Endereço Aqui)")

        ttk.Label(inner_cliente, text="Contato:", font=('Arial', 9, 'bold')).grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        self.entry_cliente_contato = ttk.Entry(inner_cliente, width=20, font=('Arial', 9))
        self.entry_cliente_contato.grid(row=0, column=3, padx=5, pady=5, sticky=tk.W)
        self.entry_cliente_contato.insert(0, "Numero aqui")

        ttk.Label(inner_cliente, text="E-mail:", font=('Arial', 9, 'bold')).grid(row=1, column=2, padx=5, pady=5, sticky=tk.W)
        self.entry_cliente_email = ttk.Entry(inner_cliente, width=20, font=('Arial', 9))
        self.entry_cliente_email.grid(row=1, column=3, padx=5, pady=5, sticky=tk.W)

        # ===== FRAME ADICIONAR PROJETO =====
        frame_projeto = ttk.LabelFrame(main_frame, text="➕ Adicionar Item ao Projeto", style='Custom.TLabelframe')
        frame_projeto.pack(fill=tk.X, pady=8)

        inner_proj = ttk.Frame(frame_projeto)
        inner_proj.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(inner_proj, text="Item Nº:", font=('Arial', 9, 'bold')).grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_item = ttk.Entry(inner_proj, width=8, font=('Arial', 9))
        self.entry_proj_item.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(inner_proj, text="Descrição:", font=('Arial', 9, 'bold')).grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_desc = ttk.Entry(inner_proj, width=30, font=('Arial', 9))
        self.entry_proj_desc.grid(row=0, column=3, padx=5, pady=5, columnspan=2)

        self.is_acessorio_var = tk.BooleanVar(value=False)
        self.check_acessorio = ttk.Checkbutton(inner_proj, text="✓ É Acessório",
                                                variable=self.is_acessorio_var,
                                                command=self._toggle_campos_acessorio)
        self.check_acessorio.grid(row=0, column=5, padx=10, pady=5, sticky=tk.W)

        self.label_tipo = ttk.Label(inner_proj, text="Tipo Vidro:", font=('Arial', 9, 'bold'))
        self.label_tipo.grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_tipo = ttk.Entry(inner_proj, width=30, font=('Arial', 9))
        self.entry_proj_tipo.grid(row=1, column=1, padx=5, pady=5, columnspan=3, sticky=tk.W)
        self.entry_proj_tipo.insert(0, "(VIDRO INCOLOR)")

        ttk.Label(inner_proj, text="Qtd:", font=('Arial', 9, 'bold')).grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_qtd = ttk.Entry(inner_proj, width=8, font=('Arial', 9))
        self.entry_proj_qtd.grid(row=2, column=1, padx=5, pady=5)

        self.label_larg = ttk.Label(inner_proj, text="Largura:", font=('Arial', 9, 'bold'))
        self.label_larg.grid(row=2, column=2, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_larg = ttk.Entry(inner_proj, width=10, font=('Arial', 9))
        self.entry_proj_larg.grid(row=2, column=3, padx=5, pady=5, sticky=tk.W)

        self.label_alt = ttk.Label(inner_proj, text="Altura:", font=('Arial', 9, 'bold'))
        self.label_alt.grid(row=2, column=4, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_alt = ttk.Entry(inner_proj, width=10, font=('Arial', 9))
        self.entry_proj_alt.grid(row=2, column=5, padx=5, pady=5, sticky=tk.W)

        # Campo m² (calculado automaticamente)
        self.label_m2 = ttk.Label(inner_proj, text="m²:", font=('Arial', 9, 'bold'))
        self.label_m2.grid(row=2, column=6, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_m2 = ttk.Entry(inner_proj, width=10, font=('Arial', 9), state='readonly')
        self.entry_proj_m2.grid(row=2, column=7, padx=5, pady=5, sticky=tk.W)

        # Vincular cálculo de m² aos campos largura e altura
        self.entry_proj_larg.bind('<KeyRelease>', self._calcular_m2)
        self.entry_proj_alt.bind('<KeyRelease>', self._calcular_m2)


        self.label_esp = ttk.Label(inner_proj, text="Espessura:", font=('Arial', 9, 'bold'))
        self.label_esp.grid(row=3, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_esp = ttk.Entry(inner_proj, width=10, font=('Arial', 9))
        self.entry_proj_esp.grid(row=3, column=1, padx=5, pady=5)
        self.entry_proj_esp.insert(0, "8MM")


        ttk.Label(inner_proj, text="Valor por m²:", font=('Arial', 9, 'bold')).grid(row=3, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_vlr_m2 = ttk.Entry(inner_proj, width=15, font=('Arial', 9))
        self.entry_proj_vlr_m2.grid(row=3, column=1, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_vlr_m2.bind('<KeyRelease>', self._calcular_vlr_unitario_from_m2)

        ttk.Label(inner_proj, text="Vlr. Unitário:", font=('Arial', 9, 'bold')).grid(row=3, column=2, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_vlr = ttk.Entry(inner_proj, width=15, font=('Arial', 9))
        self.entry_proj_vlr.grid(row=3, column=3, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_vlr.grid(row=3, column=3, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_vlr.bind('<KeyRelease>', self._calcular_vlr_m2_from_unitario)
        btn_adicionar = tk.Button(
            inner_proj, 
            text="➕ Adicionar Projeto", 
            command=self._adicionar_projeto,
            bg='#4CAF50',
            fg='white',
            font=('Arial', 10, 'bold'),
            relief=tk.RAISED,
            cursor='hand2',
            padx=10,
            pady=5
        )
        btn_adicionar.grid(row=3, column=5, padx=10, pady=10, sticky=tk.E)

        frame_tabela = ttk.LabelFrame(main_frame, text="📊 Itens Adicionados", style='Custom.TLabelframe')
        frame_tabela.pack(fill=tk.BOTH, expand=True, pady=8)

        inner_tabela = ttk.Frame(frame_tabela)
        inner_tabela.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        cols = ("item", "desc", "tipo", "qtd", "largura", "altura", "esp", "vlr_unit", "vlr_total")
        self.tabela_projetos = ttk.Treeview(inner_tabela, columns=cols, show="headings", height=8)

        self.tabela_projetos.heading("item", text="Item")
        self.tabela_projetos.heading("desc", text="Descrição")
        self.tabela_projetos.heading("tipo", text="Tipo Vidro")
        self.tabela_projetos.heading("qtd", text="Qtd")
        self.tabela_projetos.heading("largura", text="Larg.")
        self.tabela_projetos.heading("altura", text="Alt.")
        self.tabela_projetos.heading("esp", text="Esp.")
        self.tabela_projetos.heading("vlr_unit", text="Vlr. Unit.")
        self.tabela_projetos.heading("vlr_total", text="Vlr. Total")

        self.tabela_projetos.column("item", width=50, anchor=tk.CENTER)
        self.tabela_projetos.column("desc", width=200, anchor=tk.W)
        self.tabela_projetos.column("tipo", width=150, anchor=tk.W)
        self.tabela_projetos.column("qtd", width=50, anchor=tk.CENTER)
        self.tabela_projetos.column("largura", width=70, anchor=tk.CENTER)
        self.tabela_projetos.column("altura", width=70, anchor=tk.CENTER)
        self.tabela_projetos.column("esp", width=70, anchor=tk.CENTER)
        self.tabela_projetos.column("vlr_unit", width=100, anchor=tk.E)
        self.tabela_projetos.column("vlr_total", width=100, anchor=tk.E)

        self.tabela_projetos.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar_tabela = ttk.Scrollbar(inner_tabela, orient=tk.VERTICAL, command=self.tabela_projetos.yview)
        self.tabela_projetos.configure(yscroll=scrollbar_tabela.set)
        scrollbar_tabela.pack(side=tk.RIGHT, fill=tk.Y)

        # Botão remover com estilo
        btn_remover = tk.Button(
            frame_tabela, 
            text="🗑️ Remover Item Selecionado", 
            command=self._remover_projeto,
            bg='#f44336',
            fg='white',
            font=('Arial', 9, 'bold'),
            relief=tk.RAISED,
            cursor='hand2',
            padx=10,
            pady=5
        )
        btn_remover.pack(pady=10)

        # ===== FRAME RODAPÉ =====
        frame_rodape = ttk.LabelFrame(main_frame, text="📝 Informações Finais", style='Custom.TLabelframe')
        frame_rodape.pack(fill=tk.X, pady=8)

        inner_rodape = ttk.Frame(frame_rodape)
        inner_rodape.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(inner_rodape, text="Observação:", font=('Arial', 9, 'bold')).grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_obs = ttk.Entry(inner_rodape, width=80, font=('Arial', 9))
        self.entry_obs.grid(row=0, column=1, columnspan=2, padx=5, pady=5, sticky=tk.W)
        self.entry_obs.insert(0, "Prazo para Conclusão de Obra á combinar.")

        # Total com destaque
        total_frame = tk.Frame(inner_rodape, bg='#4169E1', relief=tk.RAISED, bd=2)
        total_frame.grid(row=1, column=0, columnspan=3, pady=15, sticky=tk.EW)

        ttk.Label(total_frame, text="TOTAL GERAL:", font=("Arial", 16, "bold"), background='#4169E1', foreground='white').pack(side=tk.LEFT, padx=20, pady=10)
        self.label_total = tk.Label(total_frame, text="R$ 0,00", font=("Arial", 18, "bold"), background='#4169E1', foreground='#FFD700')
        self.label_total.pack(side=tk.LEFT, padx=20, pady=10)

        self._atualizar_label_total()

        # Botão GERAR PDF com destaque
        btn_gerar_pdf = tk.Button(
            main_frame, 
            text="📄 GERAR PDF", 
            command=self._gerar_pdf,
            bg='#FF6B35',
            fg='white',
            font=('Arial', 14, 'bold'),
            relief=tk.RAISED,
            cursor='hand2',
            padx=30,
            pady=15
        )
        btn_gerar_pdf.pack(pady=15)

    def _toggle_campos_acessorio(self):
        if self.is_acessorio_var.get():
            self.entry_proj_tipo.config(state='disabled')
            self.entry_proj_larg.config(state='disabled')
            self.entry_proj_alt.config(state='disabled')
            self.entry_proj_esp.config(state='disabled')
            self.entry_proj_m2.config(state='disabled')
            self.entry_proj_vlr_m2.config(state='disabled')
            self.label_tipo.config(foreground='gray')
            self.label_larg.config(foreground='gray')
            self.label_alt.config(foreground='gray')
            self.label_esp.config(foreground='gray')
            self.label_m2.config(foreground='gray')
        else:
            self.entry_proj_tipo.config(state='normal')
            self.entry_proj_larg.config(state='normal')
            self.entry_proj_alt.config(state='normal')
            self.entry_proj_esp.config(state='normal')
            self.entry_proj_m2.config(state='readonly')
            self.entry_proj_vlr_m2.config(state='normal')
            self.label_tipo.config(foreground='black')
            self.label_larg.config(foreground='black')
            self.label_alt.config(foreground='black')
            self.label_esp.config(foreground='black')
            self.label_m2.config(foreground='black')

    def _atualizar_label_total(self):
        valor = self.total_geral_var.get()
        self.label_total.config(text=f'R$ {valor:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.'))


    def _calcular_m2(self, event=None):
        """Calcula m² automaticamente quando largura ou altura mudam"""
        try:
            if self.is_acessorio_var.get():
                return

            largura_str = self.entry_proj_larg.get().strip()
            altura_str = self.entry_proj_alt.get().strip()

            if largura_str and altura_str:
                largura = float(largura_str)
                altura = float(altura_str)
                area = largura * altura

                # Atualizar campo m² (precisa temporariamente desabilitar readonly)
                self.entry_proj_m2.config(state='normal')
                self.entry_proj_m2.delete(0, tk.END)
                self.entry_proj_m2.insert(0, f"{area:.4f}")
                self.entry_proj_m2.config(state='readonly')

                # Se já existe valor por m², calcular valor unitário
                vlr_m2_str = self.entry_proj_vlr_m2.get().strip()
                if vlr_m2_str and area > 0:
                    vlr_m2 = float(vlr_m2_str)
                    vlr_unit = area * vlr_m2
                    self.entry_proj_vlr.delete(0, tk.END)
                    self.entry_proj_vlr.insert(0, f"{vlr_unit:.2f}")
        except ValueError:
            pass

    def _calcular_vlr_unitario_from_m2(self, event=None):
        """Calcula valor unitário quando valor por m² é alterado"""
        try:
            if self.is_acessorio_var.get():
                return

            m2_str = self.entry_proj_m2.get().strip()
            vlr_m2_str = self.entry_proj_vlr_m2.get().strip()

            if m2_str and vlr_m2_str:
                area = float(m2_str)
                vlr_m2 = float(vlr_m2_str)
                vlr_unit = area * vlr_m2

                self.entry_proj_vlr.delete(0, tk.END)
                self.entry_proj_vlr.insert(0, f"{vlr_unit:.2f}")
        except ValueError:
            pass

    def _calcular_vlr_m2_from_unitario(self, event=None):
        """Calcula valor por m² quando valor unitário é alterado manualmente"""
        try:
            if self.is_acessorio_var.get():
                return

            m2_str = self.entry_proj_m2.get().strip()
            vlr_unit_str = self.entry_proj_vlr.get().strip()

            if m2_str and vlr_unit_str:
                area = float(m2_str)
                vlr_unit = float(vlr_unit_str)

                if area > 0:
                    vlr_m2 = vlr_unit / area
                    self.entry_proj_vlr_m2.delete(0, tk.END)
                    self.entry_proj_vlr_m2.insert(0, f"{vlr_m2:.2f}")
        except ValueError:
            pass

    def _adicionar_projeto(self):
        try:
            item = self.entry_proj_item.get().strip()
            desc = self.entry_proj_desc.get().strip()
            is_acessorio = self.is_acessorio_var.get()

            if not item or not desc or not self.entry_proj_qtd.get() or not self.entry_proj_vlr.get():
                messagebox.showwarning("Campos em Falta", "Item, Descrição, Qtd e Vlr. Unitário são obrigatórios.")
                return

            qtd = int(self.entry_proj_qtd.get())
            vlr_unit = float(self.entry_proj_vlr.get())

            if is_acessorio:
                tipo = ""
                larg = 0.0
                alt = 0.0
                esp = ""
                area = 0.0
                vlr_m2 = 0.0
            else:
                tipo = self.entry_proj_tipo.get().strip()
                larg = float(self.entry_proj_larg.get() or 0)
                alt = float(self.entry_proj_alt.get() or 0)
                esp = self.entry_proj_esp.get().strip()

                # Pegar área e valor por m²
                area_str = self.entry_proj_m2.get().strip()
                area = float(area_str) if area_str else (larg * alt)

                vlr_m2_str = self.entry_proj_vlr_m2.get().strip()
                vlr_m2 = float(vlr_m2_str) if vlr_m2_str else 0.0

            novo_projeto = ProjetoItem(
                item=item, descricao=desc, tipo_vidro=tipo,
                quantidade=qtd, largura=larg, altura=alt,
                espessura=esp, valor_unitario=vlr_unit,
                is_acessorio=is_acessorio, area=area, valor_por_m2=vlr_m2
            )

            self.projetos_adicionados.append(novo_projeto)

            self.tabela_projetos.insert("", tk.END, values=(
                novo_projeto.item,
                novo_projeto.descricao + (" [ACESSÓRIO]" if is_acessorio else ""),
                novo_projeto.tipo_vidro if not is_acessorio else "-",
                novo_projeto.quantidade,
                novo_projeto.largura if not is_acessorio else "-",
                novo_projeto.altura if not is_acessorio else "-",
                novo_projeto.espessura if not is_acessorio else "-",
                f"{novo_projeto.valor_unitario:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                f"{novo_projeto.valor_total:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
            ))

            novo_total_geral = self.total_geral_var.get() + novo_projeto.valor_total
            self.total_geral_var.set(novo_total_geral)
            self._atualizar_label_total()

            # Limpar campos
            self.entry_proj_item.delete(0, tk.END)
            self.entry_proj_desc.delete(0, tk.END)
            self.entry_proj_qtd.delete(0, tk.END)
            self.entry_proj_larg.delete(0, tk.END)
            self.entry_proj_alt.delete(0, tk.END)
            self.entry_proj_vlr.delete(0, tk.END)
            self.entry_proj_vlr_m2.delete(0, tk.END)

            # Limpar campo m²
            self.entry_proj_m2.config(state='normal')
            self.entry_proj_m2.delete(0, tk.END)
            self.entry_proj_m2.config(state='readonly')

            self.is_acessorio_var.set(False)
            self._toggle_campos_acessorio()
            self.entry_proj_item.focus()

        except ValueError:
            messagebox.showerror("Erro de Entrada", "Por favor, insira valores numéricos válidos (use PONTO para decimais).")
        except Exception as e:
            messagebox.showerror("Erro", f"Ocorreu um erro: {e}")

    def _remover_projeto(self):
        selecionado = self.tabela_projetos.selection()
        if not selecionado:
            messagebox.showwarning("Nenhum Item Selecionado", "Por favor, selecione um item para remover.")
            return

        index = self.tabela_projetos.index(selecionado[0])
        projeto_removido = self.projetos_adicionados.pop(index)
        novo_total = self.total_geral_var.get() - projeto_removido.valor_total
        self.total_geral_var.set(novo_total)
        self._atualizar_label_total()
        self.tabela_projetos.delete(selecionado)

    def _gerar_pdf(self):
        if not self.projetos_adicionados:
            messagebox.showwarning("Atenção", "Adicione pelo menos um projeto antes de gerar o PDF.")
            return

        try:
            cliente = Cliente(
                nome=self.entry_cliente_nome.get(),
                endereco=self.entry_cliente_endereco.get(),
                contato=self.entry_cliente_contato.get(),
                email=self.entry_cliente_email.get()
            )

            dados_orcamento = {
                "orcamento_num": self.entry_orc_num.get(),
                "data_orcamento": self.entry_orc_data.get(),
                "validade_orcamento": self.entry_orc_validade.get(),
                "observacao": self.entry_obs.get()
            }

            filepath = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF Documents", "*.pdf"), ("All Files", "*.*")],
                title="Salvar Orçamento PDF Como...",
                initialfile=f"Orcamento_{cliente.nome.replace(' ', '_')}.pdf"
            )

            if not filepath:
                messagebox.showinfo("Cancelado", "Geração de PDF cancelada.")
                return

            sucesso, mensagem = self.pdf_service.gerar_pdf(
                cliente=cliente,
                lista_projetos=self.projetos_adicionados,
                dados_orcamento=dados_orcamento,
                output_path=filepath
            )

            if sucesso:
                if messagebox.askyesno("Sucesso", f"PDF gerado com sucesso em:\n{mensagem}\n\nDeseja abrir o ficheiro?"):
                    self._abrir_ficheiro(mensagem)
                self.count_gerador += 1
            else:
                messagebox.showerror("Erro na Geração do PDF", f"Ocorreu um erro:\n{mensagem}")

        except Exception as e:
            messagebox.showerror("Erro Fatal", f"Ocorreu um erro inesperado na aplicação:\n{e}")

    def _abrir_ficheiro(self, filepath):
        try:
            if sys.platform == "win32":
                os.startfile(filepath)
            elif sys.platform == "darwin":
                os.system(f'open "{filepath}"')
            else:
                os.system(f'xdg-open "{filepath}"')
        except Exception as e:
            messagebox.showwarning("Abrir Ficheiro", f"Não foi possível abrir o ficheiro automaticamente.\nErro: {e}")
