
from helperclasses import Ray
import taichi as ti
from pyglm import glm
import taichi.math as tm

@ti.data_oriented
class Camera:
	def __init__(self, width, height, eye_position:glm.vec3, lookat:glm.vec3, up:glm.vec3, fovy, jitter:bool=False, samples:int=1) -> None:
		'''	Initialize the camera with given parameters.
		Args:
			width (int): width of the image in pixels
			height (int): height of the image in pixels
			eye_position (glm.vec3): position of the camera in world space
			lookat (glm.vec3): point the camera is looking at (can be at diff distance from eye)
			up (glm.vec3): up direction for the camera
			fovy (float): vertical field of view in degrees
			jitter (bool): whether to apply jittering within the pixel for anti-aliasing
			samples (int): number of samples per pixel for anti-aliasing
		Returns:
			None

			Note that while glm types are provided to construct the class, the 
			member variables must be of taich tm.vec3 types so that they used 
			in the create_ray Taichi function.  
		'''
		self.width = width
		self.height = height		
		self.distance_to_plane = 1.0
		self.jitter = jitter
		self.samples = samples

		# TODO: Objective 1: Compute camera frame basis vectors, and top bottom left right for ray generation
		# NOTE: glm vectors are passed in to permit the work to be done here in python, but stored vectors must be tm.vec3

		# guhhhhhhhhhhhhhhh
		# remember to normalize
		self.w = glm.normalize(eye_position - lookat) # vector pointing backwards
		self.u = glm.normalize(glm.cross(up, self.w)) # point to right of e
		self.v = glm.normalize(glm.cross(self.w, self.u)) # point up of e

		self.top = self.distance_to_plane*glm.tan(glm.radians(fovy)/2) # need to convert to radians
		self.bottom = -self.top
		self.right = self.top*width/height
		self.left= -self.right

		# make into tm vec3, need to pass components indiv fahhhhh
		self.eye_position = tm.vec3(eye_position.x, eye_position.y, eye_position.z)
		self.w = tm.vec3(self.w.x, self.w.y, self.w.z)
		self.u = tm.vec3(self.u.x, self.u.y, self.u.z)
		self.v = tm.vec3(self.v.x, self.v.y, self.v.z)


	@ti.func
	def create_ray(self, x, y) -> Ray:
		''' Create a ray going through pixel (x,y) in image space 
		Args:
			x (int): pixel x coordinate
			y (int): pixel y coordinate
		Returns:
			Ray: generated ray from camera through pixel

			If jitter is True, the ray should not go through the exact center of the
			pixel, but instead be through a random point (uniform) inthe pixel area.
		'''
		
		# TODO: Objective 1: Generate ray from camera through pixel (col, row) with jittering
		# helppppp help meeeeeeeeee
		offset_x = 0.5
		offset_y = 0.5
		if ti.static(self.jitter):
			offset_x = ti.random()
			offset_y = ti.random()

		u = self.left + (self.right-self.left)*(x+offset_x)/self.width
		v = self.bottom + (self.top - self.bottom)*(y+offset_y)/self.height
		vec = tm.normalize(u*self.u + v*self.v - self.distance_to_plane * self.w) # normalize ougruhg
		
		return Ray( self.eye_position, vec)  # gulp i sure hope this works
