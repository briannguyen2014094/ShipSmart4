# CPSC 335 Final Project Report

## 1. Team and project

**Project:** ShipSmart  
**Brian Nguyen:** Parts 5–8  
**Nabil Abdelmalek:** Parts 1–4

We chose ShipSmart because same-day delivery is easy to picture. A warehouse needs to decide which orders to pack first, what fits in a van, and how to visit its stops.

## 2. Links

**Live app:** Pending Streamlit Cloud deployment and a private-window check.  
**Public GitHub repository:** https://github.com/briannguyen2014094/ShipSmart4

## 3. Self-check result

This is the checker output for the current repository. Parts 1–4 are pending merge. Part 6 needs the heap and merge sort from Parts 3 and 2.

```
$ python check_project.py
Rules check:  OK - no built-in shortcuts found
Summary:      3 of 8 parts pass the self-check
```

## 4. Big-O table

| Part | Function | Time | Why |
|---|---|---|---|
| 1 | build_index | O(n) expected | Each order needs a constant number of dictionary operations on average. |
| 2 | merge_sort | O(n log n) | Each merge level processes all items, and there are log n levels. |
| 2 | lower_bound | O(log n) | Each step cuts the search range in half. |
| 3 | MinHeap.push / pop | O(log n) | An entry moves at most the height of the heap. |
| 4 | greedy_select | O(n log n) | Sorting the orders takes more time than scanning them once. |
| 5 | dp_select | O(n × (C + 1)) | The table has one row per order and one column per capacity from 0 to C. |
| 6 | bfs_reachable | O(V + E) | It visits each reachable node once and checks its links. |
| 6 | dijkstra | O((V + E) log V) | It scans links and uses a heap to process distance updates on a simple graph. |
| 6 | mst_kruskal | O(V + E log E) | It sets up the nodes, sorts the links, and uses union-find to check for cycles. |
| 7 | kmp_search | O(n + m) | It builds a table for the pattern and scans the text. |
| 8 | tour_brute_force | O(k × k!) | It tries k! orders and adds up k + 1 legs for each one. |
| 8 | tour_heuristic | O((p + 1) × k²) | Finding nearby stops is quadratic, and each 2-opt pass checks pairs of positions. |

Here C is van capacity, V and E are nodes and links, and n and m are text and pattern lengths for KMP. For the tours, k is the number of stops and p is the number of 2-opt passes. For Parts 1–4, the table lists the expected costs for the required algorithms.

## 5. Doubling tests

| DP capacity (kg) | Time (ms) | Ratio | KMP text length | Time (ms) | Ratio |
|---|---|---|---|---|---|
| 250 | 0.862 | — | 20,000 | 1.860 | — |
| 500 | 2.024 | 2.35× | 40,000 | 3.677 | 1.98× |
| 1,000 | 4.080 | 2.02× | 80,000 | 7.263 | 1.98× |
| 2,000 | 9.047 | 2.22× | 160,000 | 14.540 | 2.00× |
| 4,000 | 17.515 | 1.94× | 320,000 | 28.268 | 1.94× |

**DP:** We kept 40 orders fixed and doubled the capacity. The time roughly doubled, which matches the table's growth with capacity.  
**KMP:** We kept the pattern fixed and doubled the text length. The time nearly doubled each step, which matches linear growth in the text length.

## 6. Greedy vs dynamic programming

With 15 candidate orders and a 48 kg van limit, the greedy rule gives 238 delivery value at 42 kg. DP gives 273 delivery value at 48 kg. Greedy takes the best value per kilogram first, which can leave too little room for a better mix of orders. DP checks both choices for each order and finds a mix worth 35 more. The comparison used the supplied orders and a reference run of the greedy rule.

## 7. The NP-hard part

In a local test, brute force took about 0.45 seconds for 9 stops and 4.76 seconds for 10. Ten was the largest count tested that finished in under five seconds. The app offers the exact comparison for up to 9 stops.

For Cedar Ridge, Pioneer Apartments, Eastside Market, Riverbend, Harbor Plaza, and Hillcrest, the exact tour took 104 minutes. The heuristic tour took 116 minutes, or 12 minutes longer. We used the supplied road data and the same stop order for both methods.

With 50 stops, brute force would try 50! orders. Each order also needs a trip-cost calculation, so checking all of them would take far too long.

## 8. Limitations

1. The app uses fixed travel times, so it cannot account for traffic changes.
2. The loading tool plans one van at a time, so it does not assign orders across a fleet.

## 9. Contributions

**Brian Nguyen:** My assigned parts covered van loading with DP, the graph tools, delivery-note search, and route optimization. Testing for those parts included closed links, overlapping note matches, and exact versus heuristic route costs.

**Nabil Abdelmalek:** Nabil's assigned parts cover tracking lookup, deadline sorting and search, the packing queue, and greedy van loading. His code and testing summary are pending merge and confirmation.

