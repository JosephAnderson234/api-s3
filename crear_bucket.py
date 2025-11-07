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
    Crea un bucket nuevo en S3.
    Espera en event['body'] un JSON con al menos:
      - bucket: nombre del bucket a crear
      - region: (opcional) region donde crear el bucket
    """
    body = _parse_body(event)
    nombre_bucket = body.get('bucket')
    region = body.get('region')

    if not nombre_bucket:
        return {'statusCode': 400, 'message': 'Falta el parámetro "bucket" en body'}

    s3 = boto3.client('s3', region_name=region) if region else boto3.client('s3')
    try:
        if region and region != 'us-east-1':
            s3.create_bucket(Bucket=nombre_bucket, CreateBucketConfiguration={'LocationConstraint': region})
        else:
            s3.create_bucket(Bucket=nombre_bucket)
    except ClientError as e:
        return {'statusCode': 500, 'message': 'Error creando bucket', 'error': str(e)}

    return {'statusCode': 200, 'bucket': nombre_bucket, 'region': region}