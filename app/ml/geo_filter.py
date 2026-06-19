from geopy.distance import geodesic


def filter_by_location(user_location, events, radius_km=20):
    filtered = []

    for event in events:
        dist = geodesic(
            user_location,
            (event["lat"], event["lng"])
        ).km

        if dist <= radius_km:
            filtered.append(event)

    return filtered
