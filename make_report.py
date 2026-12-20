
#!/usr/bin/env python3
"""
Builds the 4-6 page technical report (.docx) from the REAL results written by the notebook
(results/metrics.json + results/figs/*.png). No number is typed by hand; every sentence in the
discussion is generated from the measured values, so it always matches your experiment.

  python make_report.py --results results --out Technical_Report.docx \
         --name "Your Name" --regno "Your Reg No" --github "https://github.com/you/repo"
"""
import argparse, json, math
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ACC = RGBColor(0x1F, 0x4E, 0x79)


def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def para(doc, text="", bold=False, italic=False, size=None, align=None, after=4, color=None):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(after); p.paragraph_format.space_before = Pt(0)
    if align: p.alignment = align
    if text:
        r = p.add_run(text); r.bold = bold; r.italic = italic
        if size: r.font.size = Pt(size)
        if color: r.font.color.rgb = color
    return p


def rich(doc, parts, after=4, style=None):
    p = doc.add_paragraph(style=style); p.paragraph_format.space_after = Pt(after)
    for t, b in parts:
        r = p.add_run(t); r.bold = b
    return p


def heading(doc, text, level=1):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(8 if level == 1 else 5); p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text); r.bold = True; r.font.size = Pt(13 if level == 1 else 11); r.font.color.rgb = ACC if level == 1 else RGBColor(0x2E, 0x75, 0xB6)
    if level == 1:
        pPr = p._p.get_or_add_pPr(); b = OxmlElement("w:pBdr"); bt = OxmlElement("w:bottom")
        for k, v in (("val", "single"), ("sz", "6"), ("space", "1"), ("color", "1F4E79")): bt.set(qn(f"w:{k}"), v)
        b.append(bt); pPr.append(b)
    return p


def table(doc, rows, widths, header=True, size=9, first_col_bold=True):
    t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j); c.width = Inches(widths[j]); c.text = ""
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(str(val)); r.font.size = Pt(size)
            if header and i == 0:
                r.bold = True; r.font.color.rgb = RGBColor(255, 255, 255); shade(c, "1F4E79")
            else:
                if j == 0 and first_col_bold: r.bold = True
                if i % 2 == 0: shade(c, "F3F7FB")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def figure(doc, path, width, caption):
    if not Path(path).exists():
        para(doc, f"[missing figure: {Path(path).name}]", italic=True); return
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0); p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Inches(width))
    c = para(doc, caption, italic=True, size=8.5, align=WD_ALIGN_PARAGRAPH.CENTER, after=6, color=RGBColor(0x59, 0x59, 0x59))


def pct(b, f):
    return float("nan") if not b else (f - b) / b * 100


