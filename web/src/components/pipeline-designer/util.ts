import { Node } from "@baklavajs/core"
import axios from "axios";
import * as api from "@/data/api";

/**
 * Gets a copy of the position of a Node
 * 
 * @param node the Node to get the position of
 * @returns the position of node
 */
export function positionOfNode(node: Node): { x: number, y: number } {
    const position = (node as any).position;
    return {
        x: position.x,
        y: position.y
    }
}

/**
 * Makes a get request to the api to get a node schema by name/id
 * 
 * @param name the name/id of the node schema to get
 * @returns the NodeSchema
 */
export async function getNodeSchema(name: string): Promise<api.NodeSchema | undefined> {
    if (name) {
        try {
            const response = await axios.get(`/api/node-schemas/${name}`);
            return response.data;
        } catch {
            return undefined;
        }
    } else {
        return undefined;
    }
}
    

/**
 * Helper function to partition an array into a map of subarrays
 * Each item of the original array gets put into the array with the 
 * key the filter function calculated
 * 
 * @param array The array to split into chunks
 * @param filter The funcito with sorts the items into the chunks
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
 * @param value the value to serch fore
 * @returns the key of value
 */
export function getKeyByValue<T, R>(map: Map<T, R>, value: R): T | undefined {
    return [...map].find(([key, val]) => val == value)?.[0]
}

/**
 * Converts a name in an input interface name
 * Input interface have a trailing space character
 * to safely distinguish them from output interfaces
 * 
 * @param name the name of the input interface
 * @returns name with a trailing space character
 */
export function toInputInterfaceName(name: string): string {
    return name + " ";
}

/**
 * Converts a name in an output interface name
 * Output interface have a leading space character
 * to safely distinguish them from input interfaces
 * 
 * @param name the name of the output interface
 * @returns name with a leading space character
 */
export function toOutputInterfaceName(name: string): string {
    return " " + name;
}

/**
 * Converts an input interface name back to the original name
 * by removing the trailing space character
 * 
 * @param name the internal input interface name
 * @returns name without the trailing space character
 */
export function fromInputInterfaceName(name: string): string {
    return name.slice(0, -1);
}

/**
 * Converts an output interface name back to the original name
 * by removing the leading space character
 * 
 * @param name the internal output interface name
 * @returns name without the leading space character
 */
export function fromOutputInterfaceName(name: string): string {
    return name.substring(1);
}