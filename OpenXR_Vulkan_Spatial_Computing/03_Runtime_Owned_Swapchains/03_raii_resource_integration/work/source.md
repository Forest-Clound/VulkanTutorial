<!--
captured with html_to_md.py
title: RAII Resource Integration
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 4977 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# RAII Resource Integration

Once we have our raw `VkImage` handles from OpenXR, we need to integrate them into our engine’s Resource Acquisition Is Initialization (**RAII**) framework. Our engine uses the `vk::raii` namespace, which provides high-level C++ wrappers that automatically manage the lifetime of Vulkan objects.

## Ecosystem Perspective {#_ecosystem_perspective}

This chapter falls under the category: **Using Vulkan with an OpenXR Runtime**.

Integrating external runtime-owned resources into a modern RAII framework requires careful handling of ownership and destruction contracts. This is a common pattern when interfacing Vulkan with external systems.

## The Ownership Contract: "Lent, Not Given" {#_the_ownership_contract_lent_not_given}

When we receive a `VkImage` from OpenXR, we are entering into a legal contract with the XR runtime. The runtime provides the raw image because it doesn’t know your engine’s specific needs—for example, if you are using **Multiview**, you might need an `e2DArray` view, whereas a simple engine might just want a standard `e2D` view.

- **We can**: Bind the image as a color attachment, transition its layout, and create our own views.
- **We cannot**: Destroy the image, change its allocation flags, or attempt to free its memory.
- **Reference Counting**: The runtime keeps an internal reference count for each image, waiting for you to signal completion via the frame lifecycle.
- **Memory Residency**: The runtime ensures the memory stays resident on the GPU, handling any necessary OS-level "pinning."

## Non-Owning Image Wrappers {#_non_owning_image_wrappers}

The simplest way to handle this in `vulkan-hpp` is to treat the `VkImage` handles as non-owning `vk::Image` objects and create our own `vk::raii::ImageView` for each one using designated initializers.

```cpp
// Wrapping the raw handles into our engine's per-frame data using designated initializers
struct XrFrameBuffer {
    vk::Image image; // Non-owning handle
    vk::raii::ImageView imageView = nullptr; // RAII owned by us
};

std::vector<XrFrameBuffer> framebuffers;
for (const auto& xrImg : xrImages) {
    XrFrameBuffer fb;
    fb.image = vk::Image(xrImg.image);

    vk::ImageViewCreateInfo viewInfo{
        .image = fb.image,
        .viewType = vk::ImageViewType::e2D, // or e2DArray for multiview
        .format = chosenFormat,
        .subresourceRange = {
            .aspectMask = vk::ImageAspectFlagBits::eColor,
            .levelCount = 1,
            .layerCount = 1
        }
    };

    fb.imageView = vk::raii::ImageView(device, viewInfo);
    framebuffers.push_back(std::move(fb));
}
```

## Integrating with Dynamic Rendering {#_integrating_with_dynamic_rendering}

Because we are using **Dynamic Rendering** (introduced in Vulkan 1.3), we don’t need to wrap these images into legacy `VkFramebuffer` objects. Instead, we can directly reference the `vk::raii::ImageView` in our `vk::RenderingAttachmentInfo`.

```cpp
// Rendering directly to the XR image using Dynamic Rendering and designated initializers
vk::RenderingAttachmentInfo colorAttachment{
    .imageView = *framebuffers[imageIndex].imageView,
    .imageLayout = vk::ImageLayout::eColorAttachmentOptimal,
    .loadOp = vk::AttachmentLoadOp::eClear,
    .storeOp = vk::AttachmentStoreOp::eStore,
    .clearValue = vk::ClearColorValue(0.0f, 0.0f, 0.0f, 1.0f)
};

vk::RenderingInfo renderingInfo{
    .renderArea = renderRect,
    .layerCount = 1,
    .colorAttachmentCount = 1,
    .pColorAttachments = &colorAttachment
};

commandBuffer.beginRendering(renderingInfo);
```

## Advanced: Interoperability with External APIs {#_advanced_interoperability_with_external_apis}

While OpenXR handles the image handles, Vulkan’s **External Memory** and **Foreign Queue** extensions allow you to go beyond the spatial standard:

- **Cross-API Sharing**: You can share these swapchain images with other APIs, such as **CUDA** for high-speed vision processing or a hardware video decoder for 360-degree playback.
- **Custom Compositing**: This level of interoperability allows your engine to perform complex, non-spatial processing on the exact same physical memory being used by the XR runtime.

## Handling the Lifetime: Hybrid Destruction {#_handling_the_lifetime_hybrid_destruction}

In our engine architecture, we keep these `XrFrameBuffer` objects alive for the duration of the ``XrSwapchain’s existence. When the user closes the application or switches environments, we destroy the `XrSwapchain`` via `xrDestroySwapchain`.

This leads to a **Hybrid Destruction** flow: 1. **Manual Destruction**: `xrDestroySwapchain` signals to the runtime that it can reclaim its VRAM. 2. **RAII Destruction**: Our `XrFrameBuffer` structures go out of scope, causing their `vk::raii::ImageView` members to automatically call `vkDestroyImageView`. 3. **Safety**: The non-owning `vk::Image` handles disappear without any Vulkan call, fulfilling our contract with the runtime.

!!! tip

    For more details, consult the official [OpenXR Specification](https://registry.khronos.org/OpenXR/specs/1.1/html/xpspec.html#swapchain_images), the [Vulkan Guide](https://docs.vulkan.org/guide/latest/index.html), and our [main tutorial series](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/03_Runtime_Owned_Swapchains/00_introduction.adoc).

[Previous](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/03_Runtime_Owned_Swapchains/02_external_image_negotiation.html) \| [Next](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/03_Runtime_Owned_Swapchains/04_memory_ownership_lifecycle.html)
