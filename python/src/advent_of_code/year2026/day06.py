"""Advent of Code 2026, day 6."""
import re
from collections import defaultdict, deque

from advent_of_code.answers import print_answers

REFERENCE_POSITIONS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}


def construct_graph(puzzle_input: str) -> dict[int, set[int]]:
    """Build an undirected graph of the light connections.

    Args:
        puzzle_input: Lines of light IDs and their connections, such as "5-7,6,2".

    Returns:
        A dictionary mapping each light ID to its directly connected light IDs.

    Raises:
        ValueError: If a line contains an invalid or missing numeric ID.
    """
    graph_map: defaultdict[int, set[int]] = defaultdict(set)
    for line in puzzle_input.splitlines():
        node, *connections = map(int, re.split(r"[-,]", line))
        for connection in connections:
            graph_map[node].add(connection)
            graph_map[connection].add(node)

    return dict(graph_map)


def find_distance_from_corner(graph: dict[int, set[int]], corner: int) -> dict[
    int,
    int,
]:
    """Find the shortest distance from a corner to each reachable light.

    Args:
        graph: Light IDs mapped to their directly connected light IDs.
        corner: ID of the starting light.

    Returns:
        A dictionary mapping each reachable light ID to its distance from the corner.

    Raises:
        KeyError: If the starting light or a reachable neighbor is not in the graph.
    """
    queue = deque([corner])
    distances_from_corner: dict[int, int] = {corner: 0}

    while queue:
        node = queue.popleft()
        for neighbor in graph[node]:
            if neighbor not in distances_from_corner:
                distances_from_corner[neighbor] = distances_from_corner[node] + 1
                queue.append(neighbor)

    return distances_from_corner


def find_distance_from_corners(graph: dict[int, set[int]], corners: list[int]):
    """Find the shortest distances from each corner to every reachable light.

    Args:
        graph: Light IDs mapped to their directly connected light IDs.
        corners: IDs of the lights to use as starting corners.

    Returns:
        A dictionary mapping each corner ID to its light-to-distance dictionary.

    Raises:
        KeyError: If a corner or a reachable neighbor is not in the graph.
    """
    distances_from_corners: dict[int, dict[int, int]] = {}
    for corner in corners:
        distances_from_corners[corner] = find_distance_from_corner(graph, corner)
    return distances_from_corners


def find_corners(graph: dict[int, set[int]]) -> list[int]:
    """Find the corner lights of a complete square grid.

    Args:
        graph: Light IDs mapped to their directly connected light IDs.

    Returns:
        The IDs of the lights with the fewest connections.

    Raises:
        ValueError: If the graph is empty.
    """
    min_length = min(len(s) for s in graph.values())
    all_smallest: list[int] = [k for k, v in graph.items() if len(v) == min_length]
    return all_smallest


def part1(puzzle_input: str) -> int:
    """Find the ID of the light in the middle of the grid.

    Args:
        puzzle_input: Light IDs and their connections, one list per line.

    Returns:
        The ID of the light in the middle of the grid.

    Raises:
        ValueError: If no light is equally distant from all corners.
    """

    graph = construct_graph(puzzle_input)
    corners = find_corners(graph)
    distances_from_corners = find_distance_from_corners(graph, corners)

    for node in graph.keys():
        distances = [
            distances_from_corners[corner][node]
            for corner in corners
        ]
        if len(set(distances)) == 1:
            return node

    raise ValueError("No node found with equal distances from all corners")


def position_from_corner_distances(
    light: int, left_distances: dict[int, int], right_distances: dict[int, int], width: int
) -> tuple[int, int]:
    """Find a light's temporary coordinates from two adjacent corners.

    Args:
        light: ID of the light to locate.
        left_distances: Shortest distances from the first corner.
        right_distances: Shortest distances from the adjacent corner.
        width: Number of connections between the two corners.

    Returns:
        The light's temporary (x, y) coordinates.
    """
    left = left_distances[light]
    right = right_distances[light]
    return (left - right + width) // 2, (left + right - width) // 2


def orient_offset(offset: tuple[int, int], rotations: int, reflected: bool) -> tuple[int, int]:
    """Apply a reflection and quarter-turn rotations to an offset.

    Args:
        offset: The (x, y) offset to transform.
        rotations: Number of counterclockwise quarter turns.
        reflected: Whether to reflect the offset before rotating.

    Returns:
        The transformed (x, y) offset.
    """
    x, y = offset
    if reflected:
        x = -x
    for _ in range(rotations):
        x, y = -y, x
    return x, y


