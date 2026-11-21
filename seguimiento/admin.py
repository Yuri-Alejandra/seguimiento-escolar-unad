from django import forms
from django.contrib import admin
from django.db import transaction
from .acceso import casos_visibles, alertas_visibles

from .models import (
    Estudiante, FactorRiesgo, Alerta, Caso,
    Accion, Compromiso, Seguimiento, CambioEstadoCaso,
)
class AccesoRestringidoAdminMixin:
    def get_queryset(self, request):
        consulta = super().get_queryset(request)

        if self.model is Alerta:
            return consulta.filter(
                pk__in=alertas_visibles(request.user)
            )

        if self.model is Caso:
            return consulta.filter(
                pk__in=casos_visibles(request.user)
            )

        if self.model in (Accion, Compromiso, Seguimiento, CambioEstadoCaso):
            return consulta.filter(
                caso__in=casos_visibles(request.user)
            )

        return consulta.none()

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "caso":
            kwargs["queryset"] = casos_visibles(request.user)

        elif db_field.name == "alerta":
            kwargs["queryset"] = alertas_visibles(request.user)

        return super().formfield_for_foreignkey(
            db_field, request, **kwargs
        )
class CasoAdminForm(forms.ModelForm):
    motivo_cambio = forms.CharField(
        label="Motivo del cambio de estado",
        required=False,
        strip=True,
        widget=forms.Textarea(attrs={"rows": 3}),
        help_text="Obligatorio cuando cambies el estado del caso.",
    )

    class Meta:
        model = Caso
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.estado_original = None

        if self.instance.pk:
            self.estado_original = (
                Caso.objects
                .values_list("estado", flat=True)
                .get(pk=self.instance.pk)
            )

    def clean(self):
        cleaned_data = super().clean()
        estado_nuevo = cleaned_data.get("estado")
        motivo = cleaned_data.get("motivo_cambio")

        if (
            self.instance.pk
            and estado_nuevo
            and estado_nuevo != self.estado_original
            and not motivo
        ):
            self.add_error(
                "motivo_cambio",
                "Escribe el motivo para cambiar el estado del caso.",
            )

        return cleaned_data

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
class AlertaAdmin(AccesoRestringidoAdminMixin, admin.ModelAdmin):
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
        
