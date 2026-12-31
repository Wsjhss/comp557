# Custom Ray Tracer
Tools: Python, json5, taichi, OpenGL

### Includes:
- A full lighting/shading pipeline with ambient, Lambertian, Blinn-Phong, and shadow rays; lights with quadratic attenuation, and anti-aliasing via camera jitter
- Arbitrary mesh geometry support with sphere, triangle-mesh, and AABB intersection
- Texture mapping
- Single AABB optimization for big meshes
- Spot lights! alongside directional and point lights


### Process screenshots (also in ./out):
<div style="display: flex, flex-direction: row, flex-wrap: wrap, gap:1em">
<img src="./out/Sphere.png" style="width: 30%"></img> 
<img src="./out/Ellipse.png" style="width: 30%"></img> 
<img src="./out/Plane.png" style="width: 30%"></img> 
<img src="./out/Plane2.png" style="width: 30%"></img> 
<img src="./out/BoxRGBLights.png" style="width: 30%"></img> 
<img src="./out/TwoMeshesSimple.png" style="width: 30%"></img> 
<img src="./out/TwoSpheresPlane.png" style="width: 30%"></img> 
<img src="./out/TorusMesh.png" style="width: 30%"></img> 
<img src="./out/BunnyMesh.png" style="width: 30%"></img> 
<img src="./out/TwoMeshes.png" style="width: 30%"></img> 
<img src="./out/261241502-JasmineWang-competition.png" style="width: 30%"></img> 
</div>