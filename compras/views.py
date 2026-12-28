import logging

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db import transaction
from django.shortcuts import redirect
from .forms import PartidaFormSet, RequisicionForm
from .models import Requisicion
from django.views.decorators.cache import never_cache


logger = logging.getLogger(__name__)

@never_cache
@login_required
def dashboard(request):
    """Renderiza el dashboard de compras."""



    return render(request, 'compras/compras_dashboard.html', {})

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
    return render(request, 'compras/formato_requisicion.html', {
        'requisicion': requisicion,
        'filas': filas,
        'firmas': {},          # todavía no tenemos las firmas
        'autorizada': requisicion.estado == 'AUTORIZADA',
        'formato': {
            'empresa': 'Multiservicio DOSA de Ingeniería Aplicada',
            'titulo': 'REQUISICIÓN DE COMPRA',
            'codigo': 'FOR06-PRO-CCC-COM-01',
            'revision': 'A000',
            'fecha_emision': '01 DE NOVIEMBRE DEL 2025',
            'fecha_ultima_revision': '01 DE NOVIEMBRE DEL 2025',
        },
    })