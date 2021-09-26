import { PipelineExecutionStatus } from "./api";

/**
 * PipelineExecutionStatus with a minimized flag
 */
export interface Execution extends PipelineExecutionStatus {
    minimized: boolean,
}