import { PlotType } from "../components/PlotType";

/**
 * Interface of a plot. Contains name, data, type and current display status. 
 */
export interface IPlot {
    name: string;
    type: PlotType;
    minimized: boolean;
    //data:...
}

/**
* Add example data to the plots array.
*/
export default function addPlotsExampleData(): IPlot[] {
    const plotsData: IPlot[] = [];
    plotsData.push({
        name: "language recognition",
        type: PlotType.LINE_CHART,
        minimized: false,
    });
    plotsData.push({
        name: "place recognition",
        type: PlotType.LINE_CHART,
        minimized: false,
    });
    plotsData.push({
        name: "gesture recognition",
        type: PlotType.LINE_CHART,
        minimized: false,
    });
    plotsData.push({
        name: "digit classification",
        type: PlotType.LINE_CHART,
        minimized: false,
    });
    plotsData.push({
        name: "DNA sequencing",
        type: PlotType.LINE_CHART,
        minimized: false,
    });
    plotsData.push({
        name: "MulTa-HDC",
        type: PlotType.LINE_CHART,
        minimized: false,
    });
    plotsData.push({
        name: "image recognition with MANN",
        type: PlotType.LINE_CHART,
        minimized: false,
    });
    plotsData.push({
        name: "Confusion Matrix Test",
        type: PlotType.CONFUSION_MATRIX,
        minimized: false,
    });
    return plotsData;
}
