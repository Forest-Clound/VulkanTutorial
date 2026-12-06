<!--
captured with html_to_md.py
title: On-GPU Inference with Cooperative Matrices
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 3212 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# On-GPU Inference with Cooperative Matrices

Neural networks rely on heavy matrix multiplication. To process sensor data at spatial frequencies, we use **Cooperative Matrices** (detailed in our Advanced Compute series) to tap into the GPU’s dedicated ML hardware.

## Ecosystem Perspective {#_ecosystem_perspective}

This chapter falls under the category: **Beyond the OpenXR Standard**.

Standard OpenXR runtimes perform sensor ingestion but do not mandate how that data is processed. You use Vulkan’s Cooperative Matrix extensions to implement high-speed ML inference on-GPU, enabling predictive filtering and object recognition that the standard OpenXR frame loop does not natively coordinate.

## The Concept: Specialized ML Hardware {#_the_concept_specialized_ml_hardware}

Neural networks rely on heavy matrix multiplication. Standard compute shaders are excellent for general-purpose tasks, but for ML, we use **Cooperative Matrices** (detailed in our Advanced Compute series). This allows a whole **Subgroup** (32 or 64 threads) to work as a single unit to multiply large matrix tiles in one operation, bypassing traditional cache levels for maximum throughput:

```cpp
// Enabling cooperative matrix features using designated initializers
vk::PhysicalDeviceCooperativeMatrixFeaturesKHR coopMatrixFeatures{
    .cooperativeMatrix = VK_TRUE
};

vk::DeviceCreateInfo deviceCreateInfo{
    .pNext = &coMatrixFeatures
};
```

In Slang, we use the `cooperative_matrix` type to tap into dedicated hardware:

```slang
// Using Slang's Matrix fragments for cooperative ML inference
[shader("compute")]
[numthreads(32, 1, 1)]
void performHandRefinement() {
    cooperative_matrix<float16_t, id_Subgroup, 16, 16> input;
    cooperative_matrix<float16_t, id_Subgroup, 16, 16> weights;

    input.load(rawJointBuffer, jointOffset);
    weights.load(weightBuffer, weightOffset);

    // High-speed Matrix-Multiply-Accumulate (MMA)
    auto result = mul(input, weights);

    result.store(refinedPoseBuffer, poseOffset);
}
```

## Advanced: Predictive Gaze and Multi-GPU Inference {#_advanced_predictive_gaze_and_multi_gpu_inference}

Vulkan allows us to push ML performance beyond standard ingestion:

- **Predictive Gaze Smoothing**: Using **Cooperative Matrix** and **Subgroup Operations**, you can run a small neural network directly in your frame loop to predict the user’s future gaze point based on recent OpenXR telemetry, faster than the extension can report.
- **Multi-GPU Inference**: You can use Vulkan’s **Device Groups** to distribute ML inference workloads (like object recognition) across multiple GPUs, aggregating results before the OpenXR composition pass.

## Why On-GPU? Latency and Power {#_why_on_gpu_latency_and_power}

Performing ML inference on the GPU is critical for spatial computing: 1. **Latency**: Sending sensor data to the CPU for ML processing causes visible lag, breaking the feeling of **Presence**. 2. **Power Efficiency**: Matrix accelerators are significantly more energy-efficient than general-purpose ALUs. For mobile headsets, this reduces thermal throttling.

!!! tip

    For more information on cooperative matrices and ML inference, consult the official [Vulkan Specification](https://registry.khronos.org/vulkan/specs/1.3-extensions/html/vkspec.html#VK_KHR_cooperative_matrix), the [Vulkan Guide](https://docs.vulkan.org/guide/latest/index.html), and our [main tutorial series](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/17_ML_Inference_Spatial/00_introduction.adoc).

[Previous](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/17_ML_Inference_Spatial/01_introduction.html) \| [Next](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/17_ML_Inference_Spatial/03_refining_spatial_data.html)
