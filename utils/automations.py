import os
import requests
from datetime import datetime, timezone


N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL")


def notify_qc_result(video_name: str, metadata: dict, qc: dict) -> None:
    """
    Fires a POST to the n8n webhook for REJECT or MANUAL_REVIEW decisions.
    Non-blocking and fail-safe — will never crash the QC pipeline.
    """

    decision = qc.get("qc_decision", "")

    if decision not in ("REJECT", "MANUAL_REVIEW"):
        return

    if not N8N_WEBHOOK_URL:
        print("[automation] N8N_WEBHOOK_URL not set. Skipping notification.")
        return

    severity = "critical" if decision == "REJECT" else "manual"

    payload = {
        "video_name":   video_name,
        "video_url":    metadata.get("video_url", video_name),
        "title":        metadata.get("title", video_name),
        "qc_decision":  decision,
        "qc_score":     qc.get("qc_score", 0),
        "qc_reasons":   qc.get("qc_reasons", []),
        "severity":     severity,
        "submitted_at": datetime.now(timezone.utc).isoformat(),
    }

    try:
        response = requests.post(N8N_WEBHOOK_URL, json=payload, timeout=3)
        response.raise_for_status()
        print(f"[automation] Notified n8n for {video_name} ({decision})")
    except Exception as e:
        print(f"[automation] Webhook failed silently for {video_name}: {e}")