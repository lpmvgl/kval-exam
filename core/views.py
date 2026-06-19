from django.contrib.messages.views import SuccessMessageMixin
from django.http import HttpResponse
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .forms import EntryForm
from .models import Entry


def ping(request):
    return HttpResponse("ok", content_type="text/plain")


class EntryList(ListView):
    model = Entry
    template_name = "core/entry_list.html"
    context_object_name = "entries"


class EntryCreate(SuccessMessageMixin, CreateView):
    model = Entry
    form_class = EntryForm
    template_name = "core/entry_form.html"
    success_url = reverse_lazy("entry-list")
    success_message = "Элемент добавлен."

    def form_invalid(self, form):
        return self.render_to_response(self.get_context_data(form=form), status=400)


class EntryUpdate(SuccessMessageMixin, UpdateView):
    model = Entry
    form_class = EntryForm
    template_name = "core/entry_form.html"
    success_url = reverse_lazy("entry-list")
    success_message = "Элемент обновлён."

    def form_invalid(self, form):
        return self.render_to_response(self.get_context_data(form=form), status=400)


class EntryDelete(DeleteView):
    model = Entry
    template_name = "core/entry_confirm_delete.html"
    success_url = reverse_lazy("entry-list")
