import axios from "axios";
import * as api from "@/data/api";

/**
 * Escapes a string so that it can be used in a url
 * 
 * @see https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/encodeURIComponent
 * @param str The string to escape
 * @returns The escaped string
 */
function fixedEncodeURIComponent(str: string): string {
    return encodeURIComponent(str).replace(/[!'()*]/g, character => '%' + character.charCodeAt(0).toString(16));
}

/**
 * Makes a get request to the api to get a node schema by id
 * 
 * @param id the name/id of the node schema to get
 * @returns the NodeSchema, ur undefined if loading was not possible
 */
export async function getNodeSchema(id: string): Promise<api.NodeSchema | undefined> {
    try {
        const response = await axios.get(`/api/node-schemas/${fixedEncodeURIComponent(id)}`);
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
    return (await axios.get("/api/node-schemas")).data.array
}

/**
 * Gets a MetaPipeline by id
 * 
 * @param id the id of the MetaPipeline
 * @returns The MetaPipeline if found, otherwise undefined
 */
export async function getMetaPipeline(id: string): Promise<api.MetaPipeline | undefined> {
    try {
        const result = await axios.get(`/api/meta-pipelines/${fixedEncodeURIComponent(id)}`);
        return result.data
    } catch(e) {
        //TODO error notification
        return undefined
    }
}

/**
 * Updates a MetaPipeline
 * 
 * @param id The old id of the MetaPipeline
 * @param pipeline The new MetaPipeline, id may have changed
 */
export async function updateMetaPipeline(id: string, pipeline: api.MetaPipeline): Promise<void> {
    try {
        await axios.put(`/api/meta-pipelines/${fixedEncodeURIComponent(id)}`, pipeline);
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
        await axios.delete(`/api/meta-pipelines/${fixedEncodeURIComponent(id)}`);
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
 export async function getDataFrame(id: number): Promise<api.DataFrame | undefined> {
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

/**
 * Makes a get request to the api to get a pipeline execution by id
 * 
 * @param id the id of the pipeline execution to get
 * @returns the PipelineExecution
 */
 export async function getPipelineExecution(id: string): Promise<api.PipelineExecution | undefined> {
    if (id) {
        try {
            const response = await axios.get(`/api/pipeline-execution/${fixedEncodeURIComponent(id)}`);
            return response.data;
        } catch {
            return undefined;
        }
    } else {
        return undefined;
    }
}