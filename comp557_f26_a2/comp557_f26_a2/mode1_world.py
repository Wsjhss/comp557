import glm
from render_context import RenderContext, fibonacci_disc_point, METERS_PER_PIXEL

WHITE = glm.vec4(1,1,1,1)       # for primary camera frustum
GREEN = glm.vec4(0.5,1,0.5,1)   # for screen plane
RED = glm.vec4(1,0,0,1)         # for left eye frustum
CYAN = glm.vec4(0,1,1,1)        # for right eye frustum
BLUE = glm.vec4(0.5,0.5,1,1)    # for focal plane


class Mode1World:
    def __init__(self):
        self.name = "1: World"
        self.draw_screen_plane = True
        self.draw_focal_plane = True
        self.draw_all_sample_frustums = False
        self.frustum_view_mode = "central" # or "stereo pair"

        # VIEWING PARAMETERS FOR THE THIRD-PERSON WORLD VIEW
        self.world_viewing_distance = 5.0 # distance from the 3rd person world camera to the origin of the world
        self.world_view_orientation = glm.mat4(1.0)
        self.fovy = 27.0 # field of view in degrees, for the 3rd person view


    def paint( self, render_ctx: RenderContext ):
        render_ctx.ctx.clear()

        w = render_ctx.ctx.viewport[2]
        h = render_ctx.ctx.viewport[3]		
        aspect = w / h
        P = glm.perspective(glm.radians(self.fovy), aspect, 0.1, 20.0)
        look_at = glm.lookAt(glm.vec3(0,0,self.world_viewing_distance), glm.vec3(0, 0, 0), glm.vec3(0, 1, 0))
        V = look_at * self.world_view_orientation 
        render_ctx.scene.paintGL( P, V )

        # calculate screen width and height
        screen_w = w*METERS_PER_PIXEL
        screen_h = h*METERS_PER_PIXEL

        ### draw primary camera axis ###
        M = glm.mat4(1.0)
        # position of camera in (0,0,SCENE_distance) from origin
        cam_M = glm.translate(M, glm.vec3(0,0,render_ctx.scene_distance))
        # draw coordinate axises at camera location
        render_ctx.line_helper.draw_axis(P, V, cam_M, scale=0.1)
        
        if self.draw_screen_plane:
            # screen rectangle at z= scene_distance - screen_distance!!!!
            # halved bc the original wire_rect is 2x2
            screen_M = glm.translate(M, glm.vec3(0,0,render_ctx.scene_distance - render_ctx.screen_distance)) * glm.scale(M, glm.vec3(screen_w/2, screen_h/2, 1))
            # render
            render_ctx.line_helper.draw_wire_rect(P, V, screen_M, GREEN)

        if self.draw_focal_plane:
            if self.frustum_view_mode == "central":
                # draw focal rectangle
                scale = render_ctx.focal_distance/render_ctx.screen_distance
                focal_M = glm.translate(M, glm.vec3(0,0,render_ctx.scene_distance - render_ctx.focal_distance)) * glm.scale(M, glm.vec3(screen_w/2*scale, screen_h/2*scale, 1))
                render_ctx.line_helper.draw_wire_rect(P, V, focal_M, BLUE)
            else:
                # draw left and right focal plane rectangles
                # LEFT
                offset = render_ctx.interocular_distance/2
                scale = render_ctx.focal_distance/render_ctx.screen_distance
                shift_x = offset*((render_ctx.focal_distance-render_ctx.screen_distance)/render_ctx.focal_distance)
                left_focal_M = glm.translate(M, glm.vec3(shift_x,0,render_ctx.scene_distance - render_ctx.focal_distance)) * glm.scale(M, glm.vec3(screen_w/2*scale, screen_h/2*scale, 1))
                render_ctx.line_helper.draw_wire_rect(P, V, left_focal_M, BLUE)
                # RIGHT
                right_focal_M = glm.translate(M, glm.vec3(-shift_x,0,render_ctx.scene_distance - render_ctx.focal_distance)) * glm.scale(M, glm.vec3(screen_w/2*scale, screen_h/2*scale, 1))
                render_ctx.line_helper.draw_wire_rect(P, V, right_focal_M, BLUE)


        if self.frustum_view_mode == "central":
            if self.draw_all_sample_frustums:
                # Visualize DOF frustums
                N = render_ctx.num_samples
                radius = render_ctx.aperture_radius
                for i in range(N):
                    x, y = fibonacci_disc_point(i,N,radius)
                    dof_frus = render_ctx.shifted_frustum(x,y,render_ctx.focal_distance)
                    render_ctx.draw_frustum(dof_frus,x,y,P,V,WHITE)
            else: 
                # primary camera frustum
                # for visualization, need to inverse both the frustum and scene distrance calc
                # transform the cube and move it to the primary camera by +scene_distance in z
                frus_M = glm.translate(glm.mat4(1.0), glm.vec3(0,0,render_ctx.scene_distance)) * glm.inverse(render_ctx.get_camera_frustum())
                render_ctx.line_helper.draw_wire_cube(P, V, frus_M, WHITE)
        else: # stereo both
            # draw left and right frustums
            # !! test for correctness by adjusting the near plane distance, screen distance, and interocular distance, and viewing the results in viewing modes 1, 4, and 5
            if self.draw_all_sample_frustums:
                # DOF
                N = render_ctx.num_samples
                radius = render_ctx.aperture_radius
                for i in range(N):
                    offset = render_ctx.interocular_distance/2
                    x, y = fibonacci_disc_point(i,N,radius)
                    # LEFT
                    left, right, bottom, top = render_ctx.get_shifted_lrtb(-offset,0,render_ctx.screen_distance) # near plane of left frus
                    shift_x = -x*render_ctx.near_distance/render_ctx.focal_distance # converage on focal???????
                    shift_y = -y*render_ctx.near_distance/render_ctx.focal_distance
                    left_frus =  glm.frustum(left+shift_x, right+shift_x, bottom+shift_y, top+shift_y, render_ctx.near_distance, render_ctx.far_distance)
                    render_ctx.draw_frustum(left_frus,x-offset,y,P,V,RED)
                    # RIGHT 
                    left, right, bottom, top = render_ctx.get_shifted_lrtb(offset,0,render_ctx.screen_distance) # near plane of RIGHT frus
                    shift_x = -x*render_ctx.near_distance/render_ctx.focal_distance # converage on focal???????
                    shift_y = -y*render_ctx.near_distance/render_ctx.focal_distance
                    right_frus =  glm.frustum(left+shift_x, right+shift_x, bottom+shift_y, top+shift_y, render_ctx.near_distance, render_ctx.far_distance)
                    render_ctx.draw_frustum(right_frus,x+offset,y,P,V,CYAN)
            else:
                offset = render_ctx.interocular_distance/2
                # converage on SCREEN PLANE NOT FOCAL
                # LEFT
                left_frus= render_ctx.shifted_frustum(-offset,0,render_ctx.screen_distance)
                render_ctx.draw_frustum(left_frus,-offset,0,P,V,RED)
                # RIGHT
                right_frus= render_ctx.shifted_frustum(offset,0,render_ctx.screen_distance)
                render_ctx.draw_frustum(right_frus,offset,0,P,V,CYAN)