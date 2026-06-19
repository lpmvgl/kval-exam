from django import forms

from .models import Entry


class EntryForm(forms.ModelForm):
    class Meta:
        model = Entry
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["when"].widget = forms.DateInput(format="%Y-%m-%d")
        self.fields["when"].input_formats = ["%Y-%m-%d"]
        for bound_field in self.fields.values():
            widget = bound_field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs.update({"class": "form-check-input"})
            elif isinstance(widget, forms.DateInput):
                widget.attrs.update({"class": "form-control", "type": "date"})
            else:
                widget.attrs.update({"class": "form-control"})
