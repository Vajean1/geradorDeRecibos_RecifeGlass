# Ficheiro: pdf_service.py

"""
Define a classe GeradorPdfService, responsável por:
1. Carregar o template HTML (Jinja2)
2. Injetar os dados nos placeholders
3. Converter o HTML final para PDF (WeasyPrint)
"""

import os
from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML, CSS
from pathlib import Path

# Importa as classes de modelo
from models import Cliente, ProjetoItem

class GeradorPdfService:
    
    def __init__(self):
        # --- Lógica de Caminhos Corrigida ---
        
        # 1. Encontra o diretório base (onde este ficheiro 'pdf_service.py' está)
        base_dir = Path(__file__).resolve().parent
        
        # 2. Aponta para a pasta 'templates' (que deve estar no mesmo nível)
        templates_dir = base_dir / "templates"
        
        # 3. Verifica se a pasta existe
        if not templates_dir.is_dir():
            print(f"ERRO CRÍTICO: A pasta 'templates' não foi encontrada em: {templates_dir}")
            print("Verifique se a pasta 'templates' existe no mesmo diretório dos seus ficheiros .py")
            raise FileNotFoundError(f"Pasta 'templates' não encontrada em {templates_dir}")
            
        # 4. Configura o Jinja2
        self.template_loader = FileSystemLoader(searchpath=str(templates_dir))
        self.template_env = Environment(loader=self.template_loader)
        
        # 5. Define o nome do template
        self.template_file = "recibo_template.html"
        
        # 6. Define o 'base_url' para o WeasyPrint (Obrigatório para o CSS/Imagens)
        self.base_url = templates_dir.as_uri()
        
        # 7. Define o caminho para o logo
        logo_path = templates_dir / 'logo.jpg'
        if not logo_path.is_file():
            print(f"AVISO: Ficheiro 'logo.jpg' não encontrado em: {logo_path}")
            self.logo_path_uri = ""
        else:
            self.logo_path_uri = logo_path.as_uri()
        
        # 8. NOVO: Verifica e carrega o CSS
        css_path = templates_dir / 'recibo_style.css'
        if not css_path.is_file():
            print(f"AVISO: Ficheiro 'recibo_style.css' não encontrado em: {css_path}")
            self.css_path = None
        else:
            self.css_path = str(css_path)
            print(f"CSS encontrado: {self.css_path}")
        
        print(f"Serviço de PDF iniciado. Base URL: {self.base_url}")
        print(f"Logo Path URI: {self.logo_path_uri}")

    def _formatar_valor(self, valor):
        """Helper para formatar números para o padrão BRL (1.234,50)"""
        # Formata sem o R$ pois já está no template
        return f'{valor:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')

    def gerar_pdf(self, cliente: Cliente, lista_projetos: list[ProjetoItem], dados_orcamento: dict, output_path="recibo_final.pdf"):
        """
        Função principal que gera o PDF.
        
        :param cliente: Objeto Cliente com os dados do cliente.
        :param lista_projetos: Uma lista de objetos ProjetoItem.
        :param dados_orcamento: Um dicionário com dados (ex: num_orcamento, data, obs, etc.)
        :param output_path: Nome do ficheiro PDF a ser salvo.
        """
        try:
            print("Iniciando geração do PDF...")
            
            # 1. Preparar o "Contexto" - os dados para o template
            projetos_formatados = []
            total_geral_calc = 0.0
            
            for proj in lista_projetos:
                total_geral_calc += proj.valor_total
                projetos_formatados.append({
                    'item': proj.item,
                    'descricao': proj.descricao,
                    'tipoVidro': proj.tipo_vidro,
                    'quantidade': proj.quantidade,
                    'largura': proj.largura,
                    'altura': proj.altura,
                    'espessura': proj.espessura,
                    'valor_unitario': self._formatar_valor(proj.valor_unitario),
                    'valor_total': self._formatar_valor(proj.valor_total)
                })

            contexto = {
                "logo_path": self.logo_path_uri,
                "cliente": cliente,
                "projetos": projetos_formatados,
                **dados_orcamento, 
                "valor_total_geral": self._formatar_valor(total_geral_calc)
            }
            
            # 2. Carregar o template
            template = self.template_env.get_template(self.template_file)
            
            # 3. Renderizar o HTML com os dados
            html_preenchido = template.render(contexto)
            
            # 4. Converter para PDF com WeasyPrint
            print(f"Renderizando HTML para {output_path}...")
            
            # Cria o objeto HTML com base_url
            html_obj = HTML(string=html_preenchido, base_url=self.base_url)
            
            # OPÇÃO A: Se o CSS existir, aplica explicitamente
            if self.css_path:
                print(f"Aplicando CSS: {self.css_path}")
                html_obj.write_pdf(output_path, stylesheets=[CSS(filename=self.css_path)])
            else:
                # OPÇÃO B: Tenta usar apenas o base_url (CSS deve estar linkado no HTML)
                print("CSS não encontrado, tentando usar CSS linkado no HTML...")
                html_obj.write_pdf(output_path)
            
            print(f"PDF '{output_path}' gerado com sucesso!")
            return True, output_path

        except Exception as e:
            print(f"Erro ao gerar o PDF: {e}")
            import traceback
            traceback.print_exc()
            return False, str(e)
    