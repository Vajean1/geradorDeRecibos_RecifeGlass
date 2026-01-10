from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML, CSS
from pathlib import Path
from models import Cliente, ProjetoItem

class GeradorPdfService:
    def __init__(self):
        base_dir = Path(__file__).resolve().parent
        templates_dir = base_dir / "templates"

        if not templates_dir.is_dir():
            raise FileNotFoundError(f"Pasta 'templates' não encontrada em {templates_dir}")

        self.template_loader = FileSystemLoader(searchpath=str(templates_dir))
        self.template_env = Environment(loader=self.template_loader)
        self.template_file = "recibo_template.html"
        self.base_url = templates_dir.as_uri()

        logo_path = templates_dir / 'logo.jpg'
        if not logo_path.is_file():
            self.logo_path_uri = ""
        else:
            self.logo_path_uri = logo_path.as_uri()

        css_path = templates_dir / 'recibo_style.css'
        if not css_path.is_file():
            self.css_path = None
        else:
            self.css_path = str(css_path)

    def _formatar_valor(self, valor):
        return f'{valor:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')

    def gerar_pdf(self, cliente: Cliente, lista_projetos: list[ProjetoItem],
                  dados_orcamento: dict, output_path="recibo_final.pdf"):
        try:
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

            html_obj = HTML(string=html_preenchido, base_url=self.base_url)

            if self.css_path:
                html_obj.write_pdf(output_path, stylesheets=[CSS(filename=self.css_path)])
            else:
                html_obj.write_pdf(output_path)

            return True, output_path

        except Exception as e:
            return False, str(e)
