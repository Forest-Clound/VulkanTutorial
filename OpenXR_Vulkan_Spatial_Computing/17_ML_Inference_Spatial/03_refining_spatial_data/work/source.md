<!--
captured with html_to_md.py
title: Refining Spatial Data
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 3606 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# Refining Spatial Data

Environmental meshes ingested from sensors often contain noise and holes. We use ML-driven refinement to turn these raw scans into clean, interactive geometry.

## Ecosystem Perspective {#_ecosystem_perspective}

This chapter falls under the category: **Beyond the OpenXR Standard**.

While OpenXR provides environmental meshes, the standard does not manage the geometric quality or topological integrity of the scan. You use Vulkan’s compute shaders and ray-tracing acceleration structures to implement real-time mesh repair and mirror-aware refinement, providing a level of physical interaction that the standard OpenXR ingestion doesn’t natively coordinate.

## The Concept: Topology Inference {#_the_concept_topology_inference}

Standard mesh smoothing removal noise but cannot fill holes or "guess" missing geometry. **Topology Inference** uses neural networks to predict missing parts of a scene.

1. **Denoising**: Identifying and removing "geometry dust."
2. **Infilling**: Predicting curvature (e.g., a wall behind a plant) to bridge gaps.
3. **Primitive Approximation**: Suggesting low-poly primitives (like a box for a table) to replace complex, noisy meshes.

The runtime handles the LiDAR-to-mesh conversion and temporal smoothing (SLAM), ensuring the refined geometry stays anchored in physical space.

## Implementation: ML-Aided Surface Reconstruction {#_implementation_ml_aided_surface_reconstruction}

In our engine, we use a compute shader to feed raw spatial vertices into our ML model. The model outputs a **Saliency Map**—a probability grid that guides the reconstruction.

```cpp
// Binding the spatial mesh and saliency map using designated initializers
vk::DescriptorBufferInfo meshInfo{
    .buffer = *rawMeshBuffer,
    .offset = 0,
    .range = VK_WHOLE_SIZE
};

vk::WriteDescriptorSet meshWrite{
    .dstSet = *reconstructionSet,
    .dstBinding = 0,
    .descriptorCount = 1,
    .descriptorType = vk::DescriptorType::eStorageBuffer,
    .pBufferInfo = &meshInfo
};
```

In Slang, we use the probability data to "snap" vertices to clean planes or cull artifacts:

```slang
// Using ML results to guide mesh reconstruction in Slang
[shader("compute")]
[numthreads(64, 1, 1)]
void reconstructSurfaces(uint3 dtid : SV_DispatchThreadID) {
    // Query the ML saliency map for this vertex's region
    float surfaceProbability = mlSaliencyMap.Load(dtid.xy);

    if (surfaceProbability > 0.95) {
        // High confidence: Snap to the predicted "clean" plane
        float3 refinedPos = predictCleanSurface(dtid.xyz);
        updateMeshVertex(dtid.x, refinedPos);
    } else if (surfaceProbability < 0.1) {
        // Low confidence: This is likely a sensor artifact (e.g., a mirror reflection)
        degenerateMeshVertex(dtid.x);
    }
}
```

## Advanced: Real-Time Mesh Repair and Mirror Estimation {#_advanced_real_time_mesh_repair_and_mirror_estimation}

Vulkan allows for a level of geometric cleanup beyond standard feeds:

- **Real-Time Mesh Repair**: Using Vulkan’s **Ray Tracing Acceleration Structures**, you can implement real-time mesh decimation and repair on-the-fly, filling holes that the standard OpenXR feed does not manage.
- **Reflective Surface Estimation**: Sensor-based meshes often fail on mirrors or glass. You can use Vulkan **Ray Tracing** to identify potential reflective surfaces by tracing rays against the scanned room and adjusting the OpenXR geometry to account for windows.

!!! tip

    For more information on scene understanding and mesh refinement, consult the official [XR_EXT_scene_understanding Specification](https://registry.khronos.org/OpenXR/specs/1.1/html/xpspec.html#XR_EXT_scene_understanding), the [Vulkan Guide](https://docs.vulkan.org/guide/latest/index.html), and our [main tutorial series](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/17_ML_Inference_Spatial/00_introduction.adoc).

[Previous](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/17_ML_Inference_Spatial/02_on_gpu_inference.html) \| [Next](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/17_ML_Inference_Spatial/04_incorporating_into_the_engine.html)
