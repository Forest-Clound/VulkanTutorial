<!--
captured with html_to_md.py
title: Conclusion
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 6753 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# Conclusion

## 1. Conclusion {#_conclusion}

Congratulations on completing the Core Vulkan tutorial series! You’ve built a solid foundation in Vulkan development that will serve you well in your graphics programming journey.

### 1.1. What You’ve Learned {#_what_youve_learned}

Throughout this tutorial series, you’ve gained knowledge and practical experience in:

1. **Vulkan Fundamentals** - Understanding the core concepts of Vulkan, its architecture, and how it differs from other graphics APIs.
2. **Setting Up a Vulkan Application** - Creating instances, selecting physical devices, creating logical devices, and establishing the rendering pipeline.
3. **Drawing Operations** - Rendering triangles, working with vertex buffers, and understanding the Vulkan rendering process.
4. **Advanced Rendering Techniques** - Implementing depth buffering, texture mapping, mipmaps, and multisampling.
5. **Asset Management** - Loading 3D models and textures for use in your Vulkan applications.
6. **Performance Optimization** - Using compute shaders and multithreading to improve application performance.
7. **Ecosystem Integration** - Working with utilities, ensuring compatibility, and understanding Vulkan profiles.
8. **Platform-Specific Development** - Adapting your Vulkan application for Android.
9. **Modern Graphics Techniques** - Migrating to glTF and KTX2 formats for improved asset management.

### 1.2. Where to Go From Here {#_where_to_go_from_here}

This tutorial series has provided you with the essential tools for more advanced Vulkan development. With these fundamentals mastered, you’re now ready to explore more complex topics and build more sophisticated applications.

1. [**Building a Simple Game Engine**](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/introduction.html) - Ready to take your Vulkan skills to the next level? This tutorial series will teach you how to structure your Vulkan code into a reusable and maintainable engine architecture. You’ll learn engine architecture and design patterns, scene management with hierarchical object systems, camera systems and controls, efficient resource and memory management, Entity Component System (ECS) patterns, render system abstraction, input handling, and robust game loop design with proper timing. The series also covers essential math and rendering concepts needed for advanced techniques like Forward+ rendering with tiled lighting, shadow mapping techniques, HRTF spatial audio integration, GPU-accelerated physics simulation using compute shaders, and Ray Query for hybrid rendering effects. This series builds upon the fundamentals you’ve learned here to help you create more structured and reusable rendering solutions, and assumes you’ve completed all the chapters in this Core Vulkan series.
2. [**AI-Assisted Vulkan Development**](https://docs.vulkan.org/tutorial/latest/AI_Assisted_Vulkan/introduction.adoc) - A practical look at using AI tools in a Vulkan workflow. This series covers cloud and local LLMs, MCP-based agent tooling, and multimodal vision models, and where each one is and isn’t a good fit for Vulkan work. You’ll set up an AI-assisted environment with Ollama and MCP servers, pick models suited to graphics programming, cut down on boilerplate, and use vision models to help diagnose visual bugs from screenshots. The series ends with a capstone project where you use these tools to build, implement, and debug a custom post-process effect. It’s aimed at developers who want a clearer, less hyped picture of what AI tooling can realistically do for a Vulkan codebase.

The repository also contains dedicated tutorials on other advanced topics. See the [advanced topics list](https://docs.vulkan.org/tutorial/latest/00_Introduction.html#_advanced_topics) in the introduction for ray tracing, opacity micromaps, advanced compute, synchronization, advanced glTF, machine learning inference, OpenXR, and more.

Future, planned tutorials will guide you through implementing more sophisticated rendering techniques and architectures.

Remember that Vulkan development is a continuous learning process. The graphics programming landscape is constantly evolving, and there’s always more to learn and explore.

### 1.3. Keep Learning with Samples and Talks {#_keep_learning_with_samples_and_talks}

Reading other people’s working Vulkan code is one of the best ways to build on what you’ve learned here, and there are several good places to find it:

- The [Khronos Vulkan Samples](https://github.com/KhronosGroup/Vulkan-Samples) are maintained by Khronos and demonstrate individual Vulkan features and best practices, from extensions such as dynamic rendering and synchronization2 to performance topics. Their documentation lives at [docs.vulkan.org/samples](https://docs.vulkan.org/samples/latest/).
- Sascha Willems' [Vulkan C++ examples](https://github.com/SaschaWillems/Vulkan) are a large collection of small, self-contained programs covering rendering techniques, compute, ray tracing, and more. They are a good place to see how a single feature is wired up without the surrounding engine code.
- [Vulkanised](https://www.vulkan.org/events), the annual Vulkan developer conference, publishes recordings and slides of its talks. If you are looking for something approachable, start with the introductory and getting-started sessions before moving on to the deep dives on drivers, tooling, and new extensions.
- The [Learning Vulkan](https://www.vulkan.org/learn) page on vulkan.org collects further guides, tutorials, and videos from the wider community.

If you want to strengthen the general graphics knowledge that this tutorial assumes, the books and tutorials listed in the [introduction](https://docs.vulkan.org/tutorial/latest/00_Introduction.html) are worth revisiting. Ray Tracing in One Weekend and the Physically Based Rendering book both explain concepts that map directly onto the ray tracing and lighting chapters of the advanced tutorials.

### 1.4. Community Resources and Getting Help {#_community_resources_and_getting_help}

As you continue your Vulkan journey, you may encounter challenges or have questions. Fortunately, there are several active communities where you can get help:

1. **Khronos Slack** - Join the official Khronos Group Slack workspace and the #vulkan channel for direct interaction with Vulkan developers and experts. You can get an invitation at [khr.io/slack](https://khr.io/slack).
2. **Vulkan Discord** - The community-run Vulkan Discord server is a great place for real-time discussions, troubleshooting, and connecting with other Vulkan developers. Join at [discord.gg/vulkan](https://discord.gg/vulkan).
3. **Reddit** - The r/vulkan subreddit ([reddit.com/r/vulkan](https://www.reddit.com/r/vulkan/)) is an active community for sharing news, asking questions, and discussing Vulkan development.
4. **Stack Overflow** - For specific programming questions, use the [vulkan](https://stackoverflow.com/questions/tagged/vulkan) tag on Stack Overflow.
5. **Vulkan Specification** - When in doubt, refer to the official [Vulkan Specification](https://docs.vulkan.org/spec/latest/) for authoritative information.

Don’t hesitate to reach out to these communities - they’re filled with developers who are passionate about Vulkan and eager to help others succeed.

Thank you for following along with this tutorial series. You’ve taken a big first step in a long journey.

[Previous: Multithreading](https://docs.vulkan.org/tutorial/latest/17_Multithreading.html) \| [Next: Building a Simple Engine](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/introduction.html)
