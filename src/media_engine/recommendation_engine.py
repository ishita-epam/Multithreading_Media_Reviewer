
class RecommendationEngine:
    GENRE_WEIGHTS = [0.50, 0.30, 0.20]

    @staticmethod
    def calculate_genre_allocation(
        limit: int,
        genre_count: int
    ) -> list[int]:

        weights = RecommendationEngine.GENRE_WEIGHTS[:genre_count]
        if not weights:
            return []

        total_weight = sum(weights)

        exact_allocation = [
            (limit * weight) / total_weight
            for weight in weights
        ]

        allocations = [
            int(value) for value in exact_allocation
        ]


        # Distribute remaining slots using largest remainders
        remaining = limit - sum(allocations)

        remainders = [
            value - int(value)
            for value in exact_allocation
        ]

        priority_order = sorted(
            range(len(remainders)),
            key=lambda index: remainders[index],
            reverse=True
        )

        for index in priority_order[:remaining]:
            allocations[index] += 1

        return allocations



    @staticmethod
    def generate_recommendations(
        preferred_genres: list[str],
        genre_candidates: dict,
        fallback_candidates: list,
        limit: int = 8
    ) -> list[dict]:

        if limit <= 0:
            raise ValueError("Limit must be greater than zero.")

        # Top three preferred genres.
        top_genres = preferred_genres[:3]

        print(f"*************************************Preferred genres: {top_genres}")

        allocations = (
            RecommendationEngine.calculate_genre_allocation(
                limit,
                len(top_genres)
            )
        )

        recommendations = []
        recommended_ids = set()

        # Select recommendations according to genre allocation.
        for genre, allocation in zip(top_genres, allocations):
            candidates = genre_candidates.get(genre, [])
            selected_count = 0

            for media, average_rating, review_count in candidates:
                if selected_count >= allocation:
                    break

                if media.media_id in recommended_ids:
                    continue

                recommendations.append({
                    "media": media,
                    "average_rating": float(average_rating),
                    "review_count": review_count,
                    "source": f"Preferred genre: {genre}"
                })

                recommended_ids.add(media.media_id)
                selected_count += 1

        # Fill remaining slots using globally top-rated media.
        for media, average_rating, review_count in fallback_candidates:

            if len(recommendations) >= limit:
                break

            if media.media_id in recommended_ids:
                continue

            recommendations.append({
                "media": media,
                "average_rating": float(average_rating),
                "review_count": review_count,
                "source": "Top-rated fallback"
            })

            recommended_ids.add(media.media_id)

        return recommendations
