<!--
captured with html_to_md.py
title: Hardware Alignment
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 5320 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# Hardware Alignment

In many modern computing environments, especially high-end gaming desktops, it is common to have multiple GPUs—such as an integrated GPU on the processor and a dedicated high-performance card. For spatial computing, it is absolutely critical that both our application and the OpenXR runtime are using the exact same physical hardware.

## Ecosystem Perspective {#_ecosystem_perspective}

This chapter falls under the category: **Using Vulkan with an OpenXR Runtime**.

Aligning your Vulkan physical device with the XR runtime’s preferred hardware is a mandatory step to ensure high-performance resource sharing. Critically, this is not a negotiation: the OpenXR runtime **enforces** which GPU you must use, and it hands you that exact device directly. There is no matching or searching to do.

## The "PCIe Tax": Why Alignment is Mandatory {#_the_pcie_tax_why_alignment_is_mandatory}

To understand why we care about hardware alignment, we must consider the cost of data movement. The PCIe bus is the highway between your CPU, system RAM, and your GPUs. While it is very fast, it is still orders of magnitude slower than the internal memory bus of a modern GPU (VRAM).

- **Display Discovery**: The runtime has negotiated with the operating system (e.g., via DXGI on Windows) to identify which physical GPU is electrically connected to the headset’s display.
- **Avoiding Cross-GPU Copies**: If our engine renders a frame on GPU A, but the headset is connected to GPU B, the OS would be forced to copy that image across the **PCIe** bus. This adds several milliseconds of latency—potentially half of your frame budget for a 90Hz headset.
- **Internal VRAM Efficiency**: Moving an image within the same GPU is almost instantaneous. By pinning the application to the same GPU, the runtime ensures your frames stay within high-speed VRAM at all times.

Because getting this wrong silently costs performance (or breaks resource sharing outright), OpenXR does not leave device selection up to the application at all—it tells you exactly which `VkPhysicalDevice` to use.

## Querying the XR Device {#_querying_the_xr_device}

Once we have initialized our `xr::Instance`, we can query the specific `VkPhysicalDevice` that the runtime requires us to use. We do this by calling `xrGetVulkanGraphicsDevice2KHR` (or the older `xrGetVulkanGraphicsDeviceKHR`).

```cpp
VkPhysicalDevice xrRequiredDevice;

XrVulkanGraphicsDeviceGetInfoKHR getInfo{XR_TYPE_VULKAN_GRAPHICS_DEVICE_GET_INFO_KHR};
getInfo.systemId = systemId;
getInfo.vulkanInstance = instance;

xrGetVulkanGraphicsDevice2KHR(xrInstance, &getInfo, &xrRequiredDevice);
```

This handle is the answer. The runtime has already resolved display topology, driver adapter enumeration, and cross-process sharing requirements on your behalf—that is precisely what this call is for. Your job is simply to use `xrRequiredDevice` as your `VkPhysicalDevice`, not to re-derive it by some other means.

## Using the Handle Directly {#_using_the_handle_directly}

In the `vulkan-hpp` RAII world, you don’t need to enumerate physical devices at all in XR mode—you already have the handle the runtime requires. Wrap it directly:

```cpp
// The runtime enforces this choice; we don't search for it, we're told it.
vk::PhysicalDevice requiredDevice(xrRequiredDevice);
```

If you still want a `vk::raii::PhysicalDevice` (for example, to reuse suitability-checking code that expects one), find the matching entry by comparing the raw handle—not any derived identifier:

```cpp
for (auto& physicalDevice : instance.enumeratePhysicalDevices()) {
    if (*physicalDevice == requiredDevice) {
        return physicalDevice;
    }
}
```

This is a simple handle comparison, not a hardware "fingerprint" match—the runtime already told us which device this is.

## Cross-Process Memory Visibility {#_cross_process_memory_visibility}

Using the runtime-provided device is the foundation of **Cross-Process Memory Visibility**. Because the XR runtime usually lives in a separate process from our engine, the images we render must be shared across process boundaries.

By using the exact `VkPhysicalDevice` the runtime requires, we guarantee that the "Wait-Acquire-Release" cycle can happen entirely on-device, without expensive CPU-side synchronization or system memory copies.

## Advanced: Multi-GPU Load Balancing and Device Groups {#_advanced_multi_gpu_load_balancing_and_device_groups}

While an OpenXR session is typically tied to the single GPU connected to the display, Vulkan allows us to go further:

- **Vulkan Device Groups**: You can use `VK_KHR_device_group` to treat multiple GPUs as a single logical device. This allows you to use a secondary GPU for heavy compute tasks (like physics or scene decomposition) and aggregate the results on the primary GPU before handing the final frame to the XR compositor.
- **Handling Hardware Changes**: If the hardware configuration changes (e.g., an external GPU is disconnected), you can use Vulkan’s hardware abstraction to detect these changes and prompt the user for a clean engine restart. On restart, simply re-query `xrGetVulkanGraphicsDevice2KHR`—the runtime will hand you whatever device is now correct.

!!! tip

    For more information on hardware alignment, check out the official [OpenXR Specification on xrGetVulkanGraphicsDevice2KHR](https://registry.khronos.org/OpenXR/specs/1.1/html/xrspec.html#xrGetVulkanGraphicsDevice2KHR), the [Vulkan Guide](https://docs.vulkan.org/guide/latest/index.html), and our [main tutorial series](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/02_OpenXR_Vulkan_Handshake/00_introduction.adoc).

[Previous](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/02_OpenXR_Vulkan_Handshake/02_system_integration.html) \| [Next](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/02_OpenXR_Vulkan_Handshake/04_vulkan_1_3_feature_requirements.html)
