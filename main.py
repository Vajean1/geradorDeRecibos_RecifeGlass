from gui import AppGUI
from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML, CSS

if __name__ == "__main__":
    app = AppGUI()
    app.mainloop()
