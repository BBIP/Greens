import datetime
from typing import List, Dict
from .validation_engine import validate_certificate, MOCK_EXTRACTED_JSONS

# Ground-truth labeled samples (mapping index of MOCK_EXTRACTED_JSONS to correct result)
# We define:
# - Anomaly: NOT_FOUND, EXPIRED, MISMATCH, INVALID
# - Normal: VALID
GROUND_TRUTH_LABELS = [
    "VALID",        # 1. EL12345 (Normal)
    "EXPIRED",      # 2. EL44444 (Anomaly)
    "MISMATCH",     # 3. GR99887 (Anomaly)
    "NOT_FOUND",    # 4. EL99999-FAKE (Anomaly)
    "INVALID",      # 5. Empty cert_number (Anomaly)
    "INVALID",      # 6. Format error (Anomaly)
    "VALID",        # 7. GR44556 (Normal)
    "EXPIRED",      # 8. GR11223 (Anomaly - also has mismatch but sequential check stops at expired)
    "VALID",        # 9. CF55443 (Normal)
    "INVALID"       # 10. Date format error (Anomaly)
]

def run_evaluation(today: datetime.date = None) -> dict:
    """
    Runs evaluation against the labeled ground truth dataset.
    Computes precision, recall, F1-score for anomaly detection,
    and class-wise accuracy details.
    """
    if today is None:
        today = datetime.date(2026, 6, 7) # Fixed evaluation target date

    results = []
    tp, fp, fn, tn = 0, 0, 0, 0
    
    # Track class-specific counts
    classes = ["VALID", "NOT_FOUND", "EXPIRED", "MISMATCH", "INVALID"]
    class_metrics = {c: {"TP": 0, "FP": 0, "FN": 0} for c in classes}
    
    for idx, sample in enumerate(MOCK_EXTRACTED_JSONS):
        actual_label = GROUND_TRUTH_LABELS[idx]
        validation_res = validate_certificate(sample, db_session=None, today=today)
        predicted_label = validation_res["result"]
        
        # Determine anomaly status (Positive = Anomaly, Negative = Normal)
        is_actual_anomaly = (actual_label != "VALID")
        is_predicted_anomaly = (predicted_label != "VALID")
        
        # Calculate binary metrics (Anomaly Detection)
        if is_actual_anomaly and is_predicted_anomaly:
            tp += 1
        elif not is_actual_anomaly and is_predicted_anomaly:
            fp += 1
        elif is_actual_anomaly and not is_predicted_anomaly:
            fn += 1
        else:
            tn += 1
            
        # Calculate class-wise metrics
        for c in classes:
            if actual_label == c and predicted_label == c:
                class_metrics[c]["TP"] += 1
            elif actual_label != c and predicted_label == c:
                class_metrics[c]["FP"] += 1
            elif actual_label == c and predicted_label != c:
                class_metrics[c]["FN"] += 1
                
        results.append({
            "index": idx + 1,
            "cert_number": sample.get("cert_number") or "<MISSING>",
            "actual": actual_label,
            "predicted": predicted_label,
            "reasons": validation_res["reasons"],
            "correct": (actual_label == predicted_label)
        })
        
    # Calculate Binary Metrics (Anomaly Detection)
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
    accuracy = (tp + tn) / len(MOCK_EXTRACTED_JSONS)
    
    # Calculate Class-wise Metrics (Precision, Recall, F1 for each status)
    class_results = {}
    for c in classes:
        c_tp = class_metrics[c]["TP"]
        c_fp = class_metrics[c]["FP"]
        c_fn = class_metrics[c]["FN"]
        
        c_prec = c_tp / (c_tp + c_fp) if (c_tp + c_fp) > 0 else 0.0
        c_rec = c_tp / (c_tp + c_fn) if (c_tp + c_fn) > 0 else 0.0
        c_f1 = 2 * (c_prec * c_rec) / (c_prec + c_rec) if (c_prec + c_rec) > 0 else 0.0
        
        class_results[c] = {
            "precision": c_prec,
            "recall": c_rec,
            "f1": c_f1,
            "correct_predictions": c_tp
        }

    return {
        "evaluation_date": today.isoformat(),
        "total_samples": len(MOCK_EXTRACTED_JSONS),
        "binary_metrics": {
            "TP": tp,
            "FP": fp,
            "FN": fn,
            "TN": tn,
            "accuracy": accuracy,
            "precision": precision,
            "recall": recall,
            "f1_score": f1_score
        },
        "class_wise_metrics": class_results,
        "sample_details": results
    }

if __name__ == "__main__":
    # Can run this file directly to output evaluation result
    eval_res = run_evaluation()
    print("=== EVALUATION REPORT ===")
    print(f"Evaluation Date: {eval_res['evaluation_date']}")
    print(f"Total Samples: {eval_res['total_samples']}")
    print("\n[Anomaly Detection Binary Metrics]")
    print(f"Accuracy:  {eval_res['binary_metrics']['accuracy']:.2%}")
    print(f"Precision: {eval_res['binary_metrics']['precision']:.2%}")
    print(f"Recall:    {eval_res['binary_metrics']['recall']:.2%}")
    print(f"F1-Score:  {eval_res['binary_metrics']['f1_score']:.2%}")
    print(f"TP: {eval_res['binary_metrics']['TP']} | FP: {eval_res['binary_metrics']['FP']} | FN: {eval_res['binary_metrics']['FN']} | TN: {eval_res['binary_metrics']['TN']}")
    
    print("\n[Detailed Results]")
    for r in eval_res['sample_details']:
        status_str = "SUCCESS" if r['correct'] else "FAIL"
        print(f"Sample #{r['index']} (Cert: {r['cert_number']}): Actual={r['actual']}, Pred={r['predicted']} -> {status_str}")
        print(f"  Reasons: {r['reasons']}")
