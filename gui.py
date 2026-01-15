import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import sys
import json
import threading
from pathlib import Path
from models import Cliente, ProjetoItem
from pdf_service import GeradorPdfService
from datetime import datetime
from zoneinfo import ZoneInfo
from PIL import Image, ImageTk

class AppGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Gerador de Orçamentos - Recife Glass")
        self.geometry("1150x900")

        self.bg_main = '#F3F4F6'
        self.bg_card = '#FFFFFF'
        self.accent = '#2563EB'
        self.accent_hover = '#1D4ED8'
        self.text_color = '#1F2937'
        self.text_light = '#6B7280'
        self.border_color = '#E5E7EB'

        self.configure(bg=self.bg_main)
        self.config_file = Path(__file__).parent / "orcamento_config.json"
        self.count_gerador = self._carregar_contador()

        try:
            self.pdf_service = GeradorPdfService()
        except FileNotFoundError as e:
            messagebox.showerror("Erro Crítico", f"{e}\nA aplicação não pode iniciar sem a pasta 'templates'.")
            self.destroy()
            return

        self.projetos_adicionados = []
        self.total_geral_var = tk.DoubleVar(value=0.0)

        self.canvas = tk.Canvas(self, bg=self.bg_main, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = ttk.Frame(self.canvas, style='Main.TFrame')

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.bind('<Configure>', self._on_canvas_configure)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        self._criar_widgets()

    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def _carregar_contador(self):
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    data = json.load(f)
                    return int(data.get("contador", 0))
            return 0
        except Exception:
            return 0

    def _salvar_contador(self):
        try:
            with open(self.config_file, 'w') as f:
                json.dump({"contador": self.count_gerador}, f)
        except Exception:
            pass

    def _parse_float(self, value_str):
        if not value_str:
            return 0.0
        try:
            return float(value_str.replace(',', '.'))
        except ValueError:
            return 0.0

    def _pegar_data_brasil(self):
        data_brasil = datetime.now(ZoneInfo('America/Sao_Paulo'))
        day = data_brasil.day
        month = data_brasil.month
        year = data_brasil.year
        return f'{day}/{month}/{year}'

    def _gera_numero_orcamento(self):
        data = datetime.now(ZoneInfo('America/Sao_Paulo'))
        proximo_num = self.count_gerador + 1
        return f'{proximo_num:02d}{data.month:02d}{data.year}'

    def _atualizar_tipo_doc(self, event=None):
        tipo = self.combo_tipo_doc.get()
        if tipo == "ORÇAMENTO":
            self.label_orc_num.config(text="Nº Orçamento:")
        else:
            self.label_orc_num.config(text="Nº O.S.:")

    def _toggle_campos_acessorio(self):
        disabled_fg = '#9CA3AF'
        normal_fg = self.text_color

        if self.is_acessorio_var.get():
            self.entry_proj_tipo.config(state='disabled')
            self.entry_proj_larg.config(state='disabled')
            self.entry_proj_alt.config(state='disabled')
            self.entry_proj_esp.config(state='disabled')
            self.entry_proj_m2.config(state='disabled')
            self.entry_proj_vlr_m2.config(state='disabled')

            self.label_tipo.config(foreground=disabled_fg)
            self.label_larg.config(foreground=disabled_fg)
            self.label_alt.config(foreground=disabled_fg)
            self.label_esp.config(foreground=disabled_fg)
            self.label_m2.config(foreground=disabled_fg)
            self.label_vlr_m2.config(foreground=disabled_fg)
        else:
            self.entry_proj_tipo.config(state='normal')
            self.entry_proj_larg.config(state='normal')
            self.entry_proj_alt.config(state='normal')
            self.entry_proj_esp.config(state='normal')
            self.entry_proj_m2.config(state='readonly')
            self.entry_proj_vlr_m2.config(state='normal')

            self.label_tipo.config(foreground=normal_fg)
            self.label_larg.config(foreground=normal_fg)
            self.label_alt.config(foreground=normal_fg)
            self.label_esp.config(foreground=normal_fg)
            self.label_m2.config(foreground=normal_fg)
            self.label_vlr_m2.config(foreground=normal_fg)

    def _atualizar_label_total(self):
        valor = self.total_geral_var.get()
        self.label_total.config(text=f'R$ {valor:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.'))

    def _calcular_m2(self, event=None):
        try:
            if self.is_acessorio_var.get():
                return

            largura = self._parse_float(self.entry_proj_larg.get())
            altura = self._parse_float(self.entry_proj_alt.get())

            if largura > 0 and altura > 0:
                area = largura * altura
                self.entry_proj_m2.config(state='normal')
                self.entry_proj_m2.delete(0, tk.END)
                self.entry_proj_m2.insert(0, f"{area:.4f}")
                self.entry_proj_m2.config(state='readonly')

                vlr_m2 = self._parse_float(self.entry_proj_vlr_m2.get())
                if vlr_m2 > 0:
                    vlr_unit = area * vlr_m2
                    self.entry_proj_vlr.delete(0, tk.END)
                    self.entry_proj_vlr.insert(0, f"{vlr_unit:.2f}")
        except Exception:
            pass

    def _calcular_vlr_unitario_from_m2(self, event=None):
        try:
            if self.is_acessorio_var.get():
                return

            area = self._parse_float(self.entry_proj_m2.get())
            vlr_m2 = self._parse_float(self.entry_proj_vlr_m2.get())

            if area > 0 and vlr_m2 > 0:
                vlr_unit = area * vlr_m2
                self.entry_proj_vlr.delete(0, tk.END)
                self.entry_proj_vlr.insert(0, f"{vlr_unit:.2f}")
        except Exception:
            pass

    def _calcular_vlr_m2_from_unitario(self, event=None):
        try:
            if self.is_acessorio_var.get():
                return

            area = self._parse_float(self.entry_proj_m2.get())
            vlr_unit = self._parse_float(self.entry_proj_vlr.get())

            if area > 0:
                vlr_m2 = vlr_unit / area
                self.entry_proj_vlr_m2.delete(0, tk.END)
                self.entry_proj_vlr_m2.insert(0, f"{vlr_m2:.2f}")
        except Exception:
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
            vlr_unit = self._parse_float(self.entry_proj_vlr.get())

            if is_acessorio:
                tipo = ""
                larg = 0.0
                alt = 0.0
                esp = ""
                area = 0.0
                vlr_m2 = 0.0
            else:
                tipo = self.entry_proj_tipo.get().strip()
                larg = self._parse_float(self.entry_proj_larg.get())
                alt = self._parse_float(self.entry_proj_alt.get())
                esp = self.entry_proj_esp.get().strip()
                area = self._parse_float(self.entry_proj_m2.get())
                if area == 0 and larg > 0 and alt > 0:
                    area = larg * alt
                vlr_m2 = self._parse_float(self.entry_proj_vlr_m2.get())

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

            self.entry_proj_item.delete(0, tk.END)
            self.entry_proj_desc.delete(0, tk.END)
            self.entry_proj_qtd.delete(0, tk.END)
            self.entry_proj_larg.delete(0, tk.END)
            self.entry_proj_alt.delete(0, tk.END)
            self.entry_proj_vlr.delete(0, tk.END)
            self.entry_proj_vlr_m2.delete(0, tk.END)

            self.entry_proj_m2.config(state='normal')
            self.entry_proj_m2.delete(0, tk.END)
            self.entry_proj_m2.config(state='readonly')

            self.is_acessorio_var.set(False)
            self._toggle_campos_acessorio()
            self.entry_proj_item.focus()

        except ValueError:
            messagebox.showerror("Erro de Entrada", "Por favor, insira valores numéricos válidos.")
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
                "tipo_documento": self.combo_tipo_doc.get(),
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

            self.config(cursor="watch")
            self.btn_gerar_pdf.config(state="disabled", text="GERANDO PDF...")
            self.update()

            def processar_pdf():
                sucesso, mensagem = self.pdf_service.gerar_pdf(
                    cliente=cliente,
                    lista_projetos=self.projetos_adicionados,
                    dados_orcamento=dados_orcamento,
                    output_path=filepath
                )
                self.after(0, lambda: self._finalizar_geracao_pdf(sucesso, mensagem))

            threading.Thread(target=processar_pdf, daemon=True).start()

        except Exception as e:
            messagebox.showerror("Erro Fatal", f"Ocorreu um erro inesperado na aplicação:\n{e}")

    def _finalizar_geracao_pdf(self, sucesso, mensagem):
        self.config(cursor="")
        self.btn_gerar_pdf.config(state="normal", text="GERAR PDF")

        if sucesso:
            if messagebox.askyesno("Sucesso", f"PDF gerado com sucesso em:\n{mensagem}\n\nDeseja abrir o ficheiro?"):
                self._abrir_ficheiro(mensagem)
            self.count_gerador += 1
            self._salvar_contador()
            self.entry_orc_num.delete(0, tk.END)
            self.entry_orc_num.insert(0, self._gera_numero_orcamento())
        else:
            messagebox.showerror("Erro na Geração do PDF", f"Ocorreu um erro:\n{mensagem}")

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

    def _criar_widgets(self):
        style = ttk.Style()
        style.theme_use('clam')

        font_main = ('Segoe UI', 10)
        font_bold = ('Segoe UI', 10, 'bold')
        font_title = ('Segoe UI', 12, 'bold')

        style.configure('Main.TFrame', background=self.bg_main)
        style.configure('Card.TLabelframe', background=self.bg_card, relief='solid', borderwidth=1, bordercolor=self.border_color)
        style.configure('Card.TLabelframe.Label', background=self.bg_card, foreground=self.accent, font=font_title)
        style.configure('Card.TFrame', background=self.bg_card)
        style.configure('Card.TLabel', background=self.bg_card, foreground=self.text_color, font=font_main)
        style.configure('Card.TCheckbutton', background=self.bg_card, foreground=self.text_color, font=font_main)
        style.configure('Modern.TEntry', fieldbackground='#F9FAFB', padding=8, relief='flat', borderwidth=1, insertcolor=self.text_color)

        style.configure("Treeview", background="white", fieldbackground="white", foreground=self.text_color, font=('Segoe UI', 9), rowheight=28, borderwidth=0)
        style.configure("Treeview.Heading", font=('Segoe UI', 9, 'bold'), background="#F3F4F6", foreground=self.text_color, relief="flat", padding=5)
        style.map("Treeview", background=[('selected', self.accent)], foreground=[('selected', 'white')])

        main_frame = ttk.Frame(self.scrollable_frame, style='Main.TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)

        header_frame = tk.Frame(main_frame, bg=self.accent, bd=0)
        header_frame.pack(fill=tk.X, pady=(0, 25))

        try:
            base_dir = Path(__file__).parent
            logo_path = base_dir / "logo.jpg"
            if not logo_path.exists():
                logo_path = base_dir / "templates" / "logo.jpg"
            if logo_path.exists():
                logo_img = Image.open(logo_path)
                logo_img.thumbnail((200, 80), Image.Resampling.LANCZOS)
                self.logo_photo = ImageTk.PhotoImage(logo_img)
                logo_label = tk.Label(header_frame, image=self.logo_photo, bg=self.accent)
                logo_label.pack(side=tk.LEFT, padx=25, pady=15)
        except Exception:
            pass

        tk.Label(header_frame, text="Elegância e Estilo na Sua Obra", font=("Segoe UI", 10, "italic"), bg=self.accent, fg='white').pack(side=tk.RIGHT, padx=25, pady=20)

        title_container = tk.Frame(header_frame, bg=self.accent)
        title_container.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        tk.Label(title_container, text="GERADOR DE ORÇAMENTOS", font=("Segoe UI", 20, "bold"), bg=self.accent, fg='white').pack(anchor='center', pady=(15, 0))
        tk.Label(title_container, text="RECIFE GLASS", font=("Segoe UI", 16), bg=self.accent, fg='#E0E7FF').pack(anchor='center')

        frame_orcamento = ttk.LabelFrame(main_frame, text="📋 Dados do Documento", style='Card.TLabelframe')
        frame_orcamento.pack(fill=tk.X, pady=10)
        inner_orc = ttk.Frame(frame_orcamento, style='Card.TFrame')
        inner_orc.pack(fill=tk.X, padx=20, pady=20)

        ttk.Label(inner_orc, text="Tipo Documento:", style='Card.TLabel').grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)
        self.combo_tipo_doc = ttk.Combobox(inner_orc, values=["ORÇAMENTO", "ORDEM DE SERVIÇO"], state="readonly", font=font_main, width=22)
        self.combo_tipo_doc.grid(row=0, column=1, padx=10, pady=10, sticky=tk.W)
        self.combo_tipo_doc.current(0)
        self.combo_tipo_doc.bind("<<ComboboxSelected>>", self._atualizar_tipo_doc)

        self.label_orc_num = ttk.Label(inner_orc, text="Nº Orçamento:", style='Card.TLabel')
        self.label_orc_num.grid(row=1, column=0, padx=10, pady=10, sticky=tk.W)
        self.entry_orc_num = ttk.Entry(inner_orc, width=25, style='Modern.TEntry')
        self.entry_orc_num.grid(row=1, column=1, padx=10, pady=10, sticky=tk.W)
        self.entry_orc_num.insert(0, f"{self._gera_numero_orcamento()}")

        ttk.Label(inner_orc, text="Data:", style='Card.TLabel').grid(row=1, column=2, padx=10, pady=10, sticky=tk.W)
        self.entry_orc_data = ttk.Entry(inner_orc, width=20, style='Modern.TEntry')
        self.entry_orc_data.grid(row=1, column=3, padx=10, pady=10, sticky=tk.W)
        self.entry_orc_data.insert(0, f"{self._pegar_data_brasil()}")

        ttk.Label(inner_orc, text="Validade:", style='Card.TLabel').grid(row=1, column=4, padx=10, pady=10, sticky=tk.W)
        self.entry_orc_validade = ttk.Entry(inner_orc, width=20, style='Modern.TEntry')
        self.entry_orc_validade.grid(row=1, column=5, padx=10, pady=10, sticky=tk.W)
        self.entry_orc_validade.insert(0, "10 DIAS")

        frame_cliente = ttk.LabelFrame(main_frame, text="👤 Dados do Cliente", style='Card.TLabelframe')
        frame_cliente.pack(fill=tk.X, pady=10)
        inner_cliente = ttk.Frame(frame_cliente, style='Card.TFrame')
        inner_cliente.pack(fill=tk.X, padx=20, pady=20)

        ttk.Label(inner_cliente, text="Nome:", style='Card.TLabel').grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)
        self.entry_cliente_nome = ttk.Entry(inner_cliente, width=45, style='Modern.TEntry')
        self.entry_cliente_nome.grid(row=0, column=1, padx=10, pady=10, sticky=tk.W)
        self.entry_cliente_nome.insert(0, "Nome")

        ttk.Label(inner_cliente, text="Contato:", style='Card.TLabel').grid(row=0, column=2, padx=10, pady=10, sticky=tk.W)
        self.entry_cliente_contato = ttk.Entry(inner_cliente, width=25, style='Modern.TEntry')
        self.entry_cliente_contato.grid(row=0, column=3, padx=10, pady=10, sticky=tk.W)
        self.entry_cliente_contato.insert(0, "Numero aqui")

        ttk.Label(inner_cliente, text="Endereço:", style='Card.TLabel').grid(row=1, column=0, padx=10, pady=10, sticky=tk.W)
        self.entry_cliente_endereco = ttk.Entry(inner_cliente, width=45, style='Modern.TEntry')
        self.entry_cliente_endereco.grid(row=1, column=1, padx=10, pady=10, sticky=tk.W)
        self.entry_cliente_endereco.insert(0, "(Endereço Aqui)")

        ttk.Label(inner_cliente, text="E-mail:", style='Card.TLabel').grid(row=1, column=2, padx=10, pady=10, sticky=tk.W)
        self.entry_cliente_email = ttk.Entry(inner_cliente, width=25, style='Modern.TEntry')
        self.entry_cliente_email.grid(row=1, column=3, padx=10, pady=10, sticky=tk.W)

        frame_projeto = ttk.LabelFrame(main_frame, text="➕ Adicionar Item ao Projeto", style='Card.TLabelframe')
        frame_projeto.pack(fill=tk.X, pady=10)
        inner_proj = ttk.Frame(frame_projeto, style='Card.TFrame')
        inner_proj.pack(fill=tk.X, padx=20, pady=20)

        ttk.Label(inner_proj, text="Item Nº:", style='Card.TLabel').grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)
        self.entry_proj_item = ttk.Entry(inner_proj, width=10, style='Modern.TEntry')
        self.entry_proj_item.grid(row=0, column=1, padx=10, pady=10, sticky=tk.W)

        ttk.Label(inner_proj, text="Descrição:", style='Card.TLabel').grid(row=0, column=2, padx=10, pady=10, sticky=tk.W)
        self.entry_proj_desc = ttk.Entry(inner_proj, width=45, style='Modern.TEntry')
        self.entry_proj_desc.grid(row=0, column=3, columnspan=2, padx=10, pady=10, sticky=tk.W)

        self.is_acessorio_var = tk.BooleanVar(value=False)
        self.check_acessorio = ttk.Checkbutton(inner_proj, text="✓ É Acessório",
                                                variable=self.is_acessorio_var,
                                                command=self._toggle_campos_acessorio,
                                                style='Card.TCheckbutton')
        self.check_acessorio.grid(row=0, column=5, padx=10, pady=10, sticky=tk.E)

        self.label_tipo = ttk.Label(inner_proj, text="Tipo Vidro:", style='Card.TLabel')
        self.label_tipo.grid(row=1, column=0, padx=10, pady=10, sticky=tk.W)
        self.entry_proj_tipo = ttk.Entry(inner_proj, width=45, style='Modern.TEntry')
        self.entry_proj_tipo.grid(row=1, column=1, columnspan=3, padx=10, pady=10, sticky=tk.W)
        self.entry_proj_tipo.insert(0, "(VIDRO INCOLOR)")

        self.label_esp = ttk.Label(inner_proj, text="Espessura:", style='Card.TLabel')
        self.label_esp.grid(row=1, column=4, padx=10, pady=10, sticky=tk.W)
        self.entry_proj_esp = ttk.Entry(inner_proj, width=15, style='Modern.TEntry')
        self.entry_proj_esp.grid(row=1, column=5, padx=10, pady=10, sticky=tk.W)

        ttk.Label(inner_proj, text="Qtd:", style='Card.TLabel').grid(row=2, column=0, padx=10, pady=10, sticky=tk.W)
        self.entry_proj_qtd = ttk.Entry(inner_proj, width=10, style='Modern.TEntry')
        self.entry_proj_qtd.grid(row=2, column=1, padx=10, pady=10, sticky=tk.W)

        self.label_larg = ttk.Label(inner_proj, text="Largura:", style='Card.TLabel')
        self.label_larg.grid(row=2, column=2, padx=10, pady=10, sticky=tk.W)
        self.entry_proj_larg = ttk.Entry(inner_proj, width=15, style='Modern.TEntry')
        self.entry_proj_larg.grid(row=2, column=3, padx=10, pady=10, sticky=tk.W)

        self.label_alt = ttk.Label(inner_proj, text="Altura:", style='Card.TLabel')
        self.label_alt.grid(row=2, column=4, padx=10, pady=10, sticky=tk.W)
        self.entry_proj_alt = ttk.Entry(inner_proj, width=15, style='Modern.TEntry')
        self.entry_proj_alt.grid(row=2, column=5, padx=10, pady=10, sticky=tk.W)

        self.entry_proj_larg.bind('<KeyRelease>', self._calcular_m2)
        self.entry_proj_alt.bind('<KeyRelease>', self._calcular_m2)

        self.label_m2 = ttk.Label(inner_proj, text="m²:", style='Card.TLabel')
        self.label_m2.grid(row=3, column=0, padx=10, pady=10, sticky=tk.W)
        self.entry_proj_m2 = ttk.Entry(inner_proj, width=10, state='readonly', style='Modern.TEntry')
        self.entry_proj_m2.grid(row=3, column=1, padx=10, pady=10, sticky=tk.W)

        self.label_vlr_m2 = ttk.Label(inner_proj, text="Valor por m²:", style='Card.TLabel')
        self.label_vlr_m2.grid(row=3, column=2, padx=10, pady=10, sticky=tk.W)
        self.entry_proj_vlr_m2 = ttk.Entry(inner_proj, width=18, style='Modern.TEntry')
        self.entry_proj_vlr_m2.grid(row=3, column=3, padx=10, pady=10, sticky=tk.W)
        self.entry_proj_vlr_m2.bind('<KeyRelease>', self._calcular_vlr_unitario_from_m2)

        ttk.Label(inner_proj, text="Vlr. Unitário:", style='Card.TLabel').grid(row=3, column=4, padx=10, pady=10, sticky=tk.W)
        self.entry_proj_vlr = ttk.Entry(inner_proj, width=18, style='Modern.TEntry')
        self.entry_proj_vlr.grid(row=3, column=5, padx=10, pady=10, sticky=tk.W)
        self.entry_proj_vlr.bind('<KeyRelease>', self._calcular_vlr_m2_from_unitario)

        btn_adicionar = tk.Button(inner_proj, text="Adicionar Projeto", command=self._adicionar_projeto, bg='#22C55E', fg='white', font=("Segoe UI", 11, "bold"), relief='flat', cursor='hand2', pady=10)
        btn_adicionar.grid(row=4, column=0, columnspan=6, padx=10, pady=20, sticky="ew")

        frame_tabela = ttk.LabelFrame(main_frame, text="📊 Itens Adicionados", style='Card.TLabelframe')
        frame_tabela.pack(fill=tk.BOTH, expand=True, pady=10)
        inner_tabela = ttk.Frame(frame_tabela, style='Card.TFrame')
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

        for col in cols: self.tabela_projetos.column(col, width=80, anchor=tk.CENTER)
        self.tabela_projetos.column("desc", width=200, anchor=tk.W)
        self.tabela_projetos.column("tipo", width=150, anchor=tk.W)

        self.tabela_projetos.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_tabela = ttk.Scrollbar(inner_tabela, orient=tk.VERTICAL, command=self.tabela_projetos.yview)
        self.tabela_projetos.configure(yscroll=scrollbar_tabela.set)
        scrollbar_tabela.pack(side=tk.RIGHT, fill=tk.Y)

        btn_remover = tk.Button(frame_tabela, text="Remover Item Selecionado", command=self._remover_projeto, bg='#EF4444', fg='white', font=("Segoe UI", 10, "bold"), relief='flat', cursor='hand2', pady=8, padx=20)
        btn_remover.pack(pady=15)

        frame_rodape = ttk.LabelFrame(main_frame, text="📝 Informações Finais", style='Card.TLabelframe')
        frame_rodape.pack(fill=tk.X, pady=10)
        inner_rodape = ttk.Frame(frame_rodape, style='Card.TFrame')
        inner_rodape.pack(anchor='center', padx=20, pady=20)

        ttk.Label(inner_rodape, text="Observação:", style='Card.TLabel').grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)
        self.entry_obs = ttk.Entry(inner_rodape, width=90, style='Modern.TEntry')
        self.entry_obs.grid(row=0, column=1, columnspan=2, padx=10, pady=10, sticky=tk.W)
        self.entry_obs.insert(0, "Prazo para Conclusão de Obra á combinar.")

        total_frame = tk.Frame(inner_rodape, bg=self.accent, bd=0)
        total_frame.grid(row=1, column=0, columnspan=3, pady=25, sticky="ew")
        tk.Label(total_frame, text="TOTAL GERAL:", font=("Segoe UI", 16, "bold"), bg=self.accent, fg='white').pack(side=tk.LEFT, padx=30, pady=15)
        self.label_total = tk.Label(total_frame, text="R$ 0,00", font=("Segoe UI", 20, "bold"), bg=self.accent, fg='#FEF3C7')
        self.label_total.pack(side=tk.RIGHT, padx=30, pady=15)
        self._atualizar_label_total()

        self.btn_gerar_pdf = tk.Button(main_frame, text="GERAR PDF", command=self._gerar_pdf, bg='#F97316', fg='white', font=("Segoe UI", 16, "bold"), relief='flat', cursor='hand2', pady=15, width=30)
        self.btn_gerar_pdf.pack(pady=30)

        # Configura rolagem para todos os widgets
        self._bind_mousewheel_recursive(self.scrollable_frame)

    def _bind_mousewheel_recursive(self, widget):
        # Não aplica em combobox e treeview para não conflitar com a rolagem interna deles
        if widget.winfo_class() not in ('TCombobox', 'Treeview'):
            widget.bind("<MouseWheel>", self._on_mousewheel, add='+')

        for child in widget.winfo_children():
            self._bind_mousewheel_recursive(child)
