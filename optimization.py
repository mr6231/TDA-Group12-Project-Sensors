import math
import re

def great_circle_distance(point1, point2, radius=1.0):
    """
    Calculate the Great-circle distance between two points on a sphere given in Cartesian coordinates.

    Args:
        point1: Tuple or list of (x, y, z) for the first point.
        point2: Tuple or list of (x, y, z) for the second point.
        radius: Radius of the sphere.

    Returns:
        Great-circle distance between point1 and point2.
    """

    x1, y1, z1 = point1
    x2, y2, z2 = point2

    # Dot product
    dot = x1*x2 + y1*y2 + z1*z2
    # Magnitudes
    mag1 = math.sqrt(x1**2 + y1**2 + z1**2)
    mag2 = math.sqrt(x2**2 + y2**2 + z2**2)

    # Cosine of the angle between vectors
    cos_theta = dot / (mag1 * mag2)

    # Clamp cos_theta to [-1, 1] to avoid floating point errors
    cos_theta = max(min(cos_theta, 1), -1)

    # Angle in radians
    theta = math.acos(cos_theta)

    # Great-circle distance
    distance = radius * theta
    return distance

def connected_points(points, max_radius):
    """
    Find all points connected to each other within a given radius.

    Args:
        points: List of points [(x,y,z), ...]
        max_radius: Maximum distance to consider two points connected

    Returns:
        List of connected components, each component is a list of points
    """
    visited = [False] * len(points)
    components = []

    def dfs(idx, component):
        visited[idx] = True
        component.append(points[idx])
        for j, p in enumerate(points):
            if not visited[j] and great_circle_distance(points[idx], p) <= max_radius:
                dfs(j, component)

    for i in range(len(points)):
        if not visited[i]:
            component = []
            dfs(i, component)
            components.append(component)

    return components

def min_connected_radius(points, initial_radius=1.0, tolerance=1e-6):
    """
    Find the minimum radius that keeps the graph fully connected.
    
    Args:
        points: List of 3D points [(x,y,z), ...]
        initial_radius: Starting radius (upper bound)
        tolerance: Stop when the radius difference is below this value
        
    Returns:
        Minimum radius that keeps the graph fully connected
    """
    # Binary search between 0 and initial_radius
    low = 0.0
    high = initial_radius
    min_radius = high
    
    while high - low > tolerance:
        mid = (low + high) / 2
        components = connected_points(points, mid)
        if len(components) == 1:
            # Graph is connected, try smaller radius
            min_radius = mid
            high = mid
        else:
            # Graph disconnected, need larger radius
            low = mid
    
    return min_radius

def print_connected_components(components):
    """
    Nicely print connected components of points.
    
    Args:
        components: List of connected components (each component is a list of points)
    """
    for i, component in enumerate(components, start=1):
        print(f"Component {i} (size {len(component)}):")
        for pt in component:
            print(f"  ({pt[0]: .6f}, {pt[1]: .6f}, {pt[2]: .6f})")
        print()  # blank line between components

def parse_points(data_str):
    """
    Convert a string of 3D points into a list of tuples.

    Args:
        data_str (str): Points in the format {{x1,y1,z1},{x2,y2,z2},...}

    Returns:
        List of tuples [(x1,y1,z1), (x2,y2,z2), ...]
    """
    # Find all sequences of numbers inside braces
    matches = re.findall(r'\{([-\d.eE,]+)\}', data_str)
    
    points = []
    for match in matches:
        nums = match.split(',')
        if len(nums) == 3:  # ensure exactly 3 numbers per point
            points.append(tuple(float(n) for n in nums))
    
    return points


data_str = '{{0.0740328,-0.0669765,-0.995004}, {0.030007,0.0287842,0.999135},' \
            '{-0.0424728,-0.0903481,-0.995004}, {0.49942,-0.26344,-0.825336},' \
            '{0.520044,0.219943,-0.825336}, {0.158841,0.54184,-0.825336},' \
            '{-0.318986,0.465907,-0.825336}, {-0.562607,0.0478954,-0.825336},' \
            '{-0.393151,-0.405282,-0.825336}, {0.0649644,-0.560893,-0.825336},' \
            '{0.475382,-0.304685,-0.825336}, {0.866629,-0.207856,-0.453596},' \
            '{0.844371,0.28511,-0.453596}, {0.563236,0.690663,-0.453596},' \
            '{0.109417,0.884465,-0.453596},{-0.377948,0.807097,-0.453596},' \
            '{-0.749438,0.482279,-0.453596},{-0.891156,0.00959889,-0.453596},' \
            '{-0.759652,-0.466025,-0.453596},{-0.395246,-0.798769,-0.453596},' \
            '{0.0903402,-0.886617,-0.453596},{0.548228,-0.702635,-0.453596},' \
            '{0.838034,-0.303231,-0.453596},{0.999467,0.0145951,0.0291995},' \
            '{0.870013,0.492164,0.0291995},{0.527371,0.849133,0.0291995},' \
            '{0.0555024,0.998031,0.0291995},{-0.429966,0.902373,0.0291995},' \
            '{-0.810076,0.585597,0.0291995},{-0.991686,0.125327,0.0291995},' \
            '{-0.930293,-0.365653,0.0291995},{-0.640942,-0.767034,0.0291995},' \
            '{-0.194535,-0.980461,0.0291995},{0.299541,-0.953636,0.0291995},' \
            '{0.720218,-0.693133,0.0291995},{0.964412,-0.262785,0.0291995},' \
            '{0.833167,0.225751,0.504846},{0.57369,0.644988,0.504846},' \
            '{0.127056,0.853807,0.504846},{-0.361029,0.784085,0.504846},' \
            '{-0.731333,0.458566,0.504846},{-0.863051,-0.0165536,0.504846},' \
            '{-0.713211,-0.486272,0.504846},{-0.330696,-0.797352,0.504846},' \
            '{0.159703,-0.848307,0.504846},{0.598002,-0.622515,0.504846},' \
            '{0.841211,-0.193636,0.504846},{0.448738,0.253724,0.856889},' \
            '{0.0444146,0.513584,0.856889},{-0.398518,0.326994,0.856889},' \
            '{-0.495025,-0.143847,0.856889},{-0.161214,-0.489644,0.856889},' \
            '{0.312737,-0.409801,0.856889},{0.514831,0.0262759,0.856889}}'

points = parse_points(data_str)

#connectedGraph = connected_points(points, 1.0)
#print_connected_components(connectedGraph)
min_r = min_connected_radius(points, initial_radius=1.0)

print(min_r)