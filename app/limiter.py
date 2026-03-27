from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

# Tiered limits per IP
READ_LIMIT = "60/minute"
WRITE_LIMIT = "30/minute"
BULK_LIMIT = "10/minute"
