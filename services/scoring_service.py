
import ahpy
import numpy as np
import skcriteria as skc

from skcriteria.agg import topsis
from skcriteria.pipeline import mkpipe
from skcriteria.preprocessing import scalers, invert_objectives


# --------------------------------
# 1. AHP: Calculate criterion weights
# --------------------------------

comparisons = {
    ("Distance", "Priority"): 5,
    ("Distance", "Capacity"): 7,
    ("Priority", "Capacity"): 3
}

ahp_model = ahpy.Compare(
    "Job Recommendation",
    comparisons,
    precision=6
)

AHP_WEIGHTS = ahp_model.target_weights
AHP_CR = ahp_model.consistency_ratio


# --------------------------------
# 2. TOPSIS: Rank jobs
# --------------------------------

def recommend_jobs(jobs):

    if not jobs:
        return []

    criteria = ["Distance", "Priority", "Capacity"]

    matrix = []

    for job in jobs:

        distance = float(job["distance"])
        capacity = float(job["capacity"])
        priority = int(job["priority"])

        if not np.isfinite(distance) or distance < 0:
            raise ValueError("Invalid job distance")

        if not np.isfinite(capacity) or capacity < 0:
            raise ValueError("Invalid job capacity")

        if priority not in (1, 2):
            raise ValueError(f"Invalid priority: {priority}")

        # Priority 1 = Emergency
        # Priority 2 = Normal
        priority_score = 3 - priority

        matrix.append([
            distance,
            priority_score,
            capacity
        ])

    matrix = np.array(matrix, dtype=float)

    # --------------------------------
    # 3. Remove constant criteria
    # --------------------------------

    active_indices = [
        i for i in range(len(criteria))
        if np.ptp(matrix[:, i]) > 1e-12
    ]

    # --------------------------------
    # 4. Calculate TOPSIS scores
    # --------------------------------

    if len(jobs) == 1 or not active_indices:

        scores = np.full(len(jobs), 0.5)

    else:

        active_criteria = [
            criteria[i] for i in active_indices
        ]

        active_matrix = matrix[:, active_indices]

        active_weights = [
            AHP_WEIGHTS[criteria[i]]
            for i in active_indices
        ]

        objectives = [
            min if criteria[i] == "Distance" else max
            for i in active_indices
        ]

        dm = skc.mkdm(
            matrix=active_matrix,
            objectives=objectives,
            weights=active_weights,
            alternatives=[
                str(job.get("id", i))
                for i, job in enumerate(jobs)
            ],
            criteria=active_criteria
        )

        topsis_pipeline = mkpipe(
            invert_objectives.NegateMinimize(),
            scalers.VectorScaler(target="matrix"),
            scalers.SumScaler(target="weights"),
            topsis.TOPSIS()
        )

        result = topsis_pipeline.evaluate(dm)

        scores = np.asarray(
            result.e_.similarity,
            dtype=float
        )

    # --------------------------------
    # 5. Attach scores and rank
    # --------------------------------

    recommended = []

    for job, score in zip(jobs, scores):

        score_100 = round(
            float(np.clip(score, 0, 1)) * 100,
            2
        )

        recommended.append({
            "id": job["id"],
            "score": score_100
        })

    # Highest score first
    recommended.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    # Assign ranks
    for rank, job in enumerate(recommended, start=1):
        job["rank"] = rank

    return recommended
