import os
import sys

# Add your project directory to the Python path
path = '/home/RSCRM/REMS-Backend'
if path not in sys.path:
    sys.path.insert(0, path)

# Set environment variables
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'

# Activate virtual environment
activate_this = '/home/RSCRM/.virtualenvs/REMS-Backend/bin/activate_this.py'
try:
    with open(activate_this) as file_:
        exec(file_.read(), dict(__file__=activate_this))
except FileNotFoundError:
    # Fallback: add the virtualenv site-packages to path
    import site
    site.addsitedir('/home/RSCRM/.virtualenvs/REMS-Backend/lib/python3.10/site-packages')

# Import Django WSGI application
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()