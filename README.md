# Comuniquémonos

A desktop app for learning the vowels in sign language. It shows how each sign is made, asks you to repeat it in front of the camera, and tells you whether it recognized it. The interface is in Spanish.

![Home screen](docs/inicio.png)

![Vowel lesson](docs/leccion.png)

## Features

- **Learn (Aprender):** a guided lesson for A, E, I, O, U. You pass each letter by holding the sign for a moment.
- **Practice (Practicar):** a free camera mode that tells you which vowel you are signing.
- **Alphabet (Abecedario):** a reference chart.
- **Ranking and profile (Clasificación, Perfil):** each person's progress, stored only on your computer.

## Installation

You need a camera and 64-bit Python 3.10, 3.11 or 3.12 (3.11 recommended).

```bash
git clone https://github.com/AlexOF1205/comuniquemonos-lsm.git
cd comuniquemonos-lsm
```

Windows (Command Prompt):

```bat
py -3.11 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m comuniquemonos
```

macOS or Linux:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m comuniquemonos
```

On Linux you may need to install Tkinter: `sudo apt install python3-tk`.

If MediaPipe cannot find its files on Windows, move the project to a path without accents or other special characters.

### Using another camera

```bash
python -m comuniquemonos --camara 1
python -m comuniquemonos --camara http://PHONE_ADDRESS:4747/video
```

The second form lets you use your phone with DroidCam. You can also set the `COMUNIQUEMONOS_CAMARA` environment variable.

## How it works

1. MediaPipe locates 21 hand landmarks in each frame.
2. The landmarks are centered on the wrist and scaled by hand size, so the distance to the camera does not matter.
3. A random forest (scikit-learn) predicts the vowel. It trains itself the first time you open the camera and is saved in `~/.comuniquemonos`.
4. A sign is accepted after 10 consecutive frames with at least 80% confidence.

## Results and limitations

Evaluated on blocks of samples the model had not seen (`python -m comuniquemonos.entrenamiento.evaluar`):

| Test | Accuracy | Correct with enough confidence |
| --- | --- | --- |
| Unchanged | 100% | 98.8% |
| Hand at half size | 100% | 98.8% |
| Opposite hand (mirrored) | 100% | 98.8% |
| Hand rotated 15 degrees | 100% | 98.4% |

These figures are optimistic: the data consists of 500 samples from **a single person** in one location, and the variations are simulated. Accuracy may drop with other people's hands. The model only knows the five vowels, so a similar-looking sign may be mistaken for one of them.

## Adding your own samples

```bash
python -m comuniquemonos.entrenamiento.capturar --salida fotos
python -m comuniquemonos.entrenamiento.extraer fotos
python -m comuniquemonos.entrenamiento.evaluar
```

Photos are saved in `fotos/`, which Git ignores. Only the hand coordinates are stored in the repository, in `comuniquemonos/datos/puntos_vocales.csv`. The model retrains automatically when that file changes.

## Development

```bash
pip install pytest ruff
python -m pytest
ruff check .
```

```text
comuniquemonos/
  interfaz/        window, screens and components
  vision/          camera, features and classifier
  entrenamiento/   capture, extraction and evaluation
  datos/           hand landmarks used for training
  recursos/        images
tests/             tests
```

## Roadmap

- Collect samples from more people.
- Review the alphabet chart: it does not include the letter Ñ, so it may not match Mexican Sign Language (LSM).
- Add the next lessons.

## License

© 2026 Alejandro Daniel Ortiz Fernández. The code is released under the [MIT License](LICENSE). The images in `comuniquemonos/recursos/vocales/` and the `abecedario.jpg` chart may belong to third parties and are not covered by it.
