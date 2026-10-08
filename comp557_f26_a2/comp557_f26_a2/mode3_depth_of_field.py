from render_context import RenderContext, fibonacci_disc_point, METERS_PER_PIXEL
import glm

class Mode3DepthOfField:
	def __init__(self):
		self.name = "3: Camera DoF"

	def paint( self, render_ctx: RenderContext ):
		render_ctx.ctx.clear()
		render_ctx.accum_buffer.begin()
		N = render_ctx.num_samples
		weight = 1.0 / N
		radius = render_ctx.aperture_radius
		for i in range(N):
			render_ctx.accum_buffer.begin_sample()

			# get frustum
			x, y = fibonacci_disc_point(i,N,radius)
			left, right, bottom, top = render_ctx.get_camera_frustum_dims()
			# need to shift frustum inversely, relatively to near_distance and focal_distance
			shift_x = -x*render_ctx.near_distance/render_ctx.focal_distance
			shift_y = -y* render_ctx.near_distance/render_ctx.focal_distance
			frus = glm.frustum(left+shift_x, right+shift_x, bottom+shift_y, top+shift_y, render_ctx.near_distance, render_ctx.far_distance)	

			shift_view = glm.translate(render_ctx.get_view_matrix(), glm.vec3(-x,-y,0))
			P, V = (frus, shift_view) 
			render_ctx.scene.paintGL( P, V )

			render_ctx.accum_buffer.accumulate( weight )
		render_ctx.accum_buffer.resolve_to_screen()