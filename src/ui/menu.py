class Menu:
    def __init__(self, gestion):
        self.__gestion = gestion

    def iniciar(self):
        while True:
            self.__mostrar_menu_principal()
            opcion = self.__pedir_texto("Seleccione una opción: ")
            if opcion == "1":
                self.__menu_profesores()
            elif opcion == "2":
                self.__menu_aprendices()
            elif opcion == "3":
                self.__menu_cursos()
            elif opcion == "4":
                self.__menu_inscripciones()
            elif opcion == "5":
                self.__menu_calificaciones()
            elif opcion == "6":
                self.__menu_informes()
            elif opcion == "0":
                print("Hasta luego.")
                break
            else:
                print("[!] Opción inválida.")

    def __mostrar_menu_principal(self):
        print("\n" + "=" * 46)
        print("   SISTEMA DE GESTIÓN ACADÉMICA")
        print("=" * 46)
        print("  1. Gestión de profesores")
        print("  2. Gestión de aprendices")
        print("  3. Gestión de cursos")
        print("  4. Inscripciones")
        print("  5. Calificaciones")
        print("  6. Informes académicos")
        print("  0. Salir")
        print("=" * 46)

    def __pedir_texto(self, mensaje):
        return input(mensaje).strip()

    def __pedir_entero(self, mensaje):
        return int(self.__pedir_texto(mensaje))

    def __pedir_decimal(self, mensaje):
        return float(self.__pedir_texto(mensaje).replace(",", "."))

    def __mostrar_lista(self, elementos):
        if not elementos:
            print("No hay resultados.")
            return
        for elemento in elementos:
            print(elemento.mostrar_informacion())

    def __pedir_notas(self):
        notas = []
        cantidad = self.__gestion.obtener_cantidad_minima_notas()
        for indice in range(1, cantidad + 1):
            notas.append(self.__pedir_decimal(f"Nota {indice}: "))
        while True:
            respuesta = self.__pedir_texto("¿Agregar otra nota? (s/n): ").lower()
            if respuesta == "s":
                notas.append(self.__pedir_decimal("Nota adicional: "))
            elif respuesta == "n":
                break
            else:
                print("[!] Escriba s o n.")
        return notas

    def __menu_profesores(self):
        while True:
            print("\n--- PROFESORES ---")
            print("1. Registrar  2. Listar  3. Buscar por documento  4. Cursos asignados  0. Volver")
            opcion = self.__pedir_texto("Opción: ")
            try:
                if opcion == "1":
                    self.__gestion.registrar_profesor(
                        self.__pedir_texto("Nombre: "),
                        self.__pedir_texto("Documento: "),
                        self.__pedir_entero("Edad: "),
                        self.__pedir_texto("Profesión: "),
                        self.__pedir_texto("Código: "),
                        self.__pedir_texto("Especialidad: ")
                    )
                    print("[OK] Profesor registrado.")
                elif opcion == "2":
                    self.__mostrar_lista(self.__gestion.listar_profesores())
                elif opcion == "3":
                    documento = self.__pedir_texto("Documento: ")
                    self.__mostrar_lista(self.__gestion.buscar_profesor_por_documento(documento))
                elif opcion == "4":
                    codigo = self.__pedir_texto("Código del profesor: ")
                    self.__mostrar_lista(self.__gestion.consultar_cursos_de_profesor(codigo))
                elif opcion == "0":
                    break
                else:
                    print("[!] Opción inválida.")
            except (ValueError, TypeError, IndexError) as error:
                print(f"[!] Error: {error}")

    def __menu_aprendices(self):
        while True:
            print("\n--- APRENDICES ---")
            print("1. Registrar  2. Listar  3. Buscar por documento  4. Sus cursos  0. Volver")
            opcion = self.__pedir_texto("Opción: ")
            try:
                if opcion == "1":
                    self.__gestion.registrar_aprendiz(
                        self.__pedir_texto("Nombre: "),
                        self.__pedir_texto("Documento: "),
                        self.__pedir_entero("Edad: "),
                        self.__pedir_texto("Teléfono: "),
                        self.__pedir_texto("Correo: "),
                        self.__pedir_texto("Dirección: ")
                    )
                    print("[OK] Aprendiz registrado.")
                elif opcion == "2":
                    self.__mostrar_lista(self.__gestion.listar_aprendices())
                elif opcion == "3":
                    documento = self.__pedir_texto("Documento: ")
                    self.__mostrar_lista(self.__gestion.buscar_aprendiz_por_documento(documento))
                elif opcion == "4":
                    documento = self.__pedir_texto("Documento del aprendiz: ")
                    self.__mostrar_lista(self.__gestion.listar_cursos_de_aprendiz(documento))
                elif opcion == "0":
                    break
                else:
                    print("[!] Opción inválida.")
            except (ValueError, TypeError, IndexError) as error:
                print(f"[!] Error: {error}")

    def __menu_cursos(self):
        while True:
            print("\n--- CURSOS ---")
            print("1. Registrar  2. Listar  3. Buscar por código  4. Asignar profesor  5. Aprendices inscritos  0. Volver")
            opcion = self.__pedir_texto("Opción: ")
            try:
                if opcion == "1":
                    print("Modalidades disponibles: " + ", ".join(self.__gestion.obtener_modalidades()))
                    self.__gestion.registrar_curso(
                        self.__pedir_texto("Código: "),
                        self.__pedir_texto("Nombre: "),
                        self.__pedir_texto("Descripción: "),
                        self.__pedir_entero("Duración en horas: "),
                        self.__pedir_texto("Modalidad: ")
                    )
                    print("[OK] Curso registrado.")
                elif opcion == "2":
                    self.__mostrar_lista(self.__gestion.listar_cursos())
                elif opcion == "3":
                    codigo = self.__pedir_texto("Código del curso: ")
                    self.__mostrar_lista(self.__gestion.buscar_curso_por_codigo(codigo))
                elif opcion == "4":
                    self.__gestion.asignar_profesor_a_curso(
                        self.__pedir_texto("Código del curso: "),
                        self.__pedir_texto("Código del profesor: ")
                    )
                    print("[OK] Profesor asignado.")
                elif opcion == "5":
                    codigo = self.__pedir_texto("Código del curso: ")
                    self.__mostrar_lista(self.__gestion.listar_aprendices_de_curso(codigo))
                elif opcion == "0":
                    break
                else:
                    print("[!] Opción inválida.")
            except (ValueError, TypeError, IndexError) as error:
                print(f"[!] Error: {error}")

    def __menu_inscripciones(self):
        while True:
            print("\n--- INSCRIPCIONES ---")
            print("1. Inscribir aprendiz  2. Cursos de un aprendiz  3. Aprendices de un curso  0. Volver")
            opcion = self.__pedir_texto("Opción: ")
            try:
                if opcion == "1":
                    inscripcion = self.__gestion.inscribir_aprendiz(
                        self.__pedir_texto("Documento del aprendiz: "),
                        self.__pedir_texto("Código del curso: ")
                    )
                    print(f"[OK] Inscripción registrada el {inscripcion.get_fecha()}.")
                elif opcion == "2":
                    documento = self.__pedir_texto("Documento del aprendiz: ")
                    self.__mostrar_lista(self.__gestion.listar_cursos_de_aprendiz(documento))
                elif opcion == "3":
                    codigo = self.__pedir_texto("Código del curso: ")
                    self.__mostrar_lista(self.__gestion.listar_aprendices_de_curso(codigo))
                elif opcion == "0":
                    break
                else:
                    print("[!] Opción inválida.")
            except (ValueError, TypeError, IndexError) as error:
                print(f"[!] Error: {error}")

    def __menu_calificaciones(self):
        while True:
            print("\n--- CALIFICACIONES ---")
            print("1. Registrar notas  2. Modificar nota  3. Consultar rendimiento  4. Ver notas  0. Volver")
            opcion = self.__pedir_texto("Opción: ")
            try:
                if opcion == "1":
                    self.__gestion.registrar_calificaciones(
                        self.__pedir_texto("Documento del aprendiz: "),
                        self.__pedir_texto("Código del curso: "),
                        self.__pedir_notas()
                    )
                    print("[OK] Calificaciones registradas.")
                elif opcion == "2":
                    self.__gestion.modificar_nota(
                        self.__pedir_texto("Documento del aprendiz: "),
                        self.__pedir_texto("Código del curso: "),
                        self.__pedir_entero("Número de nota a cambiar: "),
                        self.__pedir_decimal("Nueva nota: ")
                    )
                    print("[OK] Nota modificada.")
                elif opcion == "3":
                    resultado = self.__gestion.consultar_rendimiento(
                        self.__pedir_texto("Documento del aprendiz: "),
                        self.__pedir_texto("Código del curso: ")
                    )
                    print(resultado)
                elif opcion == "4":
                    notas = self.__gestion.consultar_notas(
                        self.__pedir_texto("Documento del aprendiz: "),
                        self.__pedir_texto("Código del curso: ")
                    )
                    print("Notas: " + ", ".join(f"{nota:.2f}" for nota in notas))
                elif opcion == "0":
                    break
                else:
                    print("[!] Opción inválida.")
            except (ValueError, TypeError, IndexError) as error:
                print(f"[!] Error: {error}")

    def __menu_informes(self):
        while True:
            print("\n--- INFORMES ACADÉMICOS ---")
            print("1. Por aprendiz  2. Por curso  3. General  0. Volver")
            opcion = self.__pedir_texto("Opción: ")
            try:
                if opcion == "1":
                    print(self.__gestion.generar_informe_por_aprendiz(
                        self.__pedir_texto("Documento del aprendiz: ")
                    ))
                elif opcion == "2":
                    print(self.__gestion.generar_informe_por_curso(
                        self.__pedir_texto("Código del curso: ")
                    ))
                elif opcion == "3":
                    print(self.__gestion.generar_informe_general())
                elif opcion == "0":
                    break
                else:
                    print("[!] Opción inválida.")
            except (ValueError, TypeError, IndexError) as error:
                print(f"[!] Error: {error}")
