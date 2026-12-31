# Working on AutoDoctor Chassis

Please describe the change, your Blender version and how to reproduce the issue. For geometry changes, include a camera view and the affected part IDs. Keep sample files free of personal data. Do not send proprietary vehicle models.

## Verification

Run the following in a fresh checkout. Blender 4.3.2 was used for the initial build. The last check uses standard Python 3.

~~~sh
blender --background --factory-startup --python-exit-code 1 --python tests/smoke.py
blender --background --factory-startup --python-exit-code 1 --python tests/extension.py
blender --background --factory-startup --python-exit-code 1 --python chassis.py -- --out build/test --glb --highlight brakes
python3 tests/check_export.py build/test
~~~

Choose a new test directory for each export. The checks cover repeated generation, selection preservation, wheel contact, consistent identifiers, all highlight modes and the correspondence between glTF nodes, materials and the parts index.

## Extension package

~~~sh
blender --command extension build --output-dir dist
blender --command extension validate dist/autodoctor_chassis-0.1.0.zip
~~~

The manifest limits the package to the two Python modules, the license and the manifest. Update the version in the manifest and chassis.py together. Avoid changing existing part IDs without documenting how to migrate them. Run the tests and rebuild the ZIP after changes to the extension.
