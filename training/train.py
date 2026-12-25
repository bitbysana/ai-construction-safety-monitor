import yaml
import argparse
from pathlib import Path
from ultralytics import YOLO

TRAINING_DIR = Path(__file__).resolve().parent


def parse_arguments():
    parser = argparse.ArgumentParser(description="Train the PPE detector")

    parser.add_argument("--batch", type=int, default=4)
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--epochs", type=int, default=120)
    parser.add_argument("--weights", default="yolov8m.pt")
    parser.add_argument("--dataset", type=Path, default=TRAINING_DIR / "dataset")

    return parser.parse_args()


def write_data_config(dataset):
    config = yaml.safe_load((TRAINING_DIR / "data.yaml").read_text())
    config["path"] = str(dataset.resolve())

    target = TRAINING_DIR / "runs" / "data.yaml"
    target.parent.mkdir(exist_ok=True)
    target.write_text(yaml.safe_dump(config, sort_keys=False))
    return target


def main():
    arguments = parse_arguments()

    YOLO(arguments.weights).train(
        data=str(write_data_config(arguments.dataset)),
        imgsz=640,
        lr0=0.001,
        workers=2,
        mixup=0.1,
        mosaic=1.0,
        patience=30,
        optimizer="AdamW",
        batch=arguments.batch,
        epochs=arguments.epochs,
        device=arguments.device,
        project=str(TRAINING_DIR / "runs"),
    )


if __name__ == "__main__":
    main()
