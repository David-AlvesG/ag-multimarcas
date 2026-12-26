from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from django import template


register = template.Library()


@register.filter
def br_currency(value):
    if value in (None, ''):
        return '0,00'

    try:
        amount = Decimal(str(value)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError):
        return str(value)

    integer, decimal = f'{abs(amount):.2f}'.split('.')
    first_group_length = ((len(integer) - 1) % 3) + 1
    groups = [integer[:first_group_length]]
    groups.extend(
        integer[index:index + 3]
        for index in range(first_group_length, len(integer), 3)
    )
    integer_with_separator = '.'.join(groups)

    return f'{"-" if amount < 0 else ""}{integer_with_separator},{decimal}'
