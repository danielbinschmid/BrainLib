import * as FormInput from "../../data/FormInput";
import * as api from "../../data/api";

/**
 * Generates a form input of the type autocomplete for the x-axis metric.
 * 
 * @param options for the x-axis of the plot 
 * @returns the IFormInput of the type autocomplete for the x-axis of the plot
 */
function xAxisMetric(options: (string | number | boolean | string[] | number[] | boolean[])[]): FormInput.IFormInput {
    return FormInput.generateAutocomplete("x-Axis Metric", options, true, true);
}

/**
 * Generates a form input of the type autocomplete for the y-axis metric.
 * 
 * @param options for the y-axis of the plot 
 * @returns the IFormInput of the type autocomplete for the y-axis of the plot
 */
function yAxisMetric(options: (string | number | boolean | string[] | number[] | boolean[])[]): FormInput.IFormInput {
    return FormInput.generateAutocomplete("y-Axis Metric", options, true, true);
}

/**
 * Generates a form input of the type autocomplete for the metrics to compare.
 * 
 * @param options for the metrics to compare of the plot
 * @returns the IFormInput of the type autocomplete for the metrics to compare of the plot
 */
function metricToCompare(options: (string | number | boolean | string[] | number[] | boolean[])[]): FormInput.IFormInput {
    return FormInput.generateAutocomplete("Metric to Compare", options, true, true);
}

/**
 * Filters all duplicates in the list.
 * 
 * @param data which should be filtered
 * @returns a filtered list without duplicates
 */
export function filterDataNoDuplicates(data: (string | number | boolean | string[] | number[] | boolean[])[]): (string | number | boolean | string[] | number[] | boolean[])[] {
    return data.filter((value, id, da) => da.indexOf(value) === id && value != null);
}

/**
 * Get a column of the data frame by name.
 * 
 * @param dataFrame which contains the specific column
 * @param name of the wanted column
 * @returns the values of the column in a list
 */
export function getColumn(dataFrame: api.DataFrame, name: string): (string | number | boolean | string[] | number[] | boolean[])[] {
    return dataFrame.data.map(data => data[name]);
}

/**
 * Get all keys of type "Float" and "Int" in DataFrame.dataTypes.
 * 
 * @param dataFrame which contains the information with which the inputs are generated
 * @returns a list with only DataFrame.dataTypes of type "Int" or "Float"
 */
export function onlyNumberOptions(dataFrame: api.DataFrame): string[] {
    const metricToCompareOptions: string[] = [];

    for (const key of Object.keys(dataFrame.dataTypes)) {
        if (dataFrame.dataTypes[key] == "int" || dataFrame.dataTypes[key] == "float") {
            metricToCompareOptions.push(key);
        }
    }

    return metricToCompareOptions;
}

/**
 * Generates the default input form with input "x-Axis Metric", "y-Axis Metric" and "Metric to Compare".
 * "Metric to Compare" dynamically generates a fourth input that depends
 * on the selected value of "Metric to Compare".
 * 
 * @param dataFrame which contains the information with which the inputs are generated
 * @returns two IFormInput lists, which contains the form inputs for the default form
 */
function defaultForm(dataFrame: api.DataFrame | null | undefined): {
    default: FormInput.IFormInput[];
    otherMetrics: FormInput.IFormInput[];
    optionals: FormInput.IFormInput[];
} {
    const inputs: {
        default: FormInput.IFormInput[];
        otherMetrics: FormInput.IFormInput[];
        optionals: FormInput.IFormInput[];
    } = {
        default: [],
        otherMetrics: [],
        optionals: []
    };

    if (dataFrame != null && dataFrame != undefined) {
        inputs.default.push(xAxisMetric(Object.keys(dataFrame.dataTypes)));
        inputs.default.push(yAxisMetric(onlyNumberOptions(dataFrame)));
        inputs.otherMetrics.push(metricToCompare(Object.keys(dataFrame.dataTypes)));

        const compareMetric = FormInput.getFormInput(inputs.otherMetrics, "Metric to Compare");

        if (compareMetric != null) {
            if (typeof (compareMetric.items) != "undefined") {
                for (const item of compareMetric.items) {
                    if (dataFrame.dataTypes[item.toString()] == "str" || dataFrame.dataTypes[item.toString()] == "int" || dataFrame.dataTypes[item.toString()] == "float") {
                        const child = FormInput.generateAutocompleteChips(item.toString(), filterDataNoDuplicates(getColumn(dataFrame, item.toString())), false, true);
                        FormInput.connectFormInputs(compareMetric, child, item.toString());
                        inputs.otherMetrics.push(child);
                    } else if (dataFrame.dataTypes[item.toString()] == "bool") {
                        const child = FormInput.generateCheckboxGroup(item.toString(), filterDataNoDuplicates(getColumn(dataFrame, item.toString())), false);
                        FormInput.connectFormInputs(compareMetric, child, item.toString());
                        inputs.otherMetrics.push(child);
                    }
                }
            }
        }
    }

    return inputs;
}

