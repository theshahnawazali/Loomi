from fastapi import FastAPI
from .connection import get_supabase


BUCKETS = {
    "models": {
        "public": False,
        "allowed_mime_types": ["application/octet-stream"],
    },
    "datasets": {
        "public": False,
        "allowed_mime_types": ["text/csv"],
    },
}


async def ensure_buckets():
    """Ensure all required buckets exist; create them if they don't."""
    supabase = await get_supabase()

    existing_buckets = await supabase.storage.list_buckets()
    existing_names = {bucket.name for bucket in existing_buckets}

    for bucket_name, options in BUCKETS.items():
        if bucket_name in existing_names:
            print(f"✅ Bucket '{bucket_name}' already exists")
        else:
            await supabase.storage.create_bucket(
                bucket_name,
                options=options
            )
            print(f"✅ Bucket '{bucket_name}' created")
