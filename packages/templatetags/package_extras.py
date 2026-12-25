import re
from django import template
from django.utils.html import escape
from django.utils.safestring import mark_safe

register = template.Library()

DAY_HEADING_RE = re.compile(r'^Day\s+\d+', re.IGNORECASE)


@register.filter
def bulletize(text):
    """
    Converts plain text with line breaks into an HTML bullet list.
    Lines starting with "Day 1", "Day 2", etc. become section headings
    (used for the Itinerary field). Everything else becomes a <li>.
    """
    if not text:
        return ''

    lines = [line.strip() for line in text.split('\n')]
    html = []
    in_list = False

    for line in lines:
        if not line:
            continue
        if DAY_HEADING_RE.match(line):
            if in_list:
                html.append('</ul>')
                in_list = False
            html.append(f'<h4 class="pkg-day-heading">{escape(line)}</h4>')
        else:
            if not in_list:
                html.append('<ul class="pkg-bullet-list">')
                in_list = True
            html.append(f'<li>{escape(line)}</li>')

    if in_list:
        html.append('</ul>')

    return mark_safe(''.join(html))

@register.filter
def inr(value):
    """
    Formats a number in Indian numbering style: 11100 -> 11,100
    100000 -> 1,00,000. Falls back to the raw value if it can't parse.
    """
    if value is None or value == '':
        return ''
    try:
        num = int(round(float(value)))
    except (TypeError, ValueError):
        return value

    negative = num < 0
    s = str(abs(num))

    if len(s) <= 3:
        formatted = s
    else:
        last3 = s[-3:]
        rest = s[:-3]
        parts = []
        while len(rest) > 2:
            parts.insert(0, rest[-2:])
            rest = rest[:-2]
        if rest:
            parts.insert(0, rest)
        formatted = ','.join(parts) + ',' + last3

    return f"-{formatted}" if negative else formatted