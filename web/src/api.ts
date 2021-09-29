import axios from "axios";
import * as api from "@/data/api";
import { notifications } from "./plugins/notificationHandler";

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
    } catch (e) {
        console.error(e);
        notifications.showError("Cannot get pipelines");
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
    } catch (e) {
        console.error(e);
        notifications.showError(`Cannot get node schma ${id}`);
        return undefined;
    }
}

/**
 * Gets the ids of all NodeSchemas
 *
 * @returns An array of all NodeSchemas
 */
export async function getNodeSchemas(): Promise<string[] | undefined> {
    try {
        return (await axios.get("/api/node-schemas")).data.array;
    } catch (e) {
        console.error(e);
        notifications.showError(`Cannot get node schmas`);
        return undefined;
    }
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
        console.error(e);
        notifications.showError(`Cannot get meta pipeline ${id}`);
        return undefined;
    }
}

/**
 * Get execution by id
 * @param id the id of the Execution
 * @returns The Execution if found, otherwise undefined
 */
export async function getExecution(
    id: string
): Promise<api.PipelineExecution | undefined> {
    try {
        const result = await axios.get(
            `/api/pipeline-executions/${fixedEncodeURIComponent(id)}`
        );

        return result.data;
    } catch (e) {
        console.error(e)
        notifications.showError(`Cannot get execution ${id}`);
        return undefined;
    }
}

/**
 * Get execution by id
 * @param id the id of the Execution
 * @returns The Execution if found, otherwise undefined
 */
export async function getDataFrame(
    id: string
): Promise<api.DataFrame | undefined> {
    try {
        const result = await axios.get(
            `/api/data-frames/${fixedEncodeURIComponent(id)}`
        );

        return result.data;
    } catch (e) {
        console.error(e);
        notifications.showError(`Cannot get data frame ${id}`);
        return undefined;
    }
}

/**
 * Gets the MetaPipelineConfigSchema of a MetaPipeline by its id
 * 
 * @param id the id of the MetaPipeline
 * @returns The corresponding MetaPipelineConfigSchema if found, otherwise undefined
 */
export async function getMetaPipelineConfigSchema(id: string): Promise<api.MetaPipelineConfigSchema | undefined> {
    try {
        const result = await axios.get(`/api/meta-pipelines/${fixedEncodeURIComponent(id)}/config-schema`);
        return result.data
    } catch (e) {
        console.error(e);
        notifications.showError(`Cannot get config schema of meta pipeline ${id}`);
        return undefined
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
    } catch (e) {
        console.error(e);
        notifications.showError(`Cannot update meta pipeline ${id}`);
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
    } catch (e) {
        console.error(e);
        notifications.showError(`Cannot add meta pipeline ${id}`);
    }
}

/**
 * Validates a MetaPipeline
 *
 * @param pipeline The MetaPipeline that should be validated
 */
export async function validateMetaPipeline(
    pipeline: api.MetaPipeline
): Promise<api.PipelineValidationResult | undefined> {
    try {
        return (await axios.post(
            `/api/validation`,
            pipeline
        )).data;
    } catch (e) {
        console.error(e);
        notifications.showError(`Cannot validate meta pipeline ${pipeline?.id}`);
        return undefined
    }
}

/**
 * Adds an execution for a pipeline with a specified parameter configuration set
 * 
 * @param executionId the id of the execution
 * @param pipelineId the id of the pipeline
 * @param configSet the configuration set of the execution for the pipeline
 */
export async function addExecution(
    executionId: string,
    pipelineId: string,
    configSet: api.MetaPipelineConfigSet
): Promise<void> {
    try {
        await axios.post(`/api/meta-pipelines/${fixedEncodeURIComponent(pipelineId)}/executions`,
            {
                id: executionId,
                config: configSet
            });
    } catch (e) {
        console.error(e);
        notifications.showError(`Cannot add execution ${executionId}`);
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
    } catch (e) {
        console.error(e);
        notifications.showError(`Cannot delete meta pipeline ${id}`);
    }
}

/**
 * Validates the specified MetaPipeline by id.
 * 
 * @param id The id of the MetaPipeline to validate
 * @returns the PipelineValidationResult
 */
export async function validatePipelineById(
    id: string
): Promise<api.PipelineValidationResult | undefined> {
    try {
        return await (
            await axios.post(
                `/api/meta-pipelines/${fixedEncodeURIComponent(id)}/validation`
            )
        ).data;
    } catch(e) {
        console.error(e);
        notifications.showError(`Cannot validate meta pipeline ${id}`);
    }
}