class CambioEstadoCasoInline(admin.StackedInline):
    model = CambioEstadoCaso
    extra = 0
    fields = (
        "estado_anterior",
        "estado_nuevo",
        "motivo",
        "registrado_por",
        "fecha_registro",
    )
    readonly_fields = fields
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(Caso)
class CasoAdmin(AccesoRestringidoAdminMixin, admin.ModelAdmin):
    form = CasoAdminForm

    inlines = (
        AccionInline,
        CompromisoInline,
        SeguimientoInline,
        CambioEstadoCasoInline,
    )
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
    list_select_related = (
        "alerta__estudiante",
        "responsable",
    )
    change_form_template = "admin/seguimiento/caso/change_form.html"

    def change_view(self, request, object_id, form_url="", extra_context=None):
        contexto = dict(extra_context or {})
        eventos = []
        caso = self.get_object(request, object_id)

        if caso is not None and self.has_view_or_change_permission(request, caso):
            eventos.append({
                "fecha": caso.fecha_apertura,
                "tipo": "Apertura del caso",
                "detalle": (
                    f"Responsable actual: {caso.responsable}. "
                    "El modelo no conserva el responsable inicial."
                ),
                "autor": "No registrado en el modelo",
            })

            fuentes = (
                (
                    "seguimiento.view_accion",
                    caso.acciones,
                    "Acción",
                    "registrada_por",
                ),
                (
                    "seguimiento.view_compromiso",
                    caso.compromisos,
                    "Compromiso",
                    "registrado_por",
                ),
                (
                    "seguimiento.view_seguimiento",
                    caso.seguimientos,
                    "Seguimiento",
                    "registrado_por",
                ),
                (
                    "seguimiento.view_cambioestadocaso",
                    caso.cambios_estado,
                    "Cambio de estado",
                    "registrado_por",
                ),
            )

            for permiso, relacion, tipo, campo_autor in fuentes:
                if not request.user.has_perm(permiso):
                    continue

                registros = relacion.select_related(campo_autor).all()

                for registro in registros:
                    if tipo == "Acción":
                        detalle = (
                            f"{registro.descripcion} "
                            f"Fecha de acción: "
                            f"{registro.fecha_accion:%d/%m/%Y}."
                        )

                    elif tipo == "Compromiso":
                        detalle = (
                            f"{registro.descripcion} "
                            f"Responsable: {registro.responsable}. "
                            f"Fecha límite: "
                            f"{registro.fecha_limite:%d/%m/%Y}. "
                            f"Estado: {registro.get_estado_display()}."
                        )

                    elif tipo == "Seguimiento":
                        detalle = (
                            f"Fecha del seguimiento: "
                            f"{registro.fecha_seguimiento:%d/%m/%Y}. "
                            f"Responsable: {registro.responsable or 'Sin asignar'}. "
                            f"Estado: {registro.get_estado_display()}. "
                            f"Avances: {registro.avances}. "
                            f"Resultados: {registro.resultados}."
                        )

                    else:
                        detalle = (
                            f"{registro.get_estado_anterior_display()} → "
                            f"{registro.get_estado_nuevo_display()}. "
                            f"Motivo: {registro.motivo}"
                        )

                    eventos.append({
                        "fecha": registro.fecha_registro,
                        "tipo": tipo,
                        "detalle": detalle,
                        "autor": getattr(registro, campo_autor),
                    })

            eventos.sort(key=lambda evento: evento["fecha"])

        contexto["cronologia"] = eventos

        return super().change_view(
            request,
            object_id,
            form_url,
            extra_context=contexto,
        )

    @transaction.atomic
    def save_model(self, request, obj, form, change):
        estado_anterior = None

        if change:
            caso_anterior = (
                Caso.objects
                .select_for_update()
                .get(pk=obj.pk)
            )
            estado_anterior = caso_anterior.estado

        super().save_model(request, obj, form, change)

        if change and estado_anterior != obj.estado:
            CambioEstadoCaso.objects.create(
                caso=obj,
                estado_anterior=estado_anterior,
                estado_nuevo=obj.estado,
                motivo=form.cleaned_data["motivo_cambio"],
                registrado_por=request.user,
            )

@admin.register(Accion)
class AccionAdmin(AccesoRestringidoAdminMixin, admin.ModelAdmin):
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
class CompromisoAdmin(AccesoRestringidoAdminMixin, admin.ModelAdmin):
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

class SeguimientoAdminForm(forms.ModelForm):
    class Meta:
        model = Seguimiento
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if not self.instance.pk:
            self.fields["estado"].initial = Seguimiento.Estado.PENDIENTE

    def clean(self):
        cleaned_data = super().clean()

        if cleaned_data.get("estado") == Seguimiento.Estado.REALIZADO:
            for campo in ("avances", "resultados"):
                if not (cleaned_data.get(campo) or "").strip():
                    self.add_error(
                        campo,
                        "Completa este campo para marcar el seguimiento "
                        "como realizado.",
                    )

        return cleaned_data        

@admin.register(Seguimiento)
class SeguimientoAdmin(AccesoRestringidoAdminMixin, admin.ModelAdmin):
    form = SeguimientoAdminForm

    list_display = (
        "id",
        "caso",
        "fecha_seguimiento",
        "responsable",
        "estado",
    )
    list_filter = (
        "estado",
        "responsable",
        "fecha_seguimiento",
    )
    search_fields = (
        "avances",
        "resultados",
        "caso__alerta__estudiante__identificador",
        "responsable__username",
    )
    readonly_fields = ("registrado_por", "fecha_registro")
    list_select_related = (
        "caso__alerta__estudiante",
        "responsable",
        "registrado_por",
    )

    def save_model(self, request, obj, form, change):
        if not change:
            obj.registrado_por = request.user

        super().save_model(request, obj, form, change)  