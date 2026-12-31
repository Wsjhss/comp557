# Skinning for Animation
Tools: Python, OpenGL, GLSL

Linear blend skinning and dual quaternion skinning for animation, with normal and weight gradient visualization support.

### Files
- `glsl/frag.glsl` : fragment shader, modified to support normal visualization
- `glsl/vertLBS.glsl`: linear blend skinning + weight gradient computation
- `glsl/vertDQS.glsl`: dual quaternion skinning + weight gradient computation

### Linear Blend vs Dual Quaternion
<img src="./data/LBS.png" style="width: 50%"></img> 
<img src="./data/DQS.png" style="width: 50%"></img> 

Eliminating the candy wrapper effect