/**
 * Checks if an id for a MetaPipeline is still available
 * @param id The id to check
 * @returns True if the id is still available, otherwise false
 */
export async function isMetaPipelineIdAvailable(id: string): Promise<boolean> {
    if (!id) {
        return false;
    }
    try {
        return (
            await axios.get(
                `/api/meta-pipelines/${fixedEncodeURIComponent(id)}/id-status`
            )
        ).data.available;
    } catch (e) {
        console.error(e);
        notifications.showError(`Cannot check if meta pipeline id ${id} is still available`);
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
    if (!id) {
        return false;
    }
    try {
        return (
            await axios.get(
                `/api/pipeline-executions/${fixedEncodeURIComponent(
                    id
                )}/id-status`
            )
        ).data.available;
    } catch (e) {
        console.error(e);
        notifications.showError(`Cannot check if execution id ${id} is still available`);
        return false;
    }
}

/**
 * Makes a get request to the api to get a pipeline execution status by id
 * 
 * @param id the id of the pipeline execution status to get
 * @returns the PipelineExecution
 */
export async function getExecutionStatus(id: string): Promise<api.PipelineExecution | undefined> {
    if (id) {
        try {
            const response = await axios.get(`/api/pipeline-executions/${fixedEncodeURIComponent(id)}`);
            return response.data;
        } catch(e) {
            console.error(e);
            notifications.showError(`Cannotget execution status of execution ${id}`);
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
export async function getAllPipelineExecutions(): Promise<
    api.PipelineExecutionStatus[] | undefined
> {
    try {
        return (await axios.get("/api/pipeline-executions")).data.array;
    } catch(e) {
        console.error(e);
        notifications.showError(`Cannot get pipeline executions`);
        return undefined;
    }
}

/*
 * Gets all plots and returns them as array of Plot.
 * 
 * @returns An array of all Plot
 */
export async function getPlots(): Promise<api.Plot[] | undefined> {
    try {
        return (await axios.get("/api/plots")).data.array
    } catch (e) {
        console.error(e);
        notifications.showError(`Cannot get all plots`);
        return undefined
    }
}

/**
 * Adds a Plot
 *
 * @param id  The id of the Plot
 * @param plotBody containing the plot type, executionID and plot data
 */
export async function addPlot(plotBody: api.PlotInput): Promise<void> {
    try {
        await axios.post(`/api/plots`, {
            name: plotBody.name,
            executionID: plotBody.executionID,
            type: plotBody.type,
            data: plotBody.data,
        });
    } catch(e) {
        console.error(e);
        notifications.showError(`Cannot add plot ${plotBody?.name}`);
    }
}

/**
 * Gets a Plot by id
 * 
 * @param id the id of the Plot
 * @returns The Plot if found, otherwise undefined
 */
export async function getPlot(id: string): Promise<api.Plot | undefined> {
    try {
        const result = await axios.get(`/api/plots/${fixedEncodeURIComponent(id)}`);
        return result.data
    } catch (e) {
        console.error(e);
        notifications.showError(`Cannot get plot ${id}`);
        return undefined
    }
}

/**
 * Updates a Plot
 * 
 * @param id The old id of the Plot
 * @param plotBody The new PlotBody, id may have changed
 */
export async function updatePlot(id: string, plotBody: api.PlotInput): Promise<void> {
    try {
        await axios.put(`/api/plots/${fixedEncodeURIComponent(id)}`, plotBody);
    } catch(e) {
        console.error(e);
        notifications.showError(`Cannot update plot ${id}`);
    }
}

/**
 * Deletes a Plot by id
 * 
 * @param id The id of the Plot to delete
 */
export async function deletePlot(id: string): Promise<void> {
    try {
        await axios.delete(`/api/plots/${fixedEncodeURIComponent(id)}`);
    } catch(e) {
        console.error(e);
        notifications.showError(`Cannot delete plot ${id}`);
    }
}

/** 
 * Requests all pipeline executions of the specified meta pipeline.
 *
 * @param id the id of the meta pipeline
 * @returns an array of PipelineExecutionStatus
 */
export async function getPipelineExecutions(
    id: string
): Promise<api.PipelineExecutionStatus[] | undefined> {
    try {
        return (
            await axios.get(
                `/api/meta-pipelines/${fixedEncodeURIComponent(id)}/executions`
            )
        ).data.array;
    } catch (e) {
        console.error(e);
        notifications.showError(`Cannot get executions of pipeline ${id}`);
        return undefined;
    }
}