/**
 * Defines the form for line charts.
 * 
 * @param dataFrame which contains the information with which the inputs are generated
 * @returns the form input for line charts
 */
export function getLineChartInputs(dataFrame: api.DataFrame | null | undefined): {
    default: FormInput.IFormInput[];
    otherMetrics: FormInput.IFormInput[];
    optionals: FormInput.IFormInput[];
} {
    const lineChartInputs: {
        default: FormInput.IFormInput[];
        otherMetrics: FormInput.IFormInput[];
        optionals: FormInput.IFormInput[];
    } = {
        default: [],
        otherMetrics: [],
        optionals: [],
    };

    if (dataFrame != null && dataFrame != undefined) {
        lineChartInputs.default.push(FormInput.generateAutocomplete("x-Axis", Object.keys(dataFrame.dataTypes), true, true));
        lineChartInputs.otherMetrics.push(FormInput.generateAutocomplete("y-Axis", onlyNumberOptions(dataFrame)));
        lineChartInputs.optionals.push(FormInput.generateAutocomplete("Other config", Object.keys(dataFrame.dataTypes), true, false));

        const compareMetric = FormInput.getFormInput(lineChartInputs.optionals, "Other config");
        if (compareMetric != null) {
            if (typeof (compareMetric.items) != "undefined") {
                for (const item of compareMetric.items) {
                    if (dataFrame.dataTypes[item.toString()] == "str" || dataFrame.dataTypes[item.toString()] == "int" || dataFrame.dataTypes[item.toString()] == "float") {
                        const child = FormInput.generateAutocompleteChips(item.toString(), filterDataNoDuplicates(getColumn(dataFrame, item.toString())), false, false);
                        FormInput.connectFormInputs(compareMetric, child, item.toString());
                        lineChartInputs.optionals.push(child);
                    } else if (dataFrame.dataTypes[item.toString()] == "bool") {
                        const child = FormInput.generateCheckboxGroup(item.toString(), filterDataNoDuplicates(getColumn(dataFrame, item.toString())), false);
                        FormInput.connectFormInputs(compareMetric, child, item.toString());
                        lineChartInputs.optionals.push(child);
                    }
                }
            }
        }
    }

    

    return lineChartInputs;
}

/**
 * Defines the form for bar charts.
 * 
 * @param dataFrame which contains the information with which the inputs are generated
 * @returns the form input for bar charts
 */
export function getBarChart(dataFrame: api.DataFrame | null | undefined): {
    default: FormInput.IFormInput[];
    otherMetrics: FormInput.IFormInput[];
    optionals: FormInput.IFormInput[];
} {
    const barChartInputs: {
        default: FormInput.IFormInput[];
        otherMetrics: FormInput.IFormInput[];
        optionals: FormInput.IFormInput[];
    } = {
        default: [],
        otherMetrics: [],
        optionals: []
    };

    if (dataFrame != null && dataFrame != undefined) {
        barChartInputs.default.push(FormInput.generateAutocomplete("x-Axis", Object.keys(dataFrame.dataTypes), true, true));
        barChartInputs.otherMetrics.push(FormInput.generateAutocomplete("y-Axis", onlyNumberOptions(dataFrame)));
    }

    return barChartInputs;
}

/**
 * Defines the form for scatter plots.
 * 
 * @param dataFrame which contains the information with which the inputs are generated
 * @returns the form input for scatter plots
 */
