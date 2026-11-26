"""Build the outside boundary of centimeter-sized wall and slab assemblies."""

from itertools import product


def solid_faces(pieces,cuts):
    """Return the exposed mesh of the union of pieces minus the planned openings."""
    axes = [sorted({position for bounds in (*pieces,*cuts) for position in (bounds[i],bounds[i+3])})
            for i in range(3)]
    cells = {}
    for cell in product(*(range(len(axis)-1) for axis in axes)):
        low = tuple(axis[i] for axis,i in zip(axes,cell))
        high = tuple(axis[i+1] for axis,i in zip(axes,cell))
        point = tuple((a+b)/2 for a,b in zip(low,high))
        def inside(bounds):
            return all(bounds[i] < point[i] < bounds[i+3] for i in range(3))
        if any(map(inside,pieces)) and not any(map(inside,cuts)):
            cells[cell] = (low,high)

    nodes, polygons, ids = [], [], {}
    for cell,(low,high) in cells.items():
        for face_axis,sign in product(range(3),(-1,1)):
            adjacent = list(cell)
            adjacent[face_axis] += sign
            if tuple(adjacent) in cells:
                continue
            u,v = (i for i in range(3) if i != face_axis)
            face = []
            for i,j in ((0,0),(1,0),(1,1),(0,1)):
                p = list(high if sign == 1 else low)
                p[u] = (low,high)[i][u]
                p[v] = (low,high)[j][v]
                p = tuple(p)
                if p not in ids:
                    ids[p] = len(nodes)
                    nodes.append(p)
                face.append(ids[p])
            polygons.append(face)
    return nodes,polygons
