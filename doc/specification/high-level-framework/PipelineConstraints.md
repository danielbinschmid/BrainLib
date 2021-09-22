# Integrity constrains for pipeline graphs

## Glossary
- Task: a node in the graph, executes a function with a defined input and output, has input- and output adapters
- Input adapter: Adapter connected to a task which handles the input of the function
- Output adapter: Adapter connected to a task which handles the output of the function
- Connection: A connection from a specific property on an input adapter to a specific property on an output adapter
- Dynamic split markers (DSM): If a dynamic split occurs, a DSM is created. These markers are handled by adapters, connections and tasks
- DSMS: List of DSM, represents the split state of a connection or node
- Select markers (SM): If a select (condition based split) occurs, for each branch, a select marker is created. These marrkers are handled by adapters, connections and tasks
- SMS: Set of selection marks, represents a sequence of conditions
- SMSC: Set of SMS, represents all options with which a a connection can be provided

## General constraints
1. Each task has exactly one output adapter
2. Each task has exactly one primary input adapter. The prrimary is the first input adapter reached (reached means that all input variables of the input adapter are connected)
3. Each pipeline has exactly one input and one output task
   1. The input task has no input adapter
   2. The DSMS of the output task must be empty
   3. The SMSC of the output task must be empty
4. Each task has 0..* secundary input adapters
5. A secundary input adapter must be reached via a cycle
6. A connection has a defined DSMS and a non-empty SMSC (each of the SMS can lead to the availability of the output)
7. Rules for SMSC
   1. If a SM x is part of all SMS of a SMSC, x is removed from all SMS of the SMSC
   2. Empty SMS are removed from a SMSC
8. An input adapter variable can be connected to a set of connections.
   1. All these connections must have the same DSMS
   2. The SMSC have to be pairwise distinct for all connections (all SMS are normalized so that all SMS have SM of the same kind, missing SM are replaced with a any marker)
   3. The DSMS of an input variable is defined as the DSMS of any connection
   4. The set of SMS of the input variable is defined as the union over all SMSC for all connections
9. An input adapter consists of a set of input adapter variables
   5. The SMSC of an input adapter is defined as the intersection of all SMSC of its variables
   6. The SMSC of an input adapter must not be empty
   7. The DSMS of an input adapter is defined the max DSMS of any of its inputs
   8. Each DSMS of a variable must be a sublist of the input adapter DSMS
10. The DSMS and SMSC of the output adapter are defined as DSMS and SMSC of the primary input adapter

## Cycle constraints
1. First, the graph is completely evaluated without loops. Each secondary input adapter is pushed on a list
2. For a specific loop input adapter, for a specific SMS S
    1. Define X as the max subset of SM of SMS, where foreach SM x in X, there is no SM y in any SMS Y of the SMSC of the primary input adapter where y and x have the same type
    2. Define W as S without X, W must be in the SMSC of the primary input adapter
    3. The graph is now traversed from the input node
        1. Secondary input adapters are handled like primary input adapters
        2. If a condition SelectionOutputAdapter is encountered, which is of the type of any SM in X, 
            - all paths with a different SM are marked as resolved
        3. If the starting secondary input adapter is encountered, the path is marked as resolved
        4. Any input, that was also available at the starting node, is marked as resolved
        5. A SMS of an input adapter is marked as resolved if any of its inputs are marked as an 
        6. Any other encountered input is marked as unresolved
        7. At At the end, there must not be an ending node with a SMS that is marked as unresolved
3. Conditions which go into loops are then added to the list of SMS, as to complete select complettness check (as they will leave the loop sooner or later)