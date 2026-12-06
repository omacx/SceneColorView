# Validation scope

## Executed

- Six Python integration tests covering custom fields/BOM/CRLF preservation, backups, idempotence, creation of missing project SRGs, refusal of edited/unsupported blocks, migration from the legacy Gem include, and self-contained declaration installation.
- Standalone C++17 CaptureSize assertions for full/half/quarter sizing, odd dimensions, small/zero dimensions, invalid divisors and overflow-safe maximum dimensions.
- Isolated C++ argument-dependent lookup regression for enum type registration in its namespace. This does not replace an engine serialization test.
- Standalone preprocessing fixture: legacy include fails without the Gem include path, while self-contained project declarations preprocess identically with and without it. This tests include independence, not AZSL language compilation.
- User-reported Windows O3DE 2.8.0 runtime/Editor builds, Material Canvas scene-color rendering, resolution switching and no errors on disable/rebuild with external standalone Gem storage. This standalone repository does not ship an engine catalog edit.

## Remaining

- Full O3DE source-engine configure/build validation of this standalone package.
- Vulkan/Linux, other desktop pipelines, standalone preview scenes, lifecycle/teardown, viewport resizes, multiple Views/pipelines and GPU synchronization validation.
- GPU time, bandwidth, persistent-memory and disabled-bookkeeping measurements.
- Materials/components explicitly depending on the Gem intentionally require migration before removal. The self-contained project layout remains installed after disable; exact restoration of the pre-install layout is not claimed.

## Standalone automatic setup revision

- No separate SetupProject.bat, setup window or external Python installation is required.
- Setup is deferred until the end of CMake configuration and gated by O3DE's dependency-expanded per-project enabled-Gem property. Registered-only and globally enabled-only Gem traversal does not install declarations.
- Six installer integration tests passed.
- Two real-CMake tests with engine target API stubs passed: late enablement with one enabled and one disabled project; repeat configuration without content/mtime changes; disabling without rewrites; and registration-only without creating ShaderLib.
- Python syntax, JSON assets, archive integrity and fixed past archive timestamps checked. Runtime C++ and shader/node assets are unchanged from the previously supplied package.
- User subsequently reported successful Windows build and scene-color rendering in a new project after adding the capture component and selecting a transparent material output. A repeated Material Canvas processing issue remains unresolved. Full source-engine multi-project testing, clean disable/removal regression testing and cross-platform validation remain outstanding.
