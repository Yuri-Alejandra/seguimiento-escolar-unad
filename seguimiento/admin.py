from django.contrib import admin
from .models import (
    Estudiante, FactorRiesgo, Alerta, Caso,
    Accion, Compromiso, Seguimiento,
)

@admin.register(Estudiante)
class EstudianteAdmin(admin.ModelAdmin):
    list_display = (
        "identificador", "nombres", "apellidos",
        "grado", "sede", "activo",
    )
    search_fields = ("identificador", "nombres", "apellidos")
    list_filter = ("grado", "sede", "activo")
    readonly_fields = ("fecha_registro",)


@admin.register(FactorRiesgo)
class FactorRiesgoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "activo")
    search_fields = ("nombre",)
    list_filter = ("activo",)


@admin.register(Alerta)
class AlertaAdmin(admin.ModelAdmin):
    list_display = (
        "id", "estudiante", "prioridad",
        "registrada_por", "fecha_registro",
    )
    search_fields = (
        "estudiante__identificador",
        "estudiante__nombres",
        "estudiante__apellidos",
        "descripcion",
    )
    list_filter = ("prioridad", "fecha_registro")
    readonly_fields = ("registrada_por", "fecha_registro")
    filter_horizontal = ("factores_riesgo",)
    list_select_related = ("estudiante", "registrada_por")

    def save_model(self, request, obj, form, change):
        if not change:
            obj.registrada_por = request.user
        super().save_model(request, obj, form, change)
        
class AccionInline(admin.StackedInline):
    model = Accion
    extra = 0
    fields = (
        "descripcion", "fecha_accion",
        "registrada_por", "fecha_registro",
    )
    readonly_fields = fields
    can_delete = False
    show_change_link = True

    def has_add_permission(self, request, obj=None):
        return False


class CompromisoInline(admin.StackedInline):
    model = Compromiso
    extra = 0
    fields = (
        "descripcion", "responsable", "fecha_limite",
        "estado", "registrado_por", "fecha_registro",
    )
    readonly_fields = fields
    can_delete = False
    show_change_link = True

    def has_add_permission(self, request, obj=None):
        return False


class SeguimientoInline(admin.StackedInline):
    model = Seguimiento
    extra = 0
    fields = (
        "fecha_seguimiento", "avances", "resultados",
        "registrado_por", "fecha_registro",
    )
    readonly_fields = fields
    can_delete = False
    show_change_link = True

    def has_add_permission(self, request, obj=None):
        return False
        
@admin.register(Caso)
class CasoAdmin(admin.ModelAdmin):



    inlines = (AccionInline, CompromisoInline, SeguimientoInline)
    list_display = (
        "id", "alerta", "responsable",
        "estado", "fecha_apertura",
    )
    search_fields = (
        "alerta__estudiante__identificador",
        "alerta__estudiante__nombres",
        "alerta__estudiante__apellidos",
    )
    list_filter = ("estado", "responsable")
    readonly_fields = ("fecha_apertura",)
    list_select_related = ("alerta__estudiante", "responsable")

@admin.register(Accion)
class AccionAdmin(admin.ModelAdmin):
    list_display = (
        "id", "caso", "fecha_accion",
        "registrada_por", "fecha_registro",
    )
    search_fields = (
        "descripcion",
        "caso__alerta__estudiante__identificador",
    )
    list_filter = ("fecha_accion",)
    readonly_fields = ("registrada_por", "fecha_registro")
    list_select_related = (
        "caso__alerta__estudiante",
        "registrada_por",
    )

    def save_model(self, request, obj, form, change):
        if not change:
            obj.registrada_por = request.user
        super().save_model(request, obj, form, change)

@admin.register(Compromiso)
class CompromisoAdmin(admin.ModelAdmin):
    list_display = (
        "id", "caso", "responsable",
        "fecha_limite", "estado",
    )
    search_fields = (
        "descripcion",
        "responsable",
        "caso__alerta__estudiante__identificador",
    )
    list_filter = ("estado", "fecha_limite")
    readonly_fields = ("registrado_por", "fecha_registro")
    list_select_related = ("caso__alerta__estudiante",)

    def save_model(self, request, obj, form, change):
        if not change:
            obj.registrado_por = request.user
        super().save_model(request, obj, form, change)

@admin.register(Seguimiento)
class SeguimientoAdmin(admin.ModelAdmin):
    list_display = (
        "id", "caso", "fecha_seguimiento",
        "registrado_por", "fecha_registro",
    )
    search_fields = (
        "avances",
        "resultados",
        "caso__alerta__estudiante__identificador",
    )
    list_filter = ("fecha_seguimiento",)
    readonly_fields = ("registrado_por", "fecha_registro")
    list_select_related = (
        "caso__alerta__estudiante",
        "registrado_por",
    )

    def save_model(self, request, obj, form, change):
        if not change:
            obj.registrado_por = request.user
        super().save_model(request, obj, form, change)        