from django import template

register = template.Library()


@register.filter(name='author_position')
def author_position(user):
    try:
        emp = user.employee_profile
        if emp.position:
            return emp.position.name
    except Exception:
        pass
    return ''


@register.filter(name='author_avatar')
def author_avatar(user):
    try:
        emp = user.employee_profile
        if emp.avatar:
            return emp.avatar.url
    except Exception:
        pass
    return ''


@register.filter(name='initials')
def initials(name):
    if not name:
        return '?'
    parts = name.strip().split()
    if len(parts) >= 2:
        return (parts[0][0] + parts[1][0]).upper()
    return name[0].upper()
