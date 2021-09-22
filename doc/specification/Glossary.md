# Glossary

## Associative store
A [Store](#store) which saves and is addressed by a hyperdimensional vector. Important implementations are the [Autoassociative store](#auto-associative-store) and the [Heteroassociative store](#heteroassociative-store).
When queried, returns the entry most [similar](#similar-vector) to the query vector.

## Autoassociative store
An [Associative store](#associative-store), where the address vector and the data vector are identical.

## Bind
[HDC](#hdc)-Operation, which takes two vectors as input, and creates a vector which is [dissimilar](#dissimilar-vector) to both input vectors. This operation can be extended to more than two input vectors by nesting bind operations. A typical implementation of this operation is element wise multiplication.

## Bundle
[HDC](#hdc)-Operation, which takes a list of vectors as input, and creates a vector which is [similar](#similar-vector) to all its input vectors. A typical implementation of this operation is element wise addition

## Configuration
A configuration is a set of configuration properties, which define how a [Pipeline](#meta-pipeline) is executed. A configuration can have sub-configurations.

## Connection
A connection between a [Property](#property) of an [Input-Adapter](#input-adapter) and an [Output-Adapter](#output-adapter). If the output is of the type list, a [Dynamic split connection](#dynamic-split-connection) can be used. If the output property is on a node which was split, a [Dynamic merge connection](#dynamic-merge-connection) can be used

## Detailed-pipeline
A pipeline consisting of [nodes](#node), which performs [HDC](#hdc)-Computing. [Pipeline-constraints](#pipeline-constraints) guarantee that the pipeline is valid. During execution, the detailed pipeline handles parallelization on a machine or a cluster of machines.

## Dissimilar vector
Two hyperdimensional vectors are dissimilar, if the angle between them is approximately 90° degrees.

## DSL
A domain specific language used to perform HDC computing using a [VSA](#vsa). The VSA checks the DSL function for integrity, and then passes all supported parts to the [VSA-Implementation](#vsa-implementation) to execute the function efficiently. DSL function include [HDC](#hdc)-specific functions like [Bundle](#bundle), [Bind](#bind), and [Permutate](#permutate), but also general functional programming concepts like output piping and loops. Supported data types are hyperdimensional vectors (both normalized and unnormalized), ints, floats, booleans, arrays of any supported type and tuples of any supported types. For details, please have a look at the DSL-specification (TODO link)

## DSL header
Type that the specifically created DSL function specifies as an input type. Correctness is checked using this type.

## Dynamic merge connection
A special kind of [Connection](#connection). If the [Node](#node) providing the Output [Property](#property) is represented during runtime by multiple [Tasks](#task), a dynamic merge connection can be used to merge the outputs together. The Input Property therefore must be of the type list of the type of the Output Property.

## Dynamic split connection
A special kind of [Connection](#connection). If the type of the output [property](#property) is a list, the output can be split dynamically, meaning that for each entry of the list, a new [Task](#task) is created during execution. The [Pipeline-constraints](#pipeline-constraints) require that a dynamic split is merged, this can be done by a [Dynamic merge connection](#dynamic-merge-connection)

## Frontend
Also known as [Web Frontend](#web-frontend). The user can execute [Pipelines](#pipeline), and display diagrams based on the pipeline results.

## General store
A generic [Store](#store), which is addressed by a vector, but can save any kind of valid [DSL](#dsl) data-type. When queried, returns the entry most [similar](#similar-vector) to the query vector.

## HDC
Hyperdimensional computing is a novel brain-inspired computation approach, which operates on hyperdimensional vectors.

## Heteroassociative store
An [Associative store](#associative-store), where the address vector and content vector can, but may not be different.

## Input-Adapter
The adapter of a [Node](#node) which defines the input of the node. It has a list of [Properties](#property), which can/must be provided. 

## Meta-node
A Meta-node is a part of the [Meta-pipeline](#meta-pipeline). It consists of a self-contained [Detailed pipeline](#detailed-pipeline), and is defined by an [Input](#input-adapter)- and [Output-Adapter](#output-adapter)

## Meta-Pipeline
A pipeline which can be executed on a specific [Configuration](#configuration) to perform Hyperdimensional computing. The result of a pipeline execution is a dataframe with all profiling results. The Meta-Pipeline consists of [Meta-nodes](#meta-node)

## Node
A node is a part of the [Detailed-pipeline](#detailed-pipeline). It has defined input- and output data, is configurable. It defines which [Task](#task) is created during runtime to execute the Node. It has a single [Output-Adapter](#output-adapter), which can be used to pipe the output into other nodes, and one or more [Input-Adapters](#input-adapter), which can be used to pipe input into the node, one of the input adapters is the [Primary Input-Adapter](#primary-input-adapter), all other input adapters are [Secondary Input-Adaptes](#secondary-input-adapter).

## Output-Adapter
The adapter of a [node](#node) which defines the output of the node. It has a list of [Properties](#property), which can be piped into [Input-Adapters](#input-adapter) using [Connections](#connection). 

## Permutate
[HDC](#hdc)-Operation which takes a vector as input, and permutates this vector. The resulting vector is [dissimilar](#dissimilar-vector) to the input vector

## Pipeline
See [Meta-Pipeline](#meta-pipeline)

## Pipeline-constraints
A set of rules, which guarantee that a guarantee that a [Detailed-Pipeline](#detailed-pipeline) is valid. They guarantee, that a single input- and output-node exist, the output is available in all cases, all input for a node is provided, and that for each [Property](#property) only one input is provided in all possible cases. For more details see the Pipeline-constraints document (TODO link)

## Primary Input-Adapter
A special kind of [Input-Adapter](#input-adapter). It is the first Input-Adapter encountered when analyzing the pipeline. It cannot be used for cycles in the pipeline.

## Property
A property on an [Input](#input-adapter)- or [Output-Adapter](#output-adapter). Consits of a name and data type. Properties on Input-Adapters are called Input Properties, Properties on Output-Adapters are called Output-Properties

## Secondary Input-Adapter
A special kind of [Input-Adapter](#input-adapter). Any non-[Primary Input-Adapter](#primary-input-adapter) is a secondary input adapter. As it was discovered after during analyzing the pipeline, it is automatically used in a cycle.

## Select
A case, which depends on an Output-[Property](#property). Can be used by [Select Output Properties](#select-output-property), to create properties which are only available in a specific case. The select must always be closed, meaning that there must always be an else-case

## Select Output Property
A special kind of [Property](#property) on an output adapter. This property is only available in a specific [Select-case](#select)

## Similar vector
Two hyperdimensional vectors are similar, if they face in roughly the same direction. 

## Store
A stores is a [VSA-Plugin](#vsa-plugin) which can be used to save hyperdimensional vectors for later usage. The most important types are the [General Store](#general-store), and the [Associative Stores](#associative-store), however the user can also implement custom stores via the VSA-Plugin functionality.

## Task
A task is the runtime version of a [Node](#node). Due to loops and dynamic splits, multiple tasks can exist for a single Node. However, due to [Select](#select), there also might be no task for a specific Node.

## VSA
The Vector Symbolic Architecture defines the vector datatype and the [HDC](#hdc) operations [Bundle](#bundle), [Bind](#bind), and [Permutate](#permutate). Uses a [VSA-Implementation](#vsa-implementation) to provide these operations and all other [DSL](#dsl)-functions. DSL-functions that are not provided by the VSA-Implementation are executed via python replacement functions.

## VSA-Implementation
The internal implementation of a [VSA](#vsa). Must implement the basic VSA operations like [Bundle](#bundle), [Bind](#bind), and [Permutate](#permutate). Also defines how vectors are stored internally, and handles memory management for vectors. The implementation can define which [DSL-functions](#dsl) it supports. Typically uses a low-level programming language like C++, frameworks which are written in low-level programming language, or specialized Hardware like Graphics cards to improve performance. 

## VSA-Plugin
A plugin for a [VSA](#vsa). This should be used, to provide DSL functions, which are state-dependent (for example writing a vector from a [Store](#store), which depends on the store itself). The user can provide multiple implementations via a registry, and force the usage of a specific implementation. Additionally, the [VSA-Implementation](#vsa-implementation) can provide a default implementation which integrates better into the low-level implementation and therefore results in improved efficiency.

## Web Frontend
See [Frontend](#frontend)