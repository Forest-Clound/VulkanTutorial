<!--
captured with html_to_md.py
title: Native Multiview
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 3916 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# Native Multiview

The technology behind **Single-Pass Stereo** is **Native Multiview** (`VK_KHR_multiview`). This feature allows a single draw call to be broadcast to multiple layers of an image array. For spatial computing, where we almost always have at least two views, this is a massive performance win.

## Ecosystem Perspective {#_ecosystem_perspective}

This chapter falls under the category: **Using Vulkan with an OpenXR Runtime**.

Leveraging Vulkan’s native multiview support is the industry-standard way to implement high-performance stereo rendering in OpenXR. It allows you to satisfy the runtime’s multi-view requirements with minimum CPU overhead.

## The CPU Overhead Win: Why We Hate Loops {#_the_cpu_overhead_win_why_we_hate_loops}

To understand the value of multiview, look at the alternative: **The Multi-Pass Loop**.

1. **Loop**: For each eye (0 to 1):
2. **Bind**: Update the view/projection UBO for that eye.
3. **Draw**: Re-issue all draw calls for the scene.

In a complex scene, the CPU does twice the work, often becoming **CPU-Bound**. **Multiview kills the loop.** You issue the draw calls **once**, and the GPU’s fixed-function hardware handles the broadcast. The CPU overhead is cut in half, and the GPU can stay saturated.

```cpp
// Enabling Multiview in Vulkan 1.3 using designated initializers
vk::RenderingInfo renderingInfo{
    .renderArea = {{0, 0}, {xrWidth, xrHeight}},
    .layerCount = 1, // Must be 1 when using multiview masks
    .viewMask = 0b11, // Broadcast to Layer 0 (Left) and Layer 1 (Right)
    .colorAttachmentCount = 1,
    .pColorAttachments = &colorAttachment
};

commandBuffer.beginRendering(renderingInfo);
```

## View Masks and the Broadcast Mechanism {#_view_masks_and_the_broadcast_mechanism}

In a standard Vulkan pipeline, a draw call targets a specific attachment. With multiview enabled, you specify a **View Mask** in your `vk::RenderingInfo`. A view mask is a bitmask where each set bit represents a layer in the output array.

- **Mask 0b11 (3)**: Renders to both Layer 0 (Left Eye) and Layer 1 (Right Eye).
- **Mask 0b1111 (15)**: Renders to four layers (used for Quad-Views).

By using multiview, you are aligning your engine with how the runtime expects to receive data. Most runtimes prefer **Array-Based Swapchains** because they allow for better hardware-level parallelization and coherent caching between eyes.

## The Hardware Implementation: SV_ViewID {#_the_hardware_implementation_sv_viewid}

When multiview is active, the GPU executes the vertex shader for each bit set in the mask. Within the shader, you access the current view index using the `SV_ViewID` semantic.

```slang
// Using the View ID in a Slang Shader
struct VertexOutput {
    float4 position : SV_Position;
    uint viewID : SV_ViewID;
};

VertexOutput main(VertexInput input, uint viewID : SV_ViewID) {
    VertexOutput output;
    // Load the correct eye matrix using the viewID
    float4x4 mvp = eyeMatrices[viewID];
    output.position = mul(mvp, float4(input.position, 1.0));
    output.viewID = viewID;
    return output;
}
```

## Advanced: View-Specific Scaling and Occlusion Culling {#_advanced_view_specific_scaling_and_occlusion_culling}

Vulkan allows for granular control that goes beyond the standard OpenXR multiview integration:

- **Per-View Attributes**: Vulkan’s **Multiview Per-View Attributes** allow you to use different resolutions or shader attributes for each view index within a single draw call. This enables optimizations like using lower-resolution geometry for peripheral views.
- **Cross-View Dependencies**: You can use Vulkan’s **Subgroup Operations** to share data between shader invocations across different views. This enables **Inter-View Occlusion Culling**, where the visibility test from one eye can be shared with the second, significantly reducing redundant work.

!!! tip

    For more information on multiview, check out the official [Vulkan Specification](https://registry.khronos.org/vulkan/specs/1.3-extensions/html/vkspec.html#VK_KHR_multiview), the [Vulkan Guide](https://docs.vulkan.org/guide/latest/index.html), and our [main tutorial series](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/08_Slang_Spatial_Shaders/00_introduction.adoc).

[Previous](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/08_Slang_Spatial_Shaders/01_introduction.html) \| [Next](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/08_Slang_Spatial_Shaders/03_slang_architecture.html)
