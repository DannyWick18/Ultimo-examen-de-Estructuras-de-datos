class Usuario:
    def __init__(self, cedula, nombre, categoria_descuento=None):
     
        #Representa una persona usuaria del sistema.
        #El self es como un "this"
        self.cedula = cedula
        self.nombre = nombre
        self.categoria_descuento = categoria_descuento

        # lista de códigos de tiquetes comprados por este usuario
        self.tiquetes = []

    def agregar_tiquete(self, codigo_tiquete):
        #Agregamos el código de un tiquete a la lista de historial del usuario
        self.tiquetes.append(codigo_tiquete)

    def obtener_tiquetes(self):
        #retorna tiquetes
        return self.tiquetes

    def actualizar_categoria(self, nueva_categoria):
        #para manejar los descuentos
        self.categoria_descuento = nueva_categoria

    def __str__(self):
        #devuelve los datos del usuario
        return f"Usuario({self.cedula}, {self.nombre}, {self.categoria_descuento})"
