from grafoLineas import GrafoLineas

class GestorSIT:
    def __init__(self):
        self.grafoLineas = GrafoLineas.crear_red_sit_cr()

    def menu_principal(self):
        while True:
            print("--------------------------------------------")
            print("SIT-CR: Sistema Nacional de Tren Interurbano")
            print("---------------------------------------------\n")
            print("[ 1 ] Comprar tiquete")
            print("[ 2 ] Consultar tiquetes por usuario")
            print("[ 3 ] Marcar tiquete como usado")
            print("[ 4 ] Mostrar estaciones")
            print("[ 5 ] Salir")

            opcion = input("Seleccione una opción: ")

            if opcion == "1":
                print("\n[ Opción: Comprar tiquete ]\n")

            elif opcion == "2":
                print("\n[ Opción: Consultar tiquetes por usuario ]\n")

            elif opcion == "3":
                print("\n[ Opción: Marcar tiquete como usado ]\n")

            elif opcion == "4":
                print("\n[ Opción: Mostrar estaciones ]\n") 
                print("\n--- Estaciones Disponibles ---")
                for est in self.grafoLineas.obtener_estaciones():
                    print("•", est)

            elif opcion == "5":
                print("\nSaliendo del sistema...\n")
                break

            else:
                print("\nOpción inválida, intente de nuevo.\n")

if __name__ == "__main__":
    GestorSIT().menu_principal()
