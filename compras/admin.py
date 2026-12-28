from django.contrib import admin
from .models import ProyectoContrato, Requisicion, RequisicionPartida


@admin.register(ProyectoContrato)
class ProyectoContratoAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nombre', 'activo')
    search_fields = ('codigo', 'nombre')


class PartidaInline(admin.TabularInline):
    model = RequisicionPartida
    extra = 1


@admin.register(Requisicion)
class RequisicionAdmin(admin.ModelAdmin):
    list_display = ('id', 'solicitante', 'proyecto', 'fecha_solicitud', 'estado', 'folio')
    inlines = [PartidaInline]