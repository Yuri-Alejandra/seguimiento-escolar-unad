from django.db.models import Q

from .models import Alerta, Caso


def consulta_general(usuario):
    if not usuario.is_authenticated:
        return False

    return (
        usuario.is_superuser
        or usuario.groups.filter(
            name__in=("Coordinador", "Directivo", "Consulta")
        ).exists()
    )


def casos_visibles(usuario):
    casos = Caso.objects.all()

    if not usuario.is_authenticated:
        return casos.none()

    if consulta_general(usuario):
        return casos

    if usuario.groups.filter(name="Orientador").exists():
        return casos.filter(responsable=usuario)

    return casos.none()


def alertas_visibles(usuario):
    alertas = Alerta.objects.all()

    if not usuario.is_authenticated:
        return alertas.none()

    if consulta_general(usuario):
        return alertas

    condicion = Q(pk__in=[])

    if usuario.groups.filter(name="Docente").exists():
        condicion |= Q(registrada_por=usuario)

    if usuario.groups.filter(name="Orientador").exists():
        condicion |= Q(caso__responsable=usuario)

    return alertas.filter(condicion).distinct()