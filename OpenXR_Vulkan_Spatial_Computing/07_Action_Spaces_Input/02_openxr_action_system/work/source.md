<!--
captured with html_to_md.py
title: The OpenXR Action System
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 4206 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# The OpenXR Action System

The OpenXR input system is built around three core concepts: **Action Sets**, **Actions**, and **Interaction Profiles**. By separating our engine’s logic from the physical hardware, we ensure that our application remains robust across a vast ecosystem of controllers.

## Ecosystem Perspective {#_ecosystem_perspective}

This chapter falls under the category: **Using Vulkan with an OpenXR Runtime**.

Defining input through an action-based system is a mandatory architectural pattern in OpenXR. You must use these abstractions to ensure your application can run on the wide variety of controllers supported by the OpenXR ecosystem.

## The Hardware Abstraction Layer: Thinking in Actions {#_the_hardware_abstraction_layer_thinking_in_actions}

In a legacy input system, you might write code like `if (buttonA.isPressed()) { jump(); }`. This is a fragile approach in XR, where hardware varies wildly. OpenXR uses an **Action-Based** model. Instead of looking for buttons, your engine defines what the user can **do**:

1. **Define the Action**: "I need an action called 'Jump'."
2. **Assign the Type**: Is it a boolean (on/off), a float (analog trigger), or a pose (hand position)?
3. **Suggest the Binding**: The XR runtime handles the translation at the last possible second, giving your engine a unified stream of events.

While the runtime acts as a translation layer—resolving paths like `/user/hand/right/input/grip/pose` to physical sensors—your engine remains focused on intent.

## 1. Action Sets: Contextual Input {#_1_action_sets_contextual_input}

An **Action Set** is a container for related actions. This allows you to enable or disable groups of inputs based on what the user is doing (e.g., "Gameplay" vs. "Menu").

```cpp
// 1. Create an Action Set using designated initializers
XrActionSetCreateInfo actionSetInfo{
    .type = XR_TYPE_ACTION_SET_CREATE_INFO,
    .actionSetName = "gameplay",
    .localizedActionSetName = "Main Gameplay",
    .priority = 0
};
XrActionSet gameplayActionSet;
xrCreateActionSet(instance, &actionSetInfo, &gameplayActionSet);
```

## 2. Actions: Defining Intent {#_2_actions_defining_intent}

Within an action set, we define our individual **Actions**.

```cpp
// 2. Create a Pose Action for hand tracking
XrActionCreateInfo actionInfo{
    .type = XR_TYPE_ACTION_CREATE_INFO,
    .actionName = "hand_pose",
    .actionType = XR_ACTION_TYPE_POSE_INPUT,
    .localizedActionName = "Hand Pose"
};
XrAction handPoseAction;
xrCreateAction(gameplayActionSet, &actionInfo, &handPoseAction);
```

## 3. Interaction Profiles: Suggesting the Map {#_3_interaction_profiles_suggesting_the_map}

Finally, we provide "Suggested Bindings" for known controller types.

```cpp
// 3. Map the action to a specific controller path using designated initializers
std::vector<XrActionSuggestedBinding> bindings = {
    { .action = handPoseAction, .binding = xrPathToString(instance, "/user/hand/right/input/grip/pose") }
};

XrInteractionProfileSuggestedBinding profileBinding{
    .type = XR_TYPE_INTERACTION_PROFILE_SUGGESTED_BINDING,
    .interactionProfile = xrPathToString(instance, "/interaction_profiles/oculus/touch_controller"),
    .countSuggestedBindings = static_cast<uint32_t>(bindings.size()),
    .suggestedBindings = bindings.data()
};
xrSuggestInteractionProfileBindings(instance, &profileBinding);
```

## Advanced: GPU-Based Input Filtering and Haptic Synthesis {#_advanced_gpu_based_input_filtering_and_haptic_synthesis}

Vulkan allows you to implement complex input logic that the OpenXR standard does not natively provide:

- **GPU-Based Input Filtering**: You can use Vulkan’s **Compute Shaders** to process high-frequency pose data streams from OpenXR, performing real-time signal analysis (like noise reduction or gesture intent prediction) directly on the GPU for maximum responsiveness.
- **Physics-Driven Haptics**: While OpenXR haptics are simple vibration commands, you can use Vulkan’s **Storage Buffers** to generate complex, physics-driven haptic waveforms in your shaders and stream them to the runtime, creating a tighter link between visual effects and physical feedback.

!!! tip

    For more details, consult the official [OpenXR Specification](https://registry.khronos.org/OpenXR/specs/1.1/html/xpspec.html#input), the [Vulkan Guide](https://docs.vulkan.org/guide/latest/index.html), and our [main tutorial series](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/07_Action_Spaces_Input/00_introduction.adoc).

[Previous](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/07_Action_Spaces_Input/01_introduction.html) \| [Next](https://docs.vulkan.org/tutorial/latest/OpenXR_Vulkan_Spatial_Computing/07_Action_Spaces_Input/03_space_manifolds.html)
