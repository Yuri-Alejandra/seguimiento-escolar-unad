import csv

from django import forms
from django.contrib.admin.views.decorators import staff_member_required
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone
from django.core.paginator import Paginator
from .acceso import casos_visibles

from .models import Caso


class FiltroCasosForm(forms.Form):
    estado = forms.ChoiceField(
        required=False,
        choices=[("", "Todos")] + list(Caso.Estado.choices),
    )
    responsable = forms.ModelChoiceField(
        queryset=Caso._meta.get_field(
            "responsable"
        ).remote_field.model.objects.all().order_by("username"),
        required=False,
        empty_label="Todos",
    )
    sede = forms.CharField(required=False, max_length=100)
    grado = forms.CharField(required=False, max_length=30)
    desde = forms.DateField(
        required=False,
        label="Apertura desde",
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    hasta = forms.DateField(
        required=False,
        label="Apertura hasta",
        widget=forms.DateInput(attrs={"type": "date"}),
    )

    def clean(self):
        datos = super().clean()
        desde = datos.get("desde")
        hasta = datos.get("hasta")

        if desde and hasta and desde > hasta:
            raise forms.ValidationError(
                "La fecha inicial no puede superar la fecha final."
            )

        return datos


def celda_csv(valor):
    texto = str(valor)
    if texto.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + texto
    return texto


@staff_member_required
def reporte_casos(request):
    if not request.user.has_perm("seguimiento.view_caso"):
        raise PermissionDenied

    formulario = FiltroCasosForm(request.GET)
    casos = casos_visibles(request.user).select_related(
        "alerta__estudiante", "responsable"
    ).order_by("-fecha_apertura", "-pk")

    valido = formulario.is_valid()

    if valido:
        datos = formulario.cleaned_data

        if datos["estado"]:
            casos = casos.filter(estado=datos["estado"])
        if datos["responsable"]:
            casos = casos.filter(responsable=datos["responsable"])
        if datos["sede"]:
            casos = casos.filter(
                alerta__estudiante__sede__icontains=datos["sede"]
            )
        if datos["grado"]:
            casos = casos.filter(
                alerta__estudiante__grado__iexact=datos["grado"]
            )
        if datos["desde"]:
            casos = casos.filter(
                fecha_apertura__date__gte=datos["desde"]
            )
        if datos["hasta"]:
            casos = casos.filter(
                fecha_apertura__date__lte=datos["hasta"]
            )
    else:
        casos = casos.none()

    if valido and request.GET.get("exportar") == "csv":
        respuesta = HttpResponse(
            content_type="text/csv; charset=utf-8"
        )
        respuesta["Content-Disposition"] = (
            'attachment; filename="reporte_casos.csv"'
        )
        respuesta.write("\ufeff")
        escritor = csv.writer(respuesta, delimiter=";")
        escritor.writerow([
            "Caso", "Estudiante", "Nombres", "Apellidos",
            "Sede", "Grado", "Responsable", "Estado",
            "Fecha de apertura",
        ])

        for caso in casos:
            estudiante = caso.alerta.estudiante
            escritor.writerow([
                celda_csv(valor) for valor in [
                    caso.pk,
                    estudiante.identificador,
                    estudiante.nombres,
                    estudiante.apellidos,
                    estudiante.sede,
                    estudiante.grado,
                    caso.responsable.get_username(),
                    caso.get_estado_display(),
                    timezone.localtime(
                        caso.fecha_apertura
                    ).strftime("%Y-%m-%d %H:%M"),
                ]
            ])

        return respuesta

    paginador = Paginator(casos, 50)
    pagina = paginador.get_page(request.GET.get("pagina"))

    parametros = request.GET.copy()
    parametros.pop("pagina", None)
    parametros.pop("exportar", None)

    return render(request, "seguimiento/reporte_casos.html", {
        "formulario": formulario,
        "casos": pagina.object_list,
        "total": paginador.count,
        "pagina": pagina,
        "filtros_url": parametros.urlencode(),
    })