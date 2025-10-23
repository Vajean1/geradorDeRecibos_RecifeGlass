# Ficheiro: gui.py

"""
Define a classe AppGUI, a janela principal da aplicação (View).
Construída com Tkinter.
Responsável por:
1. Coletar os inputs do utilizador.
2. Manter uma lista interna de projetos adicionados.
3. Chamar o GeradorPdfService quando o botão é clicado.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import sys

from models import Cliente, ProjetoItem
from pdf_service import GeradorPdfService

class AppGUI(tk.Tk):
    """Classe principal da aplicação, herda de tk.Tk (a janela)."""
    
    def __init__(self):
        super().__init__()
        
        self.title("Gerador de Orçamentos - Recife Glass v1.0")
        self.geometry("1000x750")
        
        # Instancia o serviço de PDF
        try:
            self.pdf_service = GeradorPdfService()
        except FileNotFoundError as e:
            messagebox.showerror("Erro Crítico", f"{e}\nA aplicação não pode iniciar sem a pasta 'templates'.")
            self.destroy()
            return
        
        # Lista para armazenar os objetos ProjetoItem
        self.projetos_adicionados = []
        
        # Variável para o Total Geral
        self.total_geral_var = tk.DoubleVar(value=0.0)
        
        # Chama o método que constrói a interface
        self._criar_widgets()

    def _criar_widgets(self):
        """Cria e organiza todos os widgets na janela."""
        
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # --- 1. Dados do Orçamento ---
        frame_orcamento = ttk.LabelFrame(main_frame, text="Dados Gerais do Orçamento")
        frame_orcamento.pack(fill=tk.X, expand=True, pady=5)
        
        ttk.Label(frame_orcamento, text="Nº Orçamento:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_orc_num = ttk.Entry(frame_orcamento, width=20)
        self.entry_orc_num.grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)
        self.entry_orc_num.insert(0, "23248442025")

        ttk.Label(frame_orcamento, text="Data Orçamento:").grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        self.entry_orc_data = ttk.Entry(frame_orcamento, width=20)
        self.entry_orc_data.grid(row=0, column=3, padx=5, pady=5, sticky=tk.W)
        self.entry_orc_data.insert(0, "20/10/2025")

        ttk.Label(frame_orcamento, text="Validade:").grid(row=0, column=4, padx=5, pady=5, sticky=tk.W)
        self.entry_orc_validade = ttk.Entry(frame_orcamento, width=20)
        self.entry_orc_validade.grid(row=0, column=5, padx=5, pady=5, sticky=tk.W)
        self.entry_orc_validade.insert(0, "10 DIAS")
        
        # --- 2. Dados do Cliente ---
        frame_cliente = ttk.LabelFrame(main_frame, text="Dados do Cliente")
        frame_cliente.pack(fill=tk.X, expand=True, pady=5)
        
        ttk.Label(frame_cliente, text="Nome:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_cliente_nome = ttk.Entry(frame_cliente, width=40)
        self.entry_cliente_nome.grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)
        self.entry_cliente_nome.insert(0, "CLAUDIA")

        ttk.Label(frame_cliente, text="Endereço:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_cliente_endereco = ttk.Entry(frame_cliente, width=40)
        self.entry_cliente_endereco.grid(row=1, column=1, padx=5, pady=5, sticky=tk.W)
        self.entry_cliente_endereco.insert(0, "(JABOATÃO)")

        ttk.Label(frame_cliente, text="Contato:").grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        self.entry_cliente_contato = ttk.Entry(frame_cliente, width=20)
        self.entry_cliente_contato.grid(row=0, column=3, padx=5, pady=5, sticky=tk.W)
        self.entry_cliente_contato.insert(0, "81 98892-7504")

        ttk.Label(frame_cliente, text="E-mail:").grid(row=1, column=2, padx=5, pady=5, sticky=tk.W)
        self.entry_cliente_email = ttk.Entry(frame_cliente, width=20)
        self.entry_cliente_email.grid(row=1, column=3, padx=5, pady=5, sticky=tk.W)

        # --- 3. Adicionar Projeto ---
        frame_projeto = ttk.LabelFrame(main_frame, text="Adicionar Item ao Projeto")
        frame_projeto.pack(fill=tk.X, expand=True, pady=10)
        
        # Linha 1
        ttk.Label(frame_projeto, text="Item Nº:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_item = ttk.Entry(frame_projeto, width=8)
        self.entry_proj_item.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(frame_projeto, text="Descrição:").grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_desc = ttk.Entry(frame_projeto, width=35)
        self.entry_proj_desc.grid(row=0, column=3, padx=5, pady=5, columnspan=3)

        # Linha 2
        ttk.Label(frame_projeto, text="Tipo Vidro:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_tipo = ttk.Entry(frame_projeto, width=30)
        self.entry_proj_tipo.grid(row=1, column=1, padx=5, pady=5, columnspan=3, sticky=tk.W)
        self.entry_proj_tipo.insert(0, "(VIDRO INCOLOR)")

        # Linha 3
        ttk.Label(frame_projeto, text="Qtd:").grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_qtd = ttk.Entry(frame_projeto, width=8)
        self.entry_proj_qtd.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(frame_projeto, text="Largura:").grid(row=2, column=2, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_larg = ttk.Entry(frame_projeto, width=10)
        self.entry_proj_larg.grid(row=2, column=3, padx=5, pady=5, sticky=tk.W)

        ttk.Label(frame_projeto, text="Altura:").grid(row=2, column=4, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_alt = ttk.Entry(frame_projeto, width=10)
        self.entry_proj_alt.grid(row=2, column=5, padx=5, pady=5, sticky=tk.W)

        # Linha 4
        ttk.Label(frame_projeto, text="Espessura:").grid(row=3, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_esp = ttk.Entry(frame_projeto, width=10)
        self.entry_proj_esp.grid(row=3, column=1, padx=5, pady=5)
        self.entry_proj_esp.insert(0, "8MM")

        ttk.Label(frame_projeto, text="Vlr. Unitário:").grid(row=3, column=2, padx=5, pady=5, sticky=tk.W)
        self.entry_proj_vlr = ttk.Entry(frame_projeto, width=15)
        self.entry_proj_vlr.grid(row=3, column=3, padx=5, pady=5, sticky=tk.W)
        
        # Botão para adicionar
        btn_adicionar = ttk.Button(frame_projeto, text="➕ Adicionar Projeto", command=self._adicionar_projeto)
        btn_adicionar.grid(row=3, column=5, padx=10, pady=10, sticky=tk.E)

        # --- 4. Tabela de Projetos Adicionados ---
        frame_tabela = ttk.Frame(main_frame)
        frame_tabela.pack(fill=tk.BOTH, expand=True, pady=5)
        
        cols = ("item", "desc", "tipo", "qtd", "largura", "altura", "esp", "vlr_unit", "vlr_total")
        self.tabela_projetos = ttk.Treeview(frame_tabela, columns=cols, show="headings", height=8)
        
        # Configurar colunas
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
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(frame_tabela, orient=tk.VERTICAL, command=self.tabela_projetos.yview)
        self.tabela_projetos.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Botão para remover item selecionado
        btn_remover = ttk.Button(frame_tabela, text="🗑️ Remover Item Selecionado", command=self._remover_projeto)
        btn_remover.pack(pady=5)

        # --- 5. Rodapé (Observação e Total) ---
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

        # --- 6. Botão de Ação Principal ---
        btn_gerar_pdf = ttk.Button(main_frame, text="📄 GERAR PDF", command=self._gerar_pdf)
        btn_gerar_pdf.pack(pady=15, ipady=10, ipadx=20)

    # --- Métodos de Ação (Handlers) ---

    def _atualizar_label_total(self):
        """Formata o valor do total_geral_var para R$ 1.234,50"""
        valor = self.total_geral_var.get()
        self.label_total.config(text=f'R$ {valor:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.'))

    def _adicionar_projeto(self):
        """Handler para o botão 'Adicionar Projeto'."""
        try:
            # 1. Coletar dados
            item = self.entry_proj_item.get().strip()
            desc = self.entry_proj_desc.get().strip()
            tipo = self.entry_proj_tipo.get().strip()
            esp = self.entry_proj_esp.get().strip()
            
            # Validação
            if not item or not desc or not self.entry_proj_qtd.get() or not self.entry_proj_vlr.get():
                messagebox.showwarning("Campos em Falta", "Item, Descrição, Qtd e Vlr. Unitário são obrigatórios.")
                return

            # 2. Converter dados numéricos
            qtd = int(self.entry_proj_qtd.get())
            larg = float(self.entry_proj_larg.get() or 0)
            alt = float(self.entry_proj_alt.get() or 0)
            vlr_unit = float(self.entry_proj_vlr.get())
            
            # 3. Criar objeto ProjetoItem
            novo_projeto = ProjetoItem(
                item=item, descricao=desc, tipo_vidro=tipo,
                quantidade=qtd, largura=larg, altura=alt,
                espessura=esp, valor_unitario=vlr_unit
            )
            
            # 4. Adicionar à lista
            self.projetos_adicionados.append(novo_projeto)
            
            # 5. Adicionar à Tabela
            self.tabela_projetos.insert("", tk.END, values=(
                novo_projeto.item,
                novo_projeto.descricao,
                novo_projeto.tipo_vidro,
                novo_projeto.quantidade,
                novo_projeto.largura,
                novo_projeto.altura,
                novo_projeto.espessura,
                f"{novo_projeto.valor_unitario:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                f"{novo_projeto.valor_total:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
            ))
            
            # 6. Atualizar Total
            novo_total_geral = self.total_geral_var.get() + novo_projeto.valor_total
            self.total_geral_var.set(novo_total_geral)
            self._atualizar_label_total()
            
            # 7. Limpar campos
            self.entry_proj_item.delete(0, tk.END)
            self.entry_proj_desc.delete(0, tk.END)
            # Mantém tipo de vidro para facilitar
            self.entry_proj_qtd.delete(0, tk.END)
            self.entry_proj_larg.delete(0, tk.END)
            self.entry_proj_alt.delete(0, tk.END)
            # Mantém espessura
            self.entry_proj_vlr.delete(0, tk.END)
            
            # Foca no campo Item para próxima entrada
            self.entry_proj_item.focus()

        except ValueError:
            messagebox.showerror("Erro de Entrada", "Por favor, insira valores numéricos válidos (use PONTO para decimais).")
        except Exception as e:
            messagebox.showerror("Erro", f"Ocorreu um erro: {e}")

    def _remover_projeto(self):
        """Remove o item selecionado da tabela e da lista."""
        selecionado = self.tabela_projetos.selection()
        if not selecionado:
            messagebox.showwarning("Nenhum Item Selecionado", "Por favor, selecione um item para remover.")
            return
        
        # Pega o índice do item selecionado
        index = self.tabela_projetos.index(selecionado[0])
        
        # Remove da lista de projetos
        projeto_removido = self.projetos_adicionados.pop(index)
        
        # Atualiza o total
        novo_total = self.total_geral_var.get() - projeto_removido.valor_total
        self.total_geral_var.set(novo_total)
        self._atualizar_label_total()
        
        # Remove da tabela
        self.tabela_projetos.delete(selecionado)

    def _gerar_pdf(self):
        """Handler para o botão 'GERAR PDF'."""
        
        if not self.projetos_adicionados:
            messagebox.showwarning("Atenção", "Adicione pelo menos um projeto antes de gerar o PDF.")
            return

        try:
            # 2. Coletar dados do Cliente
            cliente = Cliente(
                nome=self.entry_cliente_nome.get(),
                endereco=self.entry_cliente_endereco.get(),
                contato=self.entry_cliente_contato.get(),
                email=self.entry_cliente_email.get()
            )
            
            # 3. Coletar dados do Orçamento
            dados_orcamento = {
                "orcamento_num": self.entry_orc_num.get(),
                "data_orcamento": self.entry_orc_data.get(),
                "validade_orcamento": self.entry_orc_validade.get(),
                "observacao": self.entry_obs.get()
            }
            
            # 4. Pedir onde salvar
            filepath = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF Documents", "*.pdf"), ("All Files", "*.*")],
                title="Salvar Orçamento PDF Como...",
                initialfile=f"Orcamento_{cliente.nome.replace(' ', '_')}.pdf"
            )
            
            if not filepath:
                messagebox.showinfo("Cancelado", "Geração de PDF cancelada.")
                return

            # 5. Chamar o serviço de PDF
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
        """Tenta abrir o ficheiro PDF gerado no visualizador padrão do S.O."""
        try:
            if sys.platform == "win32":
                os.startfile(filepath)
            elif sys.platform == "darwin": # macOS
                os.system(f'open "{filepath}"')
            else: # Linux
                os.system(f'xdg-open "{filepath}"')
        except Exception as e:
            messagebox.showwarning("Abrir Ficheiro", f"Não foi possível abrir o ficheiro automaticamente.\nErro: {e}")