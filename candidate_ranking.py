
# Sample candidate records

candidates = [
    {
        "name": "Rahul Sharma",
        "score": 72.06
    },
    {
        "name": "Priya Patel",
        "score": 88.50
    },
    {
        "name": "Amit Shah",
        "score": 64.20
    }
]


# Sort candidates by score (highest first)

ranked_candidates = sorted(
    candidates,
    key=lambda candidate: candidate["score"],
    reverse=True
)


# Display ranking

print("========== CANDIDATE RANKING ==========")

for rank, candidate in enumerate(ranked_candidates, start=1):

    print(
        rank,
        candidate["name"],
        "-",
        candidate["score"],
        "%"
    )

print("=======================================")
