import { Plot } from "./api"

/**
 * Plot with a minimized flag
 */
export interface IPlot extends Plot {
    minimized: boolean;
}