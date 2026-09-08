"""
Independent AOI Geometry & Area Audit Script
============================================
MnSight SIH 2026 — Day 1 Audit
"""

import sys
import os
import math
from pyproj import Geod, Transformer

# Configure stdout for utf-8
sys.stdout.reconfigure(encoding='utf-8')

# Source table from "Balaghat / MnSight — Satellite & Geospatial Data Reference"
RAW_DMS = [
    (1,  "21°50'49.40\"N",   "80°13'40.50\"E"),
    (2,  "21°50'4.00\"N",    "80°13'40.50\"E"),
    (3,  "21°50'46.305\"N",  "80°13'43.452\"E"),
    (4,  "21°50'44.48\"N",   "80°14'4.242\"E"),
    (5,  "21°50'16.79\"N",   "80°13'23.03\"E"),
    (6,  "21°50'14.16\"N",   "80°13'24.16\"E"),
    (7,  "21°50'2.439\"N",   "80°13'12.60\"E"),
    (8,  "21°49'53.60\"N",   "80°13'7.408\"E"),
    (9,  "21°49'41.33\"N",   "80°13'9.74\"E"),
    (10, "21°49'46.11\"N",   "80°13'17.506\"E"),
    (11, "21°49'53.50\"N",   "80°13'26.31\"E"),
    (12, "21°49'56.60\"N",   "80°13'28.60\"E"),
    (13, "21°49'56.30\"N",   "80°13'31.56\"E"),
    (14, "21°50'5.11\"N",    "80°13'33.38\"E"),
    (15, "21°50'5.30\"N",    "80°13'37.12\"E"),
    (16, "21°50'33.327\"N",  "80°13'51.445\"E"),
    (17, "21°50'39.354\"N",  "80°14'1.535\"E"),
]

OFFICIAL_AREA_HA = 76.409

def parse_dms(s):
    s = s.strip()
    hemi = s[-1]
    s = s[:-1]
    parts = s.replace("°", " ").replace("'", " ").replace('"', " ").split()
    deg, m, sec = float(parts[0]), float(parts[1]), float(parts[2])
    dec = deg + m / 60.0 + sec / 3600.0
    return dec if hemi in ('N', 'E') else -dec

points = {}
print("=" * 70)
print("1. COORDINATE AUDIT & DMS -> DECIMAL CONVERSION")
print("=" * 70)
for pid, lat_s, lon_s in RAW_DMS:
    lat = parse_dms(lat_s)
    lon = parse_dms(lon_s)
    points[pid] = (lat, lon)
    print(f"Point {pid:2d} | Lat: {lat_s:>16s} -> {lat:.8f}°N | Lon: {lon_s:>16s} -> {lon:.8f}°E")

# Setup pyproj transformers and Geod
geod = Geod(ellps="WGS84")
# UTM Zone 44N (EPSG:32644)
trans_utm = Transformer.from_crs("EPSG:4326", "EPSG:32644", always_xy=True)

def shoelace_area(coords):
    n = len(coords)
    a = 0.0
    for i in range(n):
        j = (i + 1) % n
        a += coords[i][0] * coords[j][1] - coords[j][0] * coords[i][1]
    return a / 2.0

def segments_intersect(p1, p2, p3, p4):
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    def on_segment(p, q, r):
        return (min(p[0], r[0]) <= q[0] <= max(p[0], r[0]) and
                min(p[1], r[1]) <= q[1] <= max(p[1], r[1]))
    d1 = cross(p3, p4, p1)
    d2 = cross(p3, p4, p2)
    d3 = cross(p1, p2, p3)
    d4 = cross(p1, p2, p4)
    if ((d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)) and \
       ((d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0)):
        return True
    if d1 == 0 and on_segment(p3, p1, p4): return True
    if d2 == 0 and on_segment(p3, p2, p4): return True
    if d3 == 0 and on_segment(p1, p3, p2): return True
    if d4 == 0 and on_segment(p1, p4, p2): return True
    return False

def check_intersections(order):
    coords = [(points[i][1], points[i][0]) for i in order]
    n = len(coords)
    ixs = []
    for i in range(n):
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            if segments_intersect(coords[i], coords[(i+1)%n], coords[j], coords[(j+1)%n]):
                ixs.append((order[i], order[(i+1)%n], order[j], order[(j+1)%n]))
    return ixs

