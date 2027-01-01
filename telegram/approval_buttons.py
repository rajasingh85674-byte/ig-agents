def build_review_keyboard(job_id: str) -> dict:
    return {
        "inline_keyboard": [
            [
                {"text": "APPROVE", "callback_data": f"approve:{job_id}"},
                {"text": "REJECT", "callback_data": f"reject:{job_id}"},
            ],
            [
                {"text": "VIEW VIDEO", "callback_data": f"view_video:{job_id}"},
                {"text": "VIEW METADATA", "callback_data": f"view_meta:{job_id}"},
            ],
        ]
    }
