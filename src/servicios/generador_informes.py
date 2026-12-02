class GeneradorInformes:
    def informe_por_aprendiz(self, documento, calificaciones):
        seleccionadas = [
            calificacion for calificacion in calificaciones
            if calificacion.get_aprendiz().get_documento() == documento
        ]
        if not seleccionadas:
            return "No hay calificaciones registradas para ese aprendiz."
        lineas = [f"INFORME DEL APRENDIZ {documento}"]
        for calificacion in seleccionadas:
            curso = calificacion.get_curso()
            lineas.append(
                f"  Curso {curso.get_codigo()} - {curso.get_nombre()}: "
                f"{calificacion.mostrar_resumen()}"
            )
        return "\n".join(lineas)

    def informe_por_curso(self, codigo_curso, calificaciones):
        seleccionadas = [
            calificacion for calificacion in calificaciones
            if calificacion.get_curso().get_codigo() == codigo_curso
        ]
        if not seleccionadas:
            return "No hay calificaciones registradas para ese curso."
        lineas = [f"INFORME DEL CURSO {codigo_curso}"]
        for calificacion in seleccionadas:
            aprendiz = calificacion.get_aprendiz()
            lineas.append(
                f"  Aprendiz {aprendiz.get_documento()} - {aprendiz.get_nombre()}: "
                f"{calificacion.mostrar_resumen()}"
            )
        return "\n".join(lineas)

    def informe_general(self, calificaciones):
        if not calificaciones:
            return "No hay calificaciones registradas."
        lineas = ["INFORME ACADEMICO GENERAL"]
        for calificacion in calificaciones:
            curso = calificacion.get_curso()
            aprendiz = calificacion.get_aprendiz()
            lineas.append(
                f"  {curso.get_codigo()} | {aprendiz.get_documento()} | "
                f"{calificacion.mostrar_resumen()}"
            )
        promedio_general = sum(
            calificacion.calcular_promedio() for calificacion in calificaciones
        ) / len(calificaciones)
        lineas.append(f"Promedio general: {promedio_general:.2f}")
        return "\n".join(lineas)
