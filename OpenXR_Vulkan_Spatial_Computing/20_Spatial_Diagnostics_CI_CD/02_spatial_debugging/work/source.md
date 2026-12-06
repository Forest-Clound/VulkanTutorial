<!--
captured with html_to_md.py
title: Spatial Debugging: Peering into the Black Box
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 3547 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# Spatial Debugging: Peering into the Black Box

Debugging a spatial engine is fundamentally different from a standard 2D application. Because the XR runtime and its internal compositor are often black boxes, it can be hard to determine if a rendering error is in your engine, the OpenXR handshake, or the compositor’s own reprojection logic.

## Ecosystem Perspective {#_ecosystem_perspective}

This chapter falls under the category: **Using Vulkan with an OpenXR Runtime**.

Instrumenting your spatial engine with debug labels and utilizing OpenXR’s diagnostic extensions is a standard requirement for professional development. You must use these tools to create a unified view of your application’s behavior within the runtime’s ecosystem.

## The Concept: Object Tagging {#_the_concept_object_tagging}

The **XR_EXT_debug_utils** extension allows you to "label" your OpenXR resources, functionally identical to Vulkan’s `VK_EXT_debug_utils`. By assigning names to your **Action Sets**, **Spaces**, and **Swapchains**, you can see these names in external tools like RenderDoc.

```cpp
// Tagging an OpenXR swapchain using designated initializers
XrDebugUtilsObjectNameInfoEXT nameInfo{
    .type = XR_TYPE_DEBUG_UTILS_OBJECT_NAME_INFO_EXT,
    .objectType = XR_OBJECT_TYPE_SWAPCHAIN,
    .objectHandle = reinterpret_cast<uint64_t>(xrSwapchain),
    .objectName = "Main World Spatial Swapchain"
};

// Now, tools like RenderDoc will display this name for the resource
xrSetDebugUtilsObjectNameEXT(instance, &nameInfo);
```

The runtime often activates internal validation layers when debugging is enabled, ensuring parameters like `predictedDisplayTime` are within valid ranges.

## RenderDoc for Spatial Engines {#_renderdoc_for_spatial_engines}

**RenderDoc** is the gold standard for Vulkan debugging, providing excellent support for spatial pipelines:

1. **Multi-View Inspection**: You can inspect each layer of your multiview swapchain individually to find why one eye might be rendering incorrectly.
2. **Resource State Inspection**: You can verify that your `vk::RenderingInfo` has the correct `viewMask` and that your **Synchronization 2** barriers are waiting for the correct stages.
3. **Compositor Insights**: Some advanced headsets allow RenderDoc to capture the final warped and blended frame, letting you see exactly how your layers are being manipulated.

## Advanced: Inside-the-Shader Debugging and Sync Validation {#_advanced_inside_the_shader_debugging_and_sync_validation}

Vulkan allows for a level of diagnostic depth beyond standard validation:

- **Inside-the-Shader Debugging**: Using Vulkan’s **Debug Printf**, you can output real-time data directly from your shaders—such as calculated FOV tangents—providing visibility into the spatial pipeline that OpenXR layers do not offer.
- **Tracking Cross-API Race Conditions**: You can use Vulkan’s **Synchronization Validation** to detect precisely when a swapchain image is being accessed by both engine and compositor simultaneously, helping debug flickering or judder.

## Frame Analysis: Finding the Stutter {#_frame_analysis_finding_the_stutter}

A single dropped frame can cause a "stutter" that breaks immersion. Use profiling tools to see if your **Late Latching** wait is taking too long. Most runtimes provide tracing tools that show **Compositor Pacing**, helping you identify if your GPU time is low but frame misses are high due to synchronization race conditions.

!!! tip

    For more information on debugging and validation, consult the official [XR_EXT_debug_utils Specification](https://registry.khronos.org/OpenXR/specs/1.1/html/xpspec.html#XR_EXT_debug_utils), the [Vulkan Guide](https://docs.vulkan.org/guide/latest/index.html), and our [main tutorial series](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/20_Spatial_Diagnostics_CI_CD/00_introduction.adoc).

[Previous](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/20_Spatial_Diagnostics_CI_CD/01_introduction.html) \| [Next](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/20_Spatial_Diagnostics_CI_CD/03_automated_qa.html)
