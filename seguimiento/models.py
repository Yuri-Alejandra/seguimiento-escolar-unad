from django.db import models


class Estudiante(models.Model):
    identificador = models.CharField(
        "Identificador", max_length=30, unique=True
    )
    nombres = models.CharField("Nombres", max_length=100)
    apellidos = models.CharField("Apellidos", max_length=100)
    grado = models.CharField("Grado", max_length=30)
    sede = models.CharField("Sede", max_length=100)
    activo = models.BooleanField("Activo", default=True)
    fecha_registro = models.DateTimeField(
        "Fecha de registro", auto_now_add=True
    )

    class Meta:
        verbose_name = "Estudiante"
        verbose_name_plural = "Estudiantes"
        ordering = ["apellidos", "nombres"]

    def __str__(self):
        return f"{self.identificador} - {self.nombres} {self.apellidos}"
class FactorRiesgo(models.Model):
    nombre = models.CharField(
        "Nombre", max_length=100, unique=True
    )
    descripcion = models.TextField("Descripción", blank=True)
    activo = models.BooleanField("Activo", default=True)

    class Meta:
        verbose_name = "Factor de riesgo"
        verbose_name_plural = "Factores de riesgo"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Alerta(models.Model):
    class Prioridad(models.TextChoices):
        BAJA = "BAJA", "Baja"
        MEDIA = "MEDIA", "Media"
        ALTA = "ALTA", "Alta"

    estudiante = models.ForeignKey(
        Estudiante,
        on_delete=models.PROTECT,
        related_name="alertas",
        verbose_name="Estudiante",
    )
    descripcion = models.TextField("Descripción de la alerta")
    prioridad = models.CharField(
        "Prioridad",
        max_length=5,
        choices=Prioridad.choices,
        default=Prioridad.MEDIA,
    )
    factores_riesgo = models.ManyToManyField(
        FactorRiesgo,
        related_name="alertas",
        verbose_name="Factores de riesgo",
    )
    registrada_por = models.ForeignKey(
        "auth.User",
        on_delete=models.PROTECT,
        related_name="alertas_registradas",
        verbose_name="Registrada por",
        editable=False,
    )
    fecha_registro = models.DateTimeField(
        "Fecha de registro", auto_now_add=True
    )

    class Meta:
        verbose_name = "Alerta"
        verbose_name_plural = "Alertas"
        ordering = ["-fecha_registro"]

    def __str__(self):
        return f"Alerta {self.pk} - {self.estudiante.identificador}"
    
class Caso(models.Model):
    class Estado(models.TextChoices):
        ABIERTO = "ABIERTO", "Abierto"
        EN_SEGUIMIENTO = "EN_SEGUIMIENTO", "En seguimiento"
        CERRADO = "CERRADO", "Cerrado"

    alerta = models.OneToOneField(
        Alerta,
        on_delete=models.PROTECT,
        related_name="caso",
        verbose_name="Alerta de origen",
    )
    responsable = models.ForeignKey(
        "auth.User",
        on_delete=models.PROTECT,
        related_name="casos_asignados",
        verbose_name="Responsable",
    )
    estado = models.CharField(
        "Estado",
        max_length=20,
        choices=Estado.choices,
        default=Estado.ABIERTO,
    )
    fecha_apertura = models.DateTimeField(
        "Fecha de apertura",
        auto_now_add=True,
    )

    class Meta:
        verbose_name = "Caso"
        verbose_name_plural = "Casos"
        ordering = ["-fecha_apertura"]

    def __str__(self):
        return (
            f"Caso {self.pk} - "
            f"{self.alerta.estudiante.identificador}"
        )
    
class Accion(models.Model):
    caso = models.ForeignKey(
        Caso,
        on_delete=models.PROTECT,
        related_name="acciones",
        verbose_name="Caso",
    )
    descripcion = models.TextField(
        "Descripción de la acción",
    )
    fecha_accion = models.DateField(
        "Fecha de la acción",
    )
    registrada_por = models.ForeignKey(
        "auth.User",
        on_delete=models.PROTECT,
        related_name="acciones_registradas",
        verbose_name="Registrada por",
        editable=False,
    )
    fecha_registro = models.DateTimeField(
        "Fecha de registro",
        auto_now_add=True,
    )

    class Meta:
        verbose_name = "Acción"
        verbose_name_plural = "Acciones"
        ordering = ["-fecha_accion", "-fecha_registro"]

    def __str__(self):
        return f"Acción {self.pk} - Caso {self.caso_id}"    
    
