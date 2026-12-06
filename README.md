# Scene Color View Capture

Standalone Scene Color rendering Gem for O3DE.

**[Download the Gem ZIP](https://github.com/omacx/SceneColorView/raw/refs/heads/main/Downloads/SceneColorView.zip)** · [Report an issue](https://github.com/omacx/SceneColorView/issues)

Tested by the author on Windows with installed O3DE 2.8.0. Other platforms are not validated.

SceneColorView is an optional C++ rendering Gem. It captures HDR scene color immediately before transparent rendering and exposes the snapshot through the shared View SRG. It supplies a Material Canvas node and an AZSL sampling helper without modifying ForwardPassSrg or the engine's pipeline assets.

## Preview

![Scene color distortion demonstrated on a plane](docs/images/scene-color-demo.gif)

The material samples the captured scene color with a UV offset to distort the background.

## Enable and use

1. Download the Gem ZIP above and extract the `SceneColorView` folder outside your project's asset scan folder, for example `C:/Users/<you>/O3DE/Gems/SceneColorView`.
2. Close Editor, Material Canvas and Asset Processor. Register the existing Gem through Project Manager, then enable **Scene Color** for your project.
3. Configure/build your project's Editor and launcher normally. For projects that enabled SceneColorView, CMake automatically installs the shared View SRG declarations described below. No separate setup file, Python installation or manual shader edit is required; setup uses O3DE's Python command. Restart the tools and let affected shaders finish processing.
4. Add **Rendering > Scene Color View Capture** to one entity in the level. Choose full, half or quarter width/height and enable capture. Capture is off by default. Half width/height is 25% of full-resolution pixels; quarter is 6.25%.
5. In Material Canvas, use **Scene Color (View SRG)** under View in a transparent material. UV Offset accepts float2/3/4 and uses X/Y only. Leave it zero for ordinary sampling; screen UV is automatic. Connect RGB to Emissive with Base Color black and specular/clear coat zero to avoid lighting captured color again.

### Capture component

![Scene Color View Capture component with resolution choices](docs/images/capture-component.png)

### Material Canvas node

![Scene Color View SRG node inputs and outputs](docs/images/material-canvas-node.png)

Use a transparent material output. Connect RGB to Emissive and leave UV Offset at zero for an undistorted view.

Custom AZSL shaders can include:

```cpp
#include <SceneColorView/SceneColor.azsli>
```

Use `SampleSceneColorView(screenUv)` with normalized screen UVs, or `SampleSceneColorViewFromWorld(positionWS, uvOffset)`. `HasSceneColorView()` reports availability. The helper returns black when the capture is unavailable. Do not directly include the declaration-only `SceneColorView/ViewSrg.azsli` into an individual shader: all consumers must use the shared layout.

## Shared View SRG integration

Enabling this Gem opts the project into an automatic modification of its `ShaderLib/viewsrg.srgi`. At the end of CMake configuration, setup checks O3DE's dependency-expanded per-project enabled-Gem list (`LY_DELAYED_ENABLE_GEMS_"<project_name>"`). Only projects whose list contains SceneColorView are eligible. Registering the Gem or traversing its CMake directory alone does not authorize any edits. Global/non-project enablement is not used to install shader support.

For each eligible project, the installer adds a marked, self-contained block, backs up an existing file, and preserves unrelated project fields. Missing files are created. Matching declarations are not rewritten; edited managed blocks or unsupported files cause a clear configuration error rather than being overwritten. The configure log identifies each project being installed or skipped. This integration relies on O3DE's CMake enabled-Gem property and needs retesting if that engine mechanism changes.

The same declarations must be visible to the runtime `SceneAndViewSrgs` asset and material shaders. A node-only declaration would not produce matching runtime and shader layouts. Installing the extension triggers a broad shader rebuild.

The project block contains declarations, not an include into the Gem. Disabling or physically removing the Gem therefore leaves unused layout fields without breaking unrelated shader includes. It does **not** restore the original SRG layout or promise zero descriptor/constant-layout overhead. No SceneColorView capture pass or capture image is created by the declarations themselves.

Older SceneColorView prototypes installed a marked include. Enable the Gem and configure/build once to migrate that include before disabling the Gem. The script only migrates recognized managed blocks.

## Disable or remove

Remove Scene Color components from saved levels and replace/remove materials and graphs that explicitly depend on the Gem. Then disable the Gem in Project Manager, reconfigure/build and restart the tools. The self-contained View SRG extension may remain; no manual include cleanup is required for unrelated shaders.

For standalone distribution, store the Gem outside the project's recursive asset scan directory and register its location. A disabled Gem left inside an ordinary project scan folder can be processed as project assets under a different relative path. This package is standalone and does not register itself in the engine catalog.

Optional developer cleanup: after disabling the Gem and removing dependent content, close the tools and run `Tools/integrate_viewsrg.py --project <project> --remove` with Python while the Gem files remain available. This is not part of normal installation or disabling. This optional operation preserves other project fields and makes a backup, but changes the shared layout and causes shader rebuilding.

## Capture behavior and limitations

- Current-frame sampling is intended for transparent pixel shaders after the capture. This does not let opaque/depth/shadow shaders read a capture produced later in the frame.
- The feature processor inserts the pass before a desktop transparent raster child named `TransparentPass`, under a parent with an `InputOutput` color attachment. Pipelines must permit feature-processor modification; unsupported pipelines are skipped.
- Source images must be resolved, single-sampled, single-layer 2D images. Mobile subpasses, XR/multiview arrays, custom MSAA inputs and cropped/custom viewport mappings are unsupported.
- The snapshot excludes later transparent rendering and subsequent PostFX/UI. Resolution changes resize the persistent capture image at runtime; regenerating a graph is unnecessary.
- Views deliberately shared across pipelines reuse the first capture for that View in the frame. Arbitrary standalone consumer passes still need appropriate frame-graph read dependencies; shader access alone does not schedule or synchronize them.
- Capture settings are scene-wide. Standalone Material Canvas preview scenes are not automatically enabled by a level component.
- Capture disabled skips the capture draw and releases its image. The installed Gem still has feature-processor/pass bookkeeping. GPU timings and broad pipeline/platform regressions have not been measured.

## Validation

User testing on Windows with installed O3DE 2.8.0 confirmed runtime/Editor DLL builds, scene-color rendering in a Material Canvas material, resolution switching, and disable/rebuild without reported errors after moving the standalone Gem outside the project scan root and correcting the old registration path. This is not an automated cross-platform test or a clean test of the final upstream packaging.

Offline integration tests:

```text
python Tools/test_integration.py
```

Standalone image-size assertions, from the Gem root:

```text
g++ -std=c++17 -Wall -Wextra -Werror -ICode/Include Code/Tests/CaptureSizeTests.cpp -o CaptureSizeTests
./CaptureSizeTests
```

The standalone configure-isolation test is `python Tools/test_standalone_configure.py` (requires CMake). It runs real CMake with engine target API stubs, checks late project enablement, enabled-only installation, idempotence, disabling without rewrites, and registration without installation. It does not replace a full engine build.

See VALIDATION.md for the scope and remaining tests. The code is provided under the MIT license.

## Troubleshooting

- White or incorrect scene color: use a transparent material output. Opaque materials render before this capture. Route captured RGB to Emissive rather than lighting it again through Base Color.
- Repeated shader builds while Material Canvas is open: reported during user testing; closing Material Canvas lets Asset Processor finish. The cause has not been established and may involve graph regeneration/hot reload.
- Missing node IDs when opening an older graph: custom node definitions from the old project may not be installed. Use the Gem's **Scene Color (View SRG)** node.
- When reporting a problem, include the engine version, project configure output containing `SceneColorView:`, Asset Processor job errors, and Material Canvas/Editor logs.
