from render_context import RenderContext, METERS_PER_PIXEL
import glm

class Mode6Anaglyph:
	def __init__(self):
		self.name = "6: Anaglyph"

	def paint( self, render_ctx: RenderContext ):

		fbo = render_ctx.ctx.screen
		fbo.clear()
		fbo.color_mask = (True, False, False, False) # red
		fbo.clear() # clear to have color mask take effect

		# TODO: compute correct matrices and draw
		offset = render_ctx.interocular_distance/2
		shift_view = glm.translate(render_ctx.get_view_matrix(), glm.vec3(-offset,0,0))
		frus = render_ctx.shifted_frustum(-offset,0,render_ctx.screen_distance)

		P, V = (frus, shift_view) # compute the correct matricies
		render_ctx.scene.paintGL( P, V )

		fbo.color_mask = (False, True, True, False) # cyan
		fbo.clear() # clear to have color mask take effect

		# TODO: compute correct matrices and draw
		offset = -render_ctx.interocular_distance/2
		shift_view = glm.translate(render_ctx.get_view_matrix(), glm.vec3(-offset,0,0))
		frus = render_ctx.shifted_frustum(-offset,0,render_ctx.screen_distance)

		P, V = (frus, shift_view) # compute the correct matricies
		render_ctx.scene.paintGL( P, V )

		fbo.color_mask = (True, True, True, True) # og