import { PlotType } from "./PlotType";
import { Application } from "vuetify/types/services/application";
import * as api from "@/data/api";
import { VAlert } from "vuetify/lib";

/**
 * Interface of a plot. Contains name, data, type and current display status. 
 */
export interface IPlot {
    name: string;
    type: PlotType;
    minimized: boolean;
    data: Map<
        string,
        string | number | boolean | string[] | number[] | boolean[] | DuplicateValueResolverResult
    >;
    dataFrame: api.DataFrame;
}
export class DuplicateValueResolverResult {
    type: string;
    result: any;
  
    constructor(type = "", result = undefined){
      this.type = type
      this.result = result
    }
  }

/**
 * 
 */
export interface DataFrameEntry{
    column: string,
    value: any
}

export interface RemainderConfig{
    entries: DataFrameEntry[]
}

/**
 * 
 */
export interface DataFrameRow{
    entries: { [column: string]: DataFrameEntry}
}


export function vectorSimilar(rowEntry: {[column: string]: DataFrameEntry}, remainderConfig: DataFrameEntry[]): boolean {
    let similar = true
    for (const remainderColumn of remainderConfig) {
        if (rowEntry[remainderColumn.column].value != remainderColumn.value) {
            similar = false
        }
    }
    return similar;
}

/**
 * only consider the first case encountered
 * ambiguous case
 * => if the filtered data has length greater than one, stop iterating through cases and return filtered data
 * not ambiguous case
 * => append thing
 * @param recentDataFrame 
 * @param keyColumns 
 * @param metricColumns 
 * @param remainderConfigs 
 * @returns 
 */
export function filterForSingleRemaindingConfig(recentDataFrame: api.DataFrame,
    keyColumns: string[],
    metricColumns: string[],
    remainderConfig: DataFrameEntry[]): api.DataFrame {

    const cases = toCases(recentDataFrame, keyColumns);
    const filteredData: api.DataFrame = {id: "1", data: [], dataType: {}}
    let ambiguousCaseFound = false;
    for (const [key, value] of cases) {
        if (value.length > 1) {
            // ambiguous case
            let counter = 0;
            if (!ambiguousCaseFound) {
                    // iterates through rows
                for (const rowEntry of value) {
                    // check whether rowEntry fulfills constraints of remainderConfig
                    let passed = true;
                    for (const remainderColumn of remainderConfig) {
                        if (rowEntry.entries[remainderColumn.column].value != remainderColumn.value) {
                            passed = false;
                        }
                    }

                    // check whether the metrics are not None
                    for (const metricColumnTitle of metricColumns) {
                        if (rowEntry.entries[metricColumnTitle].value === "" 
                            || rowEntry.entries[metricColumnTitle].value === undefined
                            || rowEntry.entries[metricColumnTitle].value === null) {
                                passed = false;
                            }
                    } 

                    // if passed, the function appends the row to the data frame rows
                    if (passed) {
                        // initialize row
                        const row: {[name: string]: string | number | boolean | string[] | number[] | boolean[]} = {}
                        for (const key in rowEntry.entries) {
                            row[rowEntry.entries[key].column] = rowEntry.entries[key].value            
                        }
                        // push whole row
                        counter++;
                        filteredData.data.push(row)
                    }
                    if (counter > 1) {
                        ambiguousCaseFound = true;
                    }
                }
            }
        } else if (value.length == 1){
            // unambiguous case

            // the data frame row is appended to the data frame rows
            // if passed, the function appends the row to the data frame rows
                // initialize row
            const row: {[name: string]: string | number | boolean | string[] | number[] | boolean[]} = {}
            for (const key in value[0].entries) {
                row[value[0].entries[key].column] = value[0].entries[key].value            
            }
            // push whole row
            filteredData.data.push(row)
        }else{
            //case has no rows, should not occur
        }
    }
    filteredData.dataType = recentDataFrame.dataType;
    return filteredData;
}


