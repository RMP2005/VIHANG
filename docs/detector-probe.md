# YOLOv8 localization probe

The standalone experiment uses official COCO-pretrained YOLOv8n, bird detections with confidence at least 0.25, nonmaximum suppression IoU 0.45 and 640-pixel inference on CPU. Each retained box is clipped to the image, cropped and passed through the unchanged six-species preprocessing and ResNet-50 classifier. The raw crop scores have no fitted review threshold. [YOLOv8 model documentation](https://docs.ultralytics.com/models/yolov8), [official checkpoint release](https://github.com/ultralytics/assets/releases/tag/v8.3.0).

| Previously reviewed photos | Photos | At least one proposed bird box |
| --- | ---: | ---: |
| Supported species | 78 | 63 |
| Unsupported bird species | 17 | 15 |
| Bengaluru iNaturalist sanity check | 2 | 2 |
| Concrete crop and empty Blender habitat | 2 | 0 |

Ten supported-species photos produced two or more boxes. Visual inspection of iNaturalist photo `355928331` confirmed two separate Common Mynas, both correctly classified from their crops. Box count alone cannot establish bird count. Overlapping boxes on other photos need box-level annotations before they can be distinguished from repeat detections.

The species proposed from the highest-scoring box matched the photo's listed species on 55 of 78 known photos. This includes the 15 cases without a box in the denominator. Full-frame inference had 66 of 78 matches. The two approaches use the same photo-level labels. The experiment measures photo-level coverage and label agreement. Field detection precision, recall and mAP need independently reviewed boxes, including missed birds and negative scenes.

Keep the browser demo on the calibrated full-frame workflow. The detector probe is a separate local academic experiment. Ultralytics distributes YOLOv8 under AGPL-3.0 and offers a separate enterprise license. Review the applicable terms before integrating the package into a distributed or hosted portfolio application. [Ultralytics licensing](https://www.ultralytics.com/license).

## Reproduce locally

Install the optional `ultralytics==8.4.231` package and place the official `yolov8n.pt` under `models/yolo/`. The run used SHA-256 `f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36`.

```sh
YOLO_CONFIG_DIR="$PWD/models/yolo" .venv/bin/python ml/probe_detector.py \
  models/yolo/yolov8n.pt runs/six-species-expansion-v1/head.pt path/to/photo.jpg
```

Pass the visually approved paths from the [confidence experiment](confidence-gate.md) and [Bengaluru sanity check](field-validation.md) to repeat the main batch. The two negatives were a visually inspected concrete-only crop of approved photo `339187148` and the actual [Blender blockout](blender-blockout.md) before bird models. Raw local predictions and a checked overlay are under `runs/yolov8-local-v1/`.
