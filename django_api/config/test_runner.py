from django.core.management.base import CommandError
from django.db import connections
from django.test.runner import DiscoverRunner


class MySQLTestRunner(DiscoverRunner):
    def setup_databases(self, **kwargs):
        if self.keepdb:
            raise CommandError("Las pruebas requieren un esquema nuevo. Ejecuta el comando sin --keepdb.")
        with connections["default"].cursor() as cursor:
            nombre = connections["default"].settings_dict["TEST"]["NAME"]
            cursor.execute("SELECT 1 FROM information_schema.schemata WHERE schema_name = %s", [nombre])
            if cursor.fetchone():
                raise CommandError(f"El esquema {nombre} ya existe. Las pruebas se cancelaron.")

        # Conserva la confirmación de Django ante una colisión posterior al SELECT.
        self.interactive = True
        return super().setup_databases(**kwargs)
