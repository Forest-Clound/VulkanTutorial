<!--
captured with html_to_md.py
title: Building a Simple Engine: Introduction
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 4907 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# Building a Simple Engine: Introduction

## Introduction {#_introduction}

Welcome to the "Building a Simple Engine" tutorial series! This series marks a transition from the foundational Vulkan concepts covered in the previous chapters to a more structured approach focused on building a reusable rendering engine.

### A New Learning Approach {#_a_new_learning_approach}

While the previous tutorial series focused on introducing individual Vulkan concepts step by step, this series takes a different approach:

This series targets readers who have completed the [Vulkan Tutorial](https://docs.vulkan.org/tutorial/latest/00_Introduction.html) and feel comfortable with the fundamentals. We’ll emphasize architectural concepts and design patterns over exhaustive API permutations, so you develop an engine mindset rather than a collection of snippets. Expect to do more independent work: fill in smaller gaps, experiment, and lean on the [Vulkan Guide](https://docs.vulkan.org/guide/latest/), [Samples](https://docs.vulkan.org/samples/latest/), and [Specification](https://docs.vulkan.org/spec/latest/) as primary references. If a topic feels too advanced, revisit the original tutorial and return when ready.

### What to Expect {#_what_to_expect}

The "Building a Simple Engine" series is designed as a starting point for your journey into engine development, not a finishing point. We’ll cover:

1. **Engine Architecture** - How to structure your code for flexibility, maintainability, and extensibility.
2. **Resource Management** - More sophisticated approaches to handling models, textures, and other assets.
3. **Rendering Techniques** - Implementation of modern rendering approaches within an engine framework.
4. **Performance Considerations** - How to design your engine with performance in mind.
5. **Publication Considerations** - How to prepare your application for distribution in a professional environment, including packaging, deployment, and platform-specific considerations.

Throughout this series, we encourage you to experiment, extend the provided examples, and even challenge some of our design decisions. The best way to learn engine development is by doing, and sometimes by making (and learning from) mistakes.

Throughout our engine implementation, we’re using vk::raii dynamic rendering and C20 modules. The vk::raii namespace provides Resource Acquisition Is Initialization (RAII) wrappers for Vulkan objects, which helps with resource management and makes the code cleaner. Dynamic rendering simplifies the rendering process by eliminating the need for explicit render passes and framebuffers. C20 modules improve code organization, compilation times, and encapsulation compared to traditional header files.

### How to Use This Tutorial {#_how_to_use_this_tutorial}

Each chapter builds on the last to assemble a small but capable engine. Read a chapter end‑to‑end first, then implement; pause to internalize the concepts; and don’t hesitate to revisit the original Vulkan tutorial when you need a refresher. Treat the code as a starting point—experiment and extend it with your own features.

Let’s begin our journey into engine development with these chapters:

1. [Engine Architecture](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/Engine_Architecture/01_introduction.html) - How to structure your code for flexibility, maintainability, and extensibility.
2. [Camera Transformations](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/Camera_Transformations/01_introduction.html) - Implementation of camera systems and transformations.
3. [Lighting & Materials](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/Lighting_Materials/01_introduction.html) - Basic lighting models and push constants.
4. [GUI](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/GUI/01_introduction.html) - Implementation of a graphical user interface using Dear ImGui.
5. [Loading Models](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/Loading_Models/01_introduction.html) - More sophisticated approaches to handling models, textures, and other assets.
6. [Subsystems](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/Subsystems/01_introduction.html) - Implementation of Audio and Physics subsystems with Vulkan compute capabilities.
7. [Tooling](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/Tooling/01_introduction.html) - CI/CD, Debugging, Crash minidump, Distribution, and Vulkan extensions for robustness.
8. [Mobile Development](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/Mobile_Development/01_introduction.html) - Adapting the engine for Android/iOS, focusing on performance considerations and mobile-specific Vulkan extensions.
9. [Advanced Topics](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/Advanced_Topics/01_introduction.html) - Short, focused tutorials that extend the Simple Engine with specific features and optimizations.

[Previous: Main Tutorial Conclusion](https://docs.vulkan.org/tutorial/latest/conclusion.html) \| [Next: Engine Architecture](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/Engine_Architecture/01_introduction.html)

### Getting Started with Example Assets {#_getting_started_with_example_assets}

To follow along with the attachments-based Simple Engine examples and scenes, fetch the Bistro assets locally.

![The Bistro scene - a detailed outdoor café environment demonstrating the engine’s rendering capabilities](https://docs.vulkan.org/tutorial/latest/_images/images/MainEntry.png)

- Linux/macOS (default target: attachments/simple_engine/Assets/bistro at repository root):

```bash
$ cd attachments/simple_engine
$ ./fetch_bistro_assets.sh
```

- Windows (default target: attachments\simple_engine\Assets\bistro at repository root):

```
> cd attachments\simple_engine
> fetch_bistro_assets.bat
```

The scripts use SSH ([git@github.com](mailto:git@github.com):gpx1000/bistro.git) and fall back to HTTPS if SSH is unavailable. If Git LFS is installed, large files will be pulled automatically.

Next, take advantage of the install_dependencies_\* scripts to ensure you have all necessary dependencies.

Once assets are available and dependencies are ready, build and run the Simple Engine examples under attachments/simple_engine. See the later chapters for details on scene loading and subsystems referenced by the example code.
