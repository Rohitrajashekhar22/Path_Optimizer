import math

def haversine(lat1, lon1, lat2, lon2):
    """
    Calculate the great circle distance between two points
    on the earth (specified in decimal degrees)
    """
    # Convert decimal degrees to radians
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])

    # Haversine formula
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    r = 6371  # Radius of earth in kilometers
    return c * r

def calculate_total_distance(coords):
    """
    Calculate total distance for a list of coordinates
    """
    total_dist = 0
    for i in range(len(coords) - 1):
        total_dist += haversine(*coords[i], *coords[i+1])
    return total_dist

def optimize_route(coords):
    """
    For a list of coordinates, assume first is start, last is end,
    and find the order of middle points that minimizes total distance
    """
    if len(coords) <= 2:
        return coords, calculate_total_distance(coords)

    start = coords[0]
    end = coords[-1]
    stops = coords[1:-1]

    if not stops:
        return coords, calculate_total_distance(coords)

    # Find permutation of stops with minimal distance
    import itertools
    min_dist = float('inf')
    best_order = stops
    for perm in itertools.permutations(stops):
        path = [start] + list(perm) + [end]
        dist = calculate_total_distance(path)
        if dist < min_dist:
            min_dist = dist
            best_order = list(perm)

    optimal_coords = [start] + best_order + [end]
    return optimal_coords, min_dist