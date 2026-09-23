from slowapi import Limiter
from slowapi.util import get_remote_address

# Initialize the rate limiter using the client's IP address as the unique key.
limiter = Limiter(key_func=get_remote_address)