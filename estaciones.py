
class EstacionCompras:
    def __init__(self, nombre, zona=None):
        self.nombre = nombre
        self.zona = zona

    def __str__(self):
        if self.zona is not None:
            return f"Estación: {self.nombre} (Zona: {self.zona})"
        return f"Estación: {self.nombre}"
