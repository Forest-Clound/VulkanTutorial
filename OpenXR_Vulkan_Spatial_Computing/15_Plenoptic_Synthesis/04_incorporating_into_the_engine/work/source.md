<!--
captured with html_to_md.py
title: Incorporating into the Engine
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 2859 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# Incorporating into the Engine

Integrating **Plenoptic Synthesis** into our `simple_game_engine` requires a flexible rendering architecture that can switch between traditional rasterization and advanced ray tracing in `renderer_rendering.cpp`. **This is currently left as an exercise for the reader to implement.**

## Implementing the Raster Synthesis Path {#_implementing_the_raster_synthesis_path}

In `renderer_rendering.cpp`, we treat raster synthesis as a full-screen fragment pass. We sample the lightfield buffer using the quadrilinear interpolation logic we built.

```cpp
// renderer_rendering.cpp
void Renderer::RenderSynthesisRaster(...) {
    // ...
    cmd.bindPipeline(vk::PipelineBindPoint::eGraphics, *rasterSynthesisPipeline);

    // Bind the LightField buffer (using BDA address from push constants)
    cmd.pushConstants<LightFieldPushConstants>(*pipelineLayout,
        vk::ShaderStageFlagBits::eFragment, 0, synthesisPushConstants);

    // Draw full-screen triangle to trigger fragment synthesis
    cmd.draw(3, 1, 0, 0);
}
```

## Implementing the Ray Traced Path {#_implementing_the_ray_traced_path}

If the engine detects `VK_KHR_ray_tracing_pipeline` support, we can use the more accurate Ray Traced synthesis path.

```cpp
// renderer_rendering.cpp
void Renderer::RenderSynthesisRayTraced(...) {
    // ...
    cmd.bindPipeline(vk::PipelineBindPoint::eRayTracingKHR, *rtSynthesisPipeline);

    // Dispatch rays through our virtual microlens array
    // One ray per pixel of the high-res spatial display
    cmd.traceRaysKHR(sbtRayGen, sbtMiss, sbtHit, sbtCallable,
        swapChainExtent.width, swapChainExtent.height, 1);
}
```

## Sharing Logic via Slang Modules {#_sharing_logic_via_slang_modules}

We use Slang to ensure that the core interpolation logic is identical across both the raster and ray traced paths.

```slang
// synthesis_utils.slang
// Common logic for both paths
float3 samplePlenopticFunction(uint64_t bufferPtr, float4 ray) {
    // Shared quadrilinear interpolation math
    // ...
}

// fragment_synthesis.slang
[shader("pixel")]
float4 fragmentMain(V2P input) : SV_Target {
    return float4(samplePlenopticFunction(pushConstants.ptr, input.ray), 1.0);
}

// raygen_synthesis.slang
[shader("raygeneration")]
void raygenMain() {
    float4 ray = calculateRayFromMicrolens(DispatchRaysIndex().xy);
    outputImage[DispatchRaysIndex().xy] = samplePlenopticFunction(pushConstants.ptr, ray);
}
```

## Why These Changes? {#_why_these_changes}

By providing dual paths in our `Renderer`, we allow the engine to scale from low-power mobile AR glasses (using the raster path) to high-end holographic workstation displays (using ray traced paths). Because our engine already has a modular `Render` structure and utilizes Slang, sharing the complex 4D interpolation logic between these paths ensures mathematical consistency and visual fidelity.

[Previous](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/15_Plenoptic_Synthesis/03_ray_traced_synthesis.html) \| [Next](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/16_Scene_Understanding/01_introduction.html)
