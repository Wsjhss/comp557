from render_context import RenderContext, fibonacci_disc_point, METERS_PER_PIXEL
import glm

class Mode7AnaglyphDOF:
	def __init__(self):
		self.name = "7: Anaglyph DoF"

	def paint( self, render_ctx: RenderContext ):
		render_ctx.accum_buffer.begin()
		N = render_ctx.num_samples
		weight = 1.0 / N
		radius = render_ctx.aperture_radius
		for i in range(N):
			offset = render_ctx.interocular_distance/2
			x, y = fibonacci_disc_point(i,N,radius)
			
			render_ctx.accum_buffer.begin_sample()
			fbo = render_ctx.accum_buffer.scene_fbo
			fbo.color_mask = (True, False, False, False)
			fbo.clear() # clear to have color mask take effect

			# RED
			left, right, bottom, top = render_ctx.get_shifted_lrtb(-offset,0,render_ctx.screen_distance) # near plane of left frus
			shift_x = -x*render_ctx.near_distance/render_ctx.focal_distance # converage on focal???????
			shift_y = -y*render_ctx.near_distance/render_ctx.focal_distance
			left_frus =  glm.frustum(left+shift_x, right+shift_x, bottom+shift_y, top+shift_y, render_ctx.near_distance, render_ctx.far_distance)

			shift_view = glm.translate(render_ctx.get_view_matrix(), glm.vec3(-x-offset,-y,0))
			P, V = (left_frus, shift_view) 
			render_ctx.scene.paintGL( P, V )

			fbo.color_mask = (False, True, True, False)
			fbo.clear() # clear to have color mask take effect

			# CYAN
			left, right, bottom, top = render_ctx.get_shifted_lrtb(offset,0,render_ctx.screen_distance) # near plane of left frus
			shift_x = -x*render_ctx.near_distance/render_ctx.focal_distance # converage on focal???????
			shift_y = -y*render_ctx.near_distance/render_ctx.focal_distance
			right_frus =  glm.frustum(left+shift_x, right+shift_x, bottom+shift_y, top+shift_y, render_ctx.near_distance, render_ctx.far_distance)

			shift_view = glm.translate(render_ctx.get_view_matrix(), glm.vec3(-x+offset,-y,0))
			P, V = (right_frus, shift_view) 
			render_ctx.scene.paintGL( P, V )
	
			fbo.color_mask = (True, True, True, True) # REAL
			render_ctx.accum_buffer.accumulate( weight )
		
		render_ctx.accum_buffer.resolve_to_screen()