import moderngl as mgl
import glm
import math
from lines_helper import LineHelper
from accum_buffer import AccumulationBuffer
from usd_scene import USDScene

# Settings for the physical screen, used to compute the correct viewing and projection matrices.
# Computing this automatically can be tricky (e.g., EDID missing, high DPI scaling, etc.), 
# so we just hard-code it here for now.
SCREEN_WIDTH_PIXELS = 1366.0  # could query with QScreen.size().width()
SCREEN_WIDTH_METERS = 0.275   # could query with QScreen.physicalSize()
METERS_PER_PIXEL = SCREEN_WIDTH_METERS / SCREEN_WIDTH_PIXELS

GOLDEN_ANGLE = math.pi * (3.0 - math.sqrt(5.0))  # ≈ 2.39996 rad (137.508°)

def fibonacci_disc_point(i: int, N: int, radius: float = 1.0) -> tuple[float, float]:
    """ (x, y) coordinates for point i of N on a disc using a Fibonacci spiral. """
    # Radius mapped for equal-area distribution
    r = radius * math.sqrt((i + 0.5) / N)
    theta = i * GOLDEN_ANGLE
    x = r * math.cos(theta)
    y = r * math.sin(theta)
    return x, y


class RenderContext():

    def __init__(self, ctx: mgl.Context, scene: USDScene):
        """ Hold render state, and information necessary to set up
        projeciton and view matrices for rendering. """
        self.ctx = ctx
        self.scene = scene
        self.line_helper = LineHelper(ctx)
        self.accum_buffer = AccumulationBuffer(ctx)

        # Viewing parameters for the primary camera and variants, all units in meters.
        self.scene_distance = 0.5
        self.screen_distance = 0.5
        self.focal_distance = 0.6
        self.interocular_distance = 0.063
        self.aperture_radius = 0.003

        self.near_distance = 0.25
        self.far_distance = 1.0

        self.num_samples = 16

    # TODO: add helper methods here for making frustum and view matrices

    def get_camera_frustum_dims(self):
        # screen scaled
        screen_w = self.ctx.viewport[2]*METERS_PER_PIXEL
        screen_h = self.ctx.viewport[3]*METERS_PER_PIXEL

        ratio = self.near_distance/self.screen_distance #similar triangles get ratio

        # calculate left right top bottom
        left = (-screen_w/2) * ratio
        right = (screen_w/2) * ratio
        top = (screen_h/2) * ratio
        bottom = (-screen_h/2) * ratio

        return left, right, bottom, top

    def get_camera_frustum(self):
        left, right, bottom, top = self.get_camera_frustum_dims()
        return glm.frustum(left, right, bottom, top, self.near_distance, self.far_distance)
        
    def get_view_matrix(self):
        V = glm.translate(glm.mat4(1.0), glm.vec3(0,0,-self.scene_distance))
        return V

    def get_shifted_lrtb(self,x,y,dis):
        left, right, bottom, top = self.get_camera_frustum_dims()
        # need to shift frustum inversely, relatively to near_distance and inputted distance
        shift_x = -x*self.near_distance/dis
        shift_y = -y*self.near_distance/dis
        return left+shift_x, right+shift_x, bottom+shift_y, top+shift_y

    def shifted_frustum(self,x,y,dis):
        # frustum...
        left, right, bottom, top = self.get_shifted_lrtb(x,y,dis)
        frus = glm.frustum(left, right, bottom, top, self.near_distance, self.far_distance)
        return frus

    def draw_frustum(self,frus,x,y,P,V,color):
        frus_M = glm.translate(glm.mat4(1.0), glm.vec3(x,y,self.scene_distance)) * glm.inverse(frus)
        self.line_helper.draw_wire_cube(P, V, frus_M, color)
        
