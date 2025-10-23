import os
from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML, CSS
from pathlib import Path
from models import Cliente, ProjetoItem

class GeradorPdfService:
    def __init__(self):
        base_dir = Path(__file__).resolve().parent
        templates_dir = base_dir / "templates"

        if not templates_dir.is_dir():
            print(f"ERRO CRÍTICO: A pasta 'templates' não foi encontrada em: {templates_dir}")
            print("Verifique se a pasta 'templates' existe no mesmo diretório dos seus ficheiros .py")
            raise FileNotFoundError(f"Pasta 'templates' não encontrada em {templates_dir}")

        self.template_loader = FileSystemLoader(searchpath=str(templates_dir))
        self.template_env = Environment(loader=self.template_loader)
        self.template_file = "recibo_template.html"
        self.base_url = templates_dir.as_uri()

        logo_path = templates_dir / 'logo.jpg'
        if not logo_path.is_file():
            print(f"AVISO: Ficheiro 'logo.jpg' não encontrado em: {logo_path}")
            self.logo_path_uri = ""
        else:
            self.logo_path_uri = logo_path.as_uri()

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
        return f'{valor:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')

    def gerar_pdf(self, cliente: Cliente, lista_projetos: list[ProjetoItem], 
                  dados_orcamento: dict, output_path="recibo_final.pdf"):
        try:
            print("Iniciando geração do PDF...")

            projetos_formatados = []
            total_geral_calc = 0.0

            for proj in lista_projetos:
                total_geral_calc += proj.valor_total

                if proj.is_acessorio:
                    projetos_formatados.append({
                        'item': proj.item,
                        'descricao': proj.descricao,
                        'quantidade': proj.quantidade,
                        'valor_unitario': self._formatar_valor(proj.valor_unitario),
                        'valor_total': self._formatar_valor(proj.valor_total),
                        'is_acessorio': True
                    })
                else:
                    projetos_formatados.append({
                        'item': proj.item,
                        'descricao': proj.descricao,
                        'tipoVidro': proj.tipo_vidro,
                        'quantidade': proj.quantidade,
                        'largura': proj.largura,
                        'altura': proj.altura,
                        'espessura': proj.espessura,
                        'valor_unitario': self._formatar_valor(proj.valor_unitario),
                        'valor_total': self._formatar_valor(proj.valor_total),
                        'is_acessorio': False
                    })

            contexto = {
                "logo_path": self.logo_path_uri,
                "cliente": cliente,
                "projetos": projetos_formatados,
                **dados_orcamento,
                "valor_total_geral": self._formatar_valor(total_geral_calc)
            }

            template = self.template_env.get_template(self.template_file)
            html_preenchido = template.render(contexto)

            print(f"Renderizando HTML para {output_path}...")
            html_obj = HTML(string=html_preenchido, base_url=self.base_url)

            if self.css_path:
                print(f"Aplicando CSS: {self.css_path}")
                html_obj.write_pdf(output_path, stylesheets=[CSS(filename=self.css_path)])
            else:
                print("CSS não encontrado, tentando usar CSS linkado no HTML...")
                html_obj.write_pdf(output_path)

            print(f"PDF '{output_path}' gerado com sucesso!")
            return True, output_path

        except Exception as e:
            print(f"Erro ao gerar o PDF: {e}")
            import traceback
            traceback.print_exc()
            return False, str(e)
