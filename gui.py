import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import sys
from models import Cliente, ProjetoItem
from pdf_service import GeradorPdfService
from datetime import date
from datetime import datetime
from zoneinfo import ZoneInfo

class AppGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Gerador de Orçamentos - Recife Glass v1.0")
        self.geometry("1000x800")

        try:
            self.pdf_service = GeradorPdfService()
        except FileNotFoundError as e:
            messagebox.showerror("Erro Crítico", f"{e}\nA aplicação não pode iniciar sem a pasta 'templates'.")
            self.destroy()
            return

        self.projetos_adicionados = []
        self.total_geral_var = tk.DoubleVar(value=0.0)
        self._criar_widgets()

    def _gera_numero_orcamento(self):
        pass

    def _pegar_data_brasil(self):
        day = datetime.now(ZoneInfo('America/Sao_Paulo')).day

    def _criar_widgets(self):
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        frame_orcamento = ttk.LabelFrame(main_frame, text="Dados Gerais do Orçamento")
        frame_orcamento.pack(fill=tk.X, expand=True, pady=5)

        ttk.Label(frame_orcamento, text="Nº Orçamento:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_orc_num = ttk.Entry(frame_orcamento, width=20)
        self.entry_orc_num.grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)
        self.entry_orc_num.insert(0, "23248442025")

        ttk.Label(frame_orcamento, text="Data Orçamento:").grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        self.entry_orc_data = ttk.Entry(frame_orcamento, width=20)
        self.entry_orc_data.grid(row=0, column=3, padx=5, pady=5, sticky=tk.W)
        self.entry_orc_data.insert(0, f"{str(date.today()).replace('-', '/')}")

        ttk.Label(frame_orcamento, text="Validade:").grid(row=0, column=4, padx=5, pady=5, sticky=tk.W)
        self.entry_orc_validade = ttk.Entry(frame_orcamento, width=20)
        self.entry_orc_validade.grid(row=0, column=5, padx=5, pady=5, sticky=tk.W)
        self.entry_orc_validade.insert(0, "10 DIAS")

        frame_cliente = ttk.LabelFrame(main_frame, text="Dados do Cliente")
        frame_cliente.pack(fill=tk.X, expand=True, pady=5)

        ttk.Label(frame_cliente, text="Nome:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_cliente_nome = ttk.Entry(frame_cliente, width=40)
        self.entry_cliente_nome.grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)
        self.entry_cliente_nome.insert(0, "Nome")

        ttk.Label(frame_cliente, text="Endereço:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_cliente_endereco = ttk.Entry(frame_cliente, width=40)
        self.entry_cliente_endereco.grid(row=1, column=1, padx=5, pady=5, sticky=tk.W)
        self.entry_cliente_endereco.insert(0, "(Endereço Aqui)")

        ttk.Label(frame_cliente, text="Contato:").grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        self.entry_cliente_contato = ttk.Entry(frame_cliente, width=20)
        self.entry_cliente_contato.grid(row=0, column=3, padx=5, pady=5, sticky=tk.W)
        self.entry_cliente_contato.insert(0, "Numero aqui")

        ttk.Label(frame_cliente, text="E-mail:").grid(row=1, column=2, padx=5, pady=5, sticky=tk.W)
        self.entry_cliente_email = ttk.Entry(frame_cliente, width=20)
        self.entry_cliente_email.grid(row=1, column=3, padx=5, pady=5, sticky=tk.W)

        frame_projeto = ttk.LabelFrame(main_frame, text="Adicionar Item ao Projeto")
        frame_projeto.pack(fill=tk.X, expand=True, pady=10)

        ttk.Label(frame_projeto, text="Item Nº:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_item = ttk.Entry(frame_projeto, width=8)
        self.entry_proj_item.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(frame_projeto, text="Descrição:").grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_desc = ttk.Entry(frame_projeto, width=30)
        self.entry_proj_desc.grid(row=0, column=3, padx=5, pady=5, columnspan=2)

        self.is_acessorio_var = tk.BooleanVar(value=False)
        self.check_acessorio = ttk.Checkbutton(frame_projeto, text="✓ É Acessório", 
                                               variable=self.is_acessorio_var,
                                               command=self._toggle_campos_acessorio)
        self.check_acessorio.grid(row=0, column=5, padx=10, pady=5, sticky=tk.W)

        self.label_tipo = ttk.Label(frame_projeto, text="Tipo Vidro:")
        self.label_tipo.grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_tipo = ttk.Entry(frame_projeto, width=30)
        self.entry_proj_tipo.grid(row=1, column=1, padx=5, pady=5, columnspan=3, sticky=tk.W)
        self.entry_proj_tipo.insert(0, "(VIDRO INCOLOR)")

        ttk.Label(frame_projeto, text="Qtd:").grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_qtd = ttk.Entry(frame_projeto, width=8)
        self.entry_proj_qtd.grid(row=2, column=1, padx=5, pady=5)

        self.label_larg = ttk.Label(frame_projeto, text="Largura:")
        self.label_larg.grid(row=2, column=2, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_larg = ttk.Entry(frame_projeto, width=10)
        self.entry_proj_larg.grid(row=2, column=3, padx=5, pady=5, sticky=tk.W)

        self.label_alt = ttk.Label(frame_projeto, text="Altura:")
        self.label_alt.grid(row=2, column=4, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_alt = ttk.Entry(frame_projeto, width=10)
        self.entry_proj_alt.grid(row=2, column=5, padx=5, pady=5, sticky=tk.W)

        self.label_esp = ttk.Label(frame_projeto, text="Espessura:")
        self.label_esp.grid(row=3, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_esp = ttk.Entry(frame_projeto, width=10)
        self.entry_proj_esp.grid(row=3, column=1, padx=5, pady=5)
        self.entry_proj_esp.insert(0, "8MM")

        ttk.Label(frame_projeto, text="Vlr. Unitário:").grid(row=3, column=2, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_vlr = ttk.Entry(frame_projeto, width=15)
        self.entry_proj_vlr.grid(row=3, column=3, padx=5, pady=5, sticky=tk.W)

        btn_adicionar = ttk.Button(frame_projeto, text="➕ Adicionar Projeto", command=self._adicionar_projeto)
        btn_adicionar.grid(row=3, column=5, padx=10, pady=10, sticky=tk.E)

        frame_tabela = ttk.Frame(main_frame)
        frame_tabela.pack(fill=tk.BOTH, expand=True, pady=5)

        cols = ("item", "desc", "tipo", "qtd", "largura", "altura", "esp", "vlr_unit", "vlr_total")
        self.tabela_projetos = ttk.Treeview(frame_tabela, columns=cols, show="headings", height=8)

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

        scrollbar = ttk.Scrollbar(frame_tabela, orient=tk.VERTICAL, command=self.tabela_projetos.yview)
        self.tabela_projetos.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        btn_remover = ttk.Button(frame_tabela, text="Remover Item Selecionado", command=self._remover_projeto)
        btn_remover.pack(pady=5)

        frame_rodape = ttk.Frame(main_frame)
        frame_rodape.pack(fill=tk.X, expand=True, pady=10)

        ttk.Label(frame_rodape, text="Observação:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_obs = ttk.Entry(frame_rodape, width=80)
        self.entry_obs.grid(row=0, column=1, columnspan=2, padx=5, pady=5, sticky=tk.W)
        self.entry_obs.insert(0, "Prazo para Conclusão de Obra á combinar.")

        ttk.Label(frame_rodape, text="TOTAL GERAL:", font=("Arial", 14, "bold")).grid(row=1, column=1, padx=5, pady=10, sticky=tk.E)
        self.label_total = ttk.Label(frame_rodape, text="R$ 0,00", font=("Arial", 14, "bold"), foreground="green")
        self.label_total.grid(row=1, column=2, padx=5, pady=10, sticky=tk.W)
        self._atualizar_label_total()

        btn_gerar_pdf = ttk.Button(main_frame, text="GERAR PDF", command=self._gerar_pdf)
        btn_gerar_pdf.pack(pady=10, ipady=10, ipadx=10)

    def _toggle_campos_acessorio(self):
        if self.is_acessorio_var.get():
            self.entry_proj_tipo.config(state='disabled')
            self.entry_proj_larg.config(state='disabled')
            self.entry_proj_alt.config(state='disabled')
            self.entry_proj_esp.config(state='disabled')
            self.label_tipo.config(foreground='gray')
            self.label_larg.config(foreground='gray')
            self.label_alt.config(foreground='gray')
            self.label_esp.config(foreground='gray')
        else:
            self.entry_proj_tipo.config(state='normal')
            self.entry_proj_larg.config(state='normal')
            self.entry_proj_alt.config(state='normal')
            self.entry_proj_esp.config(state='normal')
            self.label_tipo.config(foreground='black')
            self.label_larg.config(foreground='black')
            self.label_alt.config(foreground='black')
            self.label_esp.config(foreground='black')

    def _atualizar_label_total(self):
        valor = self.total_geral_var.get()
        self.label_total.config(text=f'R$ {valor:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.'))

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
            else:
                tipo = self.entry_proj_tipo.get().strip()
                larg = float(self.entry_proj_larg.get() or 0)
                alt = float(self.entry_proj_alt.get() or 0)
                esp = self.entry_proj_esp.get().strip()

            novo_projeto = ProjetoItem(
                item=item, descricao=desc, tipo_vidro=tipo,
                quantidade=qtd, largura=larg, altura=alt,
                espessura=esp, valor_unitario=vlr_unit,
                is_acessorio=is_acessorio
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

if __name__ == "__main__":
    app = AppGUI()
    app.mainloop()
