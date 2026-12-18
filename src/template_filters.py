from datetime import timedelta

def hhmm(value):
    if value is None:
        return ""
    if isinstance(value, timedelta):
        minutes = value.total_seconds() // 60
        return f"{int(minutes // 60):02d}:{int(minutes % 60):02d}"
    if hasattr(value, 'strftime'):
        return value.strftime("%H:%M")
    return str(value)[:5]

def register_filters(app):
    app.add_template_filter(hhmm, 'hhmm')