from grafoLineas import GrafoLineas # Importamos la clase GrafoLineas desde grafoLineas.py
from tiquete import Tiquete # Importamos la clase Tiquete desde tiquete.py
from usuario import Usuario # Importamos la clase Usuario desde usuario.py
from collections import defaultdict # Importamos defaultdict para conteos automáticos
import datetime # Importamos datetime para manejo de fechas
import os # Importamos os para operaciones del sistema (limpiar pantalla, pausar)


class GestorSIT: #Definiendo la clase GestorSIT
    def __init__(self, tarifa_base=500): #Metodo constructor, se ejecuta al crear una instancia de la clase
        self.grafoLineas = GrafoLineas.crear_red_sit_cr() # Crea la red de SITCR usando el método de clase crear_red_sit_cr

        # almacenamiento de usuarios y tiquetes
        self.usuarios = {}             # cedula -> Usuario
        self.tiquetes = {}            # codigo -> Tiquete
        self.historial = []           # lista de códigos (ordenados por fecha de compra)

        # contadores y estadísticas
        self.contador_tiquetes = 1
        self.estacion_origen_count = defaultdict(int)
        self.estacion_destino_count = defaultdict(int)

        # tarifa y descuentos disponibles, se pueden modifcar desde aqui
        self.tarifa_base = tarifa_base
        self.categorias_descuento = {
            "estudiante": 0.50,
            "adulto_mayor": 0.30,
            "funcionario": 0.20
        }

    def _generar_codigo(self): #Metodo privado para generar un código único para cada tiquete
        codigo = f"T{self.contador_tiquetes:03d}"
        self.contador_tiquetes += 1
        return codigo

    def _clear_screen(self): #Metodo privado para limpiar la pantalla de la terminal
        #Limpia la pantalla de la terminal llamando la funcion necesaria segun el sistema operativo
        try:
            os.system('cls' if os.name == 'nt' else 'clear')
        except Exception:
            # si falla, no rompemos la ejecución
            pass

    def _pause(self): #Metodo privado para pausar la ejecución y esperar a que el usuario presione una tecla
        #Pausa la ejecución para que el usuario pueda leer la salida, segun el sistema operativo
        try:
            if os.name == 'nt':
                os.system('pause')
            else:
                input('Presione Enter para continuar...') 
        except Exception:
            #Si falla, no rompemos la ejecución
            pass

    #Metodo para comprar un tiquete
    #Este recibe como parametros los datos del usuario
    def comprar_tiquete(self, cedula, nombre, origen, destino, categoria_descuento=None): 
        """Compra un tiquete programáticamente. Devuelve el objeto Tiquete o lanza ValueError."""
        # validar ruta
        if not self.grafoLineas.existe_ruta(origen, destino):
            raise ValueError(f"No existe ruta entre {origen} y {destino}.")

        # crear o recuperar usuario
        if cedula not in self.usuarios:
            usuario = Usuario(cedula, nombre, categoria_descuento)
            self.usuarios[cedula] = usuario
        else:
            usuario = self.usuarios[cedula]
            # si se proporciona una nueva categoría, actualizamos
            if categoria_descuento is not None:
                usuario.actualizar_categoria(categoria_descuento)

        # calcular costo y aplicar descuento
        monto_base = self.grafoLineas.calcular_costo(origen, destino, tarifa_base=self.tarifa_base)
        if monto_base is None:
            raise ValueError("Ruta no disponible para calcular costo.")

        descuento_pct = 0.0 # sin descuento por defecto
        # si el usuario tiene categoria de descuento, se aplica
        if usuario.categoria_descuento:
            descuento_pct = self.categorias_descuento.get(usuario.categoria_descuento, 0.0)
        # si se pasó explicitamente categoria_descuento, tiene preferencia
        if categoria_descuento is not None:
            descuento_pct = self.categorias_descuento.get(categoria_descuento, descuento_pct)

        monto_final = int(monto_base * (1 - descuento_pct)) # monto final con descuento aplicado

        codigo = self._generar_codigo() # generar código único
        #Crear el tiquete con los datos proporcionados
        ti = Tiquete(codigo, cedula, origen, destino, monto_final, descuento_aplicado=descuento_pct)

        # almacenar
        self.tiquetes[codigo] = ti
        usuario.agregar_tiquete(codigo)
        self.historial.append(codigo)

        # estadísticas
        self.estacion_origen_count[origen] += 1
        self.estacion_destino_count[destino] += 1

        return ti # devolver el tiquete creado

    def consultar_tiquetes_por_usuario(self, cedula): #Metodo para consultar los tiquetes de un usuario por su cédula
        if cedula not in self.usuarios: #Si la cedula no se encuntra en los usuarios
            return [] #Devuelve una lista vacía
        usuario = self.usuarios[cedula]
        return [self.tiquetes[c] for c in usuario.obtener_tiquetes() if c in self.tiquetes] #Devuelve la lista de tiquetes del usuario

    def marcar_tiquete_usado(self, codigo):
        if codigo not in self.tiquetes: #Si el código del tiquete no se encuentra en los tiquetes
            raise ValueError("Código de tiquete no encontrado.")
        ti = self.tiquetes[codigo]
        if ti.esta_usado(): #Si el tiquete ya fue usado o anulado
            raise ValueError("El tiquete ya fue marcado como usado o anulado.")
        ti.marcar_usado() #Marca el tiquete como usado, caso de que no pase nada de lo anterior
        return ti

    def contar_tiquetes_por_estacion(self):
        # devuelve dos diccionarios (origenes, destinos)
        return dict(self.estacion_origen_count), dict(self.estacion_destino_count)

    def ingresos_entre_fechas(self, fecha_inicio, fecha_fin):
        """Suma ingresos entre dos datetimes (inclusive inicio, exclusivo fin)."""
        total = 0
        for ti in self.tiquetes.values():
            if fecha_inicio <= ti.fecha_compra < fecha_fin:
                total += ti.monto
        return total

    def generar_reporte_txt(self, nombre_archivo=None):
        """Genera un reporte de ventas en formato TXT."""
        if nombre_archivo is None:
            nombre_archivo = f"reporte_ventas_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        oris, dins = self.contar_tiquetes_por_estacion()
        total_ingresos = sum(t.monto for t in self.tiquetes.values())
        total_tiquetes = len(self.tiquetes)
        
        with open(nombre_archivo, 'w', encoding='utf-8') as f:
            f.write("="*60 + "\n")
            f.write("REPORTE DE VENTAS - SIT-CR\n")
            f.write("Sistema Nacional de Tren Interurbano\n")
            f.write(f"Fecha: {datetime.datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
            f.write("="*60 + "\n\n")
            
            f.write("RESUMEN GENERAL\n")
            f.write("-"*60 + "\n")
            f.write(f"Total de tiquetes vendidos: {total_tiquetes}\n")
            f.write(f"Total de ingresos: ₡{total_ingresos:,}\n")
            f.write(f"Tarifa base: ₡{self.tarifa_base}\n")
            f.write(f"Total de usuarios: {len(self.usuarios)}\n\n")
            
            f.write("TIQUETES POR ESTACION (ORIGEN)\n")
            f.write("-"*60 + "\n")
            for estacion, cantidad in sorted(oris.items()):
                f.write(f"{estacion}: {cantidad}\n")
            f.write("\n")
            
            f.write("TIQUETES POR ESTACION (DESTINO)\n")
            f.write("-"*60 + "\n")
            for estacion, cantidad in sorted(dins.items()):
                f.write(f"{estacion}: {cantidad}\n")
            f.write("\n")
            
            f.write("DETALLE DE TIQUETES\n")
            f.write("-"*60 + "\n")
            f.write(f"{'Codigo':<10} {'Usuario':<12} {'Origen':<15} {'Destino':<15} {'Monto':<10}\n")
            f.write("-"*60 + "\n")
            for codigo in self.historial:
                ti = self.tiquetes[codigo]
                f.write(f"{ti.codigo:<10} {ti.cedula_usuario:<12} {ti.origen:<15} {ti.destino:<15} ₡{ti.monto:<9}\n")
            
            f.write("="*60 + "\n")
            f.write(f"Reporte generado: {nombre_archivo}\n")
        
        return nombre_archivo

    # Menú interactivo simple que usa los métodos anteriores
    def menu_principal(self):
        while True:
            # limpiar pantalla antes de mostrar el menú
            self._clear_screen()
            print("--------------------------------------------")
            print("SIT-CR: Sistema Nacional de Tren Interurbano")
            print("---------------------------------------------\n")
            print("[ 1 ] Comprar tiquete")
            print("[ 2 ] Consultar tiquetes por usuario")
            print("[ 3 ] Marcar tiquete como usado")
            print("[ 4 ] Mostrar estaciones")
            print("[ 5 ] Estadísticas")
            print("[ 6 ] Generar reporte de ventas")
            print("[ 7 ] Salir")

            opcion = input("Seleccione una opción: ")

            # limpiar pantalla antes de procesar la opción seleccionada
            self._clear_screen()

            if opcion == "1":
                print("\n[ Opción: Comprar tiquete ]\n")
                cedula = input("Cédula: ")
                nombre = input("Nombre: ")

                # Seleccionar estación origen por número
                estaciones = self.grafoLineas.obtener_estaciones()
                print('\nSeleccione estación de origen:')
                for i, e in enumerate(estaciones, start=1):
                    print(f"[ {i} ] {e}")
                while True:
                    try:
                        idx = int(input("Número estación origen: "))
                        if 1 <= idx <= len(estaciones):
                            origen = estaciones[idx-1]
                            break
                    except ValueError:
                        pass
                    print("Selección inválida, intente de nuevo.")

                # Seleccionar estación destino por número
                print('\nSeleccione estación de destino:')
                for i, e in enumerate(estaciones, start=1):
                    print(f"[ {i} ] {e}")
                while True:
                    try:
                        idx = int(input("Número estación destino: "))
                        if 1 <= idx <= len(estaciones):
                            destino = estaciones[idx-1]
                            break
                    except ValueError:
                        pass
                    print("Selección inválida, intente de nuevo.")

                # Seleccionar categoría de descuento por número
                categorias = [None] + list(self.categorias_descuento.keys())
                print('\nSeleccione categoría de descuento:')
                for i, c in enumerate(categorias):
                    label = c if c is not None else "Sin descuento"
                    print(f"[ {i} ] {label}")
                while True:
                    try:
                        idx = int(input("Número categoría (0 = Sin descuento): "))
                        if 0 <= idx < len(categorias):
                            categoria = categorias[idx]
                            break
                    except ValueError:
                        pass
                    print("Selección inválida, intente de nuevo.")
                try:
                    ti = self.comprar_tiquete(cedula, nombre, origen, destino, categoria)
                    print("Tiquete comprado con éxito:\n", ti)
                except ValueError as e:
                    print("Error al comprar tiquete:", e)
                # Pausar para que el usuario vea el resultado
                self._pause()

            elif opcion == "2":
                print("\n[ Opción: Consultar tiquetes por usuario ]\n")
                cedula = input("Cédula usuario: ")
                tiquetes = self.consultar_tiquetes_por_usuario(cedula)
                if not tiquetes:
                    print("No se encontraron tiquetes para esa cédula.")
                else:
                    for t in tiquetes:
                        print(t)
                self._pause()

            elif opcion == "3":
                print("\n[ Opción: Marcar tiquete como usado ]\n")
                codigo = input("Código tiquete: ")
                try:
                    ti = self.marcar_tiquete_usado(codigo)
                    print("Tiquete marcado como usado:\n", ti)
                except ValueError as e:
                    print("Error:", e)
                self._pause()

            elif opcion == "4":
                print("\n[ Opción: Mostrar estaciones ]\n") 
                print("\n--- Estaciones Disponibles ---")
                for est in self.grafoLineas.obtener_estaciones():
                    print("•", est)
                self._pause()

            elif opcion == "5":
                print("\n[ Opción: Estadísticas ]\n")
                oris, dins = self.contar_tiquetes_por_estacion()
                print("Tiquetes por estación (origen):", oris)
                print("Tiquetes por estación (destino):", dins)
                print("Total ingresos históricos:", sum(t.monto for t in self.tiquetes.values()))
                self._pause()

            elif opcion == "6":
                print("\n[ Opción: Generar reporte de ventas ]\n")
                archivo = self.generar_reporte_txt()
                print(f"Reporte generado exitosamente: {archivo}")
                self._pause()

            elif opcion == "7":
                print("\nSaliendo del sistema...\n")
                break

            else:
                print("\nOpción inválida, intente de nuevo.\n")
                self._pause()


if __name__ == "__main__":
    GestorSIT().menu_principal()
