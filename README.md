# 🏢 Gerador de Orçamentos - Recife Glass

![Python](https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python)
![Tkinter](https://img.shields.io/badge/Interface-Tkinter%20(Flat)-blueviolet?style=for-the-badge)
![PDF](https://img.shields.io/badge/Report-WeasyPrint-orange?style=for-the-badge)

## 📌 Sobre o Projeto

Este projeto é uma solução Desktop desenvolvida sob medida para a empresa **Recife Glass**, especializada em vidraçaria e esquadrias. O objetivo foi modernizar e automatizar o processo de criação de orçamentos e ordens de serviço, substituindo processos manuais por uma interface intuitiva, segura e robusta.

O sistema automatiza cálculos complexos de área (m²) e precificação, garantindo precisão e agilidade no atendimento ao cliente, além de gerar documentos PDF profissionais e padronizados.

---

## 🚀 Funcionalidades Principais

*   **📄 Geração Dinâmica de Documentos**: Alternância fácil entre **Orçamento** e **Ordem de Serviço**, gerando PDFs com títulos e layouts adequados.
*   **📐 Cálculos Inteligentes**:
    *   Cálculo automático de m² (Largura x Altura).
    *   Cálculo automático de valores totais baseados no valor do m² ou valor unitário.
*   **🎨 Interface Moderna (Flat Design)**: GUI desenvolvida em Python (Tkinter) com estilização personalizada (`ttk.Style`), oferecendo um visual limpo, espaçamento adequado e tipografia moderna (Segoe UI).
*   **🔢 Numeração Persistente**: Sistema de controle que mantém a sequência numérica dos orçamentos (Ex: `01012026`) salva em disco, evitando duplicidades mesmo após reiniciar o computador.
*   **⚙️ Validação de Dados**: Regras de negócio aplicadas na interface (ex: bloqueio de campos de medidas para itens do tipo "Acessório" e obrigatoriedade de espessura para Vidros).

---

## 🛠️ Tecnologias e Arquitetura

Este projeto foi estruturado seguindo boas práticas de desenvolvimento (MVC simplificado):

*   **Python 3**: Linguagem base.
*   **Tkinter & TTK**: Construção da Interface Gráfica, utilizando estilos customizados para superar as limitações visuais nativas.
*   **WeasyPrint**: Engine profissional para renderização de PDFs a partir de HTML/CSS, permitindo um design de documento muito mais rico que bibliotecas tradicionais.
*   **Jinja2**: Motor de templates para injetar dados dinâmicos no layout do PDF.
*   **Pillow (PIL)**: Manipulação e renderização de imagens e logomarcas.
*   **JSON**: Persistência local de configurações e contadores.

---

## 📄 Licença e Direitos

Desenvolvido por Thiago Nicolas para Recife Glass. Código disponível para fins de demonstração de portfólio.
