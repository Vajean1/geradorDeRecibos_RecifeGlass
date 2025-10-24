class Cliente:
    def __init__(self, nome, endereco, contato, email):
        self.nome = nome
        self.endereco = endereco
        self.contato = contato
        self.email = email

class ProjetoItem:
    def __init__(self, item, descricao, tipo_vidro, quantidade,
                 largura, altura, espessura, valor_unitario, is_acessorio=False,
                 area=0.0, valor_por_m2=0.0):
        self.item = str(item)
        self.descricao = str(descricao)
        self.tipo_vidro = str(tipo_vidro)
        self.quantidade = int(quantidade)
        self.largura = float(largura)
        self.altura = float(altura)
        self.espessura = str(espessura)
        self.valor_unitario = float(valor_unitario)
        self.valor_total = self.quantidade * self.valor_unitario
        self.is_acessorio = is_acessorio
        self.area = float(area)
        self.valor_por_m2 = float(valor_por_m2)
