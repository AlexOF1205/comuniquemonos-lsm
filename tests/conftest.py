import os
import tempfile

# Debe definirse antes de importar el paquete: las pruebas nunca tocan el
# progreso real de quien las ejecuta.
os.environ["COMUNIQUEMONOS_DATOS"] = tempfile.mkdtemp(prefix="comuniquemonos-pruebas-")
