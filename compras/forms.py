from django import forms
from django.forms import inlineformset_factory

from .models import ProyectoContrato, Requisicion, RequisicionPartida


class RequisicionForm(forms.ModelForm):
    class Meta:
        model = Requisicion
        fields = ['proyecto', 'fecha_solicitud']
        widgets = {
            'proyecto': forms.Select(attrs={'class': 'form-select'}),
            'fecha_solicitud': forms.DateInput(
                attrs={'type': 'date', 'class': 'form-control'}, format='%Y-%m-%d'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Solo proyectos activos en la lista desplegable
        self.fields['proyecto'].queryset = ProyectoContrato.objects.filter(activo=True)


PartidaFormSet = inlineformset_factory(
    Requisicion, RequisicionPartida,
    fields=['descripcion', 'cantidad', 'unidad'],
    extra=5, can_delete=False,
)