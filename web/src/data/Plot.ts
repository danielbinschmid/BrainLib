import { Application } from "vuetify/types/services/application";
import { PlotType } from "../components/PlotType";
import * as api from "@/data/api";


/**
 * Interface of a plot. Contains name, data, type and current display status. 
 */
export interface IPlot {
    name: string;
    type: PlotType;
    minimized: boolean;
    data: Map<
        string,
        string | number | boolean | string[] | number[] | boolean[]
    >;
}


/**
 * 
 */
export interface DataFrameEntry{
    column: string,
    value: any
}

/**
 * 
 */
export interface DataFrameRow{
    entries: { [column: string]: DataFrameEntry}
}

/**
 * 
 * for keys: ignore null entries (obviously)
 * @param keyColumns 
 * @param metricColumns 
 * @param remainderConfig 
 * @returns 
 */
export function getRows(
    dataFrame: api.DataFrame,
    keyColumns: string[], // example above: ["a", "b"]
    metricColumns: string[], // example above: ["wrongs"]
    remainderConfig: DataFrameEntry[]): {keys: DataFrameEntry[], metrics: DataFrameEntry[]}[] {
        let cases = toCases(dataFrame, keyColumns);
        let extractedData: {keys: DataFrameEntry[], metrics: DataFrameEntry[]}[] = []

        for (let [key, value] of cases) {
            let keysForCase: DataFrameEntry[] = []
            let metricsForCase: DataFrameEntry[] = []
            if (value.length > 1) {
                // ambiguous case
                let rowFound = false;
                for (let rowEntry of value) {
                    if (!rowFound) {
                        // check whether rowEntry fulfills constraints of remainderConfig
                        let passed = true;
                        for (let remainderColumn of remainderConfig) {
                            if (rowEntry.entries[remainderColumn.column].value != remainderColumn.value) {
                                passed = false;
                            }
                        }

                        //
                        if (passed) {
                            // TODO: directly map int onto keys and metrics
                            for (var keyColumnIndex = 0; keyColumnIndex < keyColumns.length; keyColumnIndex++) {
                                metricsForCase.push({column: keyColumns[keyColumnIndex], value: key[keyColumnIndex]})
                            }
                            for (let metricColumnTitle of metricColumns) {
                                keysForCase.push({column: metricColumnTitle, value: rowEntry.entries[metricColumnTitle].value})
                            } 
                        }
                    }
                }

            } else if (value.length == 1){
                // unambiguous case
                for (var keyColumnIndex = 0; keyColumnIndex < keyColumns.length; keyColumnIndex++) {
                    metricsForCase.push({column: keyColumns[keyColumnIndex], value: key[keyColumnIndex]})
                }
                for (let metricColumnTitle of metricColumns) {
                    keysForCase.push({column: metricColumnTitle, value: value[0].entries[metricColumnTitle].value})
                } 
            }else{
                //case has no rows, should not occur
                console.log("no row for case")
            }
            extractedData.push({keys: keysForCase, metrics: metricsForCase})
        }
        return extractedData;
    }



/**
 * Maps an api.DataFrame to a data structure where for specified columns all the similar rows are listed. 
 * 
 * Rows for which an entry of a key column is not specified are ignored. 
 * Empty entries are assumed to be empty strings.
 * 
 * @param dataFrame 
 * @param keyColumns 
 * @returns 
 */
function toCases(
    dataFrame:api.DataFrame,
    keyColumns: string[]): Map<DataFrameEntry[], DataFrameRow[]> {

    // create a copy of the data
    let dataFrameData: {
        [name: string]: string | number | boolean | string[] | number[] | boolean[];
    }[] = dataFrame.data;

    //initialize cases
    let cases = new Map<DataFrameEntry[], DataFrameRow[]>();

    //iterate through rows of data frame
    for(var rowIndex = 0; rowIndex < dataFrameData.length; rowIndex++) {

        // caseValues consists of the row-entries of the key column
        let caseValues: DataFrameEntry[] = [];

        let nullEntry = false;

        //iterate through the key columns and initialize caseValues
        for (let keyColumn of keyColumns){
            if (dataFrameData[rowIndex][keyColumn] == "" || dataFrameData[rowIndex][keyColumn] == undefined || dataFrameData[rowIndex][keyColumn] == null) {
                nullEntry = true;
            }
            caseValues.push({column: keyColumn, value: dataFrameData[rowIndex][keyColumn]}); 
        }

        if (!nullEntry) {
            let rowToPush: DataFrameRow = {entries: {}}
            for (let column in dataFrame.data[rowIndex]){
                rowToPush.entries[column] = {column: column, value:dataFrame.data[rowIndex][column]}
            }

            // append new row to the currently found rows of the keyColumns case
            let currentDataFrameEntries = cases.get(caseValues)
            if (currentDataFrameEntries == undefined) {
                let currentDataFrameEntries: DataFrameRow[] = [] 
                currentDataFrameEntries.push(rowToPush)
                cases.set(caseValues, currentDataFrameEntries)
            }else{
                currentDataFrameEntries.push(rowToPush)
                cases.set(caseValues, currentDataFrameEntries)
            }
        }
        
    }
    return cases;   
}

export interface DataFrame {
    id: number;
    data: {
        [name: string]: string | number | boolean | string[] | number[] | boolean[];
    }[];
    dataType: {
        [name: string]: "String" | "Int" | "Float" | "Bool" | "List[string]" | "List[int]" | "List[float]" | "List[bool]";
    };
}