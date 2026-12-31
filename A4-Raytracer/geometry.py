from helperclasses import Ray, Intersection, Material, changeRayFrame, getRayPoint, changeIntersectFrame, getTriangleArea

import taichi as ti
import taichi.math as tm

EPSILON = 10 ** (-5)

@ti.dataclass
class Sphere:
    material_id: int
    radius: float
    M: tm.mat4
    M_inv: tm.mat4

@ti.func
def intersectSphere(sphere: Sphere, ray: Ray, t_min: float, t_max: float) -> Intersection:
    ''' Ray-sphere intersection  
    Args:
        sphere (Sphere): sphere to intersect with
        ray (Ray): ray in world space
        t_min (float): minimum t value for valid intersection
        t_max (float): maximum t value for valid intersection
    Returns:
        Intersection: intersection data (is_hit, t, normal, point, material)
        
        Note, nominally the intersection will be computed with the sphere
        at the origin with the specified radius.  For a sphere away from 
        the origin, the M and M_inv members of the Sphere class must be used to 
        transform the ray into the sphere's local frame for intersection, and
        likewise used to transform the resulting intersection data back to world space
        (See Objective 4).
    '''

    hit = Intersection() # default is no intersection (is_hit = False)

    # Objective 2: Implement ray-sphere intersection
    # ray is origin and direction

    # transform ray into sphere local frame first
    # HAS TO BE M_inv so we are going world to local
    # M is used to place sphere in the world (local -> world)
    ray = changeRayFrame(ray, sphere.M_inv)

    # guh
    p = ray.origin
    d = ray.direction
    r = sphere.radius

    # quadratic
    a = d.dot(d) 
    b = 2*p.dot(d) 
    c = p.dot(p) - (r**2.0)
    delta = (b**2.0)-4*a*c

    if (delta >= 0):
        root = ti.sqrt(delta)
        t = (-b - root)/(2.0*a) # take smaller t first
        if t < t_min : t = (-b + root)/(2.0*a) # take the other root

        if (t >= t_min and t <= t_max):
            point = p + t*d # point where ray intersects plane
            normal = tm.normalize(point) # center (0,0,0) -> point is the outward normal
            hit = Intersection(True, t, normal, point, sphere.material_id)
    
    # then remember to transform intersection back to world space
    if (hit.is_hit):
        hit = changeIntersectFrame(hit, sphere.M, sphere.M_inv)

    return hit



@ti.dataclass
class Plane:
    material_id: int    
    normal: tm.vec3         # only plane normal (goes through origin in local space)
    M: tm.mat4              # transformation matrix to world space  
    M_inv: tm.mat4          # inverse transformation matrix to local space  

@ti.func
def intersectPlane(plane: Plane, ray: Ray, t_min: float, t_max: float) -> Intersection:
    ''' Ray-plane intersection
    Args:
        plane (Plane): plane to intersect with
        ray (Ray): ray in world space
        t_min (float): minimum t value for valid intersection
        t_max (float): maximum t value for valid intersection
    Returns:
        Intersection: intersection data (is_hit, t, normal, point, material)
        
        Note, nominally the intersection will be computed with the plane
        at the origin with the specified normal.  For a plane away from 
        the origin, the M and M_inv members of the Plane class must be used to 
        transform the ray into the plane's local frame for intersection, and
        likewise used to transform the resulting intersection data back to world space.

        Note, the plane can have two materials (when two_materials is true) which
        are applied in a checkerboard pattern in the plane's local XZ plane.
    '''

    hit = Intersection() # default is no intersection (is_hit = False)

    # Objective 5: Implement ray-plane intersection
    ray = changeRayFrame(ray, plane.M_inv)

    # guh
    p = ray.origin
    d = ray.direction
    n = plane.normal

    dn = d.dot(n)
    a = tm.vec3(0,0,0) # a point on plane, and we know plane goes through origin here

    if (dn != 0):
        t = (a-p).dot(n) / dn
        if (t >= t_min and t <= t_max):
            point = p + t*d # point where ray intersects plane
            hit = Intersection(True, t, n, point, plane.material_id, tm.vec3(point.x, point.z, 0.0)) # xz as texture coords
    
    if (hit.is_hit):
            hit = changeIntersectFrame(hit, plane.M, plane.M_inv)
    return hit


@ti.dataclass
class AABox:
    material_id: int
    minpos: tm.vec3     # lower left corner
    maxpos: tm.vec3     # upper right corner
    M: tm.mat4
    M_inv: tm.mat4

