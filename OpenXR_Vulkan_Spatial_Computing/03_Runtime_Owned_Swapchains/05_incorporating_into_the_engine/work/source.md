<!--
captured with html_to_md.py
title: Incorporating into the Engine
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 2760 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# Incorporating into the Engine

Transitioning from a desktop-controlled swapchain to one owned by the OpenXR runtime requires us to intercept the engine’s resource creation and frame acquisition logic in `renderer_rendering.cpp`. An example of this implementation can be found in [xr_context.cpp](https://docs.vulkan.org/tutorial/attachments/openxr_engine/xr_context.cpp) and [renderer_resources.cpp](https://docs.vulkan.org/tutorial/attachments/openxr_engine/renderer_resources.cpp).

## Adjusting Swapchain Creation {#_adjusting_swapchain_creation}

In `renderer_rendering.cpp`, we need to modify `Renderer::createSwapChain` to bypass the standard Vulkan surface-based swapchain when in XR mode.

```cpp
// renderer_rendering.cpp
bool Renderer::createSwapChain() {
    if (xrMode) {
        // NEW: Negotiate with OpenXR instead of the windowing system
        vk::Extent2D xrExtent = xrContext.getRecommendedExtent();
        xrContext.createSwapchains(*device, vk::Format::eB8G8R8A8Srgb, xrExtent);

        // Use a single swapchain with 2 layers for multiview
        eyeSwapchainImages[0] = xrContext.enumerateSwapchainImages();
        eyeSwapchainImages[1].clear(); // Not used in multiview mode

        swapChainExtent = xrContext.getSwapchainExtent();
        swapChainImageFormat = xrContext.getSwapchainFormat();

        return createImageViews();
    }

    // ... original desktop vk::raii::SwapchainKHR logic ...
}
```

## Handling the Frame Lifecycle {#_handling_the_frame_lifecycle}

The "Wait-Acquire-Release" rhythm happens every frame. We must update `Renderer::Render` to synchronize with the XR compositor instead of the desktop window.

```cpp
// renderer_rendering.cpp
void Renderer::Render(...) {
    // ...
    uint32_t imageIndex;

    if (xrMode) {
        // 1. ACQUIRE: Get the index of the next available XR image from the runtime
        imageIndex = xrContext.acquireSwapchainImage();

        // 2. WAIT: Block until the image is safe to be written to
        xrContext.waitSwapchainImage();
    } else {
        // Standard desktop acquisition
        auto result = swapChain.acquireNextImage(UINT64_MAX, *imageAvailableSemaphores[currentFrame]);
        imageIndex = result.second;
    }

    // ... record and submit command buffers ...

    if (xrMode) {
        // 3. RELEASE: Hand the image back to the compositor for display
        xrContext.releaseSwapchainImage();
    } else {
        // Standard desktop present
        presentQueue.presentKHR(presentInfo);
    }
}
```

## Why These Changes? {#_why_these_changes}

By injecting these calls into `createSwapChain` and `Render`, we maintain the engine’s high-level abstractions (like `vk::raii::Image`) while relinquishing control of the **lifecycle** to the XR runtime. The `xrContext` serves as a bridge, ensuring that the engine never tries to draw into an image that the compositor is currently reading to project onto the headset’s lenses.

[Previous](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/03_Runtime_Owned_Swapchains/04_memory_ownership_lifecycle.html) \| [Next](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/04_Dynamic_Rendering/01_introduction.html)
