"""
core.py - THE ALGORITHM ENGINE  (CPSC 335 Final Project)

This is the file you complete. Every project option (GridRestore, ShipSmart,
BloodLink) uses these SAME functions, so the app works as soon as they do.

    Part 1  build_index                      hash table + duplicate check
    Part 2  merge_sort, lower_bound          divide & conquer sort, binary search
    Part 3  MinHeap                          priority queue
    Part 4  greedy_select                    greedy algorithm
    Part 5  dp_select                        dynamic programming (0/1 knapsack)
    Part 6  bfs_reachable, dijkstra, mst_kruskal   graph algorithms
    Part 7  kmp_search                       string matching
    Part 8  tour_brute_force, tour_heuristic an NP-hard problem (TSP)

RULES (checked by check_project.py):
  * Write the algorithms yourself. Inside this file do NOT use:
    sorted(), .sort(), heapq, bisect, str.find(), str.index(), str.count(), re.
  * dict, set, list, collections.deque and itertools.permutations ARE allowed.
  * Do not change any function name or its inputs/outputs. The app and the
    tests depend on them.

Delete each `raise NotImplementedError(...)` line when you write that function.
Run  python check_project.py  to see which parts pass.
"""

from collections import deque
from itertools import permutations
import time


# =====================================================================
# PART 1 - Hash table lookup                              (Weeks 2, 11)
# =====================================================================
def build_index(records, key):
    """Index records by record[key] and find duplicate keys.

    records : list of dicts, e.g. [{"id": "A", ...}, {"id": "B", ...}]
    key     : the field to index by, e.g. "id"

    Return (index, duplicates)
      index      : dict  key value -> record   (keep the FIRST record seen)
      duplicates : list of key values seen more than once, in the order found

    Example: records with ids A, B, A  ->  ({"A": ..., "B": ...}, ["A"])
    Target: expected O(n) time.
    """
    index = {}
    duplicates = []
    reported = set()
    for record in records:
        value = record[key]
        if value not in index:
            index[value] = record
        elif value not in reported:
            duplicates.append(value)
            reported.add(value)
    return index, duplicates


# =====================================================================
# PART 2 - Merge sort and binary search                        (Week 4)
# =====================================================================
def merge_sort(items, key=lambda x: x):
    """Return a NEW list with the items sorted by key(item), smallest first.

    Must be STABLE: items with equal keys keep their original order.
    Steps: 1) a list of 0 or 1 items is already sorted
           2) split in half and merge_sort each half (recursion)
           3) merge the two sorted halves: repeatedly take the smaller front item
              (when the keys are equal, take from the LEFT half -> stable)
    Target: O(n log n).
    """
    if len(items) < 2:
        return list(items)

    middle = len(items) // 2
    left = merge_sort(items[:middle], key)
    right = merge_sort(items[middle:], key)
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if key(right[j]) < key(left[i]):
            merged.append(right[j])
            j += 1
        else:
            merged.append(left[i])
            i += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def lower_bound(sorted_items, target, key=lambda x: x):
    """Binary search on a list already sorted by key.

    Return the FIRST index i where key(sorted_items[i]) >= target.
    If every item is smaller than target, return len(sorted_items).

    Example: [1, 3, 3, 5, 9] with target 3 -> 1,  target 4 -> 3,  target 10 -> 5
    Target: O(log n).  Keep two pointers lo, hi and halve the range each step.
    """
    low, high = 0, len(sorted_items)
    while low < high:
        middle = (low + high) // 2
        if key(sorted_items[middle]) < target:
            low = middle + 1
        else:
            high = middle
    return low


# =====================================================================
# PART 3 - Priority queue (binary min-heap)                    (Week 11)
# =====================================================================
class MinHeap:
    """A binary min-heap of (priority, item) pairs stored in a Python list.

    The SMALLEST priority comes out first. Priorities may be numbers or tuples.
    When two priorities are equal, the item pushed FIRST comes out first.
    Hint: store entries as (priority, counter, item) and compare (priority, counter).

    For index i: parent = (i - 1) // 2, children = 2*i + 1 and 2*i + 2.
    """

    def __init__(self):
        self._a = []          # the heap array
        self._count = 0       # insertion counter for tie-breaking

    def __len__(self):
        return len(self._a)

    def push(self, priority, item):
        """Add an item. Append at the end, then 'bubble up'. O(log n)."""
        entries = self._a
        entry = (priority, self._count, item)
        self._count += 1
        i = len(entries)
        entries.append(entry)
        while i > 0:
            parent = (i - 1) // 2
            if entries[parent] <= entry:
                break
            entries[i] = entries[parent]
            i = parent
        entries[i] = entry

    def peek(self):
        """Return (priority, item) with the smallest priority without removing it.
        Raise IndexError if the heap is empty. O(1)."""
        if not self._a:
            raise IndexError("peek from an empty heap")
        priority, _, item = self._a[0]
        return priority, item

    def pop(self):
        """Remove and return (priority, item) with the smallest priority.
        Move the last entry to the top, then 'bubble down'.
        Raise IndexError if the heap is empty. O(log n)."""
        entries = self._a
        if not entries:
            raise IndexError("pop from an empty heap")

        priority, _, item = entries[0]
        last = entries.pop()
        if entries:
            i = 0
            child = 1
            while child < len(entries):
                right = child + 1
                if right < len(entries) and entries[right] < entries[child]:
                    child = right
                if last <= entries[child]:
                    break
                entries[i] = entries[child]
                i = child
                child = 2 * i + 1
            entries[i] = last
        return priority, item