def orient_position(
    position: tuple[int, int],
    local_origin: tuple[int, int],
    reference_origin: tuple[int, int],
    rotations: int,
    reflected: bool,
) -> tuple[int, int]:
    """Transform a temporary position using a known reference position.

    Args:
        position: Temporary (x, y) coordinates of the light.
        local_origin: Temporary coordinates of the reference light.
        reference_origin: Required coordinates of the reference light.
        rotations: Number of counterclockwise quarter turns.
        reflected: Whether to reflect before rotating.

    Returns:
        The light's transformed (x, y) coordinates.
    """
    offset = position[0] - local_origin[0], position[1] - local_origin[1]
    x, y = orient_offset(offset, rotations, reflected)
    return reference_origin[0] + x, reference_origin[1] + y


def find_local_positions(
    graph: dict[int, set[int]],
    light_ids: set[int],
) -> dict[int, tuple[int, int]]:
    """Find temporary coordinates for the requested lights.

    Args:
        graph: Light IDs mapped to their directly connected light IDs.
        light_ids: IDs of the lights to locate.

    Returns:
        A dictionary mapping each requested light ID to its temporary (x, y) position.
    """
    corners = find_corners(graph)
    first_corner = corners[0]
    first_distances = find_distance_from_corner(graph, first_corner)
    adjacent_corner = min(
        (corner for corner in corners if corner != first_corner),
        key=lambda corner: first_distances[corner],
    )
    adjacent_distances = find_distance_from_corner(graph, adjacent_corner)
    width = first_distances[adjacent_corner]

    return {
        light: position_from_corner_distances(light, first_distances, adjacent_distances, width)
        for light in light_ids
    }


def find_matching_positions(
    local_positions: dict[int, tuple[int, int]],
    reference_positions: dict[int, tuple[int, int]],
    target_id: int,
) -> set[tuple[int, int]]:
    """Find target positions consistent with the known reference positions.

    Args:
        local_positions: Temporary positions of the reference and target lights.
        reference_positions: Required positions of the known reference lights.
        target_id: ID of the light whose position is needed.

    Returns:
        Distinct target positions produced by matching orientations.
    """
    reference_id = next(iter(reference_positions))
    local_origin = local_positions[reference_id]
    reference_origin = reference_positions[reference_id]
    possible_positions = set()

    for reflected in (False, True):
        for rotations in range(4):
            oriented = {
                light: orient_position(position, local_origin, reference_origin, rotations, reflected)
                for light, position in local_positions.items()
            }
            if all(oriented[light] == position for light, position in reference_positions.items()):
                possible_positions.add(oriented[target_id])

    return possible_positions


def find_light_coordinates(
    graph: dict[int, set[int]],
    reference_positions: dict[int, tuple[int, int]],
    target_id: int,
) -> str:
    """Find the coordinates of a light in the oriented grid.

    Args:
        graph: Light IDs mapped to their directly connected light IDs.
        reference_positions: Known light IDs mapped to their (x, y) coordinates.
        target_id: ID of the light whose coordinates are needed.

    Returns:
        The target light's coordinates as "x,y".

    Raises:
        ValueError: If the references do not identify a unique target position.
    """
    if not reference_positions:
        raise ValueError("At least one reference position is required")

    light_ids = set(reference_positions) | {target_id}
    local_positions = find_local_positions(graph, light_ids)
    possible_positions = find_matching_positions(local_positions, reference_positions, target_id)

    if len(possible_positions) != 1:
        raise ValueError("Reference positions are inconsistent or the target position is ambiguous")
    x, y = possible_positions.pop()
    return f"{x},{y}"

def part2(puzzle_input: str) -> str:
    """Find light 2026's coordinates in the oriented grid.

    Args:
        puzzle_input: Light IDs and their connections, one list per line.

    Returns:
        Light 2026's coordinates as "x,y".

    Raises:
        ValueError: If the references do not identify a unique target position.
    """
    graph = construct_graph(puzzle_input)
    return find_light_coordinates(graph, REFERENCE_POSITIONS, 2026)


if __name__ == "__main__":
    print_answers(2026, 6, part1, part2)
