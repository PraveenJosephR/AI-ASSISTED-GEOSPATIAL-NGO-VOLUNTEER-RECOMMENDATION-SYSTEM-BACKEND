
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

print("AHP Weights:", AHP_WEIGHTS)
print("Consistency Ratio:", AHP_CR)


# --------------------------------
# 2. TOPSIS: Rank the jobs
# --------------------------------

def recommend_jobs(jobs):

    if not jobs:
        return []

    # Prepare decision matrix
    matrix = []

    for job in jobs:

        distance = float(job["distance"])
        capacity = float(job["capacity"])
        priority = int(job["priority"])

        # Priority 1 = Emergency (better)
        # Priority 2 = Normal
        if priority not in (1, 2):
            raise ValueError(f"Invalid priority: {priority}")

        priority_score = 3 - priority

        matrix.append([
            distance,
            priority_score,
            capacity
        ])

    matrix = np.array(matrix, dtype=float)

    criteria = ["Distance", "Priority", "Capacity"]

    # Remove criteria having identical values
    # because they cannot differentiate between jobs
    active_indices = [
        i for i in range(len(criteria))
        if np.ptp(matrix[:, i]) > 1e-12
    ]

    # Handle a single job or identical jobs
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

        # Create decision matrix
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

        # TOPSIS pipeline
        topsis_pipeline = mkpipe(
            invert_objectives.NegateMinimize(),
            scalers.VectorScaler(target="matrix"),
            scalers.SumScaler(target="weights"),
            topsis.TOPSIS()
        )

        # Execute TOPSIS
        result = topsis_pipeline.evaluate(dm)

        # Extract similarity scores
        scores = np.asarray(
            result.e_.similarity,
            dtype=float
        )

    # Attach scores to original jobs
    recommended = []

    for job, score in zip(jobs, scores):

        job_result = dict(job)

        job_result["topsis_score"] = round(float(score), 4)

        recommended.append(job_result)

    # Sort highest score first
    recommended.sort(
        key=lambda x: x["topsis_score"],
        reverse=True
    )

    # Assign ranks
    for rank, job in enumerate(recommended, start=1):
        job["rank"] = rank

    return recommended
