<!--
captured with html_to_md.py
title: Managing Concurrent Frames: Rebuilding the Main Loop
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 4755 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# Managing Concurrent Frames: Rebuilding the Main Loop

## The Goal: Overlap Without Chaos {#_the_goal_overlap_without_chaos}

The purpose of a frame-in-flight system is simple: keep the GPU busy while the CPU prepares future frames. The trick is doing that without corrupting data or introducing unbounded latency. With timeline semaphores, we can express this cleanly using a single, monotonic value that represents "frame N is complete."

## A Practical Structure {#_a_practical_structure}

We’ll use a ring of per-frame data (command buffers, descriptor sets, transient buffers). Each frame has an associated timeline value that marks when it’s safe to reuse those resources.

```cpp
struct FrameContext {
    vk::raii::CommandPool   pool{nullptr};
    vk::raii::CommandBuffer cmd{nullptr};
    vk::raii::Fence         fence{nullptr}; // optional if you only use timeline waits on CPU
    uint64_t                retireValue = 0; // timeline value when this frame finishes
};

std::array<FrameContext, MaxFramesInFlight> frames;

vk::raii::Semaphore timeline = createTimelineSemaphore(device, /*initial=*/0);
uint64_t nextSubmitValue = 1; // monotonically increasing
```

## The Main Loop With Timeline Gating {#_the_main_loop_with_timeline_gating}

On each frame, choose the next `FrameContext` in the ring. Before you touch any of its resources, make sure the global timeline has advanced beyond the value at which those resources were last used.

```cpp
FrameContext& fc = frames[currentFrameIndex];

// Wait until GPU has reached the value when this frame's resources were last retired
if (fc.retireValue != 0) {
    auto waitInfo = vk::SemaphoreWaitInfo{
        .semaphoreCount = 1,
        .pSemaphores    = &(*timeline),
        .pValues        = &fc.retireValue
    };
    device.waitSemaphores(waitInfo, /*timeoutNs=*/UINT64_C(1'000'000'000)); // 1s timeout
}

// Record & submit this frame
recordCommands(fc.cmd /*, ... */);

// Define the value that represents "this frame complete"
const uint64_t frameComplete = nextSubmitValue++;

vk::SemaphoreSubmitInfo signalInfo{
    .semaphore = *timeline,
    .value     = frameComplete,
    .stageMask = vk::PipelineStageFlagBits2::eAllCommands
};

vk::CommandBufferSubmitInfo cmdInfo{ .commandBuffer = *fc.cmd };

vk::SubmitInfo2 submit{
    .commandBufferInfoCount  = 1,
    .pCommandBufferInfos     = &cmdInfo,
    .signalSemaphoreInfoCount= 1,
    .pSignalSemaphoreInfos   = &signalInfo
};

graphicsQueue.submit2(submit);

// Tag this frame's resources with the value at which they're safe to reuse
fc.retireValue = frameComplete;
```

## CPU Throttle Without Fences {#_cpu_throttle_without_fences}

To limit latency (e.g., only 2–3 frames in flight), wait for the value that corresponds to "the oldest in-flight frame has finished" before starting a new one. No per-frame fences necessary.

```cpp
const uint64_t minAllowedValue = frameCompleteValueFor(currentFrameIndex - (MaxFramesInFlight - 1));
if (minAllowedValue) {
    auto waitInfo = vk::SemaphoreWaitInfo{
        .semaphoreCount = 1,
        .pSemaphores    = &(*timeline),
        .pValues        = &minAllowedValue
    };
    device.waitSemaphores(waitInfo, UINT64_MAX);
}
```

This approach centralizes flow control around a single, debuggable counter. In the next section, we’ll use the same counter to make precise, low-overhead decisions about resource destruction and reuse.

## How to implement this in Simple Engine {#_how_to_implement_this_in_simple_engine}

To implement this in `Simple Engine`, we will refactor the `Renderer::Render` method. Currently, it relies on `inFlightFences[currentFrame]` to stall the CPU. We will replace this with a single `Renderer::frameTimeline` semaphore.

The new logic will look like this:

1. **Calculate Retire Value**: Instead of `waitForFences`, we will calculate the `retireValue` for the current frame slot. This is simply the timeline value assigned to this slot the last time it was submitted (e.g., `frameTimelineValue[currentFrame]`).
2. **Wait on Timeline**: We’ll call `device.waitSemaphores` to wait for that `retireValue`. This ensures the GPU is finished with the resources (command buffers, descriptor sets) associated with this frame slot.
3. **Submit with Signal**: When we call `queue.submit2`, we’ll include a `vk::SemaphoreSubmitInfo` that signals our `frameTimeline` with a new, incremented value.
4. **Update Frame Slot**: We’ll store this new signal value in `frameTimelineValue[currentFrame]` so we can wait for it the next time this slot comes around in the ring.

This refactor will allow us to remove the `inFlightFences` array entirely, simplifying our resource management and making it easier to integrate other asynchronous systems into the same "Master Clock."

## Navigation {#_navigation}

Previous: [Introduction](https://docs.vulkan.org/tutorial/latest/Synchronization/Frame_in_Flight/01_introduction.html) \| Next: [Resource Lifetimes](https://docs.vulkan.org/tutorial/latest/Synchronization/Frame_in_Flight/03_resource_lifetimes.html)
