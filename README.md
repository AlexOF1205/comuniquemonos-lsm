# Comuniquémonos

Aplicación de escritorio para aprender las vocales en lengua de señas. Muestra cómo se hace cada seña, te pide repetirla frente a la cámara y te dice si la reconoció.

![Pantalla de inicio](docs/inicio.png)

![Lección de las vocales](docs/leccion.png)

## Qué incluye

- **Aprender:** lección guiada de A, E, I, O, U. Cada letra se aprueba al sostener la seña un momento.
- **Practicar:** cámara libre que indica qué vocal estás haciendo.
- **Abecedario:** lámina de consulta.
- **Clasificación y perfil:** progreso de cada persona, guardado solo en tu equipo.

## Instalación

Necesitas una cámara y Python 3.10, 3.11 o 3.12 de 64 bits (se recomienda 3.11).

Windows:

```bat
py -3.11 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m comuniquemonos
```

macOS o Linux:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m comuniquemonos
```

En Linux puede faltar Tkinter: `sudo apt install python3-tk`.

Si en Windows MediaPipe no encuentra sus archivos, mueve el proyecto a una ruta sin acentos ni eñes.

### Usar otra cámara

```bash
python -m comuniquemonos --camara 1
python -m comuniquemonos --camara http://DIRECCION_DEL_TELEFONO:4747/video
```

La segunda forma sirve para usar el teléfono con DroidCam. También puedes definir la variable `COMUNIQUEMONOS_CAMARA`.

## Cómo funciona

1. MediaPipe ubica 21 puntos de la mano en cada fotograma.
2. Los puntos se centran en la muñeca y se escalan por el tamaño de la mano, para que no importe la distancia a la cámara.
3. Un bosque aleatorio (scikit-learn) decide la vocal. Se entrena solo la primera vez que abres la cámara y se guarda en `~/.comuniquemonos`.
4. La seña se aprueba tras 10 fotogramas seguidos con 80 % de confianza o más.

## Resultados y límites

Evaluación con bloques de tomas que el modelo no vio (`python -m comuniquemonos.entrenamiento.evaluar`):

| Prueba | Acierto | Con confianza suficiente |
| --- | --- | --- |
| Sin cambios | 100 % | 98.8 % |
| Mano a la mitad de tamaño | 100 % | 98.8 % |
| Mano contraria (espejo) | 100 % | 98.8 % |
| Mano girada 15 grados | 100 % | 98.4 % |

Estas cifras son optimistas: los datos son 500 tomas de **una sola persona**, en un mismo lugar, y las variantes son simuladas. Con otras manos el resultado puede bajar. El modelo solo conoce las cinco vocales, así que otra seña parecida puede confundirse con una de ellas.

## Agregar tus propias muestras

```bash
python -m comuniquemonos.entrenamiento.capturar --salida fotos
python -m comuniquemonos.entrenamiento.extraer fotos
python -m comuniquemonos.entrenamiento.evaluar
```

Las fotos quedan en `fotos/`, que Git ignora. Al repositorio solo llegan las coordenadas de la mano, en `comuniquemonos/datos/puntos_vocales.csv`. El modelo se vuelve a entrenar solo cuando ese archivo cambia.

## Desarrollo

```bash
pip install pytest ruff
python -m pytest
ruff check .
```

```text
comuniquemonos/
  interfaz/        ventana, pantallas y componentes
  vision/          cámara, características y clasificador
  entrenamiento/   captura, extracción y evaluación
  datos/           puntos de la mano para entrenar
  recursos/        imágenes
tests/             pruebas
```

## Pendiente

- Reunir muestras de más personas.
- Revisar la lámina del abecedario: no incluye la Ñ, por lo que puede no corresponder a la Lengua de Señas Mexicana.
- Agregar las siguientes lecciones.

## Licencia

© 2026 Alejandro Daniel Ortiz Fernández. El código se publica bajo la [licencia MIT](LICENSE). Las imágenes de `comuniquemonos/recursos/vocales/` y la lámina `abecedario.jpg` pueden pertenecer a terceros y no están cubiertas por ella.
