from render_context import RenderContext, METERS_PER_PIXEL
import glm

class Mode2Camera:
	def __init__(self):
		self.name = "2: Camera"

	def paint( self, render_ctx: RenderContext ):
		render_ctx.ctx.clear()
		# compute the correct matricies
		P, V = (render_ctx.get_camera_frustum(), render_ctx.get_view_matrix()) 
		render_ctx.scene.paintGL( P, V )
		