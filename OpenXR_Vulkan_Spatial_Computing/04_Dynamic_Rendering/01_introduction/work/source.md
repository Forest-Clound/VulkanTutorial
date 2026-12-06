<!--
captured with html_to_md.py
title: Dynamic Rendering for Spatial Views
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 1783 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# Dynamic Rendering for Spatial Views

In our journey to integrate OpenXR with Vulkan 1.3, we have established a robust handshake and learned how to manage images that are actually owned by the XR runtime. However, having the images is only half the battle. We now need to render our stereo views into them. In our previous engine building series, we adopted **Dynamic Rendering** (via `VK_KHR_dynamic_rendering`) as our primary rendering path. Now, we’ll see why that decision was so critical for spatial computing.

## Why Leverage Dynamic Rendering for XR? {#_why_leverage_dynamic_rendering_for_xr}

For spatial computing, the dynamic rendering system we’ve already built offers three major advantages that a legacy render pass pipeline would struggle with:

1. **Reduced Submission Latency**: Since we’ve already bypassed the need for complex render pass and framebuffer objects, we can more quickly translate our view matrices (which we’ll predict in the next chapter) into command buffer submissions.
2. **Adaptive Viewports**: XR headsets often use asymmetric projections and non-parallel views. Our dynamic rendering path makes it trivial to reconfigure viewport and scissor states for each eye without needing to match them to a predefined static structure.
3. **Multiview Integration**: When we move to `VK_KHR_multiview` for single-pass stereo rendering, our existing dynamic rendering logic integrates seamlessly, allowing us to specify a `viewMask` directly in our `vk::RenderingInfo`.

In this chapter, we will apply our engine’s rendering logic to the unique requirements of spatial displays. We’ll start by looking at how to bind our XR swapchain images directly to our rendering session and then move on to managing the complex viewports required by modern headsets.

[Previous](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/03_Runtime_Owned_Swapchains/05_incorporating_into_the_engine.html) \| [Next](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/04_Dynamic_Rendering/02_rendering_to_spatial_swapchains.html)
