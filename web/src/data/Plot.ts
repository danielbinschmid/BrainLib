import { PlotType } from "./PlotType";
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
        string | number | boolean | string[] | number[] | boolean[] | DuplicateValueResolverResult
    >;
    dataFrame: api.DataFrame;
}

/**
 * Object used to resolve duplicates for keyColumn pairs for the plot computation.
 */
export class DuplicateValueResolverResult {
    type: string;
    result: any;
  
    constructor(type = "", result = undefined){
      this.type = type
      this.result = result
    }
  }

/**
 * Mapping of a data frame entry to its column.
 */
export interface DataFrameEntry{
    column: string,
    value: any
}

/**
 * List of DataFrameEntry s, used to resolve duplicate cases for the plot computation.
 */
export interface RemainderConfig{
    entries: DataFrameEntry[]
}

/**
 * A single data frame row, column descriptors are used as keys and DataFrameEntry objects as values.
 */
export interface DataFrameRow{
    entries: { [column: string]: DataFrameEntry}
}

/**
 * Checks if a data frame row matches with a RemainderConfig.
 * @param row the row of the data frame.
 * @param remainderConfig the RemainderConfig. 
 * @returns true if they match.
 */
export function vectorSimilar(row: {[column: string]: DataFrameEntry}, remainderConfig: DataFrameEntry[]): boolean {
    let similar = true
    for (const remainderColumn of remainderConfig) {
        if (row[remainderColumn.column].value != remainderColumn.value) {
            similar = false
        }
    }
    return similar;
}

/**
 * Checks if the metric columns of a data frame row are not None. 
 * @param row the row of the data frame.
 * @param metricColumns the metric columns of the data frame.
 * @returns true, if the metric value exists (is not empty string, undefined or null).
 */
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


/**
 * Takes a data frame and a list of potential data frame rows and pushes the rows, which matches with a RemainderConfig. 
 * @param dataFrame the data frame without the rows.
 * @param rows the potential rows to push.
 * @param remainderConfig the RemainderConfig.
 * @param metricColumns the metric columns of the plot.
 */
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

/**
 * Pushes rows to a data frame.
 * @param dataFrame the data frame without the rows.
 * @param rows the rows to push.
 */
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
 * Filters data frame to a data frame, where every ambigiuous case except of the first encountered one is discarded. Furthermore filters
 * the data frame with a single RemainderConfig.
 * 
 * @param recentDataFrame the input data frame.
 * @param keyColumns the key columns of the plot.
 * @param metricColumns the metric columns of the plot.
 * @param remainderConfigs the single RemainderConfig.
 * @returns the filtered data frame.
 */
export function filterForSingleRemaindingConfig(recentDataFrame: api.DataFrame,
    keyColumns: string[],
    metricColumns: string[],
    remainderConfig: DataFrameEntry[]): api.DataFrame {

    const cases = toCases(recentDataFrame, keyColumns);
    const filteredData: api.DataFrame = {id: "1", data: [], dataTypes: {}}
    let ambiguousCaseFound = false;
    for (const [key, value] of cases) {
        if (value.length > 1) {
            // ambiguous case
            let counter = 0;
            if (!ambiguousCaseFound) {
                for (const rowEntry of value) {
                    if (vectorSimilar(rowEntry.entries, remainderConfig) && metricPassed(rowEntry, metricColumns)){
                        pushAll(filteredData, [rowEntry]);
                        counter++;
                    }
                    if (counter > 1) {
                        ambiguousCaseFound = true;
                    }
                }
            }
        } else if (value.length == 1){
            // unambiguous case
            pushAll(filteredData, value);
        }
    }
    filteredData.dataTypes = recentDataFrame.dataTypes;
    return filteredData;
}

/**
 * Removes all duplicate values from a data frame according to a list of RemainderConfigs.
 * 
 * For each case it is checked, whether a RemainderConfig resolves the case uniquely. If not, the data frame contains at least two rows
 * of the not uniquely resolved case.
 * 
 * @param keyColumns the key columns of the plot.
 * @param metricColumns the metric columns of the plot.
 * @param remainderConfig the RemainderConfig.
 * @returns The filtered data frame in which each case of the original data frame still exists.
 */
export function filterForRemaindingConfigs(
    dataFrame: api.DataFrame,
    keyColumns: string[],
    metricColumns: string[],
    remainderConfigs: RemainderConfig[],
): api.DataFrame {
    const cases = toCases(dataFrame, keyColumns);
    const filteredData: api.DataFrame = {id: "1", data: [], dataTypes: {}}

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
        }
    }
    filteredData.dataTypes = dataFrame.dataTypes;
    return filteredData;
}

/**
 * Takes keyColumns, metricColumns and a remainderConfig and yields the filtered data frame in a compressed output data structure.
 * 
 * Implemented via filterForRemaindingConfigs which filteres the DataFrame with a remainderConfig. After filtering, the algorithm iterates 
 * one time over the extant rows to convert the filtered data frame into the compressed format.
 * @param keyColumns the key columns of the plot.
 * @param metricColumns the metric columns of the plot.
 * @param remainderConfig the remainder configuration of the plot.
 * @returns The filtered data frame in {keys: DataFrameRow, metrics: DataFrameRow}[] format. Each list entry fully represents a single row.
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
 * @param dataFrame the data frame for which the cases should be extracted.
 * @param keyColumns The key columns of the plot.
 * @returns A map, where each entry is one case. Strings are used to identify cases and a list of data frame rows is used as value mapping.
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
        let caseValuesID = '';
        let nullEntry = false;

        //iterate through the key columns and initialize caseValues
        for (const keyColumn of keyColumns){
            if (dataFrameData[rowIndex][keyColumn] == "" || dataFrameData[rowIndex][keyColumn] == undefined || dataFrameData[rowIndex][keyColumn] == null) {
                nullEntry = true;
            }
            caseValuesID = caseValuesID + ', "'+ String(dataFrameData[rowIndex][keyColumn]) + '"';
            // TODO: Concatenation-uniqueness check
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
