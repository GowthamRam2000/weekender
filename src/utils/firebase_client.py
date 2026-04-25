"""Firebase Admin SDK initialization and client utilities."""

import json
from functools import lru_cache
from pathlib import Path

import firebase_admin
from firebase_admin import credentials, firestore, storage
from google.cloud.firestore import Client as FirestoreClient

from src.config import get_settings

_firebase_app = None


def initialize_firebase() -> firebase_admin.App:
    """Initialize Firebase Admin SDK."""
    global _firebase_app
    if _firebase_app is not None:
        return _firebase_app

    settings = get_settings()

    if settings.firebase_credentials_path and Path(settings.firebase_credentials_path).exists():
        cred = credentials.Certificate(settings.firebase_credentials_path)
    else:
        # Try to use application default credentials (GCP metadata, env var, etc.)
        cred = credentials.ApplicationDefault()

    config = {"storageBucket": settings.firebase_storage_bucket} if settings.firebase_storage_bucket else {}
    _firebase_app = firebase_admin.initialize_app(cred, config)
    return _firebase_app


@lru_cache
def get_firestore() -> FirestoreClient:
    """Return Firestore client."""
    initialize_firebase()
    return firestore.client()


def get_storage_bucket():
    """Return Firebase Storage bucket."""
    initialize_firebase()
    settings = get_settings()
    return storage.bucket(settings.firebase_storage_bucket)
