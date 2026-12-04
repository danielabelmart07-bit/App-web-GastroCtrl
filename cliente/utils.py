import requests
from cliente.models import Cliente
from django.conf import settings


def vincular_o_crear_cliente(nombre, telefono, direccion=None):
    telefono_limpio = telefono.strip()
    if not telefono_limpio:
        return None

    cliente, creado = Cliente.objects.get_or_create(
        telefono=telefono_limpio,
        defaults={
            'nombre': nombre.strip(),
            'direccion_habitual': direccion.strip() if direccion else ''
        }
    )

    if not creado:
        cliente.nombre = nombre.strip()
        if direccion:
            cliente.direccion_habitual = direccion.strip()
        cliente.save(update_fields=['nombre', 'direccion_habitual'])

    return cliente

def enviar_correo_brevo(asunto, contenido_html, destinatarios):
    url = "https://api.brevo.com/v3/smtp/email"
    
    payload = {
        "sender": {
            "email": settings.DEFAULT_FROM_EMAIL,
            "name": "GastroCtrl"
        },
        "to": [
            {"email" : destinatarios}
        ],
        "subject": asunto,
        "htmlContent": contenido_html
    }
    headers = {
        "accept": "application/json",
        "api-key": settings.BREVO_API_KEY,
        "content-type": "application/json"
    }

    try:
        response = requests.post(url, json=payload, headers=headers)
        if response.status_code in [200, 201]:
            return True
        else:
            print(f"Error al enviar correo por API Brevo ({response.status_code}): {response.text}")
            return False
    except Exception as e:
        print(f"Excepcion de red al conectar con Brevo: {e}")
        return False