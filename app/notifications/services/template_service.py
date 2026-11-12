from django.template import Context, Template

from apps.notifications.models import NotificationTemplate


def render_notification_template(
    *,
    event_type,
    channel,
    context,
):

    template = (
        NotificationTemplate.objects.filter(
            event_type=event_type,
            channel=channel,
            is_active=True,
        ).order_by("-version").first()
    )

    if template is None:
        return None

    template_context = Context(
        context or {},
        autoescape=True,
    )

    title = Template(
        template.title_template
    ).render(template_context)

    message = Template(
        template.message_template
    ).render(template_context)

    return {
        "title": title,
        "message": message,
        "template_version": template.version,
    }