export function getScatterPlot(dataFrame: api.DataFrame | null | undefined): {
    default: FormInput.IFormInput[];
    otherMetrics: FormInput.IFormInput[];
    optionals: FormInput.IFormInput[];
} {
    const inputs: {
        default: FormInput.IFormInput[];
        otherMetrics: FormInput.IFormInput[];
        optionals: FormInput.IFormInput[];
    } = {
        default: [],
        otherMetrics: [],
        optionals: [],
    };

    if (dataFrame != null && dataFrame != undefined) {
        inputs.default.push(FormInput.generateAutocomplete("x-Axis", Object.keys(dataFrame.dataTypes), true, true));
        inputs.otherMetrics.push(FormInput.generateAutocomplete("y-Axis", onlyNumberOptions(dataFrame)));
        inputs.optionals.push(FormInput.generateAutocomplete("Other config", Object.keys(dataFrame.dataTypes), true, false));

        const compareMetric = FormInput.getFormInput(inputs.optionals, "Other config");
        if (compareMetric != null) {
            if (typeof (compareMetric.items) != "undefined") {
                for (const item of compareMetric.items) {
                    if (dataFrame.dataTypes[item.toString()] == "str" || dataFrame.dataTypes[item.toString()] == "int" || dataFrame.dataTypes[item.toString()] == "float") {
                        const child = FormInput.generateAutocompleteChips(item.toString(), filterDataNoDuplicates(getColumn(dataFrame, item.toString())), false, false);
                        FormInput.connectFormInputs(compareMetric, child, item.toString());
                        inputs.optionals.push(child);
                    } else if (dataFrame.dataTypes[item.toString()] == "bool") {
                        const child = FormInput.generateCheckboxGroup(item.toString(), filterDataNoDuplicates(getColumn(dataFrame, item.toString())), false);
                        FormInput.connectFormInputs(compareMetric, child, item.toString());
                        inputs.optionals.push(child);
                    }
                }
            }
        }
    }
    return inputs;
}

/**
 * Defines the form for heat maps.
 * 
 * @param dataFrame which contains the information with which the inputs are generated
 * @returns the form input for heat maps
 */
export function getHeatMap(dataFrame: api.DataFrame | null | undefined): {
    default: FormInput.IFormInput[];
    otherMetrics: FormInput.IFormInput[];
    optionals: FormInput.IFormInput[];
} {
    const heatMapInputs: {
        default: FormInput.IFormInput[];
        otherMetrics: FormInput.IFormInput[];
        optionals: FormInput.IFormInput[];
    } = {
        default: [],
        otherMetrics: [],
        optionals: []
    };

    if (dataFrame != null && dataFrame != undefined) {
        heatMapInputs.default.push(FormInput.generateAutocomplete("Horizontal", Object.keys(dataFrame.dataTypes), true, true));
        heatMapInputs.default.push(FormInput.generateAutocomplete("Vertical", Object.keys(dataFrame.dataTypes), true, true));
        heatMapInputs.otherMetrics.push(FormInput.generateAutocomplete("Metric", onlyNumberOptions(dataFrame)));
    }

    return heatMapInputs;
}

/**
 * Defines the form for confusion matrices.
 * 
 * @param dataFrame which contains the information with which the inputs are generated
 * @returns the form input for confusion matrices
 */
export function getConfusionMatrix(dataFrame: api.DataFrame | null | undefined): {
    default: FormInput.IFormInput[];
    otherMetrics: FormInput.IFormInput[];
    optionals: FormInput.IFormInput[];
} {
    const confusionMatrixInputs: {
        default: FormInput.IFormInput[];
        otherMetrics: FormInput.IFormInput[];
        optionals: FormInput.IFormInput[];
    } = {
        default: [],
        otherMetrics: [],
        optionals: [],
    };

    if (dataFrame != null && dataFrame != undefined) {
        confusionMatrixInputs.default.push(FormInput.generateAutocomplete("Horizontal", Object.keys(dataFrame.dataTypes), true, true));
        confusionMatrixInputs.default.push(FormInput.generateAutocomplete("Vertical", Object.keys(dataFrame.dataTypes), true, true));
        confusionMatrixInputs.otherMetrics.push(FormInput.generateAutocomplete("Metric", onlyNumberOptions(dataFrame)));
    }

    return confusionMatrixInputs;
}