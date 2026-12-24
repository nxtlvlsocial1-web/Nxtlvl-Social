"""Lets a surgical sheet with a round opening fall over the table (Blender cloth). -> assets/drape.npz"""
import bpy, numpy as np, sys, math
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; n = 170; X, Y = np.meshgrid(np.linspace(-3.5, 3.5, n), np.linspace(-4.3, 4.3, n), indexing="ij"); R = np.hypot(X, Y); g = np.arange(n * n).reshape(n, n)
k = R.ravel(); V = np.stack([X.ravel(), Y.ravel(), .16 + .05 * np.sin(1.7 * X.ravel() + Y.ravel())], 1); pull = np.clip((1.45 - k) / .33, 0, 1); near = (k > .98) & (k < 1.16); V[near, :2] *= (1.12 / k[near])[:, None]
F = np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -1).reshape(-1, 4); F = F[(k[F] > .98).all(1)]; use = np.unique(F); m = -np.ones(n * n, int); m[use] = np.arange(len(use)); V, F, k = V[use], m[F], k[use]
me = bpy.data.meshes.new("d"); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new("d", me); bpy.context.collection.objects.link(o); vg = o.vertex_groups.new(name="pin"); vg.add(np.where(k < 1.16)[0].tolist(), 1, "ADD")
def coll(size, loc):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); c = bpy.context.object; c.scale = size; bpy.ops.object.transform_apply(scale=True); b = c.modifiers.new("b", "BEVEL"); b.width = .12; b.segments = 4; c.modifiers.new("c", "COLLISION"); c.collision.thickness_outer = .03; c.collision.cloth_friction = 12
coll((3.9, 5.4, .5), (0, 0, -.27)); c = o.modifiers.new("cloth", "CLOTH"); q = c.settings; q.quality = 7; q.mass = .25; q.tension_stiffness = q.compression_stiffness = 12; q.shear_stiffness = 4; q.bending_stiffness = .06; q.vertex_group_mass = "pin"; q.air_damping = 1.5; c.collision_settings.use_self_collision = True; c.collision_settings.self_distance_min = .012; c.collision_settings.distance_min = .012; c.point_cache.frame_end = 80; s.frame_end = 80
q.effector_weights.gravity = 1
for f in range(1, 81): s.frame_set(f)
d = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); W = np.empty(len(d.vertices) * 3, np.float32); d.vertices.foreach_get("co", W); W = W.reshape(-1, 3); np.savez_compressed(sys.argv[-1], v=W, f=F.astype(np.int32), k=k.astype(np.float32)); print(W.min(0), W.max(0), len(W))
