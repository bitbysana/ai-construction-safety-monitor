# AI Construction Safety Monitor

A Django web app that watches camera streams, checks whether construction workers wear a helmet, vest and gloves, recognises registered workers by face, logs each detection and creates a fine when equipment is missing.

## Features

- Live video from a laptop camera and an ESP32-CAM, with YOLOv8 boxes and worker names drawn on the frames
- Live detection feed and alerts on the monitor page
- Detection logs with totals, search, status filter and pagination
- Automatic fines ($50 for one missing item, $100 for several, at most one per worker each minute) that can be marked as paid
- Worker registration with a face photo, and worker deletion
- Light and dark appearance, phone and desktop layouts

## Model quality

The detector is a YOLOv8m model trained on the CPU for 74 epochs (early stopping). The shipped weights are the best epoch, 44. These are its validation results from `results.csv`:

| Precision | Recall | mAP50 | mAP50-95 |
| --------- | ------ | ----- | -------- |
| 0.232     | 0.178  | 0.135 | 0.078    |

These scores are low. The model misses most helmets, vests and gloves, and an item that is not detected counts as missing, so equipped workers will also be logged as violations and fined. Treat this project as a prototype: a person has to review every fine. The full history, curves and confusion matrix are in `apps/yolo/model_ai/detect/train3/`.

## Stack

Python 3.13, Django 6, SQLite, Ultralytics YOLOv8, OpenCV, face_recognition (dlib), plain CSS and JavaScript modules.

## Setup

`face-recognition` builds dlib, so you need CMake and a C++ compiler.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000. The first video frame takes a few seconds because the model loads on first use.

| Variable                 | Purpose                                                      |
| ------------------------ | ------------------------------------------------------------ |
| `DJANGO_SETTINGS_MODULE` | `config.settings.development` or `config.settings.production` |
| `DJANGO_SECRET_KEY`      | A long random string                                         |
| `LAPTOP_CAMERA_INDEX`    | OpenCV index of the local camera, `0` by default             |
| `ESP32_URL`              | Stream address, for example `http://<camera-ip>/stream`      |
| `TIME_ZONE`              | Time zone for the shown times, `UTC` by default              |
| `ALLOWED_HOSTS`          | Used by the production settings                              |
| `CSRF_TRUSTED_ORIGINS`   | Used by the production settings                              |

Run the tests with `python manage.py test`.

## Security

Only `/admin/` needs a login. Anyone who can reach the server can watch the cameras, add or delete workers and mark fines as paid, so keep it on a trusted network or add authentication first. Face photos are personal data: they are stored in `media/`, which git ignores, and are removed when the worker is deleted.

Video streams are synchronous and need a threaded WSGI server. They do not work under ASGI.

## Training

Download version 5 of the dataset in YOLOv8 format, unpack it into `training/dataset/`, then run:

```bash
python training/train.py --device cpu
```

Dataset: [Construction Safety](https://universe.roboflow.com/ppedetection-g0b6a/construction-safety-9f3hm/dataset/5) by ppedetection-g0b6a on Roboflow Universe, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The dataset itself is not part of this repository. Ultralytics YOLOv8 is licensed under AGPL-3.0.

## Structure

```
apps/
  core/            custom user model
  yolo/
    forms/         worker form
    models/        Worker, DetectionLog, Fine
    services/      detection, face matching, PPE rules, logs, fines, camera streams
    tests/
    urls/
    views/         pages, streams, logs, fines, workers
    model_ai/      weights and training results
config/            settings, urls, utils
shared/enums/      cameras, PPE items, violation types
static/yolo/       css, js, icons
templates/         base layout and pages
training/          training script and dataset config
constants.py       thresholds, intervals and fine amounts
```
