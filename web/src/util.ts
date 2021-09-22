/**
 * Helper function to partition an array into a map of subarrays
 * Each item of the original array is put into the array with the 
 * key the filter function calculated
 * 
 * @param array The array to split into chunks
 * @param filter The function which sorts the items into chunks
 * @returns a Map with all partitioned items
 */
 export function partition<T, S>(array: T[], filter: (item: T) => S): Map<S, T[]> {
    const result = new Map<S, T[]>();
    for (const item of array) {
        const category = filter(item);
        const categoryList = result.get(category);
        if (categoryList != undefined) {
            categoryList.push(item);
        } else {
            result.set(category, [item]);
        }
    }
    return result;
}

/**
 * Helper to get the key associated with a specific value in a map
 * 
 * @param map the map which contains the key/value pair
 * @param value the value to search for
 * @returns the key of value
 */
export function getKeyByValue<T, R>(map: Map<T, R>, value: R): T | undefined {
    return [...map].find(([key, val]) => val == value)?.[0]
}