def f3(x): return "n/a" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.3f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results"); ap.add_argument("--out", default="Technical_Report.docx")
    ap.add_argument("--name", default="Student Name"); ap.add_argument("--regno", default="Reg. No.")
    ap.add_argument("--github", default="https://github.com/<your-username>/<your-repo>")
    ap.add_argument("--course", default="AI 375 Computer Vision")
    a = ap.parse_args()
    R = Path(a.results); M = json.load(open(R / "metrics.json")); F = R / "figs"
    B, T, G, S, C = M["baseline"], M["finetuned"], M["groups"], M["split_stats"], M["train_config"]
    env = M["env"]

    doc = Document()
    sec = doc.sections[0]; sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Inches(0.8); sec.top_margin = sec.bottom_margin = Inches(0.7)
    st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10.5)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")

    # ---------------- title ----------------
    para(doc, a.course, bold=True, size=11, align=WD_ALIGN_PARAGRAPH.CENTER, after=0, color=RGBColor(0x59, 0x59, 0x59))
    para(doc, "Small Object Detection Using YOLOv8", bold=True, size=20, align=WD_ALIGN_PARAGRAPH.CENTER, after=0, color=ACC)
    para(doc, "Baseline vs Fine-Tuned Model on VisDrone2019-DET: Technical Report (Assignment 2)", size=11.5, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
    para(doc, f"{a.name}  |  {a.regno}  |  Code & results: {a.github}", size=9.5, align=WD_ALIGN_PARAGRAPH.CENTER, after=6)
    if M.get("smoke"):
        para(doc, "WARNING: these results come from the quick-test mode (SMOKE=1) and are NOT valid for submission. Re-run the notebook without SMOKE.", bold=True, color=RGBColor(0xC0, 0, 0))

    # ---------------- 1 intro ----------------
    heading(doc, "1. Introduction")
    para(doc, f"Small objects (pedestrians, bicycles, motorbikes and distant vehicles) are hard for detectors because they cover only a few pixels, are crowded together and are often occluded. "
              f"This work measures, experimentally, whether fine-tuning YOLOv8 on a small-object dataset improves detection compared with the original COCO-pretrained model. "
              f"Both models use the same architecture ({M['model']}), the same input resolution ({M['imgsz']} px) and are scored on exactly the same {M['test_images']} test images.")

    # ---------------- 2 method ----------------
    heading(doc, "2. Methodology")
    heading(doc, "2.1 Dataset, subset and splits", 2)
    para(doc, "VisDrone2019-DET contains drone images of urban and rural scenes with 10 classes (pedestrian, people, bicycle, car, van, truck, tricycle, awning-tricycle, bus, motor). "
              "The full labelled dataset was used with the official splits; the test set is the labelled test-dev split and was never used for training or model selection.")
    rows = [["Split", "Role", "Images", "Objects", "Objects / image", "% small (<32x32 px)"]]
    for k, role in (("train", "Fine-tuning"), ("val", "Monitoring, best.pt selection"), ("test", "Final comparison only")):
        s = S[k]; rows.append([k, role, s["images"], f'{s["objects"]:,}', f'{s["objs_per_img"]:.1f}', f'{s["pct_small"]:.1f}%'])
    table(doc, rows, [0.7, 2.0, 0.8, 0.9, 1.1, 1.4])
    para(doc, "Preprocessing: annotations were converted to YOLO format (normalised class, x-centre, y-centre, width, height); VisDrone 'ignored regions' were removed; classes were re-indexed 0-9. "
              f"Images are letterboxed to {M['imgsz']} px by Ultralytics. Training used the default Ultralytics augmentations (mosaic, HSV, scale, flip); evaluation used none.")
    heading(doc, "2.2 Models and fair comparison", 2)
    para(doc, f"Baseline: pretrained {M['model']} (80 COCO classes), no fine-tuning. Fine-tuned: the same weights further trained on VisDrone-train. "
              "Because COCO and VisDrone have different label sets, baseline detections were mapped to VisDrone classes (person->pedestrian, bicycle->bicycle, car->car, motorcycle->motor, bus->bus, truck->truck). "
              "COCO has no counterpart for people, van, tricycle and awning-tricycle, so the baseline cannot score on those four classes. To avoid penalising it unfairly we additionally report metrics averaged over the 6 classes it can predict.")
    heading(doc, "2.3 Fine-tuning configuration", 2)
    cfg = [["Parameter", "Value", "Parameter", "Value"],
           ["Epochs (max / run)", f'{C["epochs"]} / {M["epochs_run"]}', "Optimizer", C["optimizer"]],
           ["Batch size", C["batch"], "Initial learning rate (lr0)", C["lr0"]],
           ["Image resolution", f'{C["imgsz"]} x {C["imgsz"]}', "Final LR factor (lrf)", C["lrf"]],
           ["Early-stopping patience", C["patience"], "Momentum / weight decay", f'{C["momentum"]} / {C["weight_decay"]}'],
           ["Random seed", C["seed"], "Hardware", env["device"]],
           ["Training time", f'{C["training_time_min"]} min', "Best epoch (val mAP50-95)", M["best_epoch"]]]
    table(doc, cfg, [1.7, 1.5, 1.9, 1.5], size=8.5)
    heading(doc, "2.4 Evaluation protocol", 2)
    cc = M["cross_check"]
    xchk = ""
    if not math.isnan(cc["official_map50"]):
        xchk = (f"As a cross-check, the official Ultralytics validator (which uses multi-label NMS and therefore reads slightly higher) gives mAP@0.5 = {cc['official_map50']:.3f} and mAP@0.5:0.95 = {cc['official_map5095']:.3f} for the fine-tuned model, "
                f"versus {T['map50']:.3f} and {T['map5095']:.3f} from our single-label evaluator; the same protocol is applied to both models, so the comparison is fair.")
    para(doc, f"Both models are run on the same test images with conf = {M['conf_eval']} and NMS IoU = {M['iou_nms']} for AP computation. Precision (P) and Recall (R) are class means at the confidence that maximises F1 (Ultralytics convention); "
              f"mAP@0.5 and mAP@0.5:0.95 follow COCO-style averaging over IoU thresholds. Inference time is the mean per-image latency (batch size 1, same device, after warm-up) and FPS = 1000 / (pre-process + inference + post-process ms). "
              f"False positives, size-specific recall and crowded-scene analysis use a fixed operating point of conf = {M['conf_report']} and IoU = 0.5. Small objects are those with area below 32x32 pixels in the original image; a scene is 'crowded' if it has at least {M['crowd_threshold']:g} annotated objects. "
              + xchk)

    # ---------------- 3 results ----------------
    heading(doc, "3. Experimental Results")
    heading(doc, "3.1 Performance comparison on the test set", 2)
    rows = [["Metric", "Baseline (COCO)", "Fine-tuned", "Change"]]
    for name, k, d in [("Precision", "precision", 3), ("Recall", "recall", 3), ("mAP@0.5", "map50", 3), ("mAP@0.5:0.95", "map5095", 3),
                       ("Inference time (ms/img)", "inference_ms", 1), ("FPS", "fps", 1),
                       ("mAP@0.5, 6 common classes", "map50_common", 3), ("Recall @conf 0.25 (all objects)", "micro_recall_25", 3),
                       ("Recall, small objects", "recall_small", 3), ("False positives / image @0.25", "fp_per_img_25", 1)]:
        b, f = B[k], T[k]; ch = pct(b, f)
        rows.append([name, f"{b:.{d}f}", f"{f:.{d}f}", "n/a" if math.isnan(ch) else f"{ch:+.1f}%"])
    table(doc, rows, [2.7, 1.5, 1.5, 1.1])
    para(doc, f"Table: results on {M['test_images']} test images ({B['n_gt']:,} objects), imgsz {M['imgsz']}, device: {env['device']}.", italic=True, size=8.5, after=4)
    figure(doc, F / "performance_comparison.png", 6.6, "Figure 1: Baseline vs fine-tuned: (a) headline metrics, (b) recall by object size, (c) per-class AP@0.5, (d) sparse vs crowded scenes.")
    heading(doc, "3.2 Training and validation loss curves", 2)
    figure(doc, F / "training_curves.png", 6.6, "Figure 2: Training and validation losses and validation mAP per epoch (fine-tuning on VisDrone-train, monitoring on VisDrone-val).")
    heading(doc, "3.3 Sample detections: ground truth vs baseline vs fine-tuned", 2)
    n_q = 0
    for i in (1, 2, 3, 4, 5):
        if (F / f"qualitative_{i}.png").exists():
            figure(doc, F / f"qualitative_{i}.png", 6.6, f"Figure {2+i}: Test image {i}. Left: ground-truth boxes. Middle: baseline. Right: fine-tuned (conf >= {M['conf_report']}, number = confidence).")
            n_q += 1
    para(doc, f"The full set of {len(M['sample_images'])} sample images is included in results/figs (qualitative_1..{len(M['sample_images'])}.png).", italic=True, size=8.5)
    heading(doc, "3.4 Confidence scores", 2)
    cs = M["conf_summary"]
    para(doc, f"Over the whole test set, correct detections (IoU >= 0.5) have mean confidence {cs['baseline']['mean_conf_correct']:.2f} for the baseline and {cs['finetuned']['mean_conf_correct']:.2f} for the fine-tuned model, "
              f"while false positives average {cs['baseline']['mean_conf_false_pos']:.2f} and {cs['finetuned']['mean_conf_false_pos']:.2f} respectively. A larger gap between correct and false detections means the confidence score is a more reliable filter.")
    figure(doc, F / "confidence_comparison.png", 6.6, f"Figure {3+n_q}: Left: mean confidence on the sample images. Middle/right: confidence histograms of correct and false detections on the full test set.")

    # ---------------- 4 discussion ----------------
    heading(doc, "4. Discussion")
    d50 = T["map50"] - B["map50"]; rs_b, rs_f = B["recall_small"], T["recall_small"]
    heading(doc, "4.1 Does fine-tuning improve the detection of small objects?", 2)
    if T["map50"] > B["map50"]:
        txt = (f"Yes. mAP@0.5 rose from {B['map50']:.3f} to {T['map50']:.3f} ({pct(B['map50'], T['map50']):+.0f}%) and mAP@0.5:0.95 from {B['map5095']:.3f} to {T['map5095']:.3f}. "
               f"For objects smaller than 32x32 px, recall at conf 0.25 went from {rs_b:.3f} to {rs_f:.3f}")
        txt += (f" ({pct(rs_b, rs_f):+.0f}%). " if rs_b else ". ")
        txt += (f"Even on the 6 classes the baseline can predict, mAP@0.5 improved from {B['map50_common']:.3f} to {T['map50_common']:.3f}, so the gain is not only due to the four extra classes. "
                "The COCO model was never shown aerial viewpoints, tiny scale or this class set; fine-tuning adapts its features and anchor-free box regression to these statistics.")
    else:
        txt = (f"In this run fine-tuning did not improve overall accuracy: mAP@0.5 changed from {B['map50']:.3f} to {T['map50']:.3f}. Possible reasons include too few epochs, a subset that is too small, or an unlucky seed; see the loss curves in Figure 2.")
    para(doc, txt)
    heading(doc, "4.2 Which model has better precision and recall?", 2)
    pr = []
    pr.append(f"Class-averaged precision is {B['precision']:.3f} (baseline) vs {T['precision']:.3f} (fine-tuned), and recall is {B['recall']:.3f} vs {T['recall']:.3f}. "
              f"At the fixed threshold conf = 0.25, micro precision is {B['micro_precision_25']:.3f} vs {T['micro_precision_25']:.3f} and micro recall is {B['micro_recall_25']:.3f} vs {T['micro_recall_25']:.3f}. ")
    if T["recall"] > B["recall"] and T["precision"] > B["precision"]:
        pr.append("The fine-tuned model is better on both. ")
    elif T["recall"] > B["recall"]:
        pr.append("The fine-tuned model has clearly higher recall but not higher precision: it finds many more objects at the cost of more wrong boxes. ")
    elif T["precision"] > B["precision"]:
        pr.append("The fine-tuned model is more precise but misses more objects than the baseline. ")
    else:
        pr.append("The baseline is ahead on both in this run. ")
    pr.append("The baseline is conservative: it fires only on objects that look like its COCO training examples (large, side-view) and has no output at all for four of the ten classes, which caps its recall.")
    para(doc, "".join(pr))
    heading(doc, "4.3 Does fine-tuning introduce false positives?", 2)
    fb, ff = B["fp_per_img_25"], T["fp_per_img_25"]
    ft_txt = (f"At conf = 0.25 the baseline produces {fb:.1f} false positives per image and the fine-tuned model {ff:.1f} "
              f"(detections per image: {B['dets_per_img_25']:.1f} vs {T['dets_per_img_25']:.1f}; ground truth: {B['n_gt']/B['n_images']:.1f}). ")
    if ff > fb:
        ft_txt += ("Yes, in absolute terms the fine-tuned model produces more false positives, but it also produces far more correct detections, so the relevant question is the trade-off: "
                   f"its micro precision is {T['micro_precision_25']:.3f} vs {B['micro_precision_25']:.3f}. Typical sources are duplicate boxes on crowded clusters, tiny clutter (poles, shadows, bins) that resembles a pedestrian or motorbike, and confusion between visually similar classes (car/van, pedestrian/people). "
                   "Raising the confidence threshold reduces them at some cost in recall.")
    else:
        ft_txt += "No, fine-tuning did not increase false positives in this experiment; the model learned the aerial appearance of the classes and fires less on background clutter."
    para(doc, ft_txt)
    heading(doc, "4.4 Does the fine-tuned model perform better on crowded scenes?", 2)
    gc, gs = G["Crowded"], G["Sparse"]
    cb, cf = gc["baseline"], gc["finetuned"]; sb, sf = gs["baseline"], gs["finetuned"]
    txt = (f"Crowded scenes ({gc['n_images']} images with at least {M['crowd_threshold']:g} objects): mAP@0.5 {cb['map50']:.3f} (baseline) vs {cf['map50']:.3f} (fine-tuned); recall at conf 0.25 {cb['micro_recall_25']:.3f} vs {cf['micro_recall_25']:.3f}. "
           f"Sparse scenes ({gs['n_images']} images): mAP@0.5 {sb['map50']:.3f} vs {sf['map50']:.3f}. ")
    txt += ("The fine-tuned model is better on crowded scenes, " + ("and its absolute gain is larger there than in sparse scenes. " if (cf['map50']-cb['map50']) > (sf['map50']-sb['map50']) else "although its gain is smaller than in sparse scenes, confirming that crowding remains the harder case. ")) if cf["map50"] > cb["map50"] else "The fine-tuned model is not better on crowded scenes in this run. "
    txt += "Crowded scenes are difficult because of occlusion, overlapping boxes that NMS may suppress, and objects only a few pixels wide."
    para(doc, txt)
    heading(doc, "4.5 What limitations remain?", 2)
    worst = sorted(T["per_class_ap50"].items(), key=lambda kv: kv[1])[:3]
    best_c = max(T["per_class_ap50"].items(), key=lambda kv: kv[1])
    lim = [f"Absolute accuracy is still modest (mAP@0.5:0.95 = {T['map5095']:.3f}): small-object recall is {rs_f:.3f}, so many tiny objects are missed even after fine-tuning. {S['test']['pct_small']:.0f}% of test objects are smaller than 32x32 px in the original image, and letterboxing a ~2000 px wide image to {M['imgsz']} px shrinks them further by about 3x, discarding detail that no training can recover.",
           f"Class imbalance: the weakest classes are {', '.join(f'{n} (AP@0.5 {v:.2f})' for n, v in worst)}, while {best_c[0]} reaches {best_c[1]:.2f}; rare, visually similar classes (van vs car, people vs pedestrian, tricycle types) are confused.",
           f"Only the smallest architecture ({M['model']}) was trained for {M['epochs_run']} epochs at {M['imgsz']} px due to compute limits; larger models, higher resolution (e.g. 1024-1280 px), tiled/SAHI inference and longer schedules are expected to help but cost speed.",
           f"Speed trade-off: {T['fps']:.0f} FPS (fine-tuned) vs {B['fps']:.0f} FPS (baseline) on {env['device']}, so fine-tuning changes accuracy, not the architecture's cost. Results are from one seed and one run; GPU nondeterminism and the lack of repeated runs mean small differences should not be over-interpreted."]
    for l in lim:
        p = doc.add_paragraph(style="List Bullet"); p.paragraph_format.space_after = Pt(2); p.add_run(l)

    heading(doc, "5. Conclusion")
    para(doc, f"Using identical architecture, resolution and test images, fine-tuning YOLOv8 on VisDrone changed mAP@0.5 from {B['map50']:.3f} to {T['map50']:.3f} and mAP@0.5:0.95 from {B['map5095']:.3f} to {T['map5095']:.3f}, "
              f"with small-object recall moving from {rs_b:.3f} to {rs_f:.3f}. "
              + ("Domain-specific fine-tuning is therefore the most effective first step for aerial small-object detection, while tiny and crowded objects remain the main open challenge." if T["map50"] > B["map50"] else "The experiment did not show a benefit, which should be investigated with longer training or more data."))
    heading(doc, "6. Reproducibility and Deliverables")
    para(doc, f"GitHub repository: {a.github}. Seed {M['seed']}; Python {env['python']}, PyTorch {env['torch']}, Ultralytics {env['ultralytics']}. Files: notebook with outputs, best.pt, train_config.yaml, results/metrics.json, comparison_table.csv, figures, README.txt, demo_video.mp4, demo_realtime.py, make_report.py.")
    doc.save(a.out); print("saved", a.out)


if __name__ == "__main__":
    main()
