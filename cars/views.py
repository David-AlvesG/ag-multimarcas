from cars.models import Car, InterestedContact
from cars.forms import CarModelForm, InterestedContactForm
from decimal import Decimal, InvalidOperation
from django.db.models import Q
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, CreateView, DetailView, UpdateView, DeleteView
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST
from openai_api.client import get_car_ai_bio


class CarsListView(ListView):
    model = Car
    template_name = 'cars.html'
    context_object_name = 'cars'
    paginate_by = 12

    def get_queryset(self):
        cars = super().get_queryset().select_related('brand')
        search = self.request.GET.get('search', '').strip()
        if search:
            cars = cars.filter(Q(model__icontains=search) | Q(brand__name__icontains=search))

        brand = self.request.GET.get('brand')
        if brand:
            cars = cars.filter(brand_id=brand)

        price_min = self.request.GET.get('price_min')
        if price_min:
            try:
                cars = cars.filter(value__gte=Decimal(price_min))
            except (InvalidOperation, ValueError):
                pass

        price_max = self.request.GET.get('price_max')
        if price_max:
            try:
                cars = cars.filter(value__lte=Decimal(price_max))
            except (InvalidOperation, ValueError):
                pass

        year_min = self.request.GET.get('year_min')
        if year_min:
            try:
                cars = cars.filter(factory_year__gte=int(year_min))
            except (TypeError, ValueError):
                pass

        year_max = self.request.GET.get('year_max')
        if year_max:
            try:
                cars = cars.filter(factory_year__lte=int(year_max))
            except (TypeError, ValueError):
                pass

        sort = self.request.GET.get('sort', 'model')
        allowed_sorts = {
            'model': 'model',
            '-model': '-model',
            'price_asc': 'value',
            'price_desc': '-value',
            'year_asc': 'factory_year',
            'year_desc': '-factory_year',
        }
        return cars.order_by(allowed_sorts.get(sort, 'model'))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from cars.models import Brand
        context['brands'] = Brand.objects.all().order_by('name')
        context['years'] = (
            Car.objects.exclude(factory_year__isnull=True)
            .values_list('factory_year', flat=True)
            .distinct()
            .order_by('-factory_year')
        )
        return context


class CarDetailView(DetailView):
    model = Car
    template_name = 'car_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['contact_form'] = InterestedContactForm()
        user = self.request.user
        if user.is_authenticated and (
            self.object.owner_id == user.id or user.is_staff or user.is_superuser
        ):
            context['contacts'] = InterestedContact.objects.filter(car=self.object)
        return context


class NewCarCreateView(LoginRequiredMixin, CreateView):
    model = Car
    form_class = CarModelForm
    template_name = 'new_car.html'
    success_url = '/cars/'
    login_url = 'login'

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class CarOwnerOrAdminMixin(UserPassesTestMixin):
    def test_func(self):
        car = self.get_object()
        user = self.request.user
        return bool(user.is_authenticated and (car.owner == user or user.is_staff or user.is_superuser))


class CarUpdateView(LoginRequiredMixin, CarOwnerOrAdminMixin, UpdateView):
    model = Car
    form_class = CarModelForm
    template_name = 'car_update.html'
    login_url = 'login'

    def get_success_url(self):
        return reverse_lazy('car_detail', kwargs={'pk': self.object.pk})


class CarDeleteView(LoginRequiredMixin, CarOwnerOrAdminMixin, DeleteView):
    model = Car
    template_name = 'car_delete.html'
    success_url = '/cars/'
    login_url = 'login'


@require_POST
def register_interest(request, pk):
    car = get_object_or_404(Car, pk=pk)
    form = InterestedContactForm(request.POST)
    if form.is_valid():
        contact = form.save(commit=False)
        contact.car = car
        contact.save()
        messages.success(request, 'Contato registrado. Em breve entraremos em contato.')
    else:
        messages.error(request, 'Confira os dados do contato e tente novamente.')
    return redirect('car_detail', pk=car.pk)


@require_POST
def update_car_status(request, pk):
    car = get_object_or_404(Car, pk=pk)
    user = request.user
    if not user.is_authenticated or not (
        car.owner_id == user.id or user.is_staff or user.is_superuser
    ):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied

    status = request.POST.get('status')
    if status not in Car.Status.values:
        messages.error(request, 'Estado do anúncio inválido.')
    else:
        car.status = status
        car.save(update_fields=['status'])
        messages.success(request, 'Estado do anúncio atualizado.')
    return redirect('car_detail', pk=car.pk)


@require_POST
def generate_car_bio(request, pk):
    if not request.user.is_authenticated:
        return redirect('login')

    car = get_object_or_404(Car, pk=pk)
    if car.owner != request.user and not request.user.is_staff and not request.user.is_superuser:
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied

    if car.bio and car.bio.strip():
        messages.warning(request, 'O carro já possui uma descrição; ela não foi substituída.')
        return redirect('car_detail', pk=car.pk)

    try:
        car.bio = get_car_ai_bio(car.model, car.brand, car.model_year)
        car.save(update_fields=['bio'])
        messages.success(request, 'Descrição gerada pela IA.')
    except Exception as exc:
        messages.error(request, f'Não foi possível gerar a descrição: {exc}')

    return redirect('car_detail', pk=car.pk)
