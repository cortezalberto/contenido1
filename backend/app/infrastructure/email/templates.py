"""Centralized Email Templates.

This module provides consistent email templates for all email notifications
in the Aula AI platform, ensuring uniform styling and branding.
"""

from dataclasses import dataclass
from typing import Final

from app.domain.constants import (
    STATUS_COLORS,
    WORKFLOW_STATUS_LABELS,
    WORKFLOW_TYPE_LABELS,
)
from app.domain.entities.workflow import WorkflowStatus, WorkflowType


# =============================================================================
# Role Labels (for email templates)
# =============================================================================

ROLE_LABELS: Final[dict[str, str]] = {
    "pending": "Pendiente",
    "admin": "Administrador",
    "engineer": "Ingeniero de Contenido",
    "teacher": "Docente",
}


# =============================================================================
# Base Email Styles
# =============================================================================

BASE_STYLES: Final[str] = """
body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; margin: 0; padding: 0; }
.container { max-width: 600px; margin: 0 auto; padding: 20px; }
.header { background: #4F46E5; color: white; padding: 20px; text-align: center; border-radius: 5px 5px 0 0; }
.header h1 { margin: 0; font-size: 24px; }
.content { padding: 30px; background: #f9fafb; }
.button { display: inline-block; background: #4F46E5; color: white !important;
          padding: 12px 30px; text-decoration: none; border-radius: 5px;
          margin: 20px 0; font-weight: bold; }
.button:hover { background: #4338CA; }
.warning { background: #FEF3C7; border-left: 4px solid #F59E0B;
          padding: 10px 15px; margin: 20px 0; border-radius: 0 5px 5px 0; }
.details { background: white; padding: 15px; border-radius: 5px; margin-top: 20px; }
.details ul { margin: 10px 0; padding-left: 20px; }
.role-box { background: white; padding: 15px; border-radius: 5px;
           margin: 15px 0; text-align: center; }
.arrow { font-size: 24px; color: #4F46E5; margin: 10px 0; }
.footer { text-align: center; padding: 20px; color: #666; font-size: 12px;
         background: #f3f4f6; border-radius: 0 0 5px 5px; }
.url-text { word-break: break-all; color: #4F46E5; font-size: 14px; }
"""

FOOTER_TEXT: Final[str] = "© 2024 Aula AI - Plataforma de Generación de Contenido Educativo"


# =============================================================================
# Email Template Dataclass
# =============================================================================

@dataclass
class EmailTemplate:
    """Container for email content."""

    subject: str
    html: str
    text: str


# =============================================================================
# Template Rendering Functions
# =============================================================================

def render_base_email(content: str, title: str = "Aula AI") -> str:
    """Wrap content in the base email template."""
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        {BASE_STYLES}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Aula AI</h1>
        </div>
        <div class="content">
            {content}
        </div>
        <div class="footer">
            <p>{FOOTER_TEXT}</p>
        </div>
    </div>
</body>
</html>"""


def render_verification_email(
    user_name: str,
    verification_url: str,
) -> EmailTemplate:
    """Render email verification template."""
    content_html = f"""
<h2>¡Hola {user_name}!</h2>
<p>Gracias por registrarte en Aula AI. Para completar tu registro,
   por favor verifica tu dirección de correo electrónico.</p>
<p style="text-align: center;">
    <a href="{verification_url}" class="button">Verificar Email</a>
</p>
<p>Si no puedes hacer clic en el botón, copia y pega el siguiente
   enlace en tu navegador:</p>
<p class="url-text">{verification_url}</p>
<p>Este enlace expirará en 24 horas.</p>
<p>Si no has creado esta cuenta, puedes ignorar este correo.</p>
"""

    text_content = f"""¡Hola {user_name}!

Gracias por registrarte en Aula AI. Para completar tu registro,
por favor verifica tu dirección de correo electrónico visitando:

{verification_url}

Este enlace expirará en 24 horas.

Si no has creado esta cuenta, puedes ignorar este correo.

{FOOTER_TEXT}
"""

    return EmailTemplate(
        subject="Verifica tu cuenta - Aula AI",
        html=render_base_email(content_html, "Verificar cuenta"),
        text=text_content,
    )


def render_password_reset_email(
    user_name: str,
    reset_url: str,
) -> EmailTemplate:
    """Render password reset template."""
    content_html = f"""
<h2>Hola {user_name},</h2>
<p>Hemos recibido una solicitud para restablecer la contraseña de tu cuenta.</p>
<p style="text-align: center;">
    <a href="{reset_url}" class="button">Restablecer Contraseña</a>
