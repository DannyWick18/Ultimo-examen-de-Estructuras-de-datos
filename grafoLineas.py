from collections import deque

class GrafoLineas:
    def __init__(self):
        # Diccionario: estacion -> { vecino: peso }
        self.adyacencia = {}

    def agregar_estacion(self, nombre):
        if nombre not in self.adyacencia:
            self.adyacencia[nombre] = {}

    def agregar_conexion(self, origen, destino, peso=1):
        # Aseguramos que las estaciones existan
        self.agregar_estacion(origen)
        self.agregar_estacion(destino)

        # Como es grafo NO dirigido, se conecta en ambos sentidos
        self.adyacencia[origen][destino] = peso
        self.adyacencia[destino][origen] = peso

    def obtener_estaciones(self):
        return list(self.adyacencia.keys())
    
    # Método de búsqueda
    def _bfs_tramos(self, origen, destino):
        if origen not in self.adyacencia or destino not in self.adyacencia:
            return None

        visitado = set()
        cola = deque([(origen, 0)])
        visitado.add(origen)

        while cola:
            actual, tramos = cola.popleft()

            if actual == destino:
                return tramos

            for vecino in self.adyacencia[actual]:
                if vecino not in visitado:
                    visitado.add(vecino)
                    cola.append((vecino, tramos + 1))

        return None  # no hay ruta

    def existe_ruta(self, origen, destino):
        return self._bfs_tramos(origen, destino) is not None

    def calcular_costo(self, origen, destino, tarifa_base=500):
        tramos = self._bfs_tramos(origen, destino)
        if tramos is None:
            return None
        return tramos * tarifa_base
    
    @classmethod
    def crear_red_sit_cr(cls):
        g = cls()

        # Línea 1
        linea1 = ["Alajuela", "Río Segundo", "Heredia", "San José", "Curridabat", "Cartago"]

        # Línea 2
        linea2 = ["Grecia", "Naranjo", "Palmares", "San Ramón", "Río Segundo", "Alajuela"]

        # Conectar línea 1
        for i in range(len(linea1) - 1):
            g.agregar_conexion(linea1[i], linea1[i+1])

        # Conectar línea 2
        for i in range(len(linea2) - 1):
            g.agregar_conexion(linea2[i], linea2[i+1])

        return g
