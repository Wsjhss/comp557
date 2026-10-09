from render_context import RenderContext, METERS_PER_PIXEL
import glm

class Mode5RightEye:
	def __init__(self):
		self.name = "5: Right Eye"

	def paint( self, render_ctx: RenderContext ):
		render_ctx.ctx.screen.clear()
		render_ctx.ctx.screen.color_mask = (False, True, True, False)
		render_ctx.ctx.screen.clear() # clear to have color mask take effect

		offset = -render_ctx.interocular_distance/2
		shift_view = glm.translate(render_ctx.get_view_matrix(), glm.vec3(-offset,0,0))
		frus = render_ctx.shifted_frustum(-offset,0,render_ctx.screen_distance)

		P, V = (frus, shift_view) # compute the correct matricies
		render_ctx.scene.paintGL( P, V )

		render_ctx.ctx.screen.color_mask = (True, True, True, True)
