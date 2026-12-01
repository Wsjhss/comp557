from glm import float32
import taichi as ti
import taichi.math as tm

@ti.func
def getTriangleArea(v1: tm.vec3, v2: tm.vec3, n:tm.vec3) -> float:
    # SIGNED area
    cross_prod = ti.math.cross(v1,v2)
    return 0.5 * n.dot(cross_prod)

@ti.dataclass
class Ray:
    origin: tm.vec3
    direction: tm.vec3

@ti.func
def getRayDistance(ray: Ray, point: tm.vec3) -> float:
    return tm.length(point - ray.origin)

@ti.func
def getRayPoint(ray: Ray, t: float) -> tm.vec3:
    return ray.origin + ray.direction * t

@ti.func
def changeRayFrame(ray: Ray, M: tm.mat4) -> Ray:
    # Objective 4: Ray and Geometry Transformations
    o_temp = (M @ tm.vec4(ray.origin, 1.0)) # homogeneous coordinates
    new_o = o_temp.xyz/o_temp.w 
    new_d = (M @ tm.vec4(ray.direction, 0.0)).xyz

    return Ray(new_o, new_d)


@ti.dataclass
class Material:
    texture_id: int     # texture ID, -1 if no texture
    diffuse: tm.vec3    # kd diffuse coefficient, modulates texture if texture present
    specular: tm.vec3    # ks specular coefficient
    shininess: float    # specular exponent

@ti.dataclass
class Light:
    ltype: int       # type is either 0 for "directional" or 1 for "point"
    colour: tm.vec3   # colour and intensity of the light
    vector: tm.vec3    # position, or normalized direction towards light, depending on the light type
    attenuation: tm.vec3   # attenuation coeffs [quadratic, linear, constant] for point lights
    aim: tm.vec3
    cone_cutoff: float

@ti.dataclass 
class Intersection: # All fields will be set to zero on creation, otherwise specified in this order on construction
    is_hit: bool
    t: float
    normal: tm.vec3
    position: tm.vec3
    mat: int
    texture_coords: tm.vec3  # could be 2D (first 2 coords) or 3d texture coordinates 

@ti.func
def changeIntersectFrame(intersect: Intersection, M: tm.mat4, M_inv: tm.mat4) -> Intersection:

    # Objective 4: Ray and Geometry Transformations
    
    # need the inverse transpose of M and normalizeeee
    new_n = tm.normalize((M_inv.transpose() @ tm.vec4(intersect.normal, 0.0)).xyz)
    
    pos_temp = (M @ tm.vec4(intersect.position, 1.0))
    new_pos = pos_temp.xyz/pos_temp.w 

    return Intersection(intersect.is_hit, intersect.t, new_n, new_pos, intersect.mat, intersect.texture_coords) # change this placeholder to return a transformed intersection