import json
import os
import shutil
import subprocess
from pathlib import Path

from django.conf import settings
from django.core.mail import EmailMessage


class BaseEmail:
    serializer_class = None

    def get_serializer(self, *args, **kwargs):
        serializer_class = self.get_serializer_class()
        if serializer_class is None:
            return None
        kwargs.setdefault('context', self.get_serializer_context())
        return serializer_class(*args, **kwargs)

    def get_serializer_class(self):
        return self.serializer_class

    def get_serializer_context(self):
        """
        Extra context provided to the serializer class.
        """
        return {}


class Email(BaseEmail):
    name = None

    def __init__(self, to, data=None):
        self.to = to
        self.data = data
        if data is None:
            self.data = {}

    def send(self, due_date=None):
        send_data = None

        serializer = self.get_serializer(data=self.data)
        if serializer:
            serializer.is_valid(raise_exception=True)
            send_data = serializer.data

        # Email delivery is synchronous. This keeps delivery inside the
        # request/webhook transaction and keeps delivery observable to the caller
        # dependency from the application.
        if due_date is None:
            return send_email(self.to, self.name, send_data)
        return send_email(self.to, self.name, send_data, due_date=due_date)


def send_email(to: str | list[str], email_type: str, email_data: dict, due_date=None):
    """Render and send one email through Django's configured email backend."""
    email_data = email_data or {}
    node_binary = shutil.which('node')
    runtime_dir = Path(__file__).resolve().parent.parent / 'scripts' / 'runtime'

    if node_binary is None:
        if settings.ENVIRONMENT_NAME not in ('local', 'test'):
            raise RuntimeError('Email renderer requires Node.js outside DEBUG mode')
        rendered_email = _render_debug_email(email_type, email_data)
    else:
        render_script = '''
        const { renderEmail } = require('./email');
        console.log(JSON.stringify(renderEmail('%s', %s)));
        process.exit(0);
        ''' % (
            email_type,
            json.dumps(email_data),
        )

        try:
            node_process = subprocess.run(
                [node_binary],
                input=bytes(render_script, 'utf-8'),
                capture_output=True,
                check=True,
                cwd=runtime_dir,
                # Environmental variables are mapped manually to avoid secret values from being exposed to email renderer
                # script that is usually maintained by non-backend developers
                env={
                    'DEBUG': str(settings.DEBUG),
                    'VITE_EMAIL_ASSETS_URL': os.environ.get('VITE_EMAIL_ASSETS_URL', ''),
                    'VITE_WEB_APP_URL': os.environ.get('VITE_WEB_APP_URL', ''),
                },
            )
        except subprocess.CalledProcessError as e:
            raise RuntimeError(
                f"Email renderer failed with exit code {e.returncode}: {e.stderr.decode(errors='replace')}"
            ) from e

        rendered_email = json.loads(node_process.stdout)

    if isinstance(to, str):
        to = (to,)

    email = EmailMessage(
        rendered_email['subject'],
        rendered_email['html'],
        settings.EMAIL_FROM_ADDRESS,
        to,
        reply_to=settings.EMAIL_REPLY_ADDRESS,
    )
    email.content_subtype = 'html'
    return {'sent_emails_count': email.send()}


def _render_debug_email(email_type: str, email_data: dict):
    """Provide a deterministic local email preview when the Node toolchain is absent."""
    html = (
        '<!DOCTYPE html><html lang="en"><body>'
        f'<h1>{email_type}</h1><pre>{json.dumps(email_data, sort_keys=True)}</pre>'
    )
    if email_type == 'ACCOUNT_ACTIVATION' and {'user_id', 'token'} <= email_data.keys():
        web_app_url = os.environ.get('VITE_WEB_APP_URL', 'http://localhost:3000').rstrip('/')
        html += f'<a href="{web_app_url}/en/auth/confirm/{email_data["user_id"]}/{email_data["token"]}">Confirm account</a>'
    html += '</body></html>'
    return {'subject': email_type, 'html': html}
