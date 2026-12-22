"""Dependency-free polygon validation and point containment."""
import math


def cross(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def on_segment(p, a, b):
    return (abs(cross(a, b, p)) < 1e-9 and
            min(a[0], b[0])-1e-9 <= p[0] <= max(a[0], b[0])+1e-9 and
            min(a[1], b[1])-1e-9 <= p[1] <= max(a[1], b[1])+1e-9)


def intersect(a, b, c, d):
    return ((cross(a,b,c)*cross(a,b,d) < 0 and cross(c,d,a)*cross(c,d,b) < 0) or
            any((on_segment(c,a,b), on_segment(d,a,b), on_segment(a,c,d), on_segment(b,c,d))))


def validate_polygon(points):
    if not 3 <= len(points) <= 100:
        raise ValueError('区域需要 3～100 个顶点。')
    if any(len(p) != 2 or not all(isinstance(v, (int, float)) and math.isfinite(v) for v in p) for p in points):
        raise ValueError('区域顶点坐标无效。')
    if len({tuple(p) for p in points}) != len(points):
        raise ValueError('顶点重复；最后一个点无需重复起点。')
    n = len(points)
    for i in range(n):
        if abs(cross(points[i-1], points[i], points[(i+1)%n])) < 1e-9:
            raise ValueError('连续三个顶点不能共线。')
        for j in range(i+1, n):
            if j == i+1 or (i == 0 and j == n-1):
                continue
            if intersect(points[i], points[(i+1)%n], points[j], points[(j+1)%n]):
                raise ValueError('区域边界自相交，请沿顺时针或逆时针依次选点。')
    area = abs(sum(points[i][0]*points[(i+1)%n][1]-points[(i+1)%n][0]*points[i][1] for i in range(n)))/2
    if area < 0.01:
        raise ValueError('区域面积过小。')


def contains(points, x, y):
    inside = False
    for a, b in zip(points, points[1:]+points[:1]):
        if on_segment((x,y), a, b):
            return True
        if (a[1] > y) != (b[1] > y) and x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:
            inside = not inside
    return inside
