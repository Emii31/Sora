# Upstream Project Information

- **Base Repository**: https://github.com/kiyotakali/Miru
- **Commit**: `cbea20b436a255e3cd26d952aaf952c003990b65`
- **License**: Preserve upstream licenses.
- **Reference Projects** (For design inspiration only):
  - [Coucou](https://github.com/louis-cfm/coucou) (UI reference)
  - [OpenJarvis](https://github.com/open-jarvis/openjarvis) (Agent reference)
  - [OpenClawAndroid](https://github.com/OpenClawAndroid/openclaw-android-assistant) (Android reference)

## Constraints
- Assets (Live2D) are not redistributed in the public source. Must be obtained separately and placed in `assets/` and `miru-mobile/android/`.


## Phase 62 coding runtime dependency

Pinned androidx.javascriptengine:javascriptengine:1.1.1, stable AndroidX release, from Google's Maven repository. Official release/API references: https://developer.android.com/jetpack/androidx/releases/javascriptengine and https://developer.android.com/develop/ui/views/layout/webapps/jsengine . Generated programs use the phone's out-of-process engine. Dependency acquisition is a one-time build step; inference uses the already installed public text-model weights, not a paid provider. Upstream project and dependency attributions remain intact.
