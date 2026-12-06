<!--
captured with html_to_md.py
title: Display Time Prediction
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 4520 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# Display Time Prediction

The key to a stable and immersive spatial experience is aligning our engine’s internal state with the future point in time when the user will actually see the frame. This is where `predictedDisplayTime` from `XrFrameState` comes into play. We must use this timestamp for two critical tasks: **Locating the User’s Head (the View)** and **Calculating our Simulation (Physics and Animation)**.

## Ecosystem Perspective {#_ecosystem_perspective}

This chapter falls under the category: **Using Vulkan with an OpenXR Runtime**.

Correctly utilizing the predicted display time is a mandatory requirement for XR applications. Failing to align your simulation and rendering with this timestamp will lead to "swim" and motion sickness.

## 1. Locating the User (`xrLocateViews`) {#_1_locating_the_user_xrlocateviews}

When we render our views, we need to know exactly where the user’s eyes will be. If we use the "current" head pose, the frame will appear to lag. We use `xrLocateViews` to ask the runtime to predict the user’s pose for the future `displayTime`.

```cpp
// Predicting where the user will be at the moment of display
XrViewLocateInfo viewLocateInfo{
    .type = XR_TYPE_VIEW_LOCATE_INFO,
    .viewConfigurationType = XR_VIEW_CONFIGURATION_TYPE_PRIMARY_STEREO,
    .displayTime = frameState.predictedDisplayTime,
    .space = xrAppSpace
};

XrViewState viewState{XR_TYPE_VIEW_STATE};
uint32_t viewCountOutput;
std::vector<XrView> views(viewCount, {XR_TYPE_VIEW});
xrLocateViews(xrSession, &viewLocateInfo, &viewState, viewCount, &viewCountOutput, views.data());
```

The resulting `XrView` array contains the predicted **Pose** and **FOV**. Note that FOV can change—some headsets use dynamic lenses that shift based on focus, so we must update our projection matrices **every frame** using these values.

## 2. Simulation Alignment: Syncing Physics {#_2_simulation_alignment_syncing_physics}

It’s not just the camera that must be predicted; our entire world simulation (physics, animations, and particle systems) must be aligned with `predictedDisplayTime`.

If we use a different delta time for our simulation (like a fixed 60Hz update) than for our view prediction, objects in the world will appear to "jitter" relative to the user’s head movement. In our engine, we calculate our simulation’s delta time based on the difference between the predictions of the current and previous frames.

```cpp
double deltaTime = static_cast<double>(currentPredictedTime - lastPredictedTime) / 1e9; // Convert nanoseconds to seconds
engine.update(deltaTime);
```

## Advanced: Correlating GPU Time and Physics Poses {#_advanced_correlating_gpu_time_and_physics_poses}

While the runtime provides the best-guess pose, Vulkan allows you to refine the alignment further:

- **Correlating GPU Execution Time**: You can correlate GPU-side execution time with the OpenXR system clock. This enables you to measure exactly how long your vertex shaders take to transform the scene, allowing for "Dynamic Complexity" scaling to keep your engine’s render time perfectly within the predicted display window.
- **Physics-Aware Pose Adjustments**: If the user’s head is about to clip through a virtual wall, you can use Vulkan **Compute Shaders** to perform real-time "Pose Clamping," adjusting the OpenXR prediction based on your engine’s physics data before the final rendering pass.

## The Danger of Clock Drift {#_the_danger_of_clock_drift}

A common mistake in XR development is to use `std::chrono::now()` or `glfwGetTime()` to drive simulation. These clocks are decoupled from the XR runtime’s heartbeat.

- **System Clock**: Measures real-world wall time.
- **XR Clock**: Measures the display strobes of the headset hardware.

Even if they start at the same time, they will eventually **Drift**. After 30 minutes of gameplay, your physics engine might be 5ms ahead or behind the display’s actual refresh cycle. This drift is what causes "random" stutters and hitches that are impossible to debug if you don’t use the `predictedDisplayTime` consistently.

!!! tip

    For more information on time prediction, check out the official [OpenXR Specification](https://registry.khronos.org/OpenXR/specs/1.1/html/xpspec.html#xrLocateViews), the [Vulkan Guide](https://docs.vulkan.org/guide/latest/index.html), and our [main tutorial series](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/05_Predictive_Frame_Loop/00_introduction.adoc).

## Next Steps: Minimizing Latency {#_next_steps_minimizing_latency}

Now that our frame loop is correctly paced and our simulation is aligned with the future, we have established the foundation for a high-quality spatial experience. In the next chapter, we will explore **Late Latching** and how **Timeline Semaphores** can help us shave off those final microseconds of "swim."

[Previous](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/05_Predictive_Frame_Loop/02_xr_lifecycle.html) \| [Next](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/05_Predictive_Frame_Loop/04_incorporating_into_the_engine.html)
