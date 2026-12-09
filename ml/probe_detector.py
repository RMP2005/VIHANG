"""Check YOLOv8 bird localization and classify each retained box in a local experiment."""

import argparse
from contextlib import redirect_stdout
from hashlib import sha256
import json
from pathlib import Path
import sys

from PIL import Image, ImageOps
import torch

from pilot_model import image_tensor, prepare_rgb
from predict_pilot import load_classifier


def probe(detector, bird_class, photo, classifier, classes):
    frame = ImageOps.exif_transpose(photo).convert("RGB")
    result = detector.predict(
        frame, classes=[bird_class], conf=.25, iou=.45, imgsz=640, device="cpu", verbose=False
    )[0]
    detections = []
    with torch.inference_mode():
        for box, confidence in zip(result.boxes.xyxy.tolist(), result.boxes.conf.tolist()):
            left, top, right, bottom = (round(coordinate) for coordinate in box)
            left, top = max(0, left), max(0, top)
            right, bottom = min(frame.width, right), min(frame.height, bottom)
            if right <= left or bottom <= top:
                continue
            crop = frame.crop((left, top, right, bottom))
            padded = prepare_rgb(crop)
            scores, indices = classifier(image_tensor(padded).unsqueeze(0))[0].softmax(0).topk(min(3, len(classes)))
            detections.append({
                "box_xyxy": [left, top, right, bottom],
                "detector_score": confidence,
                "classifier_candidates": [{**classes[index], "raw_score": score}
                                          for index, score in zip(indices.tolist(), scores.tolist())],
            })
    return {"dimensions": list(frame.size), "detections": detections}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("detector", type=Path, help="Local official YOLOv8 detection weights")
    parser.add_argument("classifier", type=Path)
    parser.add_argument("photos", type=Path, nargs="+")
    args = parser.parse_args()
    if not args.detector.is_file():
        parser.error("Provide an existing local detector checkpoint")
    torch.set_num_threads(4)
    results = []
    with redirect_stdout(sys.stderr):
        from ultralytics import YOLO, __version__ as ultralytics_version

        detector = YOLO(str(args.detector), task="detect")
        bird_class, = (index for index, name in detector.names.items() if name == "bird")
        classifier, classes = load_classifier(args.classifier)
        for path in args.photos:
            with Image.open(path) as photo:
                results.append({"photo": str(path), "sha256": sha256(path.read_bytes()).hexdigest(),
                                **probe(detector, bird_class, photo, classifier, classes)})
    print(json.dumps({
        "detector": str(args.detector), "detector_sha256": sha256(args.detector.read_bytes()).hexdigest(),
        "ultralytics": ultralytics_version, "confidence": .25, "nms_iou": .45, "inference_size": 640,
        "classifier": str(args.classifier), "classifier_sha256": sha256(args.classifier.read_bytes()).hexdigest(),
        "crop_scores": "Uncalibrated. The full-frame review threshold does not apply.",
        "photos": results,
    }, indent=2))


if __name__ == "__main__":
    main()
