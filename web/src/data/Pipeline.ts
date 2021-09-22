import { MetaPipelineSummary } from "./api";

/**
 * MetaPipelineSummary with a minimized flag
 */
export interface Pipeline extends MetaPipelineSummary {
    minimized: boolean
}