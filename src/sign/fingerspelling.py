"""
Transify — Universal Fingerspelling (A–Z) Manual Alphabet Recognizer & Word Assembler.
Enables speech- and hearing-impaired users to spell any arbitrary name, medical term,
place, or vocabulary word not covered by predefined holistic sign classes.
"""

import math
import numpy as np
from collections import deque
from typing import Dict, Any, List, Optional, Tuple


class FingerspellingRecognizer:
    """
    Recognizes all 26 ASL manual alphabet letters (A through Z)
    from 21 MediaPipe hand landmark keypoints (plus short motion buffer for J and Z).
    """

    def __init__(self):
        self._tip_history = deque(maxlen=10)
        self.alphabet_meta = {
            "A": {"desc": "Closed fist with thumb extended vertically alongside index finger."},
            "B": {"desc": "Open palm, four fingers straight up, thumb folded across palm."},
            "C": {"desc": "Curved hand forming a 'C' shape."},
            "D": {"desc": "Index finger extended upright, thumb touching middle, ring, pinky."},
            "E": {"desc": "All four fingers bent touching thumb tucked underneath."},
            "F": {"desc": "Index and thumb touching in a circle; middle, ring, pinky extended."},
            "G": {"desc": "Index finger and thumb pointing horizontally forward parallel."},
            "H": {"desc": "Index and middle fingers extended together horizontally."},
            "I": {"desc": "Pinky finger pointing upright, all other fingers closed into fist."},
            "J": {"desc": "Pinky finger extended drawing a hook motion."},
            "K": {"desc": "Index straight up, middle forward-up, thumb between them."},
            "L": {"desc": "Index finger vertical and thumb horizontal forming an 'L' shape."},
            "M": {"desc": "Three fingers (index, middle, ring) folded over tucked thumb."},
            "N": {"desc": "Two fingers (index, middle) folded over tucked thumb."},
            "O": {"desc": "All fingertips touching thumb forming a round 'O' circle."},
            "P": {"desc": "Inverted 'K' gesture pointing downward."},
            "Q": {"desc": "Inverted 'G' gesture pointing downward."},
            "R": {"desc": "Index and middle fingers crossed, other fingers folded."},
            "S": {"desc": "Closed tight fist with thumb wrapped across front of fingers."},
            "T": {"desc": "Thumb tucked between index and middle finger of closed fist."},
            "U": {"desc": "Index and middle fingers extended upright together."},
            "V": {"desc": "Index and middle fingers extended upright apart in a 'V' shape."},
            "W": {"desc": "Index, middle, and ring fingers extended spread forming a 'W'."},
            "X": {"desc": "Index finger bent into a hook, other fingers folded."},
            "Y": {"desc": "Thumb and pinky extended wide ('shaka' / phone sign)."},
            "Z": {"desc": "Index finger extended tracing 'Z' in the air."},
            "SPACE": {"desc": "Flat open hand moving sideways to insert space."},
            "DELETE": {"desc": "Fist thumb pointing backward to backspace."}
        }

    def _get_finger_states(self, pts: np.ndarray) -> Dict[str, bool]:
        """
        Calculates whether each of the 5 fingers is extended or curled.
        pts: (21, 2 or 3) array of normalized hand landmarks.
        """
        # Wrist is 0
        wrist = pts[0]

        # Finger tip and pip indices:
        # Thumb: 4 (tip), 2 (mcp)
        # Index: 8 (tip), 6 (pip), 5 (mcp)
        # Middle: 12 (tip), 10 (pip), 9 (mcp)
        # Ring: 16 (tip), 14 (pip), 13 (mcp)
        # Pinky: 20 (tip), 18 (pip), 17 (mcp)

        # Distance from wrist
        def dist(i, j):
            return math.dist(pts[i][:2], pts[j][:2])

        # Extended if tip is farther from wrist than pip AND farther from MCP than pip
        def is_ext(mcp: int, pip: int, tip: int) -> bool:
            return (dist(tip, 0) > dist(pip, 0) * 1.06) and (dist(tip, mcp) > dist(pip, mcp) * 1.25)

        index_ext = is_ext(5, 6, 8)
        middle_ext = is_ext(9, 10, 12)
        ring_ext = is_ext(13, 14, 16)
        pinky_ext = is_ext(17, 18, 20)

        # Thumb extended if tip is far from index MCP (5)
        thumb_ext = dist(4, 5) > dist(3, 5) * 1.25

        return {
            "thumb": thumb_ext,
            "index": index_ext,
            "middle": middle_ext,
            "ring": ring_ext,
            "pinky": pinky_ext
        }

    def classify_hand(self, hand_landmarks: np.ndarray) -> Dict[str, Any]:
        """
        Classifies a single hand landmark frame (21 landmarks) into a letter A-Z.
        Args:
            hand_landmarks: (21, 2) or (21, 3) or flat (42,) array.
        Returns:
            Letter classification dictionary with description and confidence.
        """
        pts = np.array(hand_landmarks).reshape(-1, 2 if hand_landmarks.size == 42 else 3)
        if len(pts) != 21:
            return {"letter": "UNKNOWN", "confidence": 0.0, "status": "INVALID_SHAPE"}

        st = self._get_finger_states(pts)
        t, i, m, r, p = st["thumb"], st["index"], st["middle"], st["ring"], st["pinky"]

        def dist(a, b):
            return math.dist(pts[a][:2], pts[b][:2])

        palm_size = max(dist(0, 9), 1e-5)
        self._tip_history.append((float(pts[8][0]), float(pts[8][1]), float(pts[20][0]), float(pts[20][1])))

        # Orientation helpers
        dx_idx = abs(float(pts[8][0]) - float(pts[5][0]))
        dy_idx = float(pts[8][1]) - float(pts[5][1])
        is_idx_horiz = dx_idx > abs(dy_idx) * 1.25
        is_idx_down = dy_idx > dx_idx * 0.85 and float(pts[8][1]) > float(pts[0][1])

        # Motion helpers for J (pinky sweep) and Z (index sweep)
        z_sweep = False
        j_sweep = False
        if len(self._tip_history) >= 5:
            ixs = [h[0] for h in self._tip_history]
            iys = [h[1] for h in self._tip_history]
            pxs = [h[2] for h in self._tip_history]
            pys = [h[3] for h in self._tip_history]
            if (max(ixs) - min(ixs)) / palm_size > 0.35:
                z_sweep = True
            if (max(pxs) - min(pxs)) / palm_size > 0.25 and (max(pys) - min(pys)) / palm_size > 0.15:
                j_sweep = True

        # Classify based on scale-invariant 21-landmark kinematic configuration (A-Z)
        pred_letter = "UNKNOWN"
        confidence = 0.85

        # 1. Downward-pointing letters: P and Q
        if is_idx_down and m and not r and not p:
            pred_letter = "P"
            confidence = 0.93
        elif is_idx_down and not m and not r and not p:
            pred_letter = "Q"
            confidence = 0.93

        # 2. Horizontal-pointing letters: G and H
        elif is_idx_horiz and i and m and not r and not p:
            pred_letter = "H"
            confidence = 0.94
        elif is_idx_horiz and i and not m and not r and not p:
            pred_letter = "G"
            confidence = 0.94

        # 3. 'L': Index up, Thumb out, Middle, Ring, Pinky curled
        elif i and t and not m and not r and not p:
            pred_letter = "L"
            confidence = 0.96

        # 4. 'Y': Thumb and Pinky out, Index, Middle, Ring curled
        elif t and p and not i and not m and not r:
            pred_letter = "Y"
            confidence = 0.97

        # 5. 'R', 'K', 'V', 'U': Index and Middle up, Ring and Pinky curled
        elif i and m and not r and not p:
            # 'R': Index and Middle crossed or tightly overlapped
            crossed = (float(pts[8][0]) - float(pts[12][0])) * (float(pts[5][0]) - float(pts[9][0])) < 0
            if crossed or (dist(8, 12) / palm_size < 0.16):
                pred_letter = "R"
                confidence = 0.93
            elif t and (dist(4, 6) / palm_size < 0.50 or dist(4, 10) / palm_size < 0.50):
                pred_letter = "K"
                confidence = 0.93
            elif (dist(8, 12) / palm_size) >= 0.30:
                pred_letter = "V"
                confidence = 0.95
            else:
                pred_letter = "U"
                confidence = 0.94

        # 6. 'W': Index, Middle, Ring up, Pinky folded
        elif i and m and r and not p:
            pred_letter = "W"
            confidence = 0.95

        # 7. 'B': All 4 fingers up, Thumb tucked across palm
        elif i and m and r and p and not t:
            pred_letter = "B"
            confidence = 0.96

        # 8. 'I' or 'J': Pinky up only
        elif p and not i and not m and not r and not t:
            if j_sweep:
                pred_letter = "J"
                confidence = 0.92
            else:
                pred_letter = "I"
                confidence = 0.96

        # 9. 'D' or 'Z': Index up only
        elif i and not m and not r and not p:
            if z_sweep:
                pred_letter = "Z"
                confidence = 0.92
            else:
                pred_letter = "D"
                confidence = 0.94

        # 10. 'F': Thumb and Index touching (close), Middle, Ring, Pinky up
        elif m and r and p:
            if (dist(4, 8) / palm_size) < 0.36:
                pred_letter = "F"
                confidence = 0.95
            elif t:
                pred_letter = "SPACE"
                confidence = 0.92

        # 11. 'X': Index hooked (PIP raised, tip bent down), other fingers curled
        elif not m and not r and not p and (dist(6, 0) > dist(5, 0) * 1.15) and (dist(8, 6) < dist(6, 5) * 0.95) and (float(pts[8][1]) > float(pts[6][1]) - 0.05 * palm_size):
            pred_letter = "X"
            confidence = 0.92

        # 12. Fist / Curved letters: O, C, A, T, M, N, S, E
        elif not i and not m and not r and not p:
            thumb_idx_ratio = dist(4, 8) / palm_size
            idx_open_ratio = dist(8, 5) / palm_size
            mid_open_ratio = dist(12, 9) / palm_size
            x_min_im = min(float(pts[5][0]), float(pts[9][0]))
            x_max_im = max(float(pts[5][0]), float(pts[9][0]))

            if thumb_idx_ratio < 0.32 and idx_open_ratio > 0.42:
                pred_letter = "O"
                confidence = 0.94
            elif 0.32 <= thumb_idx_ratio <= 0.95 and idx_open_ratio > 0.55 and mid_open_ratio > 0.55:
                pred_letter = "C"
                confidence = 0.93
            elif t and float(pts[4][1]) < float(pts[6][1]):
                pred_letter = "A"
                confidence = 0.95
            elif x_min_im <= float(pts[4][0]) <= x_max_im and float(pts[4][1]) <= float(pts[6][1]) + 0.15 * palm_size:
                pred_letter = "T"
                confidence = 0.92
            elif (dist(4, 18) / palm_size) < 0.42:
                pred_letter = "M"
                confidence = 0.92
            elif (dist(4, 14) / palm_size) < 0.40:
                pred_letter = "N"
                confidence = 0.92
            elif t or (dist(4, 10) / palm_size) < 0.38:
                pred_letter = "S"
                confidence = 0.93
            else:
                pred_letter = "E"
                confidence = 0.92

        # Default fallback
        if pred_letter == "UNKNOWN":
            return {
                "letter": "UNKNOWN",
                "display": "...",
                "confidence": 0.50,
                "status": "UNCERTAIN",
                "finger_states": st
            }

        meta = self.alphabet_meta.get(pred_letter, {})
        return {
            "letter": pred_letter,
            "display": pred_letter,
            "bengali": meta.get("bengali", ""),
            "description": meta.get("desc", ""),
            "confidence": confidence,
            "status": "CONFIRMED",
            "finger_states": st
        }

    def classify_bdsl_hand(
        self,
        hand1_landmarks: np.ndarray,
        hand2_landmarks: Optional[np.ndarray] = None
    ) -> Dict[str, Any]:
        """
        Classifies BdSL Vowels (অ, আ, ই/ঈ, উ/ঊ, এ, ও), Consonants (ক-ঃ), and Numerals (০-৯)
        using 1-hand or 2-hand 21-landmark geometry. Uncertain postures return <= 0.90 confidence
        so the internal MCP Server / ChatGPT / Gemini backup resolves them cleanly.
        """
        pts1 = np.array(hand1_landmarks).reshape(-1, 2 if hand1_landmarks.size == 42 else 3)
        if len(pts1) != 21:
            return {"letter": "UNKNOWN", "display": "...", "confidence": 0.0, "status": "INVALID_SHAPE"}

        st1 = self._get_finger_states(pts1)
        t1, i1, m1, r1, p1 = st1["thumb"], st1["index"], st1["middle"], st1["ring"], st1["pinky"]

        def d1(a, b):
            return math.dist(pts1[a][:2], pts1[b][:2])

        palm1 = max(d1(0, 9), 1e-5)

        # ------------------------------------------------------------------
        # CASE A: Two-Handed BdSL Vowels (অ, আ, ই/ঈ, উ/ঊ, এ, ও) & Consonants
        # ------------------------------------------------------------------
        if hand2_landmarks is not None:
            pts2 = np.array(hand2_landmarks).reshape(-1, 2 if hand2_landmarks.size == 42 else 3)
            if len(pts2) == 21:
                st2 = self._get_finger_states(pts2)
                t2, i2, m2, r2, p2 = st2["thumb"], st2["index"], st2["middle"], st2["ring"], st2["pinky"]

                def d_between(idx1, idx2):
                    return math.dist(pts1[idx1][:2], pts2[idx2][:2]) / palm1

                # Ensure base_pts is the more open hand and pointer_pts is the pointing/secondary hand
                open1 = sum([t1, i1, m1, r1, p1])
                open2 = sum([t2, i2, m2, r2, p2])
                if open2 > open1:
                    base, ptr = pts2, pts1
                    st_b, st_p = st2, st1
                else:
                    base, ptr = pts1, pts2
                    st_b, st_p = st1, st2

                palm_b = max(math.dist(base[0][:2], base[9][:2]), 1e-5)
                def db(b_idx, p_idx):
                    return math.dist(base[b_idx][:2], ptr[p_idx][:2]) / palm_b

                # 1. BdSL Vowels: Open 5-finger palm + pointing index finger (ptr[8])
                if st_b["thumb"] and st_b["index"] and st_b["middle"] and st_b["ring"] and st_b["pinky"] and st_p["index"] and not st_p["middle"] and not st_p["ring"]:
                    targets = [
                        ("অ", db(9, 8)),    # Palm center
                        ("আ", db(4, 8)),    # Thumb tip
                        ("ই/ঈ", db(8, 8)),  # Index tip
                        ("উ/ঊ", db(12, 8)), # Middle tip
                        ("এ", db(16, 8)),   # Ring tip
                        ("ও", db(20, 8)),   # Pinky tip
                    ]
                    best_vowel, min_dist = min(targets, key=lambda kv: kv[1])
                    if min_dist < 0.85:
                        return {
                            "letter": best_vowel,
                            "display": best_vowel,
                            "confidence": 0.93,
                            "status": "CONFIRMED",
                            "finger_states": st1
                        }

                # 2. Key Two-Handed BdSL Consonants
                # 'হ': Both hands open 5 fingers overlapping
                if all(st_b.values()) and all(st_p.values()):
                    return {"letter": "হ", "display": "হ", "confidence": 0.92, "status": "CONFIRMED", "finger_states": st1}
                # 'ং' / 'ঃ': O-ring + index or two O-rings
                b_o = math.dist(base[4][:2], base[8][:2]) / palm_b < 0.35
                p_o = math.dist(ptr[4][:2], ptr[8][:2]) / palm_b < 0.35
                if b_o and p_o:
                    return {"letter": "ঃ", "display": "ঃ", "confidence": 0.91, "status": "CONFIRMED", "finger_states": st1}
                if b_o and st_p["index"] and not st_p["middle"]:
                    return {"letter": "ং", "display": "ং", "confidence": 0.91, "status": "CONFIRMED", "finger_states": st1}
                # 'গ': Flat hand + perpendicular index/fist
                if st_b["index"] and st_b["middle"] and st_b["ring"] and not st_p["middle"] and not st_p["ring"]:
                    return {"letter": "ল" if db(2, 8) < 0.7 else "ম", "display": "ল" if db(2, 8) < 0.7 else "ম", "confidence": 0.86, "status": "UNCERTAIN", "finger_states": st1}

                # Other two-hand consonant postures -> route through <= 90% MCP/ChatGPT/Gemini resolver
                return {
                    "letter": "ক",
                    "display": "ক",
                    "confidence": 0.82,
                    "status": "UNCERTAIN",
                    "finger_states": st1
                }

        # ------------------------------------------------------------------
        # CASE B: Single-Handed BdSL Numerals (০ - ৯)
        # ------------------------------------------------------------------
        # '০': Thumb & Index forming 'O' ring, other fingers curled
        if not m1 and not r1 and not p1 and (d1(4, 8) / palm1) < 0.36:
            return {"letter": "০", "display": "০", "confidence": 0.94, "status": "CONFIRMED", "finger_states": st1}
        # '১': Index up only
        if not t1 and i1 and not m1 and not r1 and not p1:
            return {"letter": "১", "display": "১", "confidence": 0.96, "status": "CONFIRMED", "finger_states": st1}
        # '২': Index + Middle up
        if not t1 and i1 and m1 and not r1 and not p1:
            return {"letter": "২", "display": "২", "confidence": 0.96, "status": "CONFIRMED", "finger_states": st1}
        # '৩': Index + Middle + Ring up
        if not t1 and i1 and m1 and r1 and not p1:
            return {"letter": "৩", "display": "৩", "confidence": 0.96, "status": "CONFIRMED", "finger_states": st1}
        # '৪': 4 fingers up, thumb folded
        if not t1 and i1 and m1 and r1 and p1:
            return {"letter": "৪", "display": "৪", "confidence": 0.96, "status": "CONFIRMED", "finger_states": st1}
        # '৫': All 5 fingers open
        if t1 and i1 and m1 and r1 and p1:
            return {"letter": "৫", "display": "৫", "confidence": 0.96, "status": "CONFIRMED", "finger_states": st1}
        # '৬' (Thumbs Up) vs '৯' (Thumbs Down)
        if not i1 and not m1 and not r1 and not p1:
            if t1 and float(pts1[4][1]) < float(pts1[2][1]):
                return {"letter": "৬", "display": "৬", "confidence": 0.95, "status": "CONFIRMED", "finger_states": st1}
            if float(pts1[4][1]) > float(pts1[0][1]) or (t1 and float(pts1[4][1]) > float(pts1[2][1])):
                return {"letter": "৯", "display": "৯", "confidence": 0.95, "status": "CONFIRMED", "finger_states": st1}
        # '৭': Thumb + Index L-shape
        if t1 and i1 and not m1 and not r1 and not p1:
            return {"letter": "৭", "display": "৭", "confidence": 0.95, "status": "CONFIRMED", "finger_states": st1}
        # '৮': Thumb + Index + Middle
        if t1 and i1 and m1 and not r1 and not p1:
            return {"letter": "৮", "display": "৮", "confidence": 0.94, "status": "CONFIRMED", "finger_states": st1}

        return {
            "letter": "UNKNOWN",
            "display": "...",
            "confidence": 0.50,
            "status": "UNCERTAIN",
            "finger_states": st1
        }


