"""
ear_calculation.py
──────────────────
Eye Aspect Ratio (EAR) hisoblash moduli.

EAR formulasi (Soukupová & Čech, 2016):

           ||p2 - p6|| + ||p3 - p5||
    EAR = ─────────────────────────
                2 * ||p1 - p4||

    p1 ──────── p4    (gorizontal: ko'z uchlari)
     \         /
    p2 p3   p5 p6     (vertikal: qovoqlar)

Ochiq ko'z: EAR ≈ 0.30
Yopiq ko'z: EAR ≈ 0.10
"""

import numpy as np
from typing import List, Tuple


def euclidean_distance(point1: Tuple[float, float],
                       point2: Tuple[float, float]) -> float:
    """
    Ikki nuqta orasidagi Evklid masofasini hisoblaydi.

    Formula: sqrt((x2-x1)^2 + (y2-y1)^2)

    Args:
        point1: Birinchi nuqta (x, y)
        point2: Ikkinchi nuqta (x, y)

    Returns:
        Masofa (piksellarda)
    """
    return np.sqrt((point1[0] - point2[0]) ** 2 +
                   (point1[1] - point2[1]) ** 2)


def calculate_ear(eye_landmarks: List[Tuple[float, float]]) -> float:
    """
    Bitta ko'z uchun EAR qiymatini hisoblaydi.

    Args:
        eye_landmarks: 6 ta (x, y) koordinata

    Returns:
        EAR qiymati (0.0 - ~0.4 oralig'ida)

    Raises:
        ValueError: Landmark soni 6 dan boshqa bo'lsa
    """
    if len(eye_landmarks) != 6:
        raise ValueError(
            f"EAR uchun 6 ta nuqta kerak, lekin {len(eye_landmarks)} ta berildi"
        )

    p1, p2, p3, p4, p5, p6 = eye_landmarks

    # Vertikal masofalar (yuqori-pastki qovoqlar orasidagi)
    vertical_1 = euclidean_distance(p2, p6)
    vertical_2 = euclidean_distance(p3, p5)

    # Gorizontal masofa (ko'zning ikki uchi orasidagi)
    horizontal = euclidean_distance(p1, p4)

    # 0 ga bo'linishni oldini olish
    if horizontal == 0:
        return 0.0

    # EAR formulasi
    ear = (vertical_1 + vertical_2) / (2.0 * horizontal)

    return ear


def calculate_average_ear(left_eye: List[Tuple[float, float]],
                          right_eye: List[Tuple[float, float]]) -> float:
    """
    Ikki ko'zning o'rtacha EAR qiymatini hisoblaydi.

    Nima uchun o'rtacha? Ba'zan bitta ko'z burchak tufayli
    yaxshi ko'rinmasligi mumkin. Ikkalasining o'rtachasi ishonchli.

    Args:
        left_eye: Chap ko'z 6 ta landmark
        right_eye: O'ng ko'z 6 ta landmark

    Returns:
        O'rtacha EAR qiymati
    """
    left_ear = calculate_ear(left_eye)
    right_ear = calculate_ear(right_eye)

    return (left_ear + right_ear) / 2.0