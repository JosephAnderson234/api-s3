import json
import boto3
from botocore.exceptions import ClientError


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
    Crea un 'directorio' en S3 creando un objeto vacío cuya key termina en '/'.
    Espera en event['body'] un JSON con:
      - bucket: nombre del bucket
      - directory: nombre del directorio a crear (sin / o con, se normaliza)
    """
    body = _parse_body(event)
    nombre_bucket = body.get('bucket')
    directory = body.get('directory')

    if not nombre_bucket or not directory:
        return {'statusCode': 400, 'message': 'Faltan parámetros: "bucket" y "directory" son requeridos en body'}

    # Normalizar key
    key = directory.rstrip('/') + '/'

    s3 = boto3.client('s3')
    try:
        s3.put_object(Bucket=nombre_bucket, Key=key)
    except ClientError as e:
        return {'statusCode': 500, 'message': 'Error creando directorio', 'error': str(e)}

    return {'statusCode': 200, 'bucket': nombre_bucket, 'directory': key}
