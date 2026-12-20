AI 375 Computer Vision - Assignment 2: Small Object Detection Using YOLOv8 (Baseline vs Fine-Tuned)
=====================================================================================================

1. DATASET
   VisDrone2019-DET (Tianjin University), aerial images, 10 classes:
   pedestrian, people, bicycle, car, van, truck, tricycle, awning-tricycle, bus, motor.
   Source: https://github.com/VisDrone/VisDrone-Dataset (files obtained from the Ultralytics release mirror
   https://github.com/ultralytics/assets/releases/download/v0.0.0/VisDrone2019-DET-{train,val,test-dev}.zip, identical to the official data).
   Splits used (no overlap):
     train = VisDrone-DET train      : 6471 images, 343205 objects
     val   = VisDrone-DET val        : 548 images, 38759 objects  (monitoring + best.pt selection)
     test  = VisDrone-DET test-dev   : 1610 images, 75102 objects  (final comparison only, never trained on)
   Share of small objects (<32x32 px in original resolution): train 60.5%, test 67.7%.

2. PREPROCESSING
   - Annotations x,y,w,h,score,category,... converted to YOLO format (class xc yc w h, normalised).
   - Ignored regions (score = 0) removed; categories shifted to 0..9.
   - Images resized (letterbox) to 640 px by Ultralytics for both models (same resolution). Ultralytics default augmentations (mosaic, HSV, flip, scale) are used in training only.
   - Baseline COCO classes are mapped to VisDrone classes: {0: 0, 1: 2, 2: 3, 3: 9, 5: 8, 7: 5} (COCO id -> VisDrone id).

3. MODELS
   Baseline  : pretrained yolov8n.pt (COCO, no fine-tuning).
   Fine-tuned: same yolov8n.pt architecture, initialised from COCO weights, trained on VisDrone train.
   Training: epochs=30 (ran 1), batch=8, imgsz=640, optimizer=AdamW, lr0=0.001, lrf=0.01, patience=10.
   Full configuration: train_config.yaml. Best weights: best.pt (selected on the validation split).

4. EXECUTION ENVIRONMENT
   {"python": "3.13.18", "torch": "2.14.1+cu130", "ultralytics": "8.4.240", "opencv": "4.14.0", "numpy": "2.4.6", "device": "Tesla T4", "platform": "Linux-6.6.159+-x86_64-with-glibc2.39", "ram_gb": 13.6}
   Training time: 1.0 min.

5. REQUIRED LIBRARIES
   ultralytics==8.4.240, torch, torchvision, opencv-python, numpy, pandas, matplotlib, pyyaml, pillow, python-docx (report only). See requirements.txt.

6. RANDOM SEED
   42 (python, numpy, torch; Ultralytics seed=42, deterministic=True).

7. HOW TO REPRODUCE
   a) Open YOLOv8_VisDrone_Assignment2.ipynb in Google Colab, set Runtime = T4 GPU, Runtime -> Run all.
      It downloads the data, evaluates the baseline, fine-tunes, evaluates the fine-tuned model on the same test set,
      and writes results/ (metrics.json, comparison_table.csv, figs/, best.pt, train_config.yaml).
   b) Report:        python make_report.py --results results --out Technical_Report.docx --name "NAME" --regno "REG" --github "URL"
   c) Demo video:    python demo_realtime.py --weights results/best.pt --source 0 --seconds 18 --out demo_video.mp4
   Note: GPU nondeterminism can change results slightly between runs even with a fixed seed.

8. CRASH SAFETY
   Training state and finished evaluations are stored on Google Drive (runs/finetune, runs/eval_cache); Run all resumes instead of repeating work.

   9. FILES
   YOLOv8_VisDrone_Assignment2.ipynb  full code with outputs | results/ metrics, tables, figures | best.pt | train_config.yaml
   demo_realtime.py + demo_video.mp4  real-time demo        | make_report.py + Technical_Report.docx | README.txt