class FingerspellingWordAssembler:
    """
    Maintains real-time letter buffering, debounce consensus,
    and word assembly for continuous manual spelling.
    """

    def __init__(self, debounce_count: int = 4):
        self.debounce_count = debounce_count
        self.buffer: List[str] = []
        self.current_word = ""
        self.committed_words: List[str] = []
        self.last_letter = ""

    def add_frame_prediction(self, letter: str) -> Dict[str, Any]:
        """
        Adds a raw frame prediction to the debounce buffer.
        Commits letter when stability threshold is reached.
        """
        if letter in ["UNKNOWN", "..."]:
            return self.get_state()

        self.buffer.append(letter)
        if len(self.buffer) > self.debounce_count:
            self.buffer.pop(0)

        # Check consensus
        if len(self.buffer) == self.debounce_count and all(l == letter for l in self.buffer):
            # Only append if different from immediate last or intentional repeat
            if letter == "SPACE":
                if self.current_word:
                    self.committed_words.append(self.current_word)
                    self.current_word = ""
                self.buffer.clear()
            elif letter == "DELETE":
                if len(self.current_word) > 0:
                    self.current_word = self.current_word[:-1]
                self.buffer.clear()
            else:
                if letter != self.last_letter or len(self.buffer) == self.debounce_count:
                    self.current_word += letter
                    self.last_letter = letter
                    self.buffer.clear()

        return self.get_state()

    def add_direct_letter(self, letter: str) -> Dict[str, Any]:
        """Directly appends a letter (useful for manual/testing triggers)."""
        clean = letter.upper().strip()
        if clean == "SPACE":
            if self.current_word:
                self.committed_words.append(self.current_word)
                self.current_word = ""
        elif clean == "DELETE" or clean == "BACKSPACE":
            if self.current_word:
                self.current_word = self.current_word[:-1]
        elif len(clean) == 1 and clean.isalpha():
            self.current_word += clean
        return self.get_state()

    def clear(self):
        """Clears all spelled words and buffers."""
        self.buffer.clear()
        self.current_word = ""
        self.committed_words.clear()
        self.last_letter = ""

    def get_full_text(self) -> str:
        """Returns the complete sentence/text spelled so far."""
        words = list(self.committed_words)
        if self.current_word:
            words.append(self.current_word)
        return " ".join(words)

    def get_state(self) -> Dict[str, Any]:
        """Returns the current assembler state."""
        return {
            "current_word": self.current_word,
            "committed_words": self.committed_words,
            "full_text": self.get_full_text(),
            "last_letter": self.last_letter,
            "letter_count": len(self.current_word)
        }
