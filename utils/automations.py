import os
import requests
from datetime import datetime, timezone


SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")


def notify_qc_result(video_name: str, metadata: dict, qc: dict) -> None:
    """
    Posts a Slack message via Incoming Webhook for REJECT or MANUAL_REVIEW decisions.
    Non-blocking and fail-safe — will never crash the QC pipeline.

    Required in .env:
        SLACK_WEBHOOK_URL = https://hooks.slack.com/services/xxx/yyy/zzz
    """

    decision = qc.get("qc_decision", "")

    if decision not in ("REJECT", "MANUAL_REVIEW"):
        return

    if not SLACK_WEBHOOK_URL:
        print("[automations] SLACK_WEBHOOK_URL not set. Skipping notification.")
        return

    score    = qc.get("qc_score", "N/A")
    reasons  = qc.get("qc_reasons", [])
    title    = metadata.get("title", video_name)
    video_url = metadata.get("video_url", "")

    # ── Formatting ────────────────────────────────────────────────────────────
    if decision == "REJECT":
        icon    = "🚨"
        color   = "#E53935"   # red
        heading = f"{icon} *Video Rejected — Propkee QC*"
    else:
        icon    = "⚠️"
        color   = "#FB8C00"   # amber
        heading = f"{icon} *Video Flagged for Manual Review — Propkee QC*"

    reasons_text = "\n".join(f"  • {r}" for r in reasons) if reasons else "  • No specific reasons captured"

    url_line = f"*Video URL:* {video_url}" if video_url else f"*File:* `{video_name}`"

    payload = {
        "attachments": [
            {
                "color": color,
                "blocks": [
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": heading
                        }
                    },
                    {
                        "type": "section",
                        "fields": [
                            {
                                "type": "mrkdwn",
                                "text": f"*Title:*\n{title}"
                            },
                            {
                                "type": "mrkdwn",
                                "text": f"*Decision:*\n{decision}"
                            },
                            {
                                "type": "mrkdwn",
                                "text": f"*QC Score:*\n{score}"
                            },
                            {
                                "type": "mrkdwn",
                                "text": f"*Submitted At:*\n{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}"
                            }
                        ]
                    },
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": f"{url_line}"
                        }
                    },
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": f"*Reason(s):*\n{reasons_text}"
                        }
                    },
                    {
                        "type": "divider"
                    }
                ]
            }
        ]
    }

    try:
        response = requests.post(SLACK_WEBHOOK_URL, json=payload, timeout=3)
        response.raise_for_status()
        print(f"[automations] Slack notified for '{video_name}' → {decision}")
    except Exception as e:
        print(f"[automations] Slack notification failed silently for '{video_name}': {e}")