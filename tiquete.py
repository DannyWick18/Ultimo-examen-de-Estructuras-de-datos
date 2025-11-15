import datetime

class Tiquete:
    def __init__(self, codigo, cedula_usuario, origen, destino, monto, descuento_aplicado=0):

        self.codigo = codigo
        self.cedula_usuario = cedula_usuario
        self.origen = origen
        self.destino = destino
        self.monto = monto
        self.descuento_aplicado = descuento_aplicado
        
        # estado del tiquete
        self.usado = False   # también puede ser 'anulado' si quieren agregarlo

        # guardar fecha/hora real de compra
        self.fecha_compra = datetime.datetime.now()

    def marcar_usado(self):
        self.usado = True

    def esta_usado(self):
       #devuelve true si el cliente ya usó el tiquete
        return self.usado

    def anular(self):
        self.usado = True  

    def __str__(self):
        estado = "USADO" if self.usado else "VÁLIDO"

        return (
            "\n----- TIQUETE SISTEMA NACIONAL DE TREN URBANO (SIT-CR) -----\n"
            f"Tiquete: {self.codigo}\n"
            f"Origen: {self.origen} → Destino: {self.destino}\n"
            f"Usuario: {self.cedula_usuario}\n"
            f"Monto: {self.monto}\n"
            f"Estado: {estado}"
            )