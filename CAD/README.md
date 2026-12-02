# Multi-sensor enclosure designs

These files describe a proposed modular enclosure for the Raspberry Pi, MPU-6500, Camera Module 3 and GPS antenna. Mechanical fit, vibration attenuation, thermal behaviour, weather resistance and RF performance require physical validation; the repository does not establish measured isolation or antenna-gain improvements.

## Files

| File | Purpose |
|---|---|
| [sensor_rig_model.scad](sensor_rig_model.scad) | Parametric OpenSCAD design |
| [generate_stl.py](generate_stl.py) | Python standard-library mesh generator |
| [main_enclosure_base.stl](main_enclosure_base.stl) | Electronics enclosure base |
| [main_enclosure_lid.stl](main_enclosure_lid.stl) | Ventilated lid |
| [elevated_gps_mast_pod.stl](elevated_gps_mast_pod.stl) | Elevated antenna support |
| [handlebar_mount_bracket.stl](handlebar_mount_bracket.stl) | Mount interface with damper attachment points |

From the repository root:

```bash
python3 CAD/generate_stl.py
```

This regenerates the four STL outputs in `CAD/`, replacing existing outputs. The Python generator and OpenSCAD source are separate implementations; inspect the chosen output in a slicer and verify dimensions before printing.

## Design intent

- Elevated GPS support separates the antenna from electronics and allows an upward-facing patch and ground plane.
- Rubber damper interfaces aim to reduce transmitted vibration; their effect depends on material, mass and mounting.
- Rigid sensor mounting aims to measure vehicle motion rather than loose-board movement.
- Camera aperture and mounting slots aim to keep the camera forward-facing.
- Ventilation and cable access support Pi operation and maintenance.

A mast does not guarantee elimination of interference, and a ground plane does not guarantee a particular SNR gain. Validate satellite reception with the logger/diagnostics and vibration behaviour with recorded IMU data. See [hardware setup](../Code/DataCollector/setup.md).

## Fabrication and assembly

Check Pi revision, camera board/lens variant, cable bends, port access, fastener clearance, antenna dimensions and handlebar diameter against the source dimensions. Use the slicer's mesh checks; generated meshes have not been certified watertight or print-ready by this documentation review.

PETG, ABS or ASA may suit warmer service conditions better than PLA, but choose material and print settings for the actual environment and printer. Start with a fit prototype. Damper hardness, wall thickness, infill and fastening need mechanical testing rather than assuming a universal setting. Ventilation means the enclosure should not be treated as waterproof.

Fit the electronics, secure the IMU and camera, route and strain-relieve the cables, mount the upward-facing GPS antenna, and attach the enclosure to the vehicle using verified fasteners. Confirm that the assembly does not obstruct controls or loosen under vibration before collecting a ride.

The imported Pi/camera case designs and their source attribution are in [Resources](../Resources/README.md); those assets are distinct from this directory's generated enclosure.