def compute_metrics(order):
    lons = [points[i][1] for i in order]
    lats = [points[i][0] for i in order]
    
    # Geodesic
    geod_area_sqm, geod_perim_m = geod.polygon_area_perimeter(lons, lats)
    geod_ha = abs(geod_area_sqm) / 10000.0
    geod_perim_km = abs(geod_perim_m) / 1000.0
    
    # Projected UTM 44N
    utm_coords = [trans_utm.transform(lon, lat) for lon, lat in zip(lons, lats)]
    utm_area_sqm = abs(shoelace_area(utm_coords))
    utm_ha = utm_area_sqm / 10000.0
    
    utm_perim_m = 0.0
    n = len(utm_coords)
    for i in range(n):
        dx = utm_coords[(i+1)%n][0] - utm_coords[i][0]
        dy = utm_coords[(i+1)%n][1] - utm_coords[i][1]
        utm_perim_m += math.hypot(dx, dy)
    utm_perim_km = utm_perim_m / 1000.0

    return geod_ha, geod_perim_km, utm_ha, utm_perim_km

print("\n" + "=" * 70)
print("2. POINT ORDERING & TOPOLOGY AUDIT")
print("=" * 70)

# Order 1: Raw sequential order as listed in source table: 1..17
order_raw = list(range(1, 18))
ixs_raw = check_intersections(order_raw)
g_ha_raw, g_p_raw, u_ha_raw, u_p_raw = compute_metrics(order_raw)
print(f"ORDER A: Raw Source Sequence [1 -> 2 -> ... -> 17]")
print(f"  Self-intersections: {len(ixs_raw)}")
for ix in ixs_raw:
    print(f"    Intersection: Segment {ix[0]}-{ix[1]} crosses Segment {ix[2]}-{ix[3]}")
print(f"  Projected Area (UTM 44N): {u_ha_raw:.3f} ha")
print(f"  Geodesic Area (WGS84):    {g_ha_raw:.3f} ha")
print(f"  Perimeter:                {g_p_raw:.3f} km")

# Segment jumps in Order A
print("\n  Consecutive distances in Raw Order (checking for abnormal jumps):")
for i in range(len(order_raw)):
    p1 = order_raw[i]
    p2 = order_raw[(i+1)%len(order_raw)]
    _, _, d = geod.inv(points[p1][1], points[p1][0], points[p2][1], points[p2][0])
    print(f"    {p1:2d} -> {p2:2d}: {d:7.1f} m")

# Order 2: Natural Perimeter / Continuous Boundary Traversal (CW: 1->3->4->17->16->2->15..5, CCW: reversed)
order_cw = [1, 3, 4, 17, 16, 2, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5]
order_ccw = list(reversed(order_cw))
ixs_ccw = check_intersections(order_ccw)
g_ha_ccw, g_p_ccw, u_ha_ccw, u_p_ccw = compute_metrics(order_ccw)

print("\n" + "-" * 70)
print(f"ORDER B: Continuous Perimeter Traversal (RFC 7946 CCW)")
print(f"  Vertex sequence: {order_ccw}")
print(f"  Self-intersections: {len(ixs_ccw)}")
print(f"  Projected Area (UTM 44N): {u_ha_ccw:.3f} ha")
print(f"  Geodesic Area (WGS84):    {g_ha_ccw:.3f} ha")
print(f"  Perimeter:                {g_p_ccw:.3f} km")

print("\n  Consecutive segment distances in Order B (perimeter loop):")
for i in range(len(order_cw)):
    p1 = order_cw[i]
    p2 = order_cw[(i+1)%len(order_cw)]
    _, _, d = geod.inv(points[p1][1], points[p1][0], points[p2][1], points[p2][0])
    print(f"    {p1:2d} -> {p2:2d}: {d:7.1f} m")

print("\n" + "=" * 70)
print("3. AREA AUDIT TABLE (Comparison against Official 76.409 ha)")
print("=" * 70)
diff_proj = u_ha_ccw - OFFICIAL_AREA_HA
diff_proj_pct = (diff_proj / OFFICIAL_AREA_HA) * 100.0
diff_geod = g_ha_ccw - OFFICIAL_AREA_HA
diff_geod_pct = (diff_geod / OFFICIAL_AREA_HA) * 100.0

print(f"Method                 | Area (ha)   | Difference (ha) | Difference (%)")
print(f"-----------------------|-------------|-----------------|---------------")
print(f"Projected (UTM Zone 44N)| {u_ha_ccw:11.3f} | {diff_proj:+15.3f} | {diff_proj_pct:+13.2f}%")
print(f"Geodesic (pyproj.Geod) | {g_ha_ccw:11.3f} | {diff_geod:+15.3f} | {diff_geod_pct:+13.2f}%")
print(f"Official Target Area   | {OFFICIAL_AREA_HA:11.3f} |               - |              -")

print("\nAudit complete.")
