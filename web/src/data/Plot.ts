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
    remainderConfig: DataFrameEntry[]): {keys: DataFrameRow, metrics: DataFrameRow}[] {
        const cases = toCases(dataFrame, keyColumns);
        const extractedData: {keys: DataFrameRow, metrics: DataFrameRow}[] = []

        for (const [key, value] of cases) {
            const keysForCase: DataFrameRow = {entries: {}}
            const metricsForCase: DataFrameRow = {entries: {}}
            if (value.length > 1) {
                // ambiguous case
                const rowFound = false;
                for (const rowEntry of value) {
                    if (!rowFound) {
                        // check whether rowEntry fulfills constraints of remainderConfig
                        let passed = true;
                        for (const remainderColumn of remainderConfig) {
                            if (rowEntry.entries[remainderColumn.column].value != remainderColumn.value) {
                                passed = false;
                            }
                        }
                        if (passed) {
                            for (const keyColumnTitle of keyColumns) {
                                keysForCase.entries[keyColumnTitle] = {column: rowEntry.entries[keyColumnTitle].column, value: rowEntry.entries[keyColumnTitle].value }
                            }
                            for (const metricColumnTitle of metricColumns) {
                                metricsForCase.entries[metricColumnTitle] = {column: rowEntry.entries[metricColumnTitle].column, value: rowEntry.entries[metricColumnTitle].value} 
                            } 
                        }
                    }
                }

            } else if (value.length == 1){
                // unambiguous case
                for (const keyColumnTitle of keyColumns) {
                    keysForCase.entries[keyColumnTitle] = {column: value[0].entries[keyColumnTitle].column, value: value[0].entries[keyColumnTitle].value }
                }
                for (const metricColumnTitle of metricColumns) {
                    metricsForCase.entries[metricColumnTitle] = {column: value[0].entries[metricColumnTitle].column, value: value[0].entries[metricColumnTitle].value} 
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
    dataFrame: api.DataFrame,
    keyColumns: string[]): Map<string, DataFrameRow[]> {

    // create a copy of the data
    const dataFrameData: {
        [name: string]: string | number | boolean | string[] | number[] | boolean[];
    }[] = dataFrame.data;

    //initialize cases
    const cases = new Map<string, DataFrameRow[]>();

    //iterate through rows of data frame
    for(let rowIndex = 0; rowIndex < dataFrameData.length; rowIndex++) {

        // caseValues consists of the row-entries of the key column
        let caseValuesID = "";

        let nullEntry = false;

        //iterate through the key columns and initialize caseValues
        for (const keyColumn of keyColumns){
            if (dataFrameData[rowIndex][keyColumn] == "" || dataFrameData[rowIndex][keyColumn] == undefined || dataFrameData[rowIndex][keyColumn] == null) {
                nullEntry = true;
            }
            caseValuesID = caseValuesID + String(dataFrameData[rowIndex][keyColumn]) 
        }
        console.log(caseValuesID)

        if (!nullEntry) {
            const rowToPush: DataFrameRow = {entries: {}}
            for (const column in dataFrame.data[rowIndex]){
                rowToPush.entries[column] = {column: column, value:dataFrame.data[rowIndex][column]}
            }

            // append new row to the currently found rows of the keyColumns case
            const currentDataFrameEntries = cases.get(caseValuesID)
            if (currentDataFrameEntries == undefined) {
                const currentDataFrameEntries: DataFrameRow[] = [] 
                currentDataFrameEntries.push(rowToPush)
                cases.set(caseValuesID, currentDataFrameEntries)
            }else{
                currentDataFrameEntries.push(rowToPush)
                cases.set(caseValuesID, currentDataFrameEntries)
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