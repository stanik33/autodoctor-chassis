# AutoDoctor Chassis

Build a vehicle chassis in Blender, highlight one system and export the individual parts for a 3D interface. A single Python script generates the geometry, materials and lighting offline.

[Русская инструкция](docs/ru.md) · [Blender extension 0.1.0](dist/autodoctor_chassis-0.1.0.zip) · [Contributor guide](CONTRIBUTING.md)

![AutoDoctor chassis viewed from the front right, with the powertrain highlighted in orange](docs/chassis.jpg)

## Try it in Blender

1. Download the [extension ZIP](dist/autodoctor_chassis-0.1.0.zip). In Blender 4.3 or later, choose **Edit → Preferences → Get Extensions → ▾ → Install from Disk**. Select the ZIP without unpacking it.
2. In the 3D Viewport, switch to **Object Mode**, press **N** and open the **AutoDoctor** tab.
3. Choose **Powertrain** and press **Create New Scene**. Your earlier scene remains in the scene selector.
4. Select **Ignition coil 3** and press **Apply Highlight**. Choose **Original materials** to clear the highlight.

If you prefer a script, open [chassis.py](chassis.py) in Blender’s Text Editor and click **Run Script**. Press **Numpad 0** for the studio camera. Save manually when ready.

## Export a model

Run this from the source directory with Blender on your PATH. Pick a fresh output directory for each run.

~~~sh
blender --background --factory-startup --python-exit-code 1 --python chassis.py -- --out build/demo --glb --render --highlight powertrain
~~~

| Output | Contents |
| --- | --- |
| chassis.blend | Isolated scene, camera, lights and materials |
| parts.json | An index of component IDs, names, systems and highlight state |
| chassis.glb | With `--glb`, a self-contained glTF 2.0 vehicle, without studio objects |
| chassis.png | With `--render`, a 1440 × 900 Cycles render. Set `--samples 96` for a smoother image |

The blend file is a Blender data library containing just the generated scene. You can open it or append the scene into another project. Blender may display a library notice when opening it.

## Find a part by ID

The model has **253 objects in 10 systems**. Blender can suffix object names when several scenes are generated in one file. Use the stable `ad_id` custom property for lookup within a scene. In GLB it is exported in the node's `extras`. For example, with a Three.js GLTFLoader result:

~~~js
const parts = new Map();
gltf.scene.traverse(node => {
  const id = node.userData.ad_id;
  if (id) parts.set(id, node);
});
const thirdCoil = parts.get('electrical.ignition-coil-3.01');
~~~

The Blender model uses metres, +X forward, +Y left and +Z up. GLB uses glTF's Y-up convention. Coils 1–4 run from the front of the engine towards the rear.

| Highlight target | CLI argument |
| --- | --- |
| Frame, wheels, suspension, brakes | `frame`, `wheels`, `suspension`, `brakes` |
| Powertrain, cooling, electrical | `powertrain`, `cooling`, `electrical` |
| Exhaust, fuel, steering | `exhaust`, `fuel`, `steering` |
| Individual ignition coil | `coil-1` through `coil-4` |
| Original materials | `none` (default) |

The geometry is a simplified rear-wheel-drive concept for teaching, illustration and interface prototypes. It has no connection to a vehicle, reads no fault codes and provides no repair guidance.

## Development

Tested with Blender 4.3.2 and its bundled glTF exporter. See [verification and packaging](CONTRIBUTING.md) to reproduce the checks. The code is licensed under [GPL-3.0-or-later](LICENSE).