</p>
<p>Si no puedes hacer clic en el botón, copia y pega el siguiente
   enlace en tu navegador:</p>
<p class="url-text">{reset_url}</p>
<div class="warning">
    <strong>⚠️ Importante:</strong> Este enlace expirará en 1 hora.
</div>
<p>Si no has solicitado restablecer tu contraseña, puedes ignorar
   este correo. Tu cuenta seguirá siendo segura.</p>
"""

    text_content = f"""Hola {user_name},

Hemos recibido una solicitud para restablecer la contraseña de tu cuenta.

Visita el siguiente enlace para restablecer tu contraseña:
{reset_url}

⚠️ Este enlace expirará en 1 hora.

Si no has solicitado restablecer tu contraseña, puedes ignorar este correo.
Tu cuenta seguirá siendo segura.

{FOOTER_TEXT}
"""

    return EmailTemplate(
        subject="Restablecer contraseña - Aula AI",
        html=render_base_email(content_html, "Restablecer contraseña"),
        text=text_content,
    )


def render_workflow_notification_email(
    user_name: str,
    workflow_type: str,
    workflow_status: str,
    subject_name: str,
    details: dict | None = None,
) -> EmailTemplate:
    """Render workflow notification template."""
    # Get color and labels
    color = STATUS_COLORS.get(workflow_status.lower(), "#6B7280")

    # Try to get workflow status label from enum
    try:
        status_enum = WorkflowStatus(workflow_status)
        status_label = WORKFLOW_STATUS_LABELS.get(status_enum, workflow_status)
    except ValueError:
        status_label = workflow_status.replace("_", " ").title()

    # Try to get workflow type label from enum
    try:
        type_enum = WorkflowType(workflow_type)
        workflow_label = WORKFLOW_TYPE_LABELS.get(type_enum, workflow_type)
    except ValueError:
        workflow_label = workflow_type.replace("_", " ").title()

    # Build details HTML if provided
    details_html = ""
    if details:
        details_items = "".join(
            f"<li><strong>{key}:</strong> {value}</li>"
            for key, value in details.items()
        )
        details_html = f'<div class="details"><h3>Detalles:</h3><ul>{details_items}</ul></div>'

    content_html = f"""
<h2>Hola {user_name},</h2>
<p>El proceso de <strong>{workflow_label}</strong> para la materia
   <strong>{subject_name}</strong> ha finalizado.</p>
<p>Estado: <span style="display: inline-block; background: {color}; color: white;
   padding: 5px 15px; border-radius: 20px; font-weight: bold;">{status_label}</span></p>
{details_html}
<p style="margin-top: 20px;">
    Puedes revisar los resultados en tu panel de control.
</p>
"""

    # Build details text if provided
    details_text = ""
    if details:
        details_text = "\nDetalles:\n" + "\n".join(
            f"- {key}: {value}" for key, value in details.items()
        )

    text_content = f"""Hola {user_name},

El proceso de {workflow_label} para la materia {subject_name} ha finalizado.

Estado: {status_label}
{details_text}

Puedes revisar los resultados en tu panel de control.

{FOOTER_TEXT}
"""

    return EmailTemplate(
        subject=f"[{status_label}] {workflow_label} - {subject_name}",
        html=render_base_email(content_html, f"{workflow_label} - {status_label}"),
        text=text_content,
    )


def render_role_change_email(
    user_name: str,
    old_role: str,
    new_role: str,
) -> EmailTemplate:
    """Render role change notification template."""
    old_label = ROLE_LABELS.get(old_role.lower(), old_role)
    new_label = ROLE_LABELS.get(new_role.lower(), new_role)

    content_html = f"""
<h2>Hola {user_name},</h2>
<p>Te informamos que tu rol en la plataforma ha sido actualizado.</p>
<div class="role-box">
    <p><strong>Rol anterior:</strong> {old_label}</p>
    <p class="arrow">↓</p>
    <p><strong>Nuevo rol:</strong> {new_label}</p>
</div>
<p>Este cambio ya está activo. Si tienes alguna pregunta,
   por favor contacta al administrador.</p>
"""

    text_content = f"""Hola {user_name},

Te informamos que tu rol en la plataforma ha sido actualizado.

Rol anterior: {old_label}
Nuevo rol: {new_label}

Este cambio ya está activo. Si tienes alguna pregunta,
por favor contacta al administrador.

{FOOTER_TEXT}
"""

    return EmailTemplate(
        subject="Tu rol ha sido actualizado - Aula AI",
        html=render_base_email(content_html, "Cambio de rol"),
        text=text_content,
    )