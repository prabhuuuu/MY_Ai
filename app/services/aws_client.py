
import boto3
from app.config import settings

def bedrock_runtime_client():
    kwargs={"region_name":settings.aws_region}

    if kwargs["region_name"] is not settings.aws_region: raise RuntimeError

    if settings.aws_access_key_id and settings.aws_secret_access_key:
        kwargs["aws_access_key_id"]=settings.aws_access_key_id
        kwargs["aws_secret_access_key"]=settings.aws_secret_access_key

        if settings.aws_session_token:
            kwargs["aws_session_token"]=settings.aws_session_token
    elif settings.aws_access_key_id or settings.aws_secret_access_key:
        raise RuntimeError("set both keys in env")
    return boto3.client("bedrock-runtime",**kwargs)