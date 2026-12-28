from django.conf import settings
from django.db import models
from django.utils import timezone
from django.db.models import Max
import uuid


class ProyectoContrato(models.Model):
    codigo = models.CharField(max_length=40, unique=True)
    nombre = models.CharField(max_length=150)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.codigo} - {self.nombre}'


class Requisicion(models.Model):
    anio = models.PositiveSmallIntegerField(editable=False)
    consecutivo = models.PositiveIntegerField(editable=False)
    departamento = models.CharField(max_length=10, editable=False)
    solicitante = models.ForeignKey('ti.Empleado', on_delete=models.PROTECT)
    proyecto = models.ForeignKey(ProyectoContrato, on_delete=models.PROTECT)
    fecha_solicitud = models.DateField(default=timezone.localdate)
    estado = models.CharField(max_length=10, default='BORRADOR')

    @property
    def folio(self):
        if not self.consecutivo:
            return 'Sin folio'
        return f'REQ-{self.departamento}-{self.consecutivo:03d}-{self.anio % 100:02d}'

    def __str__(self):
        return self.folio

    def save(self, *args, **kwargs):
        if not self.pk:   # solo al crear
            self.anio = self.fecha_solicitud.year
            self.departamento = self.solicitante.departamento
            ultimo = Requisicion.objects.filter(anio=self.anio).aggregate(
                maximo=Max('consecutivo'))['maximo'] or 0
            self.consecutivo = ultimo + 1
        super().save(*args, **kwargs)


class RequisicionPartida(models.Model):
    requisicion = models.ForeignKey(Requisicion, on_delete=models.CASCADE, related_name='partidas')
    descripcion = models.CharField(max_length=300)
    cantidad = models.DecimalField(max_digits=10, decimal_places=2)
    unidad = models.CharField(max_length=30)


def ruta_firma(instance, filename):
    # Nombre impredecible: nadie puede adivinar la dirección de una firma
    extension = filename.rsplit('.', 1)[-1].lower()
    return f'compras/firmas/{uuid.uuid4().hex}.{extension}'


class FirmaEmpleado(models.Model):
    empleado = models.OneToOneField('ti.Empleado', on_delete=models.CASCADE, related_name='firma')
    imagen = models.ImageField(upload_to=ruta_firma)

    def __str__(self):
        return f'Firma de {self.empleado}'