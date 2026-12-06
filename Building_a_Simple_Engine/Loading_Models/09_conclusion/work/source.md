<!--
captured with html_to_md.py
title: Loading Models: Conclusion
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 1279 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# Loading Models: Conclusion

## Conclusion {#_conclusion}

In this chapter, we’ve completed our simple engine by integrating model loading capabilities with the architecture and camera systems developed in the previous chapters. Building upon our knowledge of glTF from the [main tutorial](https://docs.vulkan.org/tutorial/latest/15_GLTF_KTX2_Migration.html), we’ve implemented:

1. A hierarchical scene graph for organizing 3D objects
2. Support for glTF animations
3. A PBR material system that leverages glTF’s material properties
4. Multi-object rendering with individual transformations

This approach demonstrates how the concepts learned throughout this tutorial series can be structured into a more reusable and extensible engine architecture. By combining the engine architecture principles, camera transformation systems, and now model loading capabilities, we’ve created a foundation that you can build upon for your own projects.

As you continue to develop your engine, consider exploring these advanced topics:

1. A more sophisticated material system
2. Advanced lighting techniques
3. Post-processing effects
4. Physics integration
5. Audio systems

The code for this chapter can be found in the `simple_engine/20_loading_models.cpp` file.

[C++ code](https://docs.vulkan.org/tutorial/latest/_attachments/simple_engine/20_loading_models.cpp)

[Previous: Updating Animations](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/Loading_Models/08_animations.html) \| [Next: Subsystems](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/Subsystems/01_introduction.html) \| [Back to Building a Simple Engine](https://docs.vulkan.org/tutorial/latest/00_Introduction.html)
