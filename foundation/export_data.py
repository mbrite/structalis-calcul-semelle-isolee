from __future__ import annotations

import json
from dataclasses import asdict

from .design_types import FoundationDesignResult


def result_to_json(result: FoundationDesignResult) -> str:
    payload = {
        "input": asdict(result.data),
        "soil": asdict(result.soil),
        "bending": {
            "x": asdict(result.bending.x),
            "y": asdict(result.bending.y),
        },
        "shear": {
            "x": asdict(result.shear.x),
            "y": asdict(result.shear.y),
        },
        "punching": asdict(result.punching),
        "sliding": asdict(result.sliding),
        "recommendations": result.recommendations,
        "global_ok": result.global_ok,
    }

    return json.dumps(payload, indent=2, ensure_ascii=False)
