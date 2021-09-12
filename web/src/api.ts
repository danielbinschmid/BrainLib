import axios from "axios";
import * as api from "@/data/api";

/**
 * Escapes a string so that it can be used in a url
 *
 * @see https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/encodeURIComponent
 * @param str The string to escape
 * @returns The escaped string
 */
export function fixedEncodeURIComponent(str: string): string {
    return encodeURIComponent(str).replace(
        /[!'()*]/g,
        (character) => "%" + character.charCodeAt(0).toString(16)
    );
}

/**
 * Gets all meta pipelines and returns them as array of MetaPipelineSummaries.
 *
 * @returns An array of all MetaPipelineSummaries
 */
export async function getMetaPipelines(): Promise<
    api.MetaPipelineSummary[] | undefined
> {
    try {
        return (await axios.get("/api/meta-pipelines")).data.array;
    } catch {
        return undefined;
    }
}

/**
 * Makes a get request to the api to get a node schema by id
 *
 * @param id the name/id of the node schema to get
 * @returns the NodeSchema, or undefined if loading was not possible
 */
export async function getNodeSchema(
    id: string
): Promise<api.NodeSchema | undefined> {
    try {
        const response = await axios.get(
            `/api/node-schemas/${fixedEncodeURIComponent(id)}`
        );
        return response.data;
    } catch {
        //TODO error notification
        return undefined;
    }
}

/**
 * Gets the ids of all NodeSchemas
 *
 * @returns An array of all NodeSchemas
 */
export async function getNodeSchemas(): Promise<string[] | undefined> {
    return (await axios.get("/api/node-schemas")).data.array;
}

/**
 * Gets a MetaPipeline by id
 *
 * @param id the id of the MetaPipeline
 * @returns The MetaPipeline if found, otherwise undefined
 */
export async function getMetaPipeline(
    id: string
): Promise<api.MetaPipeline | undefined> {
    try {
        const result = await axios.get(
            `/api/meta-pipelines/${fixedEncodeURIComponent(id)}`
        );
        return result.data;
    } catch (e) {
        //TODO error notification
        return undefined;
    }
}

/**
 * Updates a MetaPipeline
 *
 * @param id The old id of the MetaPipeline
 * @param pipeline The new MetaPipeline, id may have changed
 */
export async function updateMetaPipeline(
    id: string,
    pipeline: api.MetaPipeline
): Promise<void> {
    try {
        await axios.put(
            `/api/meta-pipelines/${fixedEncodeURIComponent(id)}`,
            pipeline
        );
    } catch {
        //TODO error notification
    }
}

/**
 * Adds a MetaPipeline
 *
 * @param id  The id of the MetaPipeline
 * @param description description of the pipeline to add
 */
export async function addMetaPipeline(
    id: string,
    description: string
): Promise<void> {
    try {
        await axios.post(`/api/meta-pipelines`, {
            id: id,
            description: description,
            metaNodes: [],
            connections: [],
        });
    } catch {
        //TODO error notification
    }
}

/**
 * Deletes a MetaPipeline by id
 *
 * @param id The id of the MetaPipeline to delete
 */
export async function deleteMetaPipeline(id: string): Promise<void> {
    try {
        await axios.delete(
            `/api/meta-pipelines/${fixedEncodeURIComponent(id)}`
        );
    } catch {
        //TODO error notification
    }
}

/**
 * Makes a get request to the api to get a data frame by id
 *
 * @param id the id of the data frame to get
 * @returns the DataFrame
 */
export async function getDataFrame(
    id: number
): Promise<api.DataFrame | undefined> {
    if (id) {
        try {
            const response = await axios.get(`/api/data-frames/${id}`);
            return response.data;
        } catch {
            return undefined;
        }
    } else {
        return undefined;
    }
}

/*
 * Checks if an id for a MetaPipeline is still available
 * @param id The id to check
 * @returns True if the id is still available, otherwise false
 */
export async function isMetaPipelineIdAvailable(id: string): Promise<boolean> {
    try {
        return (
            await axios.get(
                `/api/meta-pipelines/${fixedEncodeURIComponent(id)}/id-status`
            )
        ).data.available;
    } catch {
        return false;
    }
}

/**
 * Checks if an id for a PipelineExecution is still available
 * @param id The id to check
 * @returns True if the id is still available, otherwise false
 */
export async function isPipelineExecutionIdAvailable(
    id: string
): Promise<boolean> {
    try {
        return (
            await axios.get(
                `/api/pipeline-executions/${fixedEncodeURIComponent(
                    id
                )}/id-status`
            )
        ).data.available;
    } catch {
        return false;
    }
}

/**
 * Makes a get request to the api to get a pipeline execution by id
 *
 * @param id the id of the pipeline execution to get
 * @returns the PipelineExecution
 */
export async function getPipelineExecution(
    id: string
): Promise<api.PipelineExecution | undefined> {
    if (id) {
        try {
            const response = await axios.get(
                `/api/pipeline-execution/${fixedEncodeURIComponent(id)}`
            );
            return response.data;
        } catch {
            return undefined;
        }
    } else {
        return undefined;
    }
}

/**
 * Gets all pipeline executions and returns them as array of PipelineExecutionStatus.
 *
 * @returns An array of PipelineExecutionStatus
 */
export async function getPipelineExecutions(): Promise<
    api.PipelineExecutionStatus[] | undefined
> {
    try {
        return (await axios.get("/api/pipeline-executions")).data.array;
    } catch {
        return undefined;
    }
}

/**
 * Gets a plot for the specified id.
 *
 * @param id The id of the plot
 * @returns the specified plot
 */
export async function getPlot(id: string): Promise<api.Plot | undefined> {
    try {
        const result = await axios.get(
            `/api/plots/${fixedEncodeURIComponent(id)}`
        );
        return result.data;
    } catch {
        return undefined;
    }
}
