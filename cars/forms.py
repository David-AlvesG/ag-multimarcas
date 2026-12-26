from django import forms
from cars.models import Brand, Car, InterestedContact


class CarModelForm(forms.ModelForm):
    brand = forms.ModelChoiceField(
        queryset=Brand.objects.order_by('name'),
        empty_label='Selecione uma marca',
        label='Marca',
    )

    class Meta:
        model = Car
        exclude = ('owner', 'status')
        labels = {
            'model': 'Modelo',
            'brand': 'Marca',
            'factory_year': 'Ano de fabricação',
            'model_year': 'Ano do modelo',
            'plate': 'Placa',
            'value': 'Valor',
            'photo': 'Foto',
            'bio': 'Descrição',
        }
        help_texts = {
            'plate': 'Informe a placa do veículo.',
            'photo': 'Selecione uma imagem do veículo.',
        }


    def clean_value(self):
        value = self.cleaned_data.get('value')
        if value is not None and value < 20000:
            self.add_error('value', 'Valor mínimo do carro deve ser de R$20.000')
        return value

    def clean_factory_year(self):
        factory_year = self.cleaned_data.get('factory_year')
        if factory_year is not None and factory_year < 1975:
            self.add_error('factory_year', 'Não é possível cadastrar carros fabricados antes de 1975')
        return factory_year


class InterestedContactForm(forms.ModelForm):
    class Meta:
        model = InterestedContact
        exclude = ('car',)
        labels = {
            'name': 'Nome',
            'phone': 'Telefone',
            'email': 'E-mail',
            'message': 'Mensagem',
        }
