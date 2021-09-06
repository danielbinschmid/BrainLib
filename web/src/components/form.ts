import * as FormInput from "../data/FormInput";
import * as api from "../data/api";

/**
 * Generates a form input of the type autocomplete for the x-axis metric.
 * 
 * @param options for the x-axis of the plot 
 * @returns the IFormInput of the type autocomplete for the x-axis of the plot
 */
function xAxisMetric(options: string[] | number[] | boolean[]): FormInput.IFormInput {
    return FormInput.generateAutocomplete("x-Axis Metric", options);
}

/**
 * Generates a form input of the type autocomplete for the y-axis metric.
 * 
 * @param options for the y-axis of the plot 
 * @returns the IFormInput of the type autocomplete for the y-axis of the plot
 */
function yAxisMetric(options: string[] | number[] | boolean[]): FormInput.IFormInput {
    return FormInput.generateAutocomplete("y-Axis Metric", options);
}

/**
 * Generates a form input of the type autocomplete for the metrics to compare.
 * 
 * @param options for the metrics to compare of the plot
 * @returns the IFormInput of the type autocomplete for the metrics to compare of the plot
 */
function metricToCompare(options: string[] | number[] | boolean[]): FormInput.IFormInput {
    return FormInput.generateAutocomplete("Metric to Compare", options);
}

/**
 * Get the specific data from the DataFrame by name.
 * 
 * @param dataFrame which contains the data
 * @param name of the specific requested data 
 * @returns a list with the requested specific data out of the DataFrame
 */
export function getSpecificData(dataFrame: api.DataFrame, name: string): (string | number | boolean | string[] | number[] | boolean[])[] {
    const specificData: (string | number | boolean | string[] | number[] | boolean[])[] = [];

    for (const data in dataFrame.data) {
        specificData.push(dataFrame.data[data][name]);
    }

    return specificData;

}

/**
 * !!EXAMPLE!!
 * Defines the form for line charts.
 * 
 * @todo implement for dynamic generation
 * @returns the form input for line charts
 */
export function getLineChartInputs(dataFrame: api.DataFrame | null | undefined): {
    default: FormInput.IFormInput[];
    otherMetrics: FormInput.IFormInput[];
} {
    const lineChartInputs: {
        default: FormInput.IFormInput[];
        otherMetrics: FormInput.IFormInput[];
    } = {
        default: [],
        otherMetrics: [],
    };

    if (dataFrame != null && dataFrame != undefined) {
        //TODO implement
        lineChartInputs.default.push(xAxisMetric(Object.keys(dataFrame.dataType)));
        lineChartInputs.default.push(yAxisMetric(Object.keys(dataFrame.dataType)));

        const compareMetric: FormInput.IFormInput = metricToCompare(Object.keys(dataFrame.dataType));

        if (typeof (compareMetric.items) != "undefined") {
            for (const item of compareMetric.items) {
                if (dataFrame.dataType[item.toString()] == "String") {
                    //const child = FormInput.generateAutocomplete(item.toString(), )
                }
            }
        }
    }

    //TODO: replace example code
    lineChartInputs.default.push(xAxisMetric(["Dimension", "Training Size", "n"]));
    lineChartInputs.default.push(yAxisMetric(["Accuracy", "Similarity", "Probability (%)"]));

    const compareMetric: FormInput.IFormInput = metricToCompare(["VSA", "n", "bit"]);
    const vsa: FormInput.IFormInput = FormInput.generateCheckboxGroup("VSAs", ["BSC", "MAP-B", "HRR", "FHRR", "..."], false);
    const n: FormInput.IFormInput = FormInput.generateTextField("n", false);
    FormInput.connectFormInputs(compareMetric, vsa, "VSA");
    FormInput.connectFormInputs(compareMetric, n, "n");

    lineChartInputs.otherMetrics.push(compareMetric);
    lineChartInputs.otherMetrics.push(vsa);
    lineChartInputs.otherMetrics.push(n);

    return lineChartInputs;

}

/**
 * Defines the form for bar charts.
 * 
 * @todo implement
 * @returns the form input for bar charts
 */
export function getBarChart(dataFrame: api.DataFrame | null | undefined): {
    default: FormInput.IFormInput[];
    otherMetrics: FormInput.IFormInput[];
} {
    const barChartInputs: {
        default: FormInput.IFormInput[];
        otherMetrics: FormInput.IFormInput[];
    } = {
        default: [],
        otherMetrics: [],
    };

    if (dataFrame != null && dataFrame != undefined) {
        //TODO implement
    }

    //TODO: implement

    return barChartInputs;
}

/**
 * Defines the form for scatter plots.
 * 
 * @todo implement
 * @returns the form input for scatter plots
 */
export function getScatterPlot(dataFrame: api.DataFrame | null | undefined): {
    default: FormInput.IFormInput[];
    otherMetrics: FormInput.IFormInput[];
} {
    const scatterPlotInputs: {
        default: FormInput.IFormInput[];
        otherMetrics: FormInput.IFormInput[];
    } = {
        default: [],
        otherMetrics: [],
    };

    if (dataFrame != null && dataFrame != undefined) {
        //TODO implement
    }

    //TODO: implement

    return scatterPlotInputs;
}

/**
 * Defines the form for heat maps.
 * 
 * @todo implement
 * @returns the form input for heat maps
 */
export function getHeatMap(dataFrame: api.DataFrame | null | undefined): {
    default: FormInput.IFormInput[];
    otherMetrics: FormInput.IFormInput[];
} {
    const heatMapInputs: {
        default: FormInput.IFormInput[];
        otherMetrics: FormInput.IFormInput[];
    } = {
        default: [],
        otherMetrics: [],
    };

    if (dataFrame != null && dataFrame != undefined) {
        //TODO implement
    }

    //TODO: implement

    return heatMapInputs;
}

/**
 * Defines the form for confusion matrices.
 * 
 * @todo implement
 * @returns the form input for confusion matrices
 */
export function getConfusionMatrix(dataFrame: api.DataFrame | null | undefined): {
    default: FormInput.IFormInput[];
    otherMetrics: FormInput.IFormInput[];
} {
    const confusionMatrixInputs: {
        default: FormInput.IFormInput[];
        otherMetrics: FormInput.IFormInput[];
    } = {
        default: [],
        otherMetrics: [],
    };

    if (dataFrame != null && dataFrame != undefined) {
        //TODO implement
    }

    //TODO: implement

    return confusionMatrixInputs;
}