export function metricPassed(row: DataFrameRow, metricColumns: string[]): boolean {
    let metricPassed = true;
    for (const metricColumnTitle of metricColumns)  {             
        if (row.entries[metricColumnTitle].value === "" 
            || row.entries[metricColumnTitle].value === undefined
            || row.entries[metricColumnTitle].value === null) {
                metricPassed = false;
            }
    } 
    return metricPassed;
}

export function pushRowBasedOnRemainderConfig(dataFrame: api.DataFrame, rows: DataFrameRow[], remainderConfig: RemainderConfig, metricColumns: string[]): void {
    for (const row of rows) {
        if (vectorSimilar(row.entries, remainderConfig.entries) && metricPassed(row, metricColumns)) {
            const rowDataFrame: {[name: string]: string | number | boolean | string[] | number[] | boolean[]} = {}
            for (const key in row.entries) {
                rowDataFrame[row.entries[key].column] = row.entries[key].value            
            }
            dataFrame.data.push(rowDataFrame)
        }
    }
}

export function pushAll(dataFrame: api.DataFrame, rows: DataFrameRow[]): void {
    for (const row of rows) {
        const rowDataFrame: {[name: string]: string | number | boolean | string[] | number[] | boolean[]} = {}
        for (const key in row.entries) {
            rowDataFrame[row.entries[key].column] = row.entries[key].value;
        }
        dataFrame.data.push(rowDataFrame);
    }   
}

/**
     * Removes all duplicate values according to the remainderConfig.
     * @param keyColumns 
     * @param metricColumns 
     * @param remainderConfig 
     * @returns 
     */
export function filterForRemaindingConfigs(
    dataFrame: api.DataFrame,
    keyColumns: string[],
    metricColumns: string[],
    remainderConfigs: RemainderConfig[],
): api.DataFrame {
    const cases = toCases(dataFrame, keyColumns);
    const filteredData: api.DataFrame = {id: "1", data: [], dataType: {}}

    for (const [key, value] of cases) {
        if (value.length > 1) {
            // ambiguous case
            let caseFound = false;
            for (let configIndex = 0; configIndex < remainderConfigs.length; configIndex++) {
                if (!caseFound) {
                    let passedRows = 0;
                    for (const row of value) {
                        if (vectorSimilar(row.entries, remainderConfigs[configIndex].entries) && metricPassed(row, metricColumns)){
                            passedRows++;
                        }
                    }
                    if (passedRows == 0 && configIndex == remainderConfigs.length - 1) {
                        // push all
                        pushAll(filteredData, value);
                    } else if(passedRows == 1) {
                        // push and set push condition to false
                        pushRowBasedOnRemainderConfig(filteredData, value, remainderConfigs[configIndex], metricColumns);
                        caseFound = true;
                    } else if(passedRows > 1 && configIndex == remainderConfigs.length - 1) {
                        // push based on last remainder config
                        pushRowBasedOnRemainderConfig(filteredData, value, remainderConfigs[configIndex], metricColumns);
                    }
                }
            }

            if (remainderConfigs.length == 0) {
                pushAll(filteredData, value);
            }
        } else if (value.length == 1){
            // unambiguous case
            pushAll(filteredData, value);
        }else{
            //case has no rows, should not occur
        }
    }
    filteredData.dataType = dataFrame.dataType;
    return filteredData;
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
    remainderConfigs: RemainderConfig[]): {keys: DataFrameRow, metrics: DataFrameRow}[] {
        const filteredDataFrame = filterForRemaindingConfigs(dataFrame, keyColumns, metricColumns, remainderConfigs);
        const extractedData: {keys: DataFrameRow, metrics: DataFrameRow}[] = []
        for (const row of filteredDataFrame.data){
            const keys: DataFrameRow = {entries: {}};
            const metrics: DataFrameRow = {entries: {}};
            for (const keyColumn of keyColumns) {
                keys.entries[keyColumn] = {column: keyColumn, value: row[keyColumn]};
            }
            for (const metricColumn of metricColumns) {
                metrics.entries[metricColumn] = {column: metricColumn, value: row[metricColumn]};
            }
            extractedData.push({keys: keys, metrics: metrics});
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
export function toCases(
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