# =====================================================================
# PART 4 - Greedy                                               (Week 5)
# =====================================================================
def greedy_select(items, capacity):
    """Greedy choice: best value per unit of weight first.

    items    : list of dicts {"id": ..., "weight": positive int, "value": number}
    capacity : int, the most total weight you may take

    1) order the items by value / weight, highest first (use YOUR merge_sort;
       equal ratios keep their original order)
    2) walk that order and take every item that still fits

    Return (chosen_ids, total_value, total_weight), chosen_ids in the order taken.
    Target: O(n log n).
    """
    ordered = merge_sort(items, key=lambda item: -item["value"] / item["weight"])
    chosen_ids = []
    total_value = total_weight = 0
    for item in ordered:
        weight = item["weight"]
        if total_weight + weight <= capacity:
            chosen_ids.append(item["id"])
            total_value += item["value"]
            total_weight += weight
    return chosen_ids, total_value, total_weight


# =====================================================================
# PART 5 - Dynamic programming: 0/1 knapsack                (Weeks 6-7)
# =====================================================================
def dp_select(items, capacity):
    """Same input and output as greedy_select, but always the BEST total value.

    Table: best[i][c] = best value using only the first i items with capacity c
      best[0][c] = 0
      best[i][c] = best[i-1][c]                                  (skip item i)
                   or best[i-1][c - w] + v   if w <= c           (take item i)
    Then walk back from best[n][capacity] to find which items were taken.

    Return (chosen_ids, total_value, total_weight). chosen_ids in the same order
    as the items list. Target: O(n * capacity) time.
    """
    best = [[0] * (capacity + 1)]
    for item in items:
        weight, value = item["weight"], item["value"]
        previous = best[-1]
        current = previous.copy()
        for available in range(weight, capacity + 1):
            current[available] = max(previous[available], previous[available - weight] + value)
        best.append(current)

    chosen_ids = []
    remaining = capacity
    for i in range(len(items), 0, -1):
        if best[i][remaining] > best[i - 1][remaining]:
            item = items[i - 1]
            chosen_ids.append(item["id"])
            remaining -= item["weight"]

    chosen_ids.reverse()
    return chosen_ids, best[-1][capacity], capacity - remaining


# =====================================================================
# PART 6 - Graphs                                           (Weeks 9-10)
# graph format: dict  node -> list of (neighbor, weight), undirected
# =====================================================================
def bfs_reachable(graph, start, blocked_edge=None):
    """Breadth-first search from start.

    blocked_edge : None, or a pair (u, v) that may NOT be used in either
                   direction (for example a broken line or a closed road).

    Return a dict  node -> number of hops from start  for every reachable node
    (start itself has 0). Use collections.deque as the queue. Target: O(V + E).
    """
    blocked = set()
    if blocked_edge is not None:
        u, v = blocked_edge
        blocked = {(u, v), (v, u)}

    hops = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for neighbor, _ in graph.get(node, ()):
            if neighbor not in hops and (node, neighbor) not in blocked:
                hops[neighbor] = hops[node] + 1
                queue.append(neighbor)
    return hops


def dijkstra(graph, start):
    """Shortest paths from start (all weights >= 0). Use YOUR MinHeap.

    Return (dist, prev)
      dist[node] : length of the shortest path from start
      prev[node] : the node just before it on that path (prev[start] = None)
    Only reachable nodes appear in dist and prev. Target: O((V + E) log V).
    """
    dist = {start: 0}
    prev = {start: None}
    queue = MinHeap()
    queue.push(0, start)

    while len(queue):
        distance, node = queue.pop()
        if distance != dist[node]:
            continue  # A shorter route was found after this entry was pushed.

        for neighbor, weight in graph.get(node, ()):
            candidate = distance + weight
            if neighbor not in dist or candidate < dist[neighbor]:
                dist[neighbor] = candidate
                prev[neighbor] = node
                queue.push(candidate, neighbor)
    return dist, prev


def path_to(prev, target):
    """GIVEN (do not change). Rebuild the path start -> target from prev."""
    if target not in prev:
        return []
    path = []
    while target is not None:
        path.append(target)
        target = prev[target]
    path.reverse()
    return path


