class SkellyScoringEngine:

    WEIGHTS = {
        "posture": 0.35,
        "eye_contact": 0.35,
        "head_alignment": 0.15,
        "hand_gesture": 0.15,
    }

    def calculate(
        self,
        posture: dict,
        eye_contact: dict,
        head_alignment: dict,
        hand_gesture: dict,
    ) -> dict:

        results = {
            "posture": posture,
            "eye_contact": eye_contact,
            "head_alignment": head_alignment,
            "hand_gesture": hand_gesture,
        }

        weighted_total = 0.0
        active_weight = 0.0

        component_scores = {}

        for name, result in results.items():

            score = result.get("score")

            if score is None:
                component_scores[name] = None
                continue

            weight = self.WEIGHTS[name]

            weighted_total += score * weight
            active_weight += weight

            component_scores[name] = score

        if active_weight > 0:
            overall_score = round(
                weighted_total / active_weight
            )
        else:
            overall_score = 0

        if overall_score >= 85:
            performance = "Excellent"
        elif overall_score >= 70:
            performance = "Good"
        elif overall_score >= 50:
            performance = "Needs Improvement"
        else:
            performance = "Poor"

        suggestions = []

        for result in results.values():

            suggestions.extend(
                result.get("suggestions", [])
            )

        suggestions = list(
            dict.fromkeys(suggestions)
        )

        return {
            "overall_score": overall_score,
            "performance": performance,
            "component_scores": component_scores,
            "suggestions": suggestions,
        }