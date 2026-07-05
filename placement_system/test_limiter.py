"""Test if rate limiter is blocking login"""
from app import create_app, limiter

app = create_app()

with app.app_context():
    print('=== Rate Limiter Configuration ===')
    print(f'Storage URI: {limiter.storage_uri}')
    print(f'Default limits: {limiter.default_limits}')
    print(f'Key function: {limiter.key_func}')
    print('\nRate Limiter initialized and configured.')