@ti.func
def intersectAABox(aabox: AABox, ray: Ray, t_min: float, t_max: float) -> Intersection:
    hit = Intersection() # default is no intersection (is_hit = False)

    # Objective 7: Implement ray-box intersection

    ray = changeRayFrame(ray, aabox.M_inv)
    
    p = ray.origin
    d = ray.direction
    minpos = aabox.minpos
    maxpos = aabox.maxpos   

    t_entry = -ti.math.inf
    t_exit = ti.math.inf
    entry_normal = tm.vec3(0.0, 0.0, 0.0)
    exit_normal = tm.vec3(0.0, 0.0, 0.0)
    missed = False

    # GUHHH i hate this thing
    # find when the ray is inside each xyz slab
    for i in range(3):
        if (d[i] != 0):
            ti_min = (minpos[i] - p[i])/d[i] # when ray reaches minpos[i]
            ti_max = (maxpos[i] - p[i])/d[i] # when ray reaches maxpos[i]

            ti_entry = min(ti_min, ti_max)
            ti_exit = max(ti_min, ti_max)

            if ti_entry > t_entry : 
                t_entry = ti_entry
                entry_normal = tm.vec3(0.0, 0.0, 0.0)
                if d[i] > 0 : entry_normal[i] = -1.0
                else: entry_normal[i] = 1.0

            if ti_exit < t_exit : 
                t_exit = ti_exit
                exit_normal = tm.vec3(0.0, 0.0, 0.0)
                if d[i] > 0 : exit_normal[i] = 1.0
                else: exit_normal[i] = -1.0

        else: # parallel ray, di = 0
            if not (p[i] >= minpos[i] and p[i] <= maxpos[i]):
                missed = True
                break # complete miss
            # else continue

    if (not missed) and (t_entry <= t_exit):
        t = t_entry
        normal = entry_normal
        if t < t_min: 
            t = t_exit
            normal = exit_normal
        if t >= t_min and t <= t_max:
            point = getRayPoint(ray, t)
            hit = Intersection(True, t, normal, point, aabox.material_id)
        # else no hit

    if (hit.is_hit):
        hit = changeIntersectFrame(hit, aabox.M, aabox.M_inv)
    return hit


@ti.dataclass
class Mesh:
    material_id: int
    faces_ids_start: ti.i32  # index of the first face in the global face array
    faces_ids_count: ti.i32  # number of faces in this mesh
    M: tm.mat4
    M_inv: tm.mat4
    min_bound: tm.vec3
    max_bound: tm.vec3

@ti.func
def intersectMesh(mesh: Mesh,                  # data for this mesh (start face and number of faces, etc.)
                  meshes_verts: ti.template(), # all vertices (for all meshes)
                  meshes_faces: ti.template(), # all faces (for all meshes)
                  meshes_uvs: ti.template(), # UVS (for all meshes)
                  ray: Ray,
                  t_min: float,
                  t_max: float
) -> Intersection:
    
    out_intersect = Intersection() # default is no intersection (is_hit = False)

    # Objective 8: Implement ray-mesh intersection
    ray = changeRayFrame(ray, mesh.M_inv)

    # basically go through each triangle and retain the one with the lowest t and output that
    # AAAAAAAAAAAAAAAAAAAA
    # faces store the index of vertices, and verts store their coords by index, all vec3
    p = ray.origin
    d = ray.direction

    # NOTE: EXTRA FEATURE- single AABB mesh rendering acceleration
    # compute box with intersect aabox I HATE THAT THINGGGGGG
    minpos = mesh.min_bound
    maxpos = mesh.max_bound   

    t_entry = -ti.math.inf
    t_exit = ti.math.inf
    missed = False

    # GUHHH i hate this thing
    # find when the ray is inside each xyz slab
    for i in range(3):
        if (d[i] != 0):
            ti_min = (minpos[i] - p[i])/d[i] # when ray reaches minpos[i]
            ti_max = (maxpos[i] - p[i])/d[i] # when ray reaches maxpos[i]

            ti_entry = min(ti_min, ti_max)
            ti_exit = max(ti_min, ti_max)

            if ti_entry > t_entry : 
                t_entry = ti_entry
            if ti_exit < t_exit : 
                t_exit = ti_exit

        else: # parallel ray, di = 0
            if not (p[i] >= minpos[i] and p[i] <= maxpos[i]):
                missed = True
                break # complete miss
            # else continue

    if (t_exit < t_min or 
        t_entry > t_max or
        t_exit < t_entry
        ): missed = True

    # === triangle computation start here ===

    if not missed:
        curr_t = ti.math.inf # save the smallest t

        for i in range(mesh.faces_ids_start, mesh.faces_ids_start + mesh.faces_ids_count):   

            # get coords of vertices, all these are vec3
            a = meshes_verts[meshes_faces[i].x]
            b = meshes_verts[meshes_faces[i].y]
            c = meshes_verts[meshes_faces[i].z]

            AB = b-a; BC = c-b; CA = a-c
            n = tm.normalize(AB.cross(BC))

            dn = d.dot(n)
            if (dn != 0): #else no intersection, go to next loop
                t = (a-p).dot(n)/dn
                x = getRayPoint(ray, t)

                if t >= t_min and t <= t_max:
                    # check if point is in triangle with cross product
                    AX = x-a; BX = x-b; CX = x-c

                    # compute barycentric weights
                    # helpppppppppppppppppppppppppppppp
                    area_a = getTriangleArea(BX, CX, n)
                    area_b = getTriangleArea(CX, AX, n)
                    area_c = getTriangleArea(AX, BX, n)
                    area_t = area_a + area_b + area_c
                    alpha = area_a / area_t
                    beta = area_b / area_t
                    gamma = area_c / area_t

                    if (
                        (alpha > 0) and
                        (beta > 0) and
                        (gamma > 0) and
                        t < curr_t
                    ):
                        curr_t = t

                        # NOTE: EXTRA FEATURE- Texture mapping support
                        a_uv = meshes_uvs[meshes_faces[i].x]
                        b_uv = meshes_uvs[meshes_faces[i].y]
                        c_uv = meshes_uvs[meshes_faces[i].z]

                        texture_coords = alpha*a_uv + beta*b_uv + gamma*c_uv

                        out_intersect = Intersection(True, t, n, x, mesh.material_id, tm.vec3(texture_coords, 0.0)) 
                        
    
    if (out_intersect.is_hit):
        out_intersect = changeIntersectFrame(out_intersect, mesh.M, mesh.M_inv)
    return out_intersect
