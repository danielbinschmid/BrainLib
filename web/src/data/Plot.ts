import { PlotType } from "../components/PlotType";

let plotsData: Plot[] = [];

/**
 * Interface with data, current status and column size of the plots.
 */
export interface Plot {
    name: string;
    type: PlotType;
    columnSize: number;
    minimized: boolean;
    //data:...
}

/**
     * Add example data to the plots array.
     
addPlotsExampleData(): function {
    plotsData.push({
        name: "language recognition",
        type: PlotType.LINE_CHART,
        minimized: false,
        columnSize: 4,
    });
    this.plotsData.push({
        name: "place recognition",
        type: PlotType.LINE_CHART,
        minimized: false,
        columnSize: 4,
    });
    this.plotsData.push({
        name: "gesture recognition",
        type: PlotType.LINE_CHART,
        minimized: false,
        columnSize: 4,
    });
    this.plotsData.push({
        name: "digit classification",
        type: PlotType.LINE_CHART,
        minimized: false,
        columnSize: 4,
    });
    this.plotsData.push({
        name: "DNA sequencing",
        type: PlotType.LINE_CHART,
        minimized: false,
        columnSize: 4,
    });
    this.plotsData.push({
        name: "MulTa-HDC",
        type: PlotType.LINE_CHART,
        minimized: false,
        columnSize: 4,
    });
    this.plotsData.push({
        name: "image recognition with MANN",
        type: PlotType.LINE_CHART,
        minimized: false,
        columnSize: 4,
    });
}
*/