class Compromiso(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = "PENDIENTE", "Pendiente"
        CUMPLIDO = "CUMPLIDO", "Cumplido"
        INCUMPLIDO = "INCUMPLIDO", "Incumplido"

    caso = models.ForeignKey(
        Caso,
        on_delete=models.PROTECT,
        related_name="compromisos",
        verbose_name="Caso",
    )
    descripcion = models.TextField(
        "Descripción del compromiso",
    )
    responsable = models.CharField(
        "Responsable del compromiso",
        max_length=150,
    )
    fecha_limite = models.DateField(
        "Fecha límite",
    )
    estado = models.CharField(
        "Estado",
        max_length=15,
        choices=Estado.choices,
        default=Estado.PENDIENTE,
    )
    registrado_por = models.ForeignKey(
        "auth.User",
        on_delete=models.PROTECT,
        related_name="compromisos_registrados",
        verbose_name="Registrado por",
        editable=False,
    )
    fecha_registro = models.DateTimeField(
        "Fecha de registro",
        auto_now_add=True,
    )

    class Meta:
        verbose_name = "Compromiso"
        verbose_name_plural = "Compromisos"
        ordering = ["fecha_limite", "pk"]

    def __str__(self):
        return f"Compromiso {self.pk} - Caso {self.caso_id}"
    
class Seguimiento(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = "PENDIENTE", "Pendiente"
        REALIZADO = "REALIZADO", "Realizado"
        CANCELADO = "CANCELADO", "Cancelado"

    caso = models.ForeignKey(
        Caso,
        on_delete=models.PROTECT,
        related_name="seguimientos",
        verbose_name="Caso",
    )
    fecha_seguimiento = models.DateField(
        "Fecha del seguimiento",
    )
    responsable = models.ForeignKey(
        "auth.User",
        on_delete=models.PROTECT,
        related_name="seguimientos_asignados",
        verbose_name="Responsable del seguimiento",
        null=True,
    )
    estado = models.CharField(
        "Estado",
        max_length=15,
        choices=Estado.choices,
        default=Estado.REALIZADO,
    )
    avances = models.TextField(
        "Avances del caso",
        blank=True,
    )
    resultados = models.TextField(
        "Resultados y observaciones",
        blank=True,
    )
    registrado_por = models.ForeignKey(
        "auth.User",
        on_delete=models.PROTECT,
        related_name="seguimientos_registrados",
        verbose_name="Registrado por",
        editable=False,
    )
    fecha_registro = models.DateTimeField(
        "Fecha de registro",
        auto_now_add=True,
    )

    class Meta:
        verbose_name = "Seguimiento"
        verbose_name_plural = "Seguimientos"
        ordering = ["-fecha_seguimiento", "-fecha_registro"]

    def __str__(self):
        return f"Seguimiento {self.pk} - Caso {self.caso_id}"
    
        
class CambioEstadoCaso(models.Model):
    caso = models.ForeignKey(
        Caso,
        on_delete=models.PROTECT,
        related_name="cambios_estado",
        verbose_name="Caso",
    )
    estado_anterior = models.CharField(
        "Estado anterior",
        max_length=20,
        choices=Caso.Estado.choices,
    )
    estado_nuevo = models.CharField(
        "Estado nuevo",
        max_length=20,
        choices=Caso.Estado.choices,
    )
    motivo = models.TextField("Motivo del cambio")
    registrado_por = models.ForeignKey(
        "auth.User",
        on_delete=models.PROTECT,
        related_name="cambios_estado_registrados",
        verbose_name="Registrado por",
        editable=False,
    )
    fecha_registro = models.DateTimeField(
        "Fecha del cambio",
        auto_now_add=True,
    )

    class Meta:
        verbose_name = "Cambio de estado del caso"
        verbose_name_plural = "Cambios de estado del caso"
        ordering = ["-fecha_registro", "-pk"]

    def __str__(self):
        return (
            f"Caso {self.caso_id}: "
            f"{self.get_estado_anterior_display()} → "
            f"{self.get_estado_nuevo_display()}"
        )