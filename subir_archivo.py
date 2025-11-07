import base64
import boto3
import json
from botocore.exceptions import ClientError


def _strip_data_uri(b64str: str) -> str:
    # Si viene como data:<tipo>;base64,<data> quitar el prefijo
    if ',' in b64str and b64str.startswith('data:'):
        return b64str.split(',', 1)[1]
    return b64str


def upload_base_64_to_s3(s3_bucket_name, s3_file_name, base_64_str):
    """Sube una cadena base64 a S3 y retorna el bucket y key."""
    s3 = boto3.resource('s3')
    decoded = base64.b64decode(_strip_data_uri(base_64_str))
    s3.Object(s3_bucket_name, s3_file_name).put(Body=decoded)
    return (s3_bucket_name, s3_file_name)


def _parse_body(event):
    body = event.get('body')
    if isinstance(body, str):
        try:
            return json.loads(body)
        except Exception:
            return {}
    return body or {}


def lambda_handler(event, context):
    """
    Espera en event['body'] el JSON con:
      - bucket: nombre del bucket
      - directory: (opcional) directorio en el bucket
      - filename: nombre del archivo a crear
      - base64: cadena base64 del contenido (puede contener data URI)
    """
    body = _parse_body(event)
    bucket = body.get('bucket')
    directory = body.get('directory')
    filename = body.get('filename')
    b64 = body.get('base64') or body.get('data')

    if not bucket or not filename or not b64:
        return {'statusCode': 400, 'message': 'Faltan parámetros: se requieren "bucket", "filename" y "base64" en body'}

    # Construir key
    if directory:
        key = f"{directory.rstrip('/')}/{filename}"
    else:
        key = filename

    try:
        upload_base_64_to_s3(bucket, key, b64)
    except ClientError as e:
        return {'statusCode': 500, 'message': 'Error subiendo archivo', 'error': str(e)}
    except Exception as e:
        return {'statusCode': 500, 'message': 'Error procesando base64 o S3', 'error': str(e)}

    return {'statusCode': 200, 'bucket': bucket, 'key': key}
