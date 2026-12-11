from django import forms
from .models import Booking

class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["comment"]
        widgets = {"comment": forms.Textarea(attrs={"rows": 3, "placeholder": "Например: Впервые на занятии"})}
        labels = {"comment": "Комментарий для тренера"}

class TrainingFilterForm(forms.Form):
    q = forms.CharField(required=False, label="Название", widget=forms.TextInput(attrs={"placeholder": "Например, утренняя"}))
    direction = forms.ChoiceField(required=False, label="Направление", choices=())

    def __init__(self, *args, **kwargs):
        directions = kwargs.pop("directions", [])
        super().__init__(*args, **kwargs)
        self.fields["direction"].choices = [("", "Все направления")] + [(d, d) for d in directions]
