from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.cache import never_cache

from .forms import PartidaFormSet, RequisicionForm
from .models import Requisicion


@never_cache
@login_required
def dashboard(request):
    """Dashboard de compras: resumen del mes en curso."""
    hoy = timezone.localdate()
    mes = Requisicion.objects.filter(
        fecha_solicitud__year=hoy.year, fecha_solicitud__month=hoy.month,
    ).aggregate(
        total=Count('id'),
        autorizadas=Count('id', filter=Q(estado='AUTORIZADA')),
        pendientes=Count('id', filter=Q(estado='PENDIENTE')),
        rechazadas=Count('id', filter=Q(estado='RECHAZADA')),
    )
    return render(request, 'compras/compras_dashboard.html', mes)


@login_required
def requisiciones_lista(request):
    requisiciones = Requisicion.objects.select_related('solicitante', 'proyecto')
    return render(request, 'compras/lista.html', {'requisiciones': requisiciones})


@login_required
def requisicion_crear(request):
    empleado = getattr(request.user, 'empleado', None)
    if empleado is None:
        messages.error(request, 'Tu usuario no tiene un empleado asociado.')
        return redirect('requisiciones_lista')

    requisicion = Requisicion(solicitante=empleado)

    if request.method == 'POST':
        form = RequisicionForm(request.POST, instance=requisicion)
        formset = PartidaFormSet(request.POST, instance=requisicion)
        if form.is_valid() and formset.is_valid():
            renglones = [f for f in formset.forms if f.cleaned_data]
            if not renglones:
                messages.error(request, 'Agrega al menos un renglón.')
            else:
                with transaction.atomic():
                    form.save()
                    formset.save()
                messages.success(request, f'Requisición {requisicion.folio} guardada.')
                return redirect('requisiciones_lista')
    else:
        form = RequisicionForm(instance=requisicion)
        formset = PartidaFormSet(instance=requisicion)

    return render(request, 'compras/formulario.html', {'form': form, 'formset': formset})


@login_required
def requisicion_imprimir(request, pk):
    requisicion = get_object_or_404(Requisicion, pk=pk)
    partidas = list(requisicion.partidas.all())
    # El formato tiene siempre 16 filas; las que sobran quedan en blanco
    filas = [
        (n, partidas[n - 1] if n <= len(partidas) else None)
        for n in range(1, 17)
    ]

    # Firma del solicitante (None si no tiene cargada)
    firma = getattr(requisicion.solicitante, 'firma', None)

    return render(request, 'compras/formato_requisicion.html', {
        'requisicion': requisicion,
        'filas': filas,
        'firmas': {},   # todavía no tenemos las firmas
        'autorizada': requisicion.estado == 'AUTORIZADA',
        'firma_solicita': firma.imagen if firma and requisicion.estado != 'BORRADOR' else None,
    })