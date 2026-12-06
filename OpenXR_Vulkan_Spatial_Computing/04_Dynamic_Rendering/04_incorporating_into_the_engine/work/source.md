<!--
captured with html_to_md.py
title: Incorporating into the Engine
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 4650 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# Incorporating into the Engine

In this chapter, we’ve transitioned to direct spatial rendering by leveraging the engine’s existing dynamic rendering path in `renderer_rendering.cpp`. This bypasses legacy state and allows for eye-specific viewport management. An example of this implementation can be found in [renderer_rendering.cpp](https://docs.vulkan.org/tutorial/attachments/openxr_engine/renderer_rendering.cpp) and [renderer_pipelines.cpp](https://docs.vulkan.org/tutorial/attachments/openxr_engine/renderer_pipelines.cpp).

## Direct Rendering into Spatial Swapchains {#_direct_rendering_into_spatial_swapchains}

In `renderer_rendering.cpp`, our `Render` function already uses `vk::RenderingInfo`. To support OpenXR, we must ensure we point it at the correct runtime image:

```cpp
// renderer_rendering.cpp
void Renderer::Render(...) {
    // ... Wait for runtime to be ready ...
    uint32_t imageIndex = xrContext.acquireSwapchainImage();
    xrContext.waitSwapchainImage();

    for (uint32_t eye = 0; eye < 2; ++eye) {
        // 1. Point rendering at the acquired XR image view
        // Our engine uses a single multiview swapchain at index [0]
        vk::RenderingAttachmentInfo colorAttachment{
            .imageView = *eyeSwapchainImageViews[0][imageIndex],
            .imageLayout = vk::ImageLayout::eColorAttachmentOptimal,
            .loadOp = vk::AttachmentLoadOp::eClear,
            .storeOp = vk::AttachmentStoreOp::eStore,
            .clearValue = vk::ClearValue{vk::ClearColorValue{std::array<float, 4>{0.1f, 0.1f, 0.1f, 1.0f}}}
        };

        vk::RenderingInfo passInfo{
            .renderArea = vk::Rect2D({0, 0}, swapChainExtent),
            .layerCount = 1,
            .viewMask = (1u << eye), // Render specifically to this eye's layer
            .colorAttachmentCount = 1,
            .pColorAttachments = &colorAttachment
        };

        commandBuffer.beginRendering(passInfo);

        // Issue draws for this eye
        RenderEye(commandBuffer, eye);

        commandBuffer.endRendering();
    }

    // 2. Hand the image back to OpenXR
    xrContext.releaseSwapchainImage();
}
```

## Managing Stereo Viewports {#_managing_stereo_viewports}

For headsets, we must render from two different viewpoints. In our engine’s `Render` loop, we apply view-specific viewports and scissors:

```cpp
// renderer_rendering.cpp
void Renderer::Render(...) {
    // ... inside the render loop ...

    for (uint32_t eye = 0; eye < 2; ++eye) {
        // Retrieve asymmetric projection and eye-specific viewport from OpenXR
        // xrContext provides these based on xrLocateViews
        auto viewport = xrContext.getViewport(eye);
        auto scissor = xrContext.getScissor(eye);

        commandBuffer.setViewport(0, viewport);
        commandBuffer.setScissor(0, scissor);

        // Update the eye-specific View and Projection matrices in our UBO
        // Note: Shaders don't need to change yet! We are rendering each eye sequentially.
        updateUniformBuffer(currentFrame, eye);

        // Draw the scene for this eye
        // ...
    }
}
```

## The updateUniformBuffer Helper {#_the_updateuniformbuffer_helper}

Since our engine is currently rendering eyes **sequentially** (one after another), we can reuse our existing shaders. We simply need to update the view and projection matrices in our `UniformBufferObject` for each eye pass.

```cpp
// renderer_rendering.cpp
void Renderer::updateUniformBuffer(uint32_t currentFrame, uint32_t eye, const XrPosef* overridePose) {
    // 1. Retrieve the predicted View and Projection from OpenXR
    // If overridePose is null, we query the latest from the context
    glm::mat4 viewMatrix = overridePose ? xrPoseToMatrix(*overridePose) : xrContext.getViewMatrix(eye);
    glm::mat4 projMatrix = xrContext.getProjectionMatrix(eye);

    // 2. Update the UBO for the current frame and eye
    UniformBufferObject ubo{};
    ubo.view = viewMatrix;
    ubo.proj = projMatrix;
    ubo.camPos = overridePose ? glm::vec3(overridePose->position.x, overridePose->position.y, overridePose->position.z)
                              : xrContext.getEyePosition(eye);

    // 3. Directly update the mapped memory
    // uniformBuffersMapped is indexed by frame and eye
    memcpy(uniformBuffersMapped[currentFrame][eye], &ubo, sizeof(UniformBufferObject));
}
```

## Why These Changes? {#_why_these_changes}

By binding the XR image directly into `vk::RenderingInfo` and updating viewports/scissors per-eye, we eliminate the need for an intermediate "Blit" pass. This ensures that every GPU cycle is spent on spatial content, not memory copies. At this stage, our shaders remain unchanged because we are essentially just "drawing the world twice" from different perspectives. In later chapters, we’ll see how **Multiview** can collapse these two passes into one.

[Previous](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/04_Dynamic_Rendering/03_stereo_viewport_scissor.html) \| [Next](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/05_Predictive_Frame_Loop/01_introduction.html)