def mst_kruskal(nodes, edges):
    """Minimum spanning tree with Kruskal's algorithm + union-find.

    nodes : list of node ids
    edges : list of (u, v, cost)

    Sort the edges by cost (YOUR merge_sort), then add each edge whose ends are
    in different components. Return (tree_edges, total_cost), tree_edges as
    (u, v, cost) in the order added. Target: O(E log E).
    """
    parent = {node: node for node in nodes}
    size = {node: 1 for node in parent}

    def find_root(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    tree_edges = []
    total_cost = 0
    for u, v, cost in merge_sort(edges, key=lambda edge: edge[2]):
        root_u, root_v = find_root(u), find_root(v)
        if root_u == root_v:
            continue

        if size[root_u] < size[root_v]:
            root_u, root_v = root_v, root_u
        parent[root_v] = root_u
        size[root_u] += size[root_v]
        tree_edges.append((u, v, cost))
        total_cost += cost
    return tree_edges, total_cost


# =====================================================================
# PART 7 - String matching                                     (Week 12)
# =====================================================================
def kmp_search(text, pattern):
    """Knuth-Morris-Pratt. Return a list of EVERY start index where pattern
    occurs in text, overlapping matches included. Empty pattern -> [].

    Example: kmp_search("aaaa", "aa") -> [0, 1, 2]
    1) build the failure table: fail[i] = length of the longest proper prefix of
       pattern[:i+1] that is also a suffix of it
    2) scan the text once, never moving backwards in the text
    Target: O(n + m).  Do not use str.find, str.index, `in` on strings, or re.
    """
    if not pattern:
        return []

    failure = [0] * len(pattern)
    matched = 0
    for i in range(1, len(pattern)):
        while matched and pattern[i] != pattern[matched]:
            matched = failure[matched - 1]
        if pattern[i] == pattern[matched]:
            matched += 1
        failure[i] = matched

    matches = []
    matched = 0
    for i, char in enumerate(text):
        while matched and char != pattern[matched]:
            matched = failure[matched - 1]
        if char == pattern[matched]:
            matched += 1
        if matched == len(pattern):
            matches.append(i - matched + 1)
            matched = failure[matched - 1]  # Keep any prefix that can overlap.
    return matches


# =====================================================================
# PART 8 - An NP-hard problem: the shortest tour (TSP)          (Week 14)
# dist format: dist[a][b] = travel cost from place a to place b
# =====================================================================
def tour_cost(order, dist):
    """GIVEN (do not change). Cost of order[0] -> ... -> order[-1] -> order[0]."""
    return sum(dist[order[i]][order[(i + 1) % len(order)]] for i in range(len(order)))


def tour_brute_force(start, stops, dist):
    """EXACT answer: try every order of the stops (itertools.permutations).

    Each tour begins at start, visits every stop once, and returns to start.
    Return (order, cost) where order is a list beginning with start
    (do not repeat start at the end). If stops is empty return ([start], 0).
    Target: O(n!) - only for about 9 stops or fewer.
    """
    if not stops:
        return [start], 0

    best_order = [start, *stops]
    best_cost = tour_cost(best_order, dist)
    for stop_order in permutations(stops):
        order = [start, *stop_order]
        cost = tour_cost(order, dist)
        if cost < best_cost:
            best_order, best_cost = order, cost
    return best_order, best_cost


def tour_heuristic(start, stops, dist):
    """FAST answer: nearest neighbor, then 2-opt improvement.

    1) nearest neighbor: from start, always go to the closest unvisited stop
    2) 2-opt: try reversing every segment order[i..j] (i >= 1, so start stays
       first); keep a reversal if it makes the tour shorter; repeat until no
       reversal helps
    Return (order, cost) in the same format as tour_brute_force.
    """
    if not stops:
        return [start], 0

    order = [start]
    unvisited = list(stops)
    while unvisited:
        travel_costs = dist[order[-1]]
        closest = min(range(len(unvisited)), key=lambda i: travel_costs[unvisited[i]])
        order.append(unvisited.pop(closest))

    cost = tour_cost(order, dist)
    while True:
        best_change = 0
        best_segment = None
        for first in range(1, len(order) - 1):
            before, head = order[first - 1], order[first]
            forward_cost = reverse_cost = 0
            for last in range(first + 1, len(order)):
                previous, tail = order[last - 1], order[last]
                after = order[(last + 1) % len(order)]
                # Accumulate both directions so this also works for asymmetric costs.
                forward_cost += dist[previous][tail]
                reverse_cost += dist[tail][previous]
                old_cost = dist[before][head] + forward_cost + dist[tail][after]
                new_cost = dist[before][tail] + reverse_cost + dist[head][after]
                change = new_cost - old_cost
                if change < best_change:
                    best_change = change
                    best_segment = first, last

        if best_segment is None:
            return order, cost

        first, last = best_segment
        candidate = order[:first] + order[first:last + 1][::-1] + order[last + 1:]
        candidate_cost = tour_cost(candidate, dist)
        if candidate_cost >= cost:  # Ignore apparent gains from floating-point rounding.
            return order, cost
        order, cost = candidate, candidate_cost


# =====================================================================
# GIVEN - timing helper for the speed report               (Weeks 3, 13)
# =====================================================================
def time_it(func, *args, repeat=3):
    """GIVEN (do not change). Best wall-clock time in seconds over `repeat` runs."""
    best = None
    for _ in range(repeat):
        t0 = time.perf_counter()
        func(*args)
        t = time.perf_counter() - t0
        best = t if best is None or t < best else best
    return